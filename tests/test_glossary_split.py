# SPDX-License-Identifier: Apache-2.0
"""The Glossary is an index page plus letter pages, each under a size cap (issue #562).

Glossary.md keeps its name and URL and carries the intro and a letter bar; the term rows live in
Glossary-<letters>.md. A page that grows past the cap, or a letter page the index forgets to link, fails here.
"""

import re
from pathlib import Path

from wikitext import glossary_pages

WIKI = Path(__file__).resolve().parent.parent / "docs" / "wiki"
SIZE_CAP = 40_000  # bytes; the single page was 300 KB
ROW = re.compile(r"^\| \*\*", re.MULTILINE)


def letter_pages(wiki: Path) -> list[Path]:
    return glossary_pages(wiki)[1:]


def split_problems(wiki: Path, cap: int = SIZE_CAP) -> list[str]:
    """What is wrong with the glossary pages in wiki: an unlinked or oversized letter page, a row on the index."""
    pages = letter_pages(wiki)
    index = (wiki / "Glossary.md").read_text(encoding="utf-8")
    problems = []
    if not pages:
        return ["no Glossary-<letters>.md page was found"]
    if ROW.search(index):
        problems.append("Glossary.md holds term rows; they belong on the letter pages")
    for page in pages:
        if f"]({page.name})" not in index:
            problems.append(f"Glossary.md does not link {page.name}")
        size = len(page.read_bytes())
        if size > cap:
            problems.append(f"{page.name} is {size} bytes, over the {cap} byte cap")
        if not ROW.search(page.read_text(encoding="utf-8")):
            problems.append(f"{page.name} has no term row")
    return problems


def test_the_index_links_every_letter_page_and_none_is_over_the_cap():
    assert len(letter_pages(WIKI)) >= 8, "the guard collected too few letter pages"
    assert split_problems(WIKI) == []


def test_a_term_row_is_on_exactly_one_page():
    seen: dict[str, str] = {}
    for page in letter_pages(WIKI):
        for line in page.read_text(encoding="utf-8").splitlines():
            if line.startswith("| **"):
                assert line not in seen, f"{line[:40]} is on {seen[line]} and {page.name}"
                seen[line] = page.name
    assert len(seen) > 900


def test_the_guard_bites(tmp_path):
    (tmp_path / "Glossary.md").write_text("# Glossary\n\n[A](Glossary-A.md)\n", encoding="utf-8")
    (tmp_path / "Glossary-A.md").write_text("# A\n\n| **a** | x |\n", encoding="utf-8")
    (tmp_path / "Glossary-B.md").write_text("# B\n\n| **b** | x |\n" + "| **c** | y |\n" * 10, encoding="utf-8")
    assert split_problems(tmp_path) == ["Glossary.md does not link Glossary-B.md"]
    assert any("over the 100 byte cap" in p for p in split_problems(tmp_path, cap=100))
    (tmp_path / "Glossary.md").write_text("# Glossary\n\n| **a** | x |\n", encoding="utf-8")
    assert any("holds term rows" in p for p in split_problems(tmp_path))
