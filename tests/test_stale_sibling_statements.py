# SPDX-License-Identifier: Apache-2.0
"""Pages that were written beside their siblings no longer say the siblings may not exist (issue #444).

Several lessons were written while the pages they point at did not exist yet, so they carried notes such as "the link
may not resolve until the pages merge", "named in plain text, not linked" or "planned lesson". Every one of those pages
is in the wiki now. A note that says otherwise tells the reader a working link is dead, so each phrase below must be
gone, and each page that named its siblings in plain text must link them to a file that exists. The pages with their own
lesson test have their checks there; these are the pages that had none.
"""

import hashlib
import re
from pathlib import Path

from wikitext import page_text

WIKI = Path(__file__).resolve().parent.parent / "docs" / "wiki"
LINK = re.compile(r"\]\(([A-Za-z0-9_-]+)\.md(?:#[^)]*)?\)")

# page stem -> phrases that were true before the siblings existed and are false now
STALE = {
    "LAMP-and-LEMP-From-Zero": ("may not be merged yet", "links can be dead"),
    "WordPress-and-PHP-Security-WAF-and-Static-Sites": ("may not resolve until they are merged",),
    "WordPress-at-Scale-CDN-WAF-and-CI": ("may not open yet", "the same caution about links"),
    "DNS-Cloudflare-and-Hosting-Your-Own-Website": ("If it is not merged yet", "lead nowhere", "written at the same time", "once it is merged"),
    "Rate-Limiting-at-Every-Layer": ("may not resolve until", "written at the same time"),
    "IDS-and-IPS-Snort-and-Suricata": ("may not resolve until", "are written at the same time", "They may not resolve"),
    "File-Integrity-and-Alerting-Tripwire-AIDE-Wazuh": ("may not resolve until", "same caveat"),
    "Packet-Filters-Compared-iptables-nftables-ufw-pf": ("may not resolve until", "being written at the same time"),
    "Security-Tools-Basics-Nmap-OpenVAS-Burp-Metasploit": ("may not resolve until", "written at the same time as this one"),
    "Red-and-Blue-Yin-and-Yang-and-Your-Lab-OS": ("may not resolve until lesson 2 merges", "written alongside this lesson", "when it merges"),
    "OpenTofu-From-Zero": ("may not resolve yet", "are written alongside this page"),
    "Plans-State-Drift-and-Recovery": ("may not be merged yet", "Planned lessons in this infrastructure-as-code track", "the link will resolve once it is"),
    "The-CIA-Triad-Confidentiality-Integrity-Availability": ("are not written yet", "named, not linked"),
    "Build-and-Destroy-Stack-Per-Service": ("being written at the same time", "a planned lesson", "once the lessons are merged"),
    "Spacelift-From-Zero": ("plain text here until they merge", "named but not linked", "not linked until it merges"),
}

# The infrastructure-as-code track: Spacelift from zero names all three of its siblings, and each must be a link.
TRACK = ("OpenTofu-From-Zero", "Plans-State-Drift-and-Recovery", "Build-and-Destroy-Stack-Per-Service")


