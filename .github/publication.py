"""Package the validated Quarto site and check a manual GitHub publication."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
from urllib.request import urlopen
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

SITE = Path("book/_book")
OUT = Path("dist/release")
VERSION = re.compile(r"v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")
BOOK = "handbook-html.zip"
SUMS = "SHA256SUMS"


def check(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def downloads():
    paths = Path(".github/downloads.txt").read_text().splitlines()
    check(paths and all(re.fullmatch(r"(kits/)?[a-z][a-z0-9-]*\.zip", p) for p in paths),
          "Lista de downloads inválida")
    check(len({Path(p).name for p in paths} | {BOOK}) == len(paths) + 1, "Nomes repetidos")
    return paths


def check_version(tag, previous):
    match = VERSION.fullmatch(tag)
    check(match, "Use uma versão estável vX.Y.Z sem zeros à esquerda")
    candidate = tuple(map(int, match.groups()))
    for item in previous:
        old = VERSION.fullmatch(item)
        if old:
            check(candidate > tuple(map(int, old.groups())), f"Versão já usada ou anterior a {item}")


def gh(*args):
    return subprocess.check_output(["gh", *args], text=True).strip()


def preflight():
    repo = os.environ["GITHUB_REPOSITORY"]
    check(os.environ["GITHUB_EVENT_NAME"] == "workflow_dispatch"
          and os.environ["GITHUB_REF"] == "refs/heads/main", "Publicação restrita à main")
    check(gh("api", f"repos/{repo}/branches/main", "--jq", ".commit.sha") ==
          os.environ["GITHUB_SHA"], "A main mudou. Inicie outra execução.")
    tags = gh("api", "--paginate", f"repos/{repo}/tags?per_page=100", "--jq", ".[].name")
    releases = gh("api", "--paginate", f"repos/{repo}/releases?per_page=100", "--jq", ".[].tag_name")
    check_version(os.environ["VERSION"], tags.splitlines() + releases.splitlines())


def package():
    paths = downloads()
    check(SITE.is_dir() and not SITE.is_symlink(), "Site ausente")
    files = sorted(SITE.rglob("*"))
    check(not any(p.is_symlink() for p in files), "Link simbólico no site")
    check({p.relative_to(SITE).as_posix() for p in files if p.suffix == ".zip"} == set(paths),
          "Os ZIPs do site divergem do catálogo")
    OUT.mkdir(parents=True, exist_ok=True)
    for name in paths:
        with ZipFile(SITE / name) as archive:
            check(archive.namelist() and archive.testzip() is None, name)
        (OUT / Path(name).name).write_bytes((SITE / name).read_bytes())
    # Quarto links to the directory at the top of the sidebar. Support file:// too.
    for page in SITE.glob("*.html"):
        page.write_text(page.read_text().replace('href="./"', 'href="./index.html"'))
    check((SITE / "index.html").stat().st_size > 0, "Índice vazio")
    stamp = {"commit": os.environ["GITHUB_SHA"], "version": os.getenv("VERSION") or "preview"}
    (SITE / "publication.json").write_text(json.dumps(stamp) + "\n")
    with ZipFile(OUT / BOOK, "w") as book:
        for p in sorted(SITE.rglob("*")):
            rel = p.relative_to(SITE)
            if p.is_file() and not any(part.startswith(".") for part in rel.parts):
                book.writestr(ZipInfo(rel.as_posix()), p.read_bytes(), compress_type=ZIP_DEFLATED)
    names = sorted([BOOK] + [Path(p).name for p in paths])
    (OUT / SUMS).write_text("".join(f"{digest((OUT / n).read_bytes())}  {n}\n" for n in names))
    validate()


def validate():
    paths = downloads()
    expected = {Path(p).name for p in paths} | {BOOK, SUMS}
    check({p.name for p in OUT.iterdir()} == expected, "Pacote incompleto ou arquivo extra")
    hashes = {n: digest((OUT / n).read_bytes()) for n in expected}
    lines = "".join(f"{hashes[n]}  {n}\n" for n in sorted(expected - {SUMS}))
    check((OUT / SUMS).read_text() == lines, "SHA256SUMS divergente")
    with ZipFile(OUT / BOOK) as archive:
        check(archive.testzip() is None and archive.read("index.html"), "Livro corrompido")
        stamp = json.loads(archive.read("publication.json"))
        check(stamp == {"commit": os.environ["GITHUB_SHA"],
                        "version": os.getenv("VERSION") or "preview"}, "Revisão divergente")
        for name in paths:
            check(digest(archive.read(name)) == hashes[Path(name).name], name)
    return hashes


def verify_site():
    validate()
    root = os.environ["PAGE_URL"].rstrip("/") + "/"
    with ZipFile(OUT / BOOK) as archive:
        for name in ["publication.json", "index.html", *downloads()]:
            url = root + name + "?rev=" + os.environ["GITHUB_SHA"]
            for attempt in range(8):
                try:
                    with urlopen(url, timeout=20) as page:
                        check(page.read() == archive.read(name), f"Página divergente: {name}")
                    print("Pages OK", name)
                    break
                except (OSError, ValueError):
                    if attempt == 7:
                        raise
                    time.sleep(5)


def publish():
    hashes = validate()
    preflight()
    tag = os.environ["VERSION"]
    sha = os.environ["GITHUB_SHA"]
    repo = os.environ["GITHUB_REPOSITORY"]
    notes = (f"[Ler o livro]({os.environ['PAGE_URL']}) · [Revisão {sha[:8]}]"
             f"(https://github.com/{repo}/commit/{sha})\n\n"
             "Extraia handbook-html.zip para leitura offline. SHA256SUMS permite conferir os downloads.")
    print(gh("release", "create", tag, "--repo", repo, "--target", sha, "--latest",
             "--title", f"{repo.split('/')[-1]} · {tag}", "--notes", notes,
             *[str(OUT / n) for n in sorted(hashes)]))
    ref = gh("api", f"repos/{repo}/git/ref/tags/{tag}", "--jq", ".object.sha")
    check(ref == sha, "A tag não corresponde ao commit")
    release = json.loads(gh("api", f"repos/{repo}/releases/tags/{tag}"))
    observed = {a["name"]: a["digest"] for a in release["assets"] if a["state"] == "uploaded"}
    check(not release["draft"] and observed == {n: "sha256:" + h for n, h in hashes.items()},
          "Downloads da release divergentes")
    print("Release OK", tag, sha, len(hashes), "arquivos")


if __name__ == "__main__":
    {"package": package, "preflight": preflight, "site": verify_site, "publish": publish}[sys.argv[1]]()
