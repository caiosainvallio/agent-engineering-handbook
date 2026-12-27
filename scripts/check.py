"""Validate this repository's deliberately narrow, dependency-free skill format."""

import argparse
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "book"
OUT = BOOK / "_book"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def members(folder):
    return {
        folder.name + "/" + p.name: p
        for p in sorted(folder.iterdir())
        if p.suffix in {".md", ".py", ".csv"} and p.is_file()
    }


def application():
    src = ROOT / "reference"
    files = [src / name for name in ("README.md", "apple.swift", "verify.py", "ci.py")]
    files += sorted((src / "editais").glob("*.py")) + sorted(
        (src / "tests").glob("*.py")
    )
    files += sorted(
        f for f in (src / "evidence").rglob("*") if f.suffix in (".json", ".jsonl")
    )
    return {"reference/" + str(p.relative_to(src)): p for p in files} | {
        "reference/gate.py": ROOT / "skills/agent-evals/gate.py"
    }


def extra_archives():
    app = ROOT / "investigation"
    files = [
        app / "README.md",
        *sorted((app / "investiga").glob("*.py")),
        *sorted((app / "tests").glob("*.py")),
    ]
    files.extend(
        f
        for f in (app / "evidence").rglob("*")
        if f.suffix in (".json", ".jsonl", ".patch")
    )
    lab = ROOT / "labs"
    exercises = [
        lab / name
        for name in ("README.md", "starter.py", "solution.py", "check.py", "field.py", "usage.py", "local_field.py", "local_review.py",
                     "paired.py", "paired_review.py", "paired_report.py", "contract_check.py",
                     "bounded.py", "bounded_review.py", "revisions.py")
    ]
    exercises.append(ROOT / "tests/test_revisions.py")
    exercises.extend(
        f for f in (lab / "evidence").glob("*") if f.suffix in (".json", ".jsonl")
    )
    # Field comparisons use the exact helpers from the two matched skill packages.
    exercises.extend(file for skill in ("agent-architecture", "agent-evals")
                     for file in members(ROOT / "skills" / skill).values())
    return {
        name: {str(f.relative_to(ROOT)): f for f in members}
        for name, members in (("investiga.zip", files), ("laboratorios.zip", exercises))
    }


def skill(folder):
    name = folder.name
    raw = (folder / "SKILL.md").read_text()
    # This subset is valid YAML. The quoted description is a JSON string.
    m = re.fullmatch(
        r'---\nname: ([a-z0-9]+(?:-[a-z0-9]+)*)\ndescription: ("[^\n]*")\n---\n([\s\S]+)',
        raw,
    )
    require(m and m[1] == name and len(name) <= 64, f"{name}: frontmatter")
    desc = json.loads(m[2])
    require(isinstance(desc, str) and 0 < len(desc.strip()) <= 1024, name)
    for section in ("Trigger", "Procedure", "Acceptance", "Validation"):
        require("## " + section + "\n\n" in raw, f"{name}: {section}")
    for file in ("template.md", "example.md", "references.md"):
        require(f"]({file})" in raw and (folder / file).is_file(), f"{name}: {file}")
    fields = lambda file: re.findall(r"^## (.+)$", (folder / file).read_text(), re.M)
    require(
        len(fields("template.md")) >= 3
        and fields("template.md") == fields("example.md"),
        f"{name}: inconsistent record",
    )
    require("https://" in (folder / "references.md").read_text(), f"{name}: sources")
    files = set(members(folder).values())
    pending, seen = [folder / "SKILL.md"], set()
    while pending:
        file = pending.pop()
        if file in seen:
            continue
        require(
            file in files and not file.is_symlink(), f"Invalid package member {file}"
        )
        seen.add(file)
        if file.suffix != ".md":
            continue
        for url in re.findall(r"\]\(([^)]+)\)", file.read_text()):
            if not url.startswith("https://"):
                pending.append(folder / url)
    require(seen == files, f"{name}: unreachable resources {files-seen}")


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids, self.links = set(), []
        self.feed(path.read_text())

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.add(a["id"])
        for key in ("href", "src"):
            if a.get(key):
                self.links.append(a[key])