# Record of the old single page (before the split into parts, issue #562), taken from the commit before it.
SPLIT_SECTIONS = (
    ('What you will be able to do', 8),
    ('Where this project already touches these ideas (and the gaps)', 9),
    ('Two paths through this page', 3),
    ('Reading a plan like a reviewer', 1),
    ('The five outcomes and the symbols', 10),
    ('"Forces replacement": the part beginners miss', 3),
    ('What a no-op looks like', 5),
    ('The discard decision rule', 7),
    ('Who may approve what', 6),
    ('State: the record, the map and the secret', 0),
    ('What state is', 2),
    ('Where it lives', 1),
    ('Why teams use remote state', 8),
    ('Locking', 1),
    ('Why state holds secrets', 1),
    ('Drift', 11),
    ('Changing the map without changing the world', 9),
    ('`-target`: a last resort', 1),
    ('Lifecycle settings that act as seat belts', 4),
    ('Four classic disasters (concept level)', 7),
    ('Saved plans, and why CI applies the file', 5),
    ('Hands-on: free exercises', 6),
    ('Exercise 1: read a create plan, and a no-op', 75),
    ('Exercise 2: update in place versus replace', 30),
    ('Exercise 3: a saved plan, a reviewer script and a stale plan', 37),
    ('Exercise 4: look at the state, and find the secret in it', 52),
    ('Exercise 5: locking, from two terminals', 56),
    ('Exercise 6: create drift, see it, then revert and accept', 34),
    ('Exercise 7: the index shift', 143),
    ('Exercise 8: rename, and lost state', 131),
    ('Exercise 9: import, `state rm` and `removed`', 107),
    ('Exercise 10: lifecycle seat belts, and `-target`', 107),
    ('Exercise 11: the drill (break it on purpose, recover from a state copy)', 103),
    ('Optional: put the scratch state in a bucket of your own', 21),
    ('Build it, break it, detect it, evade it, defend it', 7),
    ('Checkpoint', 10),
    ('Claims register', 26),
    ('Where to next', 2),
)
SPLIT_CODE_DIGEST = 'db67e0fb55f3727ed49b51e0783419f398bd96386d0f92ed851dcfadbeb5727d'


# Record of the old single secrets-from-day-one page (issue #562), taken from the commit before the split
# (show 637c573:docs/wiki/Secrets-From-Day-One.md).
SD1_SPLIT_SECTIONS = (
    ("The maintainer's rule, in his words", 8),
    ('What you will be able to do', 10),
    ('What the wiki already says (and the gap)', 11),
    ('Why never hardcode', 1),
    ('How far one pasted value travels', 9),
    ('The order: people first, then machines', 7),
    ('Step 1: a password manager, from the first day', 2),
    ('What goes in it, and what does not', 2),
    ('Several tools, no recommendation', 5),
    ('The loop: protecting the thing that protects everything', 7),
    ('Step 2: a secrets manager for machines', 2),
    ('The vocabulary', 7),
    ('One config and one short-lived token per asset', 9),
    ('How a host gets its secret: the first-boot pattern', 6),
    ('Injected at run time with doppler run', 4),
    ('Step 3: the .env rules', 1),
    ('Local development only', 6),
    ("What a server's file may hold", 10),
    ('Environment variables, files, or injected at run time', 6),
    ('Secret scanning: three layers and their limits', 1),
    ('Pre-commit, CI, and push protection', 7),
    ('What scanners miss', 8),
    ('Rotation, expiry and proving a value is dead', 9),
    ('Proving the old value is dead', 7),
    ('Least-privilege tokens', 7),
    ('After a leak: revoke, rotate, look, then clean', 6),
    ('Why deleting the file is not enough', 4),
    ('Solo lab versus enterprise IAM', 9),
    ('Who can actually touch your lab', 1),
    ('Bots in the logs', 4),
    ('The honest limits', 7),
    ('Threat model of the secrets path', 13),
    ('Hands-on: free and local', 2),
    ('Setup', 13),
    ('Exercise 1: plant a dummy secret and catch it', 199),
    ('Exercise 2: .env, .env.example and .gitignore that work together', 60),
    ('Exercise 3: environment, file or injected? Who can read each', 22),
    ('Exercise 4: the leak drill (revoke, rotate, check, then clean)', 75),
    ('Exercise 5: read an SSH auth log (the noise and the signal)', 96),
    ('Clean up', 4),
    ('Optional: your own Doppler account (free plan)', 2),
    ('Cost and teardown (read first)', 12),
    ('Steps', 25),
    ('Build, break, detect, evade, defend', 6),
    ('Flip the board', 27),
    ('Checkpoint', 9),
    ('Common mistakes', 11),
    ('Claims register', 32),
    ('Where to next', 1),
)
SD1_SPLIT_CODE_DIGEST = 'e1fa9aa01bfb91b765a820e35b2d8c9959116484c1e7460c5f6c43d5e8ef27c2'

