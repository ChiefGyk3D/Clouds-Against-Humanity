# SPDX-License-Identifier: Apache-2.0
"""The plans, state, drift and recovery lesson is a short hub and parts, none of them long (issue #562).

The lesson was one page of about 1,400 lines. It is now a hub that keeps the page name and URL, the intro and the
banners, plus numbered part pages. The hub must list every part, each part must link back to the hub and stay under
a line cap, the manifest must hold the pages as one series with the hub first, and every exercise the hub indexes must
point at a part that really holds that heading. The text itself moved verbatim; that was proved once by script at the
split, since the old single page no longer exists to compare against.
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import gen_wiki_nav as gwn
from wikitext import page_text

ROOT = Path(__file__).resolve().parent.parent
WIKI = ROOT / "docs" / "wiki"
STEM = "Plans-State-Drift-and-Recovery"
SERIES = "Plans, state, drift and recovery"
MAX_PART_LINES = 450
PARTS = (
    f"{STEM}-Part-1-Reading-Plans-and-State",
    f"{STEM}-Part-2-State-Locking-and-Drift-Exercises",
    f"{STEM}-Part-3-Moving-and-Losing-State",
    f"{STEM}-Part-4-The-Drill-and-the-Checkpoint",
)
LINK = re.compile(r"\]\(([A-Za-z0-9_-]+)\.md(?:#([^)]*))?\)")


def part_names(wiki: Path) -> list[str]:
    return sorted(p.stem for p in wiki.glob(f"{STEM}-Part-*.md"))


def split_problems(wiki: Path, cap: int = MAX_PART_LINES, expected: tuple[str, ...] = PARTS) -> list[str]:
    """Every way the split is broken: a part missing or extra, one the hub does not list, a long part, no way back."""
    parts = part_names(wiki)
    problems = []
    if tuple(parts) != tuple(sorted(expected)):
        problems.append(f"parts are {parts}, expected {sorted(expected)}")
    hub = page_text(wiki / f"{STEM}.md")
    linked = [name for name, _ in LINK.findall(hub)]
    for name in parts:
        if name not in linked:
            problems.append(f"the hub does not list {name}")
        text = page_text(wiki / f"{name}.md")
        lines = len(text.splitlines())
        if lines > cap:
            problems.append(f"{name} is {lines} lines, over {cap}")
        if f"]({STEM}.md)" not in text:
            problems.append(f"{name} does not link back to the hub")
    return problems


def test_the_hub_lists_every_part_and_each_part_is_short():
    assert part_names(WIKI) == sorted(PARTS)
    assert split_problems(WIKI) == []


def test_every_exercise_the_hub_indexes_is_a_heading_of_the_part_it_names():
    hub = page_text(WIKI / f"{STEM}.md")
    index = [(n, a) for n, a in LINK.findall(hub) if n.startswith(f"{STEM}-Part-") and a]
    assert len(index) >= 11, "the hub indexes fewer than the eleven exercises"
    for name, anchor in index:
        text = page_text(WIKI / f"{name}.md")
        assert anchor in {gwn.slug(h) for h in re.findall(r"^#{2,3} (.+)$", text, re.MULTILINE)}, (name, anchor)


def test_the_manifest_holds_hub_and_parts_as_one_series_hub_first():
    m = gwn.read_manifest(ROOT)
    group = next(g["id"] for g in gwn.groups_of(m) if any(e["page"] == STEM for e in gwn.entries(m, g["id"])))
    rows = [e for e in gwn.entries(m, group) if e.get("series") == SERIES]
    assert [e["page"] for e in rows] == [STEM, *PARTS]


def test_the_split_check_bites(tmp_path):
    wiki = tmp_path
    for name in (STEM, *(f"{STEM}-Part-{i}-X" for i in (1, 2, 3))):
        body = "\n".join(["line"] * 10)
        (wiki / f"{name}.md").write_text(f"# t\n\n{body}\n[hub]({STEM}.md)\n", encoding="utf-8")
    hub = "\n".join(f"- [p]({STEM}-Part-{i}-X.md)" for i in (1, 2, 3))
    (wiki / f"{STEM}.md").write_text(f"# hub\n\n{hub}\n", encoding="utf-8")
    fake = tuple(f"{STEM}-Part-{i}-X" for i in (1, 2, 3))
    assert split_problems(wiki, expected=fake) == []
    assert any("expected" in p for p in split_problems(wiki, expected=(*fake, f"{STEM}-Part-4-X")))
    (wiki / f"{STEM}-Part-2-X.md").write_text("\n".join(["line"] * 500) + f"\n[hub]({STEM}.md)\n", encoding="utf-8")
    assert any("over" in p for p in split_problems(wiki, expected=fake))
    (wiki / f"{STEM}.md").write_text(f"# hub\n\n- [p]({STEM}-Part-1-X.md)\n", encoding="utf-8")
    assert any("does not list" in p for p in split_problems(wiki, expected=fake))
    (wiki / f"{STEM}-Part-3-X.md").write_text("# t\n", encoding="utf-8")
    assert any("does not link back" in p for p in split_problems(wiki, expected=fake))