def html(names):
    pages = {p.resolve(): Page(p) for p in OUT.glob("*.html")}
    expected = {p.stem for p in BOOK.glob("*.qmd")}
    require(expected == {p.stem for p in pages}, "Missing or stale HTML")
    require((OUT / "search.json").stat().st_size > 0, "Missing search index")
    workshop = pages[(OUT / "palestras.html").resolve()]
    for number in range(1, 25):
        require(f"p{number}" in workshop.ids, f"Missing rendered talk section {number}")
    count = 0
    for p, page in pages.items():
        for link in page.links:
            u = urlsplit(link)
            if u.scheme or u.netloc:
                continue
            target = (p.parent / unquote(u.path)).resolve() if u.path else p
            if target.is_dir():
                target = target / "index.html"
            require(
                target.is_relative_to(OUT.resolve()) and target.is_file(),
                f"{p.name}: {link}",
            )
            if u.fragment and target in pages:
                require(unquote(u.fragment) in pages[target].ids, f"{p.name}: {link}")
            count += 1
    expected_kits = {n + ".zip" for n in names}
    require(
        {p.name for p in (OUT / "kits").glob("*.zip")} == expected_kits,
        "Unexpected published archives. Move obsolete generated ZIPs out of book/_book/kits.",
    )
    for name in names:
        with ZipFile(OUT / "kits" / (name + ".zip")) as z:
            require(z.testzip() is None, name)
            files = members(ROOT / "skills" / name)
            require(sorted(z.namelist()) == sorted(files), name)
            for key, file in files.items():
                require(z.read(key) == file.read_bytes(), key)
    for name, items in extra_archives().items():
        with ZipFile(OUT / name) as z:
            require(z.testzip() is None and set(z.namelist()) == set(items), name)
            for k, f in items.items():
                require(z.read(k) == f.read_bytes(), k)
    with ZipFile(OUT / "editais.zip") as z:
        files = application()
        require(
            z.testzip() is None and sorted(z.namelist()) == sorted(files),
            "Reference ZIP",
        )
        for key, file in files.items():
            require(z.read(key) == file.read_bytes(), key)
    print(
        f"{len(pages)} pages, {count} local references, {len(names)} skills and 3 project/lab archives verified"
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--html", action="store_true")
    args = parser.parse_args()
    names = []
    kits = BOOK / "kits"
    kits.mkdir(exist_ok=True)
    for folder in sorted((ROOT / "skills").iterdir()):
        if not folder.is_dir() or folder.name.startswith((".", "__")):
            continue
        skill(folder)
        names.append(folder.name)
        with ZipFile(kits / (folder.name + ".zip"), "w") as z:
            for key, file in members(folder).items():
                z.writestr(ZipInfo(key), file.read_bytes())
    require(set(names) == {"agent-architecture", "agent-evals"}, "Check skill coverage")
    library = (BOOK / "pratica.qmd").read_text()
    require(
        set(re.findall(r"\]\(kits/([^/]+)\.zip\)", library)) == set(names),
        "Update skill downloads",
    )
    coverage = (BOOK / "mapa.qmd").read_text()
    labels = [f"Lecture {i}" for i in range(1, 16)] + ["Andrew Ng", "Terminal-Bench"]
    for label in labels:
        rows = [r for r in coverage.splitlines() if r.startswith("|" + label + "|")]
        require(len(rows) == 1, label)
        chapter, kit, source = re.findall(r"\]\(([^)]+)\)", rows[0])
        body = (BOOK / chapter).read_text()
        require(
            kit.split("#")[-1] in names
            and all(
                x in body
                for x in (kit, source, "{mermaid}", "## Exercício", "https://youtu.be/")
            ),
            label,
        )
    require(
        (ROOT / "skills/agent-architecture/handoff.md").read_bytes()
        == (ROOT / "skills/agent-evals/handoff.md").read_bytes(),
        "Handoff contract drift",
    )
    for name, items in extra_archives().items():
        with ZipFile(BOOK / name, "w") as z:
            for k, f in sorted(items.items()):
                z.writestr(ZipInfo(k), f.read_bytes(), compress_type=8)
    with ZipFile(BOOK / "editais.zip", "w") as z:
        for key, file in application().items():
            z.writestr(ZipInfo(key), file.read_bytes(), compress_type=8)
    tree = (BOOK / "temas.qmd").read_text()
    require(tree.count('<details class="branch"') == 5, "Missing thematic branch")
    require(
        "riscos.qmd#acidentes" in tree and "seguranca.qmd#caso-seguranca" in tree,
        "Missing safety coverage",
    )
    for topic in ("workflows", "arquiteturas", "contexto", "riscos"):
        require(topic + ".qmd" in tree and topic + ".qmd" in coverage, topic)
    print(f"{len(names)} skills, {len(labels)} sessions")
    if args.html:
        html(names)


if __name__ == "__main__":
    main()