# Record of the old single OpenTofu-from-zero page (issue #562), taken from the commit before the split
# (show 28d6856:docs/wiki/OpenTofu-From-Zero.md).
OT_SPLIT_SECTIONS = (
    ('What you will be able to do', 11),
    ('The free path and the optional own-account path', 5),
    ('What infrastructure as code is, and why', 7),
    ('Install OpenTofu', 13),
    ('The parts of a configuration', 12),
    ('The lifecycle: init, fmt, validate, plan, apply, destroy', 12),
    ('How to read a plan', 10),
    ('The state file in plain words', 6),
    ('Many copies: count and for_each', 4),
    ('Modules at beginner level', 1),
    ('Tests without building anything: tofu test and mock providers', 1),
    ('OpenTofu and Terraform', 6),
    ('Hands-on: free exercises', 2),
    ('Exercise 1: check the install', 14),
    ('Exercise 2: your first init, fmt, validate, plan, apply, destroy', 143),
    ('Exercise 3: read the plan symbols', 49),
    ('Exercise 4: the state file, and why it can hold secrets', 50),
    ('Exercise 5: count against for_each', 50),
    ('Exercise 6: a module, and a test with a mock provider', 80),
    ('Exercise 7 (centerpiece): build and destroy a bunch', 208),
    ('Optional: your own account', 1),
    ('Build it, break it, detect it, defend it', 48),
    ('Flip the board', 4),
    ('How this repository uses it', 6),
    ('Checkpoint', 8),
    ('Claims register', 15),
    ('Where to next', 5),
)
OT_SPLIT_CODE_DIGEST = '7c2c8279586041dfa3335df5b5c3900d6cdbb6046b38ac4788862e600d94e777'

def lesson_text(stem: str) -> str:
    """The lesson's page and, when it was split into parts (issue #562), every part: stale phrases may sit in any."""
    paths = [WIKI / f"{stem}.md", *sorted(WIKI.glob(f"{stem}-Part-*.md"))]
    return "\n".join(page_text(path) for path in paths)


def stale_phrases(body: str, phrases: tuple[str, ...]) -> list[str]:
    return [p for p in phrases if p in body]


def test_no_page_still_says_its_existing_siblings_may_not_exist():
    assert STALE, "the guard collected no pages"
    for stem, phrases in STALE.items():
        path = WIKI / f"{stem}.md"
        assert path.is_file(), stem
        body = lesson_text(stem)
        assert not stale_phrases(body, phrases), (stem, stale_phrases(body, phrases))


def test_spacelift_from_zero_links_the_other_lessons_of_its_track():
    body = page_text(WIKI / "Spacelift-From-Zero.md")
    links = set(LINK.findall(body))
    for stem in TRACK:
        assert stem in links, f"{stem} exists and must be linked"
        assert (WIKI / f"{stem}.md").is_file(), stem


def split_inventory(texts: list[str]) -> tuple[list[tuple[str, int]], str]:
    """Each `##`/`###` heading outside a code fence with its count of non-blank lines, and a digest of every fenced line.

    Lines before a page's first heading (its title, links and banners) belong to no section."""
    sections: list[list] = []
    code: list[str] = []
    for text in texts:
        current = None
        fence = False
        for line in text.splitlines():
            if line.startswith("```"):
                fence = not fence
                if current is not None:
                    code.append(line)
                    current[1] += 1
                continue
            heading = None if fence else re.match(r"^#{2,3} (.+)$", line)
            if heading:
                current = [heading.group(1), 0]
                sections.append(current)
                continue
            if current is not None:
                current[1] += 1 if line.strip() else 0
                if fence:
                    code.append(line)
    return [(h, n) for h, n in sections], hashlib.sha256("\n".join(code).encode()).hexdigest()


