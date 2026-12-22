"""Rebuild every page's navigation: sidebar, chapter strip, chapter label and pager."""

import html
import re
from pathlib import Path

from palette import PARTS, part_of

SITE = Path(__file__).resolve().parent.parent / "site"

CHAPTERS: dict[int, tuple[str, str | None]] = {
    0: ("Introduction", "index.html"),
    1: ("Prerequisites and installation", "chapters/01-prerequisites-and-installation.html"),
    2: ("The assay and your data", "chapters/02-the-assay-and-your-data.html"),
    3: ("Cell Ranger ARC", "chapters/03-cellranger-arc.html"),
    4: ("Splitting pooled samples", "chapters/04-souporcell.html"),
    5: ("Removing ambient RNA", "chapters/05-cellbender.html"),
    6: ("Quality control", "chapters/06-quality-control.html"),
    7: ("Clustering and annotation", "chapters/07-clustering-and-annotation.html"),
    8: ("Side analyses in R", "chapters/08-side-analyses.html"),
    9: ("Handing off to Python", "chapters/09-handing-off-to-python.html"),
    10: ("Chromatin topics", "chapters/10-chromatin-topics.html"),
    11: ("Motif enrichment", "chapters/11-motif-enrichment.html"),
    12: ("SCENIC+", "chapters/12-scenicplus.html"),
    13: ("Interpreting the results", "chapters/13-interpreting-the-results.html"),
}

APPENDICES: dict[str, tuple[str, str | None]] = {
    "A": ("Glossary", "appendices/glossary.html"),
    "B": ("Troubleshooting", None),
}

ORDER: list[int | str] = [*CHAPTERS, *APPENDICES]

OPTIONAL = {5, 8}

SIDEBAR_BODY = re.compile(r'(<p class="book-subtitle">[^\n]*</p>\n)(.*?)(\n    </nav>)', re.S)
SUBCHAPTER = re.compile(r'<h2 id="([^"]+)"><span class="secnum">([^<]+)</span>(.*?)</h2>', re.S)
BODY = re.compile(r"<body[^>]*>")
EYEBROW = re.compile(r'(<header class="chapter-header">\s*)<p class="eyebrow">.*?</p>', re.S)
H1 = re.compile(r'<h1>(?:<span class="chapter-number"[^>]*>[^<]*</span>)?')
STRIP = re.compile(r'\n *<nav class="chapter-strip".*?</nav>', re.S)
HEADER_END = re.compile(r'(<header class="chapter-header">.*?)(\n        </header>)', re.S)
PAGER = re.compile(r'<nav class="pager" aria-label="Chapters">.*?</nav>', re.S)


def subchapters(href: str) -> list[tuple[str, str, str]]:
    page = (SITE / href).read_text(encoding="utf-8")
    return [
        (anchor, number, html.unescape(re.sub(r"<[^>]+>", "", title)).strip())
        for anchor, number, title in SUBCHAPTER.findall(page)
    ]


def badge(number: object, title: str) -> str:
    return f'<span class="num">{number}</span><span>{title}</span>'


def status(number: int, planned: bool) -> str:
    words = (["optional"] if number in OPTIONAL else []) + (["planned"] if planned else [])
    return " · ".join(words)


def sidebar(page: str, prefix: str) -> str:
    expand = " data-expand-all" if page == CHAPTERS[0][1] else ""
    lines = [f'      <div class="toc" id="toc"{expand}>']
    for numeral, part_title, numbers in PARTS:
        lines += [
            f'        <p class="toc-part"><span>Part {numeral}</span> {part_title}</p>',
            "        <ol>",
        ]
        for number in numbers:
            title, href = CHAPTERS[number]
            if not href:
                lines.append(
                    f'          <li class="toc-planned" data-chapter="{number}">'
                    f'<span class="planned">{badge(number, title)}'
                    f'<span class="tag">{status(number, True)}</span></span></li>'
                )
                continue
            lines += toc_entry(number, title, href, page, prefix, status(number, False))
        lines.append("        </ol>")
    lines += ['        <p class="toc-part">Appendices</p>', "        <ol>"]
    for letter, (title, href) in APPENDICES.items():
        if not href:
            lines.append(
                f'          <li class="toc-planned" data-chapter="{letter}" data-appendix>'
                f'<span class="planned">{badge(letter, title)}'
                '<span class="tag">planned</span></span></li>'
            )
            continue
        lines += toc_entry(letter, title, href, page, prefix, "")
    lines += ["        </ol>", "      </div>"]
    return "\n".join(lines)


