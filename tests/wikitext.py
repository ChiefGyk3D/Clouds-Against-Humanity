# SPDX-License-Identifier: Apache-2.0
"""Read a wiki page without its generated blocks (issue #417, #441, #521).

Since issue #521 the page files carry no navigation block: the publish step adds the links to the page's track,
its previous and next page and related pages. This helper still strips any such block (a branch from before the
change may carry one) and the contents block that stays in the long pages. Navigation is not lesson content, so a test that
counts the links a page makes, names pages it must NOT link, or looks at the first lines of a page reads the page
through this helper and sees what the author wrote. Since issue #441 the longest pages also carry a generated
contents block (links to the page's own headings); it is stripped too. The stripping itself is
gen_wiki_nav.strip_generated, tested in tests/test_wiki_page_nav.py and tests/test_wiki_page_contents.py.
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import gen_wiki_nav


def page_text(path: Path) -> str:
    """The text of a wiki page file with the generated navigation blocks and the contents block removed."""
    return gen_wiki_nav.strip_generated(Path(path).read_text(encoding="utf-8"))


def nav_text(wiki: Path) -> str:
    """The navigation manifest, docs/wiki/_nav/, as one text in the shape the single file used to have: the index head,
    then `pages:` with `  <group id>:` and its indented `- {page: ...}` lines in group order, then links, readers, goals."""
    nav = Path(wiki) / "_nav"
    index = (nav / "index.yaml").read_text(encoding="utf-8")
    ids = re.findall(r"^  - \{id: ([a-z0-9_-]+),", index, re.MULTILINE)
    head, sep, tail = index.partition("\nlinks:\n")
    out = [head, "pages:"]
    for gid in ids:
        out.append(f"  {gid}:")
        file = nav / f"{gid}.yaml"
        if file.is_file():
            out += [f"    {line}" for line in file.read_text(encoding="utf-8").splitlines() if line.startswith("- ")]
    return "\n".join(out) + "\n" + sep + tail


def glossary_pages(wiki: Path) -> list[Path]:
    """The Glossary index, Glossary.md, then its letter pages, Glossary-<letters>.md, in name order (issue #562)."""
    wiki = Path(wiki)
    return [wiki / "Glossary.md", *sorted(wiki.glob("Glossary-*.md"))]


def glossary_text(wiki: Path, *, strip: bool = False) -> str:
    """The whole Glossary as one text: the index and every letter page joined, so a test sees every term row."""
    read = page_text if strip else (lambda p: p.read_text(encoding="utf-8"))
    return "\n".join(read(p) for p in glossary_pages(wiki))


# File names of every glossary page, for tests that skip the glossary when they count the pages that link a lesson.
GLOSSARY_FILES = frozenset(p.name for p in glossary_pages(Path(__file__).resolve().parent.parent / "docs" / "wiki"))
