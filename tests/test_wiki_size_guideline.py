# SPDX-License-Identifier: Apache-2.0
"""No wiki page is longer than MAX_PAGE_LINES unless it is on a ratcheting allowlist (issue #563, epic #558).

The size guideline is in docs/wiki-authoring.md. A page counts by its author text: the generated navigation and
contents blocks are taken out (tests/wikitext.page_text), because they are not something an author writes or a reader
scrolls past on purpose. Every page file in docs/wiki/ is checked, the generated Contents, _Sidebar and Home included.
The four allowlisted author pages in LONG_PAGES are the only exceptions; the generated files stay under the limit, so
none is excluded.

The allowlist holds the pages that were over the limit when the guideline was written, with their line counts.
It only goes down:
  - a page not on the list that is over the limit fails (split it, or write a shorter page);
  - a listed page that grows past its recorded count fails;
  - a listed page that is at or under the limit fails until its entry is removed;
  - a listed page that is shorter than recorded but still over the limit fails until the entry is lowered
    to its new count, so the ratchet never leaves slack to grow back into;
  - a listed page that no longer exists fails.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from wikitext import page_text

WIKI = Path(__file__).resolve().parent.parent / "docs" / "wiki"

# The limit is a hard cap, not a target. Parts of a split page stay under about 450 lines (see docs/wiki-authoring.md);
# 1,000 is the line past which the data splits cleanly: on 2026-12-01 four pages were over it and the next longest
# was 969, and every hub and part was under 450.
MAX_PAGE_LINES = 1000

# Pages over MAX_PAGE_LINES and their recorded line counts. Remove an entry when its page is split or cut to the
# limit; lower it when the page shrinks. Never raise one, and never add a page: split it instead (issue #562).
LONG_PAGES = {
    "IPv6-Adoption-and-Handling-It-Safely": 1029,
    "Packet-Filters-Compared-iptables-nftables-ufw-pf": 1016,
    "Behind-a-CDN-Real-Client-IPs-and-OSI-Basics": 1012,
    "Subnets-NAT-and-Firewalls-By-Hand": 1003,
}


def line_counts(wiki: Path) -> dict[str, int]:
    return {p.stem: len(page_text(p).splitlines()) for p in sorted(wiki.glob("*.md"))}


def size_problems(counts: dict[str, int], allowlist: dict[str, int], limit: int = MAX_PAGE_LINES) -> list[str]:
    """Every way the size guideline is broken, one line each."""
    problems = []
    for page, lines in sorted(counts.items()):
        if page in allowlist:
            recorded = allowlist[page]
            if lines <= limit:
                problems.append(f"{page} is {lines} lines, at or under {limit}: remove it from LONG_PAGES")
            elif lines > recorded:
                problems.append(f"{page} grew to {lines} lines, past its recorded {recorded}: split it")
            elif lines < recorded:
                problems.append(f"{page} shrank to {lines} lines: lower its LONG_PAGES entry from {recorded}")
        elif lines > limit:
            problems.append(f"{page} is {lines} lines, over {limit}: split it into a hub and parts")
    for page in sorted(set(allowlist) - set(counts)):
        problems.append(f"{page} is in LONG_PAGES but is not a wiki page: remove it")
    return problems


def test_no_wiki_page_is_over_the_limit_except_the_ratcheted_allowlist():
    counts = line_counts(WIKI)
    assert len(counts) >= 200, "the guard collected too few wiki pages"
    assert size_problems(counts, LONG_PAGES) == []


def test_the_generated_pages_are_checked_and_under_the_limit():
    counts = line_counts(WIKI)
    for name in ("Contents", "_Sidebar", "Home"):
        assert name in counts, name
        assert counts[name] <= MAX_PAGE_LINES, name


def test_the_guard_bites_on_a_new_long_page():
    counts = {"A": 10, "B": MAX_PAGE_LINES + 1}
    assert size_problems(counts, {}) == [f"B is {MAX_PAGE_LINES + 1} lines, over {MAX_PAGE_LINES}: split it into a hub and parts"]
    assert size_problems({"A": 10, "B": MAX_PAGE_LINES}, {}) == []


def test_the_guard_bites_on_growth_of_an_allowlisted_page():
    allow = {"B": MAX_PAGE_LINES + 5}
    assert size_problems({"B": MAX_PAGE_LINES + 5}, allow) == []
    problems = size_problems({"B": MAX_PAGE_LINES + 6}, allow)
    assert len(problems) == 1 and "grew" in problems[0]


def test_the_guard_bites_on_a_stale_allowlist_entry():
    allow = {"B": MAX_PAGE_LINES + 5, "Gone": MAX_PAGE_LINES + 1}
    # a page now at the limit, a page that shrank but is still long, and an entry whose page is gone
    problems = size_problems({"B": MAX_PAGE_LINES}, allow)
    assert any(p.startswith("B ") and "remove it" in p for p in problems)
    assert any(p.startswith("Gone ") and "not a wiki page" in p for p in problems)
    shrunk = size_problems({"B": MAX_PAGE_LINES + 2}, allow)
    assert any(p.startswith("B ") and "lower its" in p for p in shrunk)