def test_the_split_lesson_still_holds_every_section_of_the_old_page_once():
    """The parts are compared with a record of the pre-split page (git show ce040cc:docs/wiki/Plans-State-Drift-and-Recovery.md,
    issue #562), not with themselves: a part that loses or repeats a section, an exercise or a code block fails."""
    paths = sorted(WIKI.glob("Plans-State-Drift-and-Recovery-Part-*.md"))
    assert len(paths) == 4, "the split lesson has no parts"
    texts = [page_text(p) for p in paths]
    sections, digest = split_inventory(texts)
    sections = [s for s in sections if "(from the Hands-on section" not in s[0]]  # headings the split added
    assert tuple(sections) == SPLIT_SECTIONS
    assert digest == SPLIT_CODE_DIGEST
    assert sum(h.startswith("Exercise ") for h, _ in sections) == 11


def test_the_split_inventory_bites_when_an_exercise_is_lost_or_repeated():
    texts = [page_text(p) for p in sorted(WIKI.glob("Plans-State-Drift-and-Recovery-Part-*.md"))]
    lost = [texts[0], re.sub(r"### Exercise 5:.*?(?=### Exercise 6:)", "", texts[1], flags=re.DOTALL), *texts[2:]]
    assert split_inventory(lost) != split_inventory(texts)
    repeated = [*texts, texts[0]]
    assert split_inventory(repeated) != split_inventory(texts)


def test_the_guard_bites():
    assert stale_phrases("their links may not resolve until the pages merge", ("may not resolve until",))
    assert not stale_phrases("their links resolve", ("may not resolve until",))
    assert "stem" not in set(LINK.findall("see [x](other.md)"))


def test_the_secrets_lesson_still_holds_every_section_of_the_old_page_once():
    """The parts are compared with a record of the pre-split page (git show 637c573:docs/wiki/Secrets-From-Day-One.md,
    issue #562), not with themselves: a part that loses or repeats a section, an exercise or a code block fails."""
    paths = sorted(WIKI.glob("Secrets-From-Day-One-Part-*.md"))
    assert len(paths) == 4, "the split lesson has no parts"
    texts = [page_text(p) for p in paths]
    sections, digest = split_inventory(texts)
    sections = [s for s in sections if "(from the Hands-on section" not in s[0]]  # headings the split added
    assert tuple(sections) == SD1_SPLIT_SECTIONS
    assert digest == SD1_SPLIT_CODE_DIGEST
    assert sum(h.startswith("Exercise ") for h, _ in sections) == 5


def test_the_secrets_inventory_bites_when_an_exercise_is_lost_or_repeated():
    texts = [page_text(p) for p in sorted(WIKI.glob("Secrets-From-Day-One-Part-*.md"))]
    lost = [texts[0], re.sub(r"### Exercise 2:.*", "", texts[1], flags=re.DOTALL), *texts[2:]]
    assert split_inventory(lost) != split_inventory(texts)
    repeated = [*texts, texts[2]]
    assert split_inventory(repeated) != split_inventory(texts)


def test_the_opentofu_lesson_still_holds_every_section_of_the_old_page_once():
    """The parts are compared with a record of the pre-split page (git show 28d6856:docs/wiki/OpenTofu-From-Zero.md,
    issue #562), not with themselves: a part that loses or repeats a section, an exercise or a code block fails."""
    paths = sorted(WIKI.glob("OpenTofu-From-Zero-Part-*.md"))
    assert len(paths) == 4, "the split lesson has no parts"
    texts = [page_text(p) for p in paths]
    sections, digest = split_inventory(texts)
    sections = [s for s in sections if "(from the Hands-on section" not in s[0]]  # headings the split added
    assert tuple(sections) == OT_SPLIT_SECTIONS
    assert digest == OT_SPLIT_CODE_DIGEST
    assert sum(h.startswith("Exercise ") for h, _ in sections) == 7


def test_the_opentofu_inventory_bites_when_an_exercise_is_lost_or_repeated():
    texts = [page_text(p) for p in sorted(WIKI.glob("OpenTofu-From-Zero-Part-*.md"))]
    lost = [texts[0], re.sub(r"### Exercise 5:.*?(?=### Exercise 6:)", "", texts[1], flags=re.DOTALL), *texts[2:]]
    assert split_inventory(lost) != split_inventory(texts)
    repeated = [*texts, texts[2]]
    assert split_inventory(repeated) != split_inventory(texts)
