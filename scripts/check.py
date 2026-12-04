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
    return {folder.name + "/" + p.name: p for p in sorted(folder.iterdir())
            if p.suffix in {".md", ".py", ".csv"} and p.is_file()}


def skill(folder):
    name = folder.name
    raw = (folder / "SKILL.md").read_text()
    # This subset is valid YAML. The quoted description is a JSON string.
    m = re.fullmatch(
        r'---\nname: ([a-z0-9]+(?:-[a-z0-9]+)*)\ndescription: ("[^\n]*")\n---\n([\s\S]+)', raw)
    require(m and m[1] == name and len(name) <= 64, f"{name}: frontmatter")
    desc = json.loads(m[2])
    require(isinstance(desc, str) and 0 < len(desc.strip()) <= 1024, name)
    for section in ("Trigger", "Procedure", "Acceptance", "Validation"):
        require("## " + section + "\n\n" in raw, f"{name}: {section}")
    for file in ("template.md", "example.md", "references.md"):
        require(f"]({file})" in raw and (folder/file).is_file(), f"{name}: {file}")
    fields = lambda file: re.findall(r"^## (.+)$", (folder/file).read_text(), re.M)
    require(len(fields("template.md")) >= 3 and fields("template.md") == fields("example.md"),
            f"{name}: inconsistent record")
    require("https://" in (folder/"references.md").read_text(), f"{name}: sources")
    files = set(members(folder).values())
    pending, seen = [folder/"SKILL.md"], set()
    while pending:
        file = pending.pop()
        if file in seen:
            continue
        require(file in files and not file.is_symlink(), f"Invalid package member {file}")
        seen.add(file)
        if file.suffix != ".md":
            continue
        for url in re.findall(r"\]\(([^)]+)\)", file.read_text()):
            if not url.startswith("https://"):
                pending.append(folder/url)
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
    require((OUT/"search.json").stat().st_size > 0, "Missing search index")
    count = 0
    for p, page in pages.items():
        for link in page.links:
            u = urlsplit(link)
            if u.scheme or u.netloc:
                continue
            target = (p.parent/unquote(u.path)).resolve() if u.path else p
            if target.is_dir():
                target = target / "index.html"
            require(target.is_relative_to(OUT.resolve()) and target.is_file(), f"{p.name}: {link}")
            if u.fragment and target in pages:
                require(unquote(u.fragment) in pages[target].ids, f"{p.name}: {link}")
            count += 1
    expected_kits = {n+".zip" for n in names}
    require({p.name for p in (OUT/"kits").glob("*.zip")} == expected_kits,
            "Unexpected published archives. Move obsolete generated ZIPs out of book/_book/kits.")
    for name in names:
        with ZipFile(OUT/"kits"/(name+".zip")) as z:
            require(z.testzip() is None, name)
            files = members(ROOT/"skills"/name)
            require(sorted(z.namelist()) == sorted(files), name)
            for key, file in files.items():
                require(z.read(key) == file.read_bytes(), key)
    print(f"{len(pages)} pages, {count} local references, {len(names)} verified archives")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--html", action="store_true")
    args = parser.parse_args()
    names = []
    kits = BOOK/"kits"
    kits.mkdir(exist_ok=True)
    for folder in sorted((ROOT/"skills").iterdir()):
        if not folder.is_dir() or folder.name.startswith((".", "__")):
            continue
        skill(folder)
        names.append(folder.name)
        with ZipFile(kits/(folder.name+".zip"), "w") as z:
            for key, file in members(folder).items():
                z.writestr(ZipInfo(key), file.read_bytes())
    require(set(names) == {"agent-architecture", "agent-evals"}, "Check skill coverage")
    library = (BOOK/"pratica.qmd").read_text()
    require(set(re.findall(r"\]\(kits/([^/]+)\.zip\)", library)) == set(names),
            "Update skill downloads")
    coverage = (BOOK/"mapa.qmd").read_text()
    labels = [f"Lecture {i}" for i in range(1,16)] + ["Andrew Ng", "Terminal-Bench"]
    for label in labels:
        rows = [r for r in coverage.splitlines() if r.startswith("|"+label+"|")]
        require(len(rows) == 1, label)
        chapter, kit, source = re.findall(r"\]\(([^)]+)\)", rows[0])
        body = (BOOK/chapter).read_text()
        require(kit.split("#")[-1] in names and all(x in body for x in
                (kit, source, "{mermaid}", "## Exercício", "https://youtu.be/")), label)
    tree = (BOOK/"temas.qmd").read_text()
    require(tree.count('<details class="branch"') == 5, "Missing thematic branch")
    require("riscos.qmd#acidentes" in tree and "seguranca.qmd#caso-seguranca" in tree,
            "Missing safety coverage")
    for topic in ("workflows", "arquiteturas", "contexto", "riscos"):
        require(topic+".qmd" in tree and topic+".qmd" in coverage, topic)
    print(f"{len(names)} skills, {len(labels)} sessions")
    if args.html:
        html(names)


if __name__ == "__main__":
    main()