def toc_entry(key: int | str, title: str, href: str, page: str, prefix: str,
              tag: str) -> list[str]:
    current = ' aria-current="page"' if href == page else ""
    target = "" if href == page else f"{prefix}{href}"
    tag_html = f'<span class="tag">{tag}</span>' if tag else ""
    appendix = " data-appendix" if key in APPENDICES else ""
    lines = [
        f'          <li class="toc-chapter" data-chapter="{key}"{appendix}>',
        f'            <div class="toc-row"><a href="{prefix}{href}"{current}>'
        f"{badge(key, title)}{tag_html}</a></div>",
        f'            <ol class="subchapters" id="toc-ch-{key}">',
    ]
    lines += [
        f'              <li><a href="{target}#{anchor}">{label} {html.escape(text)}</a></li>'
        for anchor, label, text in subchapters(href)
    ]
    return lines + ["            </ol>", "          </li>"]


def strip(page: str, prefix: str) -> str:
    lines = [
        '          <nav class="chapter-strip" aria-label="Where this chapter sits in the book">',
        "            <ol>",
    ]
    for number, (title, href) in CHAPTERS.items():
        label = f"Chapter {number} · {title}"
        if not href:
            note = status(number, True).replace(" · ", ", ")
            lines.append(
                f'              <li data-chapter="{number}" class="is-planned">'
                f'<span class="segment" title="{label} ({note})">'
                f'<span class="visually-hidden">{label} ({note})</span></span></li>'
            )
            continue
        if number in OPTIONAL:
            label += " (optional)"
        current = ' aria-current="page"' if href == page else ""
        lines.append(
            f'              <li data-chapter="{number}"><a class="segment" href="{prefix}{href}"'
            f'{current} title="{label}"><span class="visually-hidden">{label}</span></a></li>'
        )
    lines += ["            </ol>", "          </nav>"]
    return "\n" + "\n".join(lines)


def pager(key: int | str, prefix: str) -> str:
    def card(kind: str, other: int | str) -> str:
        if other in APPENDICES:
            title, href = APPENDICES[other]
            name = f"Appendix {other} · {title}"
            attrs = f'data-chapter="{other}" data-appendix'
        else:
            title, href = CHAPTERS[other]
            name = f"Chapter {other} · {title}" + (" (optional)" if other in OPTIONAL else "")
            attrs = f'data-chapter="{other}"'
        if href:
            label = "Previous" if kind == "prev" else "Next"
            return (
                f'          <a class="{kind}" href="{prefix}{href}" {attrs}>\n'
                f'            <span class="label">{label}</span>\n'
                f'            <span class="title">{name}</span>\n'
                "          </a>"
            )
        return (
            f'          <span class="{kind} planned" {attrs}>\n'
            '            <span class="label">Next · planned</span>\n'
            f'            <span class="title">{name}</span>\n'
            "          </span>"
        )

    position = ORDER.index(key)
    cards = []
    if position > 0:
        cards.append(card("prev", ORDER[position - 1]))
    if position + 1 < len(ORDER):
        cards.append(card("next", ORDER[position + 1]))
    return '<nav class="pager" aria-label="Chapters">\n' + "\n".join(cards) + "\n        </nav>"


def sync(number: int | str, href: str) -> None:
    path = SITE / href
    page = path.read_text(encoding="utf-8")
    prefix = "../" * href.count("/")

    match = SIDEBAR_BODY.search(page)
    if not match:
        raise SystemExit(f"{href}: sidebar not found")
    page = page[: match.start(2)] + sidebar(href, prefix) + page[match.end(2):]

    if number in APPENDICES:
        page = BODY.sub(f'<body data-chapter="{number}" data-appendix>', page, count=1)
        eyebrow = f'<p class="eyebrow">Appendix {number}</p>'
    else:
        numeral, part_title = part_of(number)
        page = BODY.sub(f'<body data-chapter="{number}">', page, count=1)
        optional = " · Optional" if number in OPTIONAL else ""
        eyebrow = (f'<p class="eyebrow">Chapter {number} · Part {numeral} · '
                   f'{part_title}{optional}</p>')
    page, found = EYEBROW.subn(lambda m: m.group(1) + eyebrow, page, count=1)
    if not found:
        raise SystemExit(f"{href}: chapter header eyebrow not found")
    page = H1.sub(f'<h1><span class="chapter-number" aria-hidden="true">{number}</span>',
                  page, count=1)
    page = STRIP.sub("", page, count=1)
    page = HEADER_END.sub(lambda m: m.group(1) + strip(href, prefix) + m.group(2), page,
                          count=1)
    page, found = PAGER.subn(pager(number, prefix), page, count=1)
    if not found:
        raise SystemExit(f"{href}: pager not found")
    path.write_text(page, encoding="utf-8")


def main() -> None:
    for key, (_, href) in [*CHAPTERS.items(), *APPENDICES.items()]:
        if href:
            sync(key, href)


if __name__ == "__main__":
    main()
