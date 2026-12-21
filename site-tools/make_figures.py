"""Draw the guide's SVG figures; mock data uses a fixed seed so reruns are identical."""

import math
import random
from pathlib import Path
from xml.sax.saxutils import escape

from palette import HUES, chapter_colors, hex_to_oklab, oklab_to_hex

OUT_DIR = Path(__file__).resolve().parent.parent / "site" / "assets" / "img"
SEED = 20261216

FONT = "system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif"
INK = "#191919"
INK_2 = "#666666"
SURFACE = "#ffffff"
AXIS = "#c2c2c2"
EDGE = "#8a8a8a"
NEUTRAL_FILL = "#f2f2f2"
SERIES = ("#257de0", "#f47230", "#00b894")
TF_COLOR = "#6a4ce2"
CELL_TYPES = ("Cell type A", "Cell type B", "Cell type C")
SIMULATED = "Illustrative - simulated data"
SWAP = "#c42b2b"
MONO = "ui-monospace, 'SF Mono', Menlo, Consolas, monospace"
Z_MAX = 2.5


def svg(width: int, height: int, title: str, desc: str, body: list[str]) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" role="img">\n'
        f"<title>{escape(title)}</title>\n"
        f"<desc>{escape(desc)}</desc>\n"
        f"<style>text {{ font-family: {FONT}; }} .mono {{ font-family: {MONO}; }}</style>\n"
        f'<rect width="{width}" height="{height}" fill="{SURFACE}"/>\n'
        + "\n".join(body)
        + "\n</svg>\n"
    )


def text(
    x: float,
    y: float,
    content: str,
    size: float = 13,
    anchor: str = "start",
    weight: int = 400,
    fill: str = INK,
    italic: bool = False,
    halo: bool = False,
    extra: str = "",
) -> str:
    attrs = f'x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}"'
    if anchor != "start":
        attrs += f' text-anchor="{anchor}"'
    if weight != 400:
        attrs += f' font-weight="{weight}"'
    if italic:
        attrs += ' font-style="italic"'
    if halo:
        attrs += (
            f' stroke="{SURFACE}" stroke-width="4" stroke-linejoin="round"'
            ' paint-order="stroke"'
        )
    if extra:
        attrs += f" {extra}"
    return f"<text {attrs}>{escape(content)}</text>"


Parts = list[tuple[str, bool]]


def rich_text(
    x: float, y: float, parts: Parts, size: float = 12, fill: str = INK,
    anchor: str = "start", weight: int = 400,
) -> str:
    spans = "".join(
        f'<tspan fill="{SWAP}" font-weight="700" text-decoration="underline">'
        f"{escape(t)}</tspan>" if swap else escape(t)
        for t, swap in parts
    )
    extra = f' text-anchor="{anchor}"' if anchor != "start" else ""
    extra += f' font-weight="{weight}"' if weight != 400 else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}"{extra}>{spans}</text>'


def arrow_marker(marker_id: str, color: str) -> str:
    return (
        f'<marker id="{marker_id}" viewBox="0 0 10 10" refX="9" refY="5" '
        'markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        f'<path d="M0,0 L10,5 L0,10 z" fill="{color}"/></marker>'
    )


def simulated_label(width: int, height: int, label: str = SIMULATED) -> str:
    return text(width - 12, height - 10, label, size=11, anchor="end", fill=INK_2,
                italic=True)


DIV_LOW = hex_to_oklab("#1b64be")
DIV_MID = hex_to_oklab("#efefef")
DIV_HIGH = (
    DIV_LOW[0],
    0.17 * math.cos(math.radians(27)),
    0.17 * math.sin(math.radians(27)),
)


def diverging(z: float) -> str:
    t = max(-1.0, min(1.0, z / Z_MAX))
    end = DIV_HIGH if t > 0 else DIV_LOW
    f = abs(t)
    return oklab_to_hex(tuple(mid + (e - mid) * f for mid, e in zip(DIV_MID, end)))


def chapter_box(
    x: float, y: float, w: float, h: float, title: str, subtitle: str | Parts,
    number: int, dashed: bool = False,
) -> list[str]:
    colors = chapter_colors(number)
    stroke = (
        f'stroke="{INK_2}" stroke-width="1.2" stroke-dasharray="6 4"' if dashed
        else f'stroke="{colors["soft"]}" stroke-width="1"'
    )
    parts = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="{colors["tint"]}" '
        f"{stroke}/>",
        f'<rect x="{x + 7}" y="{y + 9}" width="4" height="{h - 18}" rx="2" '
        f'fill="{colors["mark"]}"/>',
    ]
    label, _, rest = title.partition(" · ")
    parts.append(
        f'<text x="{x + 20}" y="{y + 21}" font-size="13.5" font-weight="600" fill="{INK}">'
        f'<tspan fill="{colors["ink"]}" font-weight="750">{escape(label)}</tspan>'
        f" · {escape(rest)}</text>"
    )
    sub = [(subtitle, False)] if isinstance(subtitle, str) else subtitle
    parts.append(rich_text(x + 20, y + 38, sub, size=12, fill=INK_2))
    return parts


def roadmap() -> str:
    width = 720
    spine_x, spine_w = 140, 290
    side_x, side_w = 460, 245
    box_h = 50
    spine_cx = spine_x + spine_w / 2
    spine_right = spine_x + spine_w

    y_fastq, y_ch3 = 72, 144
    group_top = y_ch3 + box_h + 22
    y_ch4 = group_top + 30
    y_ch5 = y_ch4 + 62
    group_bottom = y_ch5 + box_h + 12
    after = [group_bottom + 22 + i * 68 for i in range(7)]
    y_ch6, y_ch7, y_ch9, y_ch10, y_ch11, y_ch12, y_ch13 = after
    height = y_ch13 + box_h + 18

    def mid(y: float) -> float:
        return y + box_h / 2

    def down_arrow(y_from: float, y_to: float) -> str:
        return (
            f'<path d="M{spine_cx} {y_from} V{y_to}" stroke="{EDGE}" '
            'stroke-width="1.5" fill="none" marker-end="url(#arrow)"/>'
        )

    body = [
        "<defs>",
        arrow_marker("arrow", EDGE),
        "</defs>",
    ]

    x = 20
    for number in range(len(HUES)):
        body.append(
            f'<rect x="{x + number * 9}" y="23" width="7" height="12" rx="2" '
            f'fill="{chapter_colors(number)["mark"]}"/>'
        )
    x += len(HUES) * 9 + 8
    body.append(text(x, 33.5, "Each chapter's colour, as in the sidebar", size=12.5))
    x += 262
    body.append(
        f'<rect x="{x}" y="22" width="22" height="14" rx="3" fill="none" '
        f'stroke="{INK_2}" stroke-width="1.2" stroke-dasharray="4 3"/>'
    )
    body.append(text(x + 28, 33.5, "Optional chapter", size=12.5))

    body.append(
        f'<rect x="{spine_x}" y="{y_fastq}" width="{spine_w}" height="{box_h}" '
        f'rx="{box_h / 2}" fill="{NEUTRAL_FILL}" stroke="{AXIS}"/>'
    )
    body.append(text(spine_cx, y_fastq + 21, "Your FASTQ files", size=13.5,
                     anchor="middle", weight=600))
    body.append(text(spine_cx, y_fastq + 38, "Gene Expression + Chromatin Accessibility",
                     size=12, anchor="middle", fill=INK_2))

    body += chapter_box(spine_x, y_ch3, spine_w, box_h, "Ch 3 · Cell Ranger ARC",
                        "Bash · align and count reads per cell", 3)

    body.append(
        f'<rect x="{spine_x - 10}" y="{group_top}" width="{spine_w + 20}" '
        f'height="{group_bottom - group_top}" rx="12" fill="#f7f7f7" '
        f'stroke="{AXIS}" stroke-width="1"/>'
    )
    body.append(text(spine_x, group_top + 19, "Both start from Chapter 3's output",
                     size=11.5, fill=INK_2, italic=True))
    body += chapter_box(
        spine_x, y_ch4, spine_w, box_h, "Ch 4 · Splitting pooled samples",
        [("Bash · ", False), ("3", True), (" pooled embryos, so k = ", False),
         ("3", True)],
        4,
    )
    body += chapter_box(spine_x, y_ch5, spine_w, box_h, "Ch 5 · Removing ambient RNA",
                        "Python · optional; CellBender on a GPU", 5, dashed=True)

    spine = [
        (y_ch6, "Ch 6 · Joint quality control", "R · Seurat + Signac", 6),
        (y_ch7, "Ch 7 · Clustering and annotation", "R · Seurat + Signac", 7),
        (y_ch9, "Ch 9 · Handing off to Python", "R → Python · plain files", 9),
        (y_ch10, "Ch 10 · Chromatin topics", "Python · pycisTopic", 10),
        (y_ch11, "Ch 11 · Motif enrichment", "Python · cisTarget databases", 11),
        (y_ch12, "Ch 12 · SCENIC+", "Python · eRegulons", 12),
        (y_ch13, "Ch 13 · Interpreting the results", "Python · plots", 13),
    ]
    for y, title, subtitle, number in spine:
        body += chapter_box(spine_x, y, spine_w, box_h, title, subtitle, number)

    body.append(down_arrow(y_fastq + box_h, y_ch3))
    body.append(down_arrow(y_ch3 + box_h, group_top))
    body.append(down_arrow(group_bottom, y_ch6))
    ys = [y for y, *_ in spine]
    for a, b in zip(ys, ys[1:]):
        body.append(down_arrow(a + box_h, b))

    body += chapter_box(side_x, y_ch7, side_w, box_h, "Ch 8 · Side analyses in R",
                        "R · optional; nothing later needs it", 8, dashed=True)
    body.append(
        f'<path d="M{spine_right} {mid(y_ch7)} H{side_x}" stroke="{EDGE}" '
        'stroke-width="1.5" stroke-dasharray="5 4" fill="none" marker-end="url(#arrow)"/>'
    )

    body.append(
        f'<path d="M{spine_x} {mid(y_ch3)} H116 V{mid(y_ch10)} H{spine_x}" '
        f'stroke="{EDGE}" stroke-width="1.5" fill="none" marker-end="url(#arrow)"/>'
    )
    frag_y = (mid(y_ch6) + mid(y_ch9)) / 2
    body.append(text(108, frag_y - 4, "ATAC", size=12, anchor="end", fill=INK_2))
    body.append(text(108, frag_y + 12, "fragments", size=12, anchor="end", fill=INK_2))

    body.append(
        f'<path d="M{spine_right} {mid(y_ch9)} H448 V{mid(y_ch12)} H{spine_right}" '
        f'stroke="{EDGE}" stroke-width="1.5" fill="none" marker-end="url(#arrow)"/>'
    )
    ann_y = (mid(y_ch10) + mid(y_ch11)) / 2
    body.append(text(458, ann_y - 4, "AnnData +", size=12, fill=INK_2))
    body.append(text(458, ann_y + 12, "cell types", size=12, fill=INK_2))

    prep_h = y_ch3 + box_h - y_fastq
    body.append(
        f'<rect x="{side_x}" y="{y_fastq}" width="{side_w}" height="{prep_h}" rx="8" '
        f'fill="{NEUTRAL_FILL}"/>'
    )
    body.append(text(side_x + 16, y_fastq + 24, "Before you start", size=13.5,
                     weight=600))
    for number, lines, y in ((1, ("Prerequisites and", "installation"), y_fastq + 46),
                             (2, ("The assay and your data",), y_fastq + 84)):
        ink = chapter_colors(number)["ink"]
        body.append(f'<circle cx="{side_x + 26}" cy="{y - 4}" r="10" fill="{ink}"/>')
        body.append(text(side_x + 26, y, str(number), size=11.5, anchor="middle",
                         weight=700, fill=SURFACE))
        for k, line in enumerate(lines):
            body.append(text(side_x + 44, y + k * 16, line, size=12.5))
    body.append(text(side_x + 16, y_fastq + 110, "Installs and background; no data yet",
                     size=12, fill=INK_2))

    return svg(
        width, height,
        "How the chapters connect",
        "Flow from FASTQ files through Cell Ranger ARC in Bash (chapter 3). Chapters 4 "
        "and 5 both start from its output: splitting pooled samples with souporcell "
        "(3 pooled embryos, so k = 3) and, optionally, removing ambient RNA with "
        "CellBender. Then "
        "quality control and clustering in R (chapters 6 and 7), with an optional R "
        "side trip (chapter 8), a hand-off to Python (chapter 9), and pycisTopic, "
        "motif enrichment, SCENIC+ and interpretation in Python (chapters 10 to 13). "
        "The ATAC fragments file goes from chapter 3 straight to chapter 10, and the "
        "annotated cells from chapter 9 are used again in chapter 12.",
        body,
    )


def experiment() -> str:
    rng = random.Random(SEED + 2)
    width, height = 720, 350
    panel_w, gap, top, panel_h = 162, 18, 34, 222
    xs = [12 + i * (panel_w + gap) for i in range(4)]
    colors = SERIES

    def half_dot(cx: float, cy: float, r: float, left: str, right: str) -> str:
        return (
            f'<path d="M{cx} {cy - r} A{r} {r} 0 0 0 {cx} {cy + r} Z" fill="{left}"/>'
            f'<path d="M{cx} {cy - r} A{r} {r} 0 0 1 {cx} {cy + r} Z" fill="{right}"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{SURFACE}" '
            'stroke-width="1"/>'
        )

    body = ["<defs>", arrow_marker("arrow", EDGE), "</defs>"]
    titles = ("Embryos", "One library", "Cell Ranger ARC", "souporcell")
    captions = (
        [[("Nuclei from ", False), ("3", True)], [("chicken embryos", False)]],
        [[("pooled into one 10x", False)], [("library and sequenced", False)]],
        [[("Ch 3 finds the cells;", False)], [("origin unknown", False)]],
        [[("Ch 4, k = ", False), ("3", True), (": each cell", False)],
         [("goes back to its embryo", False)]],
    )
    for i, x in enumerate(xs):
        body.append(
            f'<rect x="{x}" y="{top}" width="{panel_w}" height="{panel_h}" rx="12" '
            f'fill="#fafafa" stroke="#e5e5e5"/>'
        )
        body.append(text(x + panel_w / 2, top + 26, titles[i], size=13.5,
                         anchor="middle", weight=600))
        for j, line in enumerate(captions[i]):
            body.append(rich_text(x + panel_w / 2, top + panel_h - 30 + j * 16, line,
                                  size=12, fill=INK_2, anchor="middle"))
        if i < 3:
            ay = top + panel_h / 2
            body.append(
                f'<path d="M{x + panel_w + 2} {ay} H{x + panel_w + gap - 2}" '
                f'stroke="{EDGE}" stroke-width="1.5" marker-end="url(#arrow)"/>'
            )

    cx = xs[0] + panel_w / 2
    for k, cy in enumerate((88, 124, 160)):
        body.append(
            f'<ellipse cx="{cx}" cy="{cy}" rx="54" ry="15" fill="{colors[k]}" '
            f'fill-opacity="0.18" stroke="{colors[k]}" stroke-width="2"/>'
        )
        body.append(text(cx, cy + 4.5, f"Embryo {k + 1}", size=12.5, anchor="middle"))

    tube_x, tube_y, tube_w, tube_h = xs[1] + 46, 72, 70, 106
    body.append(
        f'<rect x="{tube_x}" y="{tube_y}" width="{tube_w}" height="{tube_h}" rx="28" '
        f'fill="{SURFACE}" stroke="{INK_2}" stroke-width="1.5"/>'
    )
    dots = []
    while len(dots) < 21:
        dx, dy = rng.uniform(10, tube_w - 10), rng.uniform(12, tube_h - 12)
        if all((dx - a) ** 2 + (dy - b) ** 2 > 110 for a, b, _ in dots):
            dots.append((dx, dy, len(dots) % 3))
    for dx, dy, k in dots:
        body.append(
            f'<circle cx="{tube_x + dx:.1f}" cy="{tube_y + dy:.1f}" r="5" '
            f'fill="{colors[k]}" stroke="{SURFACE}" stroke-width="1"/>'
        )

    box_x = xs[2] + 46
    body.append(
        f'<rect x="{box_x}" y="{tube_y}" width="{tube_w}" height="{tube_h}" rx="10" '
        f'fill="{SURFACE}" stroke="{INK_2}" stroke-width="1.5"/>'
    )
    for dx, dy, _ in dots:
        body.append(
            f'<circle cx="{box_x + dx:.1f}" cy="{tube_y + dy:.1f}" r="5" '
            f'fill="#a9a9a9" stroke="{SURFACE}" stroke-width="1"/>'
        )

    centres = ((xs[3] + 44, 92), (xs[3] + 118, 92), (xs[3] + 44, 152))
    for k, (gx, gy) in enumerate(centres):
        for _ in range(6):
            body.append(
                f'<circle cx="{gx + rng.uniform(-14, 14):.1f}" '
                f'cy="{gy + rng.uniform(-9, 9):.1f}" r="5" fill="{colors[k]}" '
                f'stroke="{SURFACE}" stroke-width="1"/>'
            )
        body.append(text(gx, gy + 26, f"Embryo {k + 1}", size=11.5, anchor="middle"))
    dbx, dby = xs[3] + 118, 148
    body.append(half_dot(dbx - 8, dby, 5.5, colors[0], colors[1]))
    body.append(half_dot(dbx + 8, dby, 5.5, colors[1], colors[2]))
    body.append(text(dbx, dby + 30, "doublets", size=11.5, anchor="middle",
                     fill=INK_2))

    body.append(text(width / 2, top + panel_h + 36,
                     "souporcell tells the embryos apart by small DNA differences "
                     "(SNPs) in each cell's reads.", size=12.5, anchor="middle"))
    body.append(rich_text(width / 2, top + panel_h + 56,
                          [("Set k to the number of individuals pooled in that "
                            "library: here ", False), ("3", True), (".", False)],
                          size=12.5, anchor="middle"))
    body.append(text(width - 12, height - 10, "Schematic - dot counts are illustrative",
                     size=11, anchor="end", fill=INK_2, italic=True))

    return svg(
        width, height,
        "Our experiment, from embryos to cells",
        "Four panels left to right. Embryos: nuclei come from 3 chicken embryos, "
        "embryo 1, 2 and 3, each in its own colour. One library: the nuclei are "
        "mixed together in one 10x library and sequenced. Cell Ranger ARC: chapter 3 "
        "finds the cells, shown grey because their embryo of origin is unknown. "
        "souporcell: chapter 4 with k = 3 sorts the cells back into embryo 1, 2 and "
        "3 and flags doublets that mix two embryos. Text below: souporcell tells the "
        "embryos apart by small DNA differences in each cell's reads; set k to the "
        "number of individuals pooled in the library, here 3.",
        body,
    )


def umap() -> str:
    rng = random.Random(SEED)
    width, height = 720, 440
    left, right, top, bottom = 60, 700, 70, 400

    def px(u: float, v: float) -> tuple[float, float]:
        return left + u * (right - left), bottom - v * (bottom - top)

    points = []
    for _ in range(170):
        points.append((rng.gauss(0.22, 0.065), rng.gauss(0.62, 0.085), 0))
    for _ in range(150):
        t = rng.random()
        u = 0.40 + 0.30 * t + rng.gauss(0, 0.022)
        v = 0.22 + 0.10 * math.sin(math.pi * t) + rng.gauss(0, 0.03)
        points.append((u, v, 1))
    for _ in range(120):
        points.append((rng.gauss(0.80, 0.05), rng.gauss(0.68, 0.07), 2))
    rng.shuffle(points)

    body = ["<defs>", arrow_marker("axis", INK_2), "</defs>"]

    x = 60
    for i, name in enumerate(CELL_TYPES):
        body.append(f'<circle cx="{x + 6}" cy="30" r="6" fill="{SERIES[i]}"/>')
        body.append(text(x + 18, 34.5, name, size=12.5))
        x += 120

    for u, v, k in points:
        cx, cy = px(min(max(u, 0.02), 0.98), min(max(v, 0.02), 0.98))
        body.append(
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="3.4" fill="{SERIES[k]}" '
            f'fill-opacity="0.9" stroke="{SURFACE}" stroke-width="0.8"/>'
        )

    for name, (u, v) in zip(CELL_TYPES, ((0.22, 0.95), (0.55, 0.06), (0.80, 0.95))):
        lx, ly = px(u, v)
        body.append(text(lx, ly, name, size=13, anchor="middle", weight=600, halo=True))

    body.append(
        f'<path d="M40 420 H104" stroke="{INK_2}" stroke-width="1.5" '
        'marker-end="url(#axis)"/>'
    )
    body.append(
        f'<path d="M40 420 V356" stroke="{INK_2}" stroke-width="1.5" '
        'marker-end="url(#axis)"/>'
    )
    body.append(text(112, 424, "UMAP 1", size=11.5, fill=INK_2))
    body.append(text(33, 414, "UMAP 2", size=11.5, fill=INK_2,
                     extra='transform="rotate(-90 33 414)"'))
    body.append(simulated_label(width, height))

    return svg(
        width, height,
        "Mock UMAP of simulated cells",
        "Scatter of 440 simulated cells in three well-separated groups labelled cell "
        "type A (upper left), cell type B (an arc along the bottom) and cell type C "
        "(upper right). The axes are UMAP 1 and UMAP 2 and have no units.",
        body,
    )


def heatmap() -> str:
    rng = random.Random(SEED + 1)
    width, height = 720, 310
    genes = [f"gene{c}" for c in "ABCDEFGHI"]
    per_type, tile_w, tile_h, gap = 12, 12, 22, 4
    x0, y0 = 110, 50
    cells = [t for t in range(len(CELL_TYPES)) for _ in range(per_type)]

    values = []
    for g in range(len(genes)):
        row = []
        for t in cells:
            mean = 1.5 if t == g // 3 else -0.75
            if g == 2 and t == 1:
                mean = 0.4
            row.append(max(-Z_MAX, min(Z_MAX, rng.gauss(mean, 0.5))))
        values.append(row)

    def col_x(c: int) -> float:
        return x0 + c * tile_w + (c // per_type) * gap

    body = []
    for g, row in enumerate(values):
        for c, z in enumerate(row):
            body.append(
                f'<rect x="{col_x(c)}" y="{y0 + g * tile_h}" width="{tile_w - 1}" '
                f'height="{tile_h - 1}" fill="{diverging(z)}"/>'
            )

    block_w = per_type * tile_w - 1
    for t in range(len(CELL_TYPES)):
        bx = col_x(t * per_type)
        body.append(
            f'<rect x="{bx}" y="{y0 - 18}" width="{block_w}" height="12" '
            f'fill="{SERIES[t]}"/>'
        )
        body.append(text(bx + block_w / 2, y0 + len(genes) * tile_h + 18,
                         CELL_TYPES[t], size=12, anchor="middle"))
    body.append(text(x0 - 8, y0 - 8, "Cell type", size=11.5, anchor="end",
                     fill=INK_2))
    body.append(text(col_x(len(cells) - 1) / 2 + x0 / 2,
                     y0 + len(genes) * tile_h + 40,
                     "Columns: individual cells, grouped by cell type", size=11.5,
                     anchor="middle", fill=INK_2))

    heat_right = col_x(len(cells) - 1) + tile_w
    for g, name in enumerate(genes):
        body.append(text(heat_right + 8, y0 + g * tile_h + tile_h / 2 + 4, name,
                         size=12, italic=True))

    leaf_x, scale = x0 - 6, 55
    tree = (
        (((0, 1, 0.35), 2, 0.6), ((3, 4, 0.3), 5, 0.55), 1.0),
        ((6, 7, 0.4), 8, 0.65),
        1.3,
    )

    def draw(node: object) -> tuple[float, float]:
        if isinstance(node, int):
            return y0 + node * tile_h + tile_h / 2, 0.0
        left_node, right_node, h = node
        y1, h1 = draw(left_node)
        y2, h2 = draw(right_node)
        xn = leaf_x - h * scale
        body.append(
            f'<path d="M{leaf_x - h1 * scale:.1f} {y1} H{xn:.1f} V{y2} '
            f'H{leaf_x - h2 * scale:.1f}" stroke="{INK_2}" stroke-width="1.2" '
            'fill="none"/>'
        )
        return (y1 + y2) / 2, h

    draw(tree)

    lx = 612
    body.append(text(lx, 58, "Cell type", size=12, weight=600))
    for t, name in enumerate(CELL_TYPES):
        body.append(
            f'<rect x="{lx}" y="{68 + t * 18}" width="12" height="12" rx="2" '
            f'fill="{SERIES[t]}"/>'
        )
        body.append(text(lx + 18, 78.5 + t * 18, name, size=12))

    bar_top, bar_h = 156, 100
    stops = "".join(
        f'<stop offset="{i / 10:.1f}" stop-color="{diverging(Z_MAX - i * Z_MAX / 5)}"/>'
        for i in range(11)
    )
    body.insert(0, f'<defs><linearGradient id="zscale" x1="0" x2="0" y1="0" y2="1">'
                   f"{stops}</linearGradient></defs>")
    body.append(text(lx, bar_top - 10, "z-score", size=12, weight=600))
    body.append(
        f'<rect x="{lx}" y="{bar_top}" width="12" height="{bar_h}" '
        'fill="url(#zscale)"/>'
    )
    for z, label in ((2, "2"), (0, "0"), (-2, "-2")):
        ty = bar_top + (Z_MAX - z) / (2 * Z_MAX) * bar_h
        body.append(f'<path d="M{lx + 12} {ty:.1f} H{lx + 16}" stroke="{INK_2}"/>')
        body.append(text(lx + 20, ty + 4, label, size=11.5, fill=INK_2))
    body.append(simulated_label(width, height))

    return svg(
        width, height,
        "Mock marker-gene heatmap",
        "Heatmap of nine simulated genes (geneA to geneI) across 36 simulated cells "
        "grouped into cell types A, B and C. Each cell type has a block of three "
        "genes that are high (red) in it and low (blue) elsewhere; geneC is also "
        "moderately high in cell type B. A dendrogram on the left groups the genes "
        "into the same three blocks.",
        body,
    )


def eregulon() -> str:
    width, height = 720, 360
    body = [
        "<defs>",
        arrow_marker("bind", TF_COLOR),
        arrow_marker("link", EDGE),
        "</defs>",
    ]
    for x, label in ((105, "Transcription factor"), (360, "Enhancer regions"),
                     (610, "Target genes")):
        body.append(text(x, 34, label, size=12.5, anchor="middle", weight=600,
                         fill=INK_2))

    body.append(
        f'<rect x="24" y="52" width="672" height="286" rx="14" fill="none" '
        f'stroke="{AXIS}" stroke-width="1.2" stroke-dasharray="6 4"/>'
    )
    body.append(text(40, 57, "One eRegulon", size=12, weight=600, halo=True))

    tf_x, tf_y, tf_w, tf_h = 55, 170, 100, 44
    body.append(
        f'<rect x="{tf_x}" y="{tf_y}" width="{tf_w}" height="{tf_h}" rx="22" '
        f'fill="{TF_COLOR}"/>'
    )
    body.append(text(tf_x + tf_w / 2, tf_y + 28, "TF1", size=15, anchor="middle",
                     weight=700, fill=SURFACE))

    region_x, region_w, region_h = 300, 120, 36
    region_mids = [113, 195, 277]
    gene_x, gene_w, gene_h = 560, 100, 34
    gene_mids = [97, 167, 237, 307]

    for i, mid in enumerate(region_mids):
        sy = tf_y + tf_h / 2
        body.append(
            f'<path d="M{tf_x + tf_w} {sy} C220 {sy} 240 {mid} {region_x} {mid}" '
            f'stroke="{TF_COLOR}" stroke-width="2" fill="none" '
            'marker-end="url(#bind)"/>'
        )

    for r, g in ((0, 0), (0, 1), (1, 1), (1, 2), (2, 3)):
        sy, gy = region_mids[r], gene_mids[g]
        body.append(
            f'<path d="M{region_x + region_w} {sy} C490 {sy} 500 {gy} {gene_x} {gy}" '
            f'stroke="{EDGE}" stroke-width="1.5" fill="none" '
            'marker-end="url(#link)"/>'
        )

    for i, mid in enumerate(region_mids):
        top = mid - region_h / 2
        body.append(
            f'<rect x="{region_x}" y="{top}" width="{region_w}" height="{region_h}" '
            f'rx="6" fill="{NEUTRAL_FILL}" stroke="{AXIS}"/>'
        )
        body.append(text(region_x + 48, mid + 4.5, f"region{i + 1}", size=13,
                         anchor="middle"))
        body.append(
            f'<rect x="{region_x + 96}" y="{top + 8}" width="7" height="{region_h - 16}" '
            f'rx="2" fill="{TF_COLOR}"/>'
        )

    for i, mid in enumerate(gene_mids):
        body.append(
            f'<rect x="{gene_x}" y="{mid - gene_h / 2}" width="{gene_w}" '
            f'height="{gene_h}" rx="6" fill="{SURFACE}" stroke="{INK}" '
            'stroke-width="1.2"/>'
        )
        body.append(text(gene_x + gene_w / 2, mid + 4.5, f"gene{'ABCD'[i]}", size=13,
                         anchor="middle", italic=True))

    body.append(text(214, 160, "binds its motif", size=11.5, anchor="end",
                     fill=INK_2, halo=True))
    body.append(text(490, 84, "linked to", size=11.5, anchor="middle", fill=INK_2,
                     halo=True))

    body.append(f'<rect x="44" y="306" width="7" height="18" rx="2" fill="{TF_COLOR}"/>')
    body.append(text(58, 320, "TF1 binding motif inside a region", size=12,
                     fill=INK_2))
    body.append(simulated_label(width, height, "Illustrative - placeholder names"))

    return svg(
        width, height,
        "Sketch of one eRegulon",
        "Transcription factor TF1 on the left has arrows to three enhancer regions "
        "(region1 to region3), each marked as containing a TF1 binding motif. The "
        "regions have arrows to four target genes: region1 to geneA and geneB, "
        "region2 to geneB and geneC, region3 to geneD. A dashed outline around all "
        "of them is labelled one eRegulon.",
        body,
    )


def ensembl_folders() -> str:
    width, height = 720, 410
    char_w, row_h, indent, x0, y0 = 7.5, 28, 18, 24, 74
    use_label = "← use this file"
    rows = [
        (0, [("ftp.ensembl.org/pub/", False)], "", "dir"),
        (1, [("release-", False), ("110", True), ("/", False)],
         "one folder per Ensembl release", "dir"),
        (2, [("fasta/", False)], "genome sequence", "dir"),
        (3, [("gallus_gallus", True), ("/", False)], "one folder per species", "dir"),
        (4, [("dna/", False)], "", "dir"),
        (5, [("Gallus_gallus.bGalGal1.mat.broiler.GRCg7b", True),
             (".dna.toplevel.fa.gz", False)], use_label, "use"),
        (5, [("…dna_rm.toplevel.fa.gz", False)], "skip: repeats replaced by N", "skip"),
        (5, [("…dna_sm.toplevel.fa.gz", False)], "skip: repeats in lower case", "skip"),
        (2, [("gtf/", False)], "gene annotation", "dir"),
        (3, [("gallus_gallus", True), ("/", False)], "", "dir"),
        (4, [("Gallus_gallus.bGalGal1.mat.broiler.GRCg7b", True), (".", False),
             ("110", True), (".gtf.gz", False)], use_label, "use"),
        (4, [("…110.abinitio.gtf.gz", False)], "skip: predicted genes only", "skip"),
    ]

    body = [
        f'<text x="{x0}" y="32" font-size="12.5" fill="{INK}">'
        f'<tspan fill="{SWAP}" font-weight="700" text-decoration="underline">red</tspan>'
        " = depends on your species and Ensembl release; replace it with yours</text>",
    ]
    positions: list[tuple[int, float, float]] = []
    for i, (depth, parts, note, kind) in enumerate(rows):
        x = x0 + depth * indent
        y = y0 + i * row_h
        parent = next(
            (p for p in reversed(positions) if p[0] == depth - 1), None
        ) if depth else None
        if parent:
            body.append(
                f'<path d="M{parent[1] + 6} {parent[2] + 6} V{y - 4} H{x - 5}" '
                f'stroke="{AXIS}" stroke-width="1.2" fill="none"/>'
            )
        positions.append((depth, x, y))
        ink = INK_2 if kind == "skip" else INK
        weight = ' font-weight="600"' if kind == "dir" else ""
        spans = "".join(
            f'<tspan fill="{SWAP}" font-weight="700" text-decoration="underline">'
            f"{escape(t)}</tspan>" if swap else escape(t)
            for t, swap in parts
        )
        body.append(
            f'<text class="mono" x="{x}" y="{y}" font-size="12.5" fill="{ink}"{weight}>'
            f"{spans}</text>"
        )
        if note:
            end = x + sum(len(t) for t, _ in parts) * char_w + 14
            body.append(text(end, y, note, size=12,
                             weight=600 if kind == "use" else 400,
                             fill=INK if kind == "use" else INK_2,
                             italic=kind == "skip"))
    body.append(text(width - 12, height - 10,
                     "Ensembl release 110, chicken: my setup", size=11,
                     anchor="end", fill=INK_2, italic=True))
    return svg(
        width, height,
        "Where the reference files live on the Ensembl download site",
        "Folder tree on ftp.ensembl.org/pub. Inside release-110 are a fasta folder "
        "and a gtf folder. fasta/gallus_gallus/dna holds the genome file "
        "Gallus_gallus.bGalGal1.mat.broiler.GRCg7b.dna.toplevel.fa.gz, which is the "
        "one to use, next to repeat-masked dna_rm and dna_sm versions to skip. "
        "gtf/gallus_gallus holds Gallus_gallus.bGalGal1.mat.broiler.GRCg7b.110.gtf.gz, "
        "the one to use, and an abinitio file of predicted genes to skip. The "
        "release number, species folder and species-specific part of each file "
        "name are shown in red because they change with your species and release.",
        body,
    )


def assay() -> str:
    width, height = 720, 372
    gex, atac = SERIES[0], SERIES[1]
    body = ["<defs>", arrow_marker("arrow", EDGE), "</defs>"]

    body.append(f'<circle cx="105" cy="170" r="80" fill="#eef5fd" stroke="#9dc8f7" '
                'stroke-width="1.5"/>')
    body.append(f'<circle cx="92" cy="158" r="36" fill="#f2efe9" stroke="{INK_2}" '
                'stroke-width="1.5"/>')
    squiggle = " ".join(
        f"{'M' if i == 0 else 'L'}{66 + i * 2.6:.1f} {158 + 9 * math.sin(i / 2.2):.1f}"
        for i in range(21)
    )
    body.append(f'<path d="{squiggle}" stroke="{INK_2}" stroke-width="1.6" fill="none"/>')
    body.append(f'<circle cx="142" cy="208" r="17" fill="#d9d9d9" stroke="{INK_2}" '
                'stroke-width="1.2"/>')
    for k in range(8):
        a = k * math.pi / 4
        x1, y1 = 142 + 17 * math.cos(a), 208 + 17 * math.sin(a)
        x2, y2 = 142 + 24 * math.cos(a), 208 + 24 * math.sin(a)
        body.append(f'<path d="M{x1:.1f} {y1:.1f} L{x2:.1f} {y2:.1f}" '
                    f'stroke="{INK_2}" stroke-width="1.4"/>')
    body.append(text(88, 212, "nucleus", size=11.5, anchor="middle", fill=INK_2))
    body.append(text(105, 278, "One nucleus and one gel bead", size=12.5,
                     anchor="middle", weight=600))
    body.append(text(105, 295, "share a droplet", size=12.5, anchor="middle",
                     weight=600))
    body.append(text(105, 312, "(bead carries the barcodes)", size=11.5,
                     anchor="middle", fill=INK_2))

    boxes = (
        (58, gex, "Gene Expression library",
         ("RNA being made in the nucleus;", "every copy gets the barcode")),
        (196, atac, "Chromatin Accessibility library",
         ("Tn5 cuts DNA where it is open;", "every fragment gets the barcode")),
    )
    for y, color, title, lines in boxes:
        body.append(f'<rect x="228" y="{y}" width="262" height="112" rx="10" '
                    f'fill="{color}" fill-opacity="0.10"/>')
        body.append(f'<rect x="235" y="{y + 10}" width="4" height="92" rx="2" '
                    f'fill="{color}"/>')
        body.append(text(250, y + 24, title, size=13.5, weight=600))
        body.append(text(250, y + 82, lines[0], size=12, fill=INK_2))
        body.append(text(250, y + 98, lines[1], size=12, fill=INK_2))
        body.append(
            f'<path d="M185 {170 + (y - 127) * 0.35:.0f} C205 {170 + (y - 127) * 0.35:.0f} '
            f'205 {y + 56} 226 {y + 56}" stroke="{EDGE}" stroke-width="1.5" '
            'fill="none" marker-end="url(#arrow)"/>'
        )

    wave = " ".join(
        f"{'M' if i == 0 else 'L'}{276 + i * 4:.1f} {111 + 4 * math.sin(i / 1.6):.1f}"
        for i in range(36)
    )
    body.append(f'<rect x="252" y="104" width="18" height="14" rx="2" fill="{gex}"/>')
    body.append(f'<path d="{wave}" stroke="{INK}" stroke-width="1.8" fill="none"/>')
    body.append(text(422, 116, "AAAA", size=11.5, fill=INK_2,
                     extra=f'font-family="{MONO}"'))

    body.append(f'<path d="M252 250 H468" stroke="{INK}" stroke-width="1.8"/>')
    for cx in (270, 296, 430, 456):
        body.append(f'<circle cx="{cx}" cy="250" r="11" fill="#d9d9d9" '
                    f'stroke="{INK_2}" stroke-width="1"/>')
    for cx in (338, 388):
        body.append(f'<path d="M{cx - 6} 238 L{cx + 6} 262 M{cx + 6} 238 L{cx - 6} 262" '
                    f'stroke="{atac}" stroke-width="2.4" stroke-linecap="round"/>')
    body.append(text(363, 232, "open", size=11, anchor="middle", fill=INK_2))

    stacks = (
        (58, gex, "Gene Expression FASTQs",
         ("R1  barcode + UMI", "R2  the RNA", "I1, I2  sample index")),
        (196, atac, "ATAC FASTQs",
         ("R1, R3  DNA, both ends", "R2  barcode", "I1  sample index")),
    )
    for y, color, title, lines in stacks:
        body.append(
            f'<path d="M490 {y + 56} H504" stroke="{EDGE}" stroke-width="1.5" '
            'marker-end="url(#arrow)"/>'
        )
        for k in range(3):
            fx, fy = 508 + k * 4, y + 30 - k * 4
            body.append(
                f'<path d="M{fx} {fy} h22 l8 8 v32 h-30 z" fill="{SURFACE}" '
                f'stroke="{color}" stroke-width="1.5"/>'
            )
        body.append(text(554, y + 18, title, size=12.5, weight=600))
        for j, line in enumerate(lines):
            body.append(text(554, y + 42 + j * 18, line, size=11.5, fill=INK_2,
                             extra='class="mono"'))

    body.append(text(width / 2, height - 30,
                     "One nucleus, two libraries. Cell Ranger ARC (Chapter 3) uses "
                     "the shared barcodes to pair them up.", size=12.5,
                     anchor="middle"))
    body.append(text(width - 12, height - 8, "Schematic", size=11, anchor="end",
                     fill=INK_2, italic=True))

    return svg(
        width, height,
        "One nucleus, two libraries",
        "Left: a droplet holding one nucleus and one gel bead that carries the "
        "barcodes. Middle: two libraries come from it. The Gene Expression library "
        "copies RNA being made in the nucleus, and every copy gets the barcode. The "
        "Chromatin Accessibility library uses the Tn5 enzyme to cut DNA where it is "
        "open between nucleosomes, and every fragment gets the barcode. Right: each "
        "library becomes its own FASTQ files: for Gene Expression, R1 holds the "
        "barcode and UMI, R2 the RNA, and I1 and I2 the sample index; for ATAC, R1 "
        "and R3 hold the DNA from both ends of each fragment, R2 the barcode and I1 the "
        "sample index. Text below: Cell Ranger ARC uses the shared barcodes to pair "
        "the two libraries.",
        body,
    )


def filename_anatomy() -> str:
    width, height = 720, 236
    size, char_w = 22, 13.2
    parts = [
        ("sample1_GEX", "sample name", "goes in the CSV", 1),
        ("_S1", "sample number", "", 2),
        ("_L001", "lane", "", 1),
        ("_R1", "read type", "R1, R2, R3, I1, I2", 2),
        ("_001", "always 001", "", 1),
        (".fastq.gz", "compressed FASTQ", "", 2),
    ]
    total = sum(len(t) for t, *_ in parts) * char_w
    x = (width - total) / 2
    y_name, y_bracket = 64, 80
    rows = {1: 108, 2: 158}
    body = []
    first_w = len(parts[0][0]) * char_w
    body.append(f'<rect x="{x - 4:.1f}" y="{y_name - 22}" width="{first_w + 8:.1f}" '
                f'height="30" rx="5" fill="{SERIES[0]}" fill-opacity="0.14"/>')
    spans = "".join(
        f'<tspan font-weight="700">{escape(t)}</tspan>' if i == 0 else escape(t)
        for i, (t, *_) in enumerate(parts)
    )
    body.append(f'<text class="mono" x="{x:.1f}" y="{y_name}" font-size="{size}" '
                f'fill="{INK}">{spans}</text>')
    for t, label, sub, row in parts:
        w = len(t) * char_w
        x0, x1 = x + 3, x + w - 3
        mid = (x0 + x1) / 2
        body.append(f'<path d="M{x0:.1f} {y_bracket - 5} V{y_bracket} H{x1:.1f} '
                    f'V{y_bracket - 5}" stroke="{INK_2}" stroke-width="1.2" fill="none"/>')
        ly = rows[row]
        body.append(f'<path d="M{mid:.1f} {y_bracket} V{ly - 14}" stroke="{AXIS}" '
                    'stroke-width="1"/>')
        body.append(text(mid, ly, label, size=12.5, anchor="middle",
                         weight=700 if t == parts[0][0] else 600))
        if sub:
            body.append(text(mid, ly + 16, sub, size=11.5, anchor="middle",
                             fill=INK_2))
        x += w
    body.append(text(width / 2, height - 22,
                     "Cell Ranger ARC finds a library's files by this name; the part "
                     "before _S1 goes in the libraries CSV.", size=12.5,
                     anchor="middle"))
    return svg(
        width, height,
        "Parts of a FASTQ file name",
        "The file name sample1_GEX_S1_L001_R1_001.fastq.gz split into parts: "
        "sample1_GEX is the sample name, which goes in the libraries CSV; S1 is the "
        "sample number; L001 is the lane; R1 is the read type, one of R1, R2, R3, I1 "
        "or I2; 001 is always 001; and .fastq.gz marks a compressed FASTQ file.",
        body,
    )


def chapter_badge(x: float, y: float, number: int) -> str:
    ink = chapter_colors(number)["ink"]
    return (
        f'<rect x="{x}" y="{y}" width="24" height="20" rx="5" fill="{ink}"/>'
        + text(x + 12, y + 14.5, str(number), size=11.5, anchor="middle", weight=700,
               fill=SURFACE)
    )


def outputs_map() -> str:
    width, height = 720, 352
    body = ["<defs>", arrow_marker("arrow", EDGE), "</defs>"]
    inputs = (("FASTQ files", 2), ("Libraries CSV", 2), ("Reference", 1))
    for i, (label, chapter) in enumerate(inputs):
        colors = chapter_colors(chapter)
        y = 96 + i * 60
        body.append(f'<rect x="16" y="{y}" width="180" height="44" rx="8" '
                    f'fill="{colors["tint"]}" stroke="{colors["soft"]}"/>')
        body.append(f'<rect x="23" y="{y + 9}" width="4" height="26" rx="2" '
                    f'fill="{colors["mark"]}"/>')
        body.append(text(36, y + 19, label, size=13, weight=600))
        body.append(text(36, y + 35, f"from Chapter {chapter}", size=11.5, fill=INK_2))
        body.append(f'<path d="M196 {y + 22} C210 {y + 22} 206 163 220 163" '
                    f'stroke="{EDGE}" stroke-width="1.4" fill="none" '
                    'marker-end="url(#arrow)"/>')

    c3 = chapter_colors(3)
    body.append(f'<rect x="222" y="120" width="134" height="86" rx="10" '
                f'fill="{c3["tint"]}" stroke="{c3["soft"]}"/>')
    body.append(f'<rect x="229" y="132" width="4" height="62" rx="2" fill="{c3["mark"]}"/>')
    body.append(f'<text class="mono" x="242" y="152" font-size="12.5" fill="{INK}" '
                'font-weight="600">cellranger-arc</text>')
    body.append(f'<text class="mono" x="242" y="170" font-size="12.5" fill="{INK}" '
                'font-weight="600">count</text>')
    body.append(text(242, 188, "Chapter 3", size=11.5, fill=c3["ink"], weight=600))
    body.append(f'<path d="M356 163 H364" stroke="{EDGE}" stroke-width="1.4" '
                'marker-end="url(#arrow)"/>')

    body.append(f'<rect x="366" y="22" width="338" height="314" rx="12" '
                f'fill="#fafafa" stroke="#e5e5e5"/>')
    body.append(f'<text class="mono" x="382" y="46" font-size="13" font-weight="700" '
                f'fill="{INK}">outs/</text>')
    body.append(text(688, 46, "used in", size=11.5, anchor="end", fill=INK_2,
                     italic=True))
    rows = (
        ("web_summary.html", [3]),
        ("summary.csv", [5]),
        ("raw_feature_bc_matrix.h5", [5]),
        ("filtered_feature_bc_matrix.h5", [6, 9]),
        ("filtered_feature_bc_matrix/", [3, 4]),
        ("gex_possorted_bam.bam", [3, 4]),
        ("atac_fragments.tsv.gz", [6, 10]),
    )
    for i, (name, chapters) in enumerate(rows):
        y = 64 + i * 38
        if i:
            body.append(f'<path d="M382 {y - 8} H688" stroke="#ececec" stroke-width="1"/>')
        body.append(f'<text class="mono" x="382" y="{y + 17}" font-size="12.5" '
                    f'fill="{INK}">{escape(name)}</text>')
        for k, chapter in enumerate(reversed(chapters)):
            body.append(chapter_badge(664 - k * 30, y + 3, chapter))
    return svg(
        width, height,
        "What goes into Cell Ranger ARC and where its outputs go",
        "Three inputs, FASTQ files and the libraries CSV from chapter 2 and the "
        "reference from chapter 1, feed cellranger-arc count in chapter 3. Its outs "
        "folder holds, among other files: web_summary.html, read in chapter 3; "
        "summary.csv and raw_feature_bc_matrix.h5, used in chapter 5; "
        "filtered_feature_bc_matrix.h5, used in chapters 6 and 9; the "
        "filtered_feature_bc_matrix folder and gex_possorted_bam.bam, used in "
        "chapters 3 and 4; and "
        "atac_fragments.tsv.gz, used in chapters 6 and 10.",
        body,
    )


def cross_sensitivity() -> str:
    rng = random.Random(SEED + 3)
    width, height = 720, 356
    top, bottom = 58, 298
    panels = ((78, 338, "Clear separation", (3.55, 0.24, 3.3, 0.26), (0.7, 0.45)),
              (438, 698, "Poor separation", (2.2, 0.5, 1.95, 0.5), (1.0, 0.6)))
    cell_color, empty_color = chapter_colors(3)["mark"], "#bdbdbd"
    body = []

    body.append(f'<circle cx="86" cy="26" r="5" fill="{cell_color}"/>')
    body.append(text(97, 30.5, "Cells", size=12.5))
    body.append(f'<circle cx="160" cy="26" r="5" fill="{empty_color}"/>')
    body.append(text(171, 30.5, "Non-cells (mostly empty droplets)", size=12.5))

    for left, right, title, cells, empties in panels:
        def px(v: float) -> float:
            return left + v / 5 * (right - left)

        def py(v: float) -> float:
            return bottom - v / 5 * (bottom - top)

        body.append(f'<rect x="{left}" y="{top}" width="{right - left}" '
                    f'height="{bottom - top}" fill="{SURFACE}" stroke="{AXIS}"/>')
        for d in range(6):
            body.append(f'<path d="M{px(d):.1f} {top} V{bottom}" stroke="#eeeeee"/>')
            body.append(f'<path d="M{left} {py(d):.1f} H{right}" stroke="#eeeeee"/>')
            label = ("1", "10", "100", "1k", "10k", "100k")[d]
            body.append(text(px(d), bottom + 16, label, size=11, anchor="middle",
                             fill=INK_2))
            body.append(text(left - 6, py(d) + 4, label, size=11, anchor="end",
                             fill=INK_2))
        body.append(text((left + right) / 2, top - 10, title, size=13.5,
                         anchor="middle", weight=600))
        body.append(text((left + right) / 2, bottom + 36,
                         "ATAC transposition events in peaks", size=11.5,
                         anchor="middle", fill=INK_2))
        clip = lambda v: min(max(v, 0.02), 4.95)
        for _ in range(650):
            x, y = clip(rng.gauss(*empties)), clip(rng.gauss(empties[0] + 0.2, empties[1]))
            body.append(f'<circle cx="{px(x):.1f}" cy="{py(y):.1f}" r="2.3" '
                        f'fill="{empty_color}" fill-opacity="0.75"/>')
        for _ in range(220):
            x, y = clip(rng.gauss(cells[0], cells[1])), clip(rng.gauss(cells[2], cells[3]))
            body.append(f'<circle cx="{px(x):.1f}" cy="{py(y):.1f}" r="2.6" '
                        f'fill="{cell_color}" fill-opacity="0.9"/>')
    body.append(text(30, (top + bottom) / 2, "RNA UMIs per barcode", size=11.5,
                     anchor="middle", fill=INK_2,
                     extra=f'transform="rotate(-90 30 {(top + bottom) / 2})"'))
    body.append(simulated_label(width, height))
    return svg(
        width, height,
        "Mock cross-sensitivity plots",
        "Two log-log scatter plots of simulated barcodes, with ATAC transposition "
        "events in peaks on the x axis and RNA UMIs on the y axis, both from 1 to "
        "100k. Left, clear separation: cells form a tight group at the upper right, "
        "far from the grey cloud of non-cell barcodes at the lower left. Right, "
        "poor separation: cells sit lower and spread into the non-cell cloud.",
        body,
    )


def genotype_grid() -> str:
    width, height = 720, 350
    size, step, top = 20, 23, 70
    ref_fill, alt_fill = "#e4e4e4", chapter_colors(4)["mark"]
    genotypes = {
        0: "RARBRRAR",
        1: "ARRRABRR",
        2: "RRARBARA",
        "d": "BBRBBBBR",
    }
    cells = (
        (1, 1, {2, 6}), (2, 0, {0, 5}), (3, 2, {0, 4}), (4, 0, {2, 7}),
        (5, "d", {0, 3}), (6, 1, {4, 7}), (7, 2, {1, 6}), (8, 0, {4, 5}),
        (9, 1, {2, 3}),
    )

    def square(x: float, y: float, allele: str) -> str:
        if allele == "N":
            return (f'<rect x="{x + 0.5}" y="{y + 0.5}" width="{size - 1}" '
                    f'height="{size - 1}" rx="3" fill="{SURFACE}" stroke="{AXIS}" '
                    'stroke-dasharray="3 2"/>')
        if allele == "B":
            half = size / 2
            return (f'<path d="M{x + 3} {y} H{x + half} V{y + size} H{x + 3} '
                    f'Q{x} {y + size} {x} {y + size - 3} V{y + 3} Q{x} {y} {x + 3} {y} Z" '
                    f'fill="{ref_fill}"/>'
                    f'<path d="M{x + half} {y} H{x + size - 3} Q{x + size} {y} '
                    f'{x + size} {y + 3} V{y + size - 3} Q{x + size} {y + size} '
                    f'{x + size - 3} {y + size} H{x + half} Z" fill="{alt_fill}"/>')
        fill = alt_fill if allele == "A" else ref_fill
        return f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="3" fill="{fill}"/>'

    def grid(x0: float, rows: list[tuple[int, object, set[int]]]) -> list[str]:
        parts = []
        for col in range(8):
            parts.append(text(x0 + col * step + size / 2, top - 8, str(col + 1), size=10.5,
                              anchor="middle", fill=INK_2))
        for r, (name, group, missing) in enumerate(rows):
            y = top + r * step
            parts.append(text(x0 - 8, y + 14.5, f"cell {name}", size=12, anchor="end"))
            for col, allele in enumerate(genotypes[group]):
                parts.append(square(x0 + col * step, y, "N" if col in missing else allele))
        return parts

    left_x, right_x = 96, 440
    grid_w = 8 * step - 3
    body = ["<defs>", arrow_marker("arrow", EDGE), "</defs>"]
    body.append(text(left_x + grid_w / 2, 34, "Cells as they come", size=13.5,
                     anchor="middle", weight=600))
    body.append(text(right_x + grid_w / 2, 34, "Cells grouped by genotype", size=13.5,
                     anchor="middle", weight=600))
    body += grid(left_x, list(cells))

    order = [c for g in (0, 1, 2, "d") for c in cells if c[1] == g]
    body += grid(right_x, order)
    groups = ((0, "cluster 0", SERIES[0]), (1, "cluster 1", SERIES[1]),
              (2, "cluster 2", SERIES[2]), ("d", "doublet 0/1", EDGE))
    row = 0
    for group, label, color in groups:
        n = sum(1 for c in order if c[1] == group)
        y0, y1 = top + row * step, top + (row + n) * step - 3
        body.append(f'<rect x="{right_x + grid_w + 8}" y="{y0}" width="4" '
                    f'height="{y1 - y0}" rx="2" fill="{color}"/>')
        body.append(text(right_x + grid_w + 18, (y0 + y1) / 2 + 4.5, label, size=12))
        row += n

    mid_y = top + 4.5 * step
    body.append(f'<path d="M{left_x + grid_w + 14} {mid_y} H{right_x - 58}" '
                f'stroke="{EDGE}" stroke-width="1.5" marker-end="url(#arrow)"/>')
    arrow_mid = (left_x + grid_w + right_x - 44) / 2
    body.append(text(arrow_mid, mid_y - 24, "souporcell groups", size=12,
                     anchor="middle", fill=INK_2))
    body.append(text(arrow_mid, mid_y - 10, "matching alleles", size=12,
                     anchor="middle", fill=INK_2))

    legend = (("R", "reference allele"), ("A", "other allele"),
              ("B", "both alleles"), ("N", "no reads at this site"))
    lx = left_x
    for allele, label in legend:
        body.append(square(lx, 296, allele))
        body.append(text(lx + 28, 310.5, label, size=12))
        lx += 28 + len(label) * 6.6 + 30
    body.append(text(width - 12, height - 10, "Schematic - patterns are illustrative",
                     size=11, anchor="end", fill=INK_2, italic=True))
    return svg(
        width, height,
        "How souporcell groups cells by genotype",
        "Two grids of 9 cells by 8 variant sites. Each square shows the alleles seen "
        "in that cell's reads at that site: the reference allele, the other allele, "
        "both, or no reads. Left, the cells in barcode order, with no visible "
        "pattern. Right, the same cells regrouped: cells 2, 4 and 8 share one "
        "pattern and form cluster 0; cells 1, 6 and 9 form cluster 1; cells 3 and "
        "7 form cluster 2. Cell 5 shows both alleles wherever clusters 0 and 1 "
        "differ, so it is a doublet of those two.",
        body,
    )


def rounded_bar(x0: float, y: float, length: float, h: float, fill: str) -> str:
    r = min(4.0, length / 2)
    x1 = x0 + length
    return (f'<path d="M{x0:.1f} {y} H{x1 - r:.1f} Q{x1:.1f} {y} {x1:.1f} {y + r} '
            f'V{y + h - r} Q{x1:.1f} {y + h} {x1 - r:.1f} {y + h} H{x0:.1f} Z" '
            f'fill="{fill}"/>')


def souporcell_summary() -> str:
    width, height = 720, 300
    categories = ("cluster 0", "cluster 1", "cluster 2", "doublet", "unassigned")
    panels = ((112, "A healthy run", (2140, 1985, 2290, 245, 70)),
              (472, "Worth a closer look", (3010, 2870, 40, 190, 1150)))
    span, scale_max, top, step, bar_h = 200, 3400, 66, 34, 18
    singlet, other = chapter_colors(4)["mark"], "#a6a6a6"
    body = []
    for left, title, values in panels:
        body.append(text(left + span / 2 - 30, 38, title, size=13.5, anchor="middle",
                         weight=600))
        for i, (label, value) in enumerate(zip(categories, values)):
            y = top + i * step
            length = value / scale_max * span
            body.append(text(left - 10, y + 13.5, label, size=12, anchor="end"))
            body.append(rounded_bar(left, y, length, bar_h,
                                    singlet if i < 3 else other))
            body.append(text(left + length + 6, y + 13.5, f"{value:,}", size=12,
                             fill=INK_2))
        body.append(f'<path d="M{left} {top - 8} V{top + 5 * step - 6}" '
                    f'stroke="{AXIS}" stroke-width="1"/>')
        body.append(text(left, top + 5 * step + 16, "number of cells", size=11.5,
                         fill=INK_2))
    body.append(simulated_label(width, height))
    return svg(
        width, height,
        "Mock souporcell summaries",
        "Two horizontal bar charts of simulated cell counts per souporcell status. "
        "Left, a healthy run: clusters 0, 1 and 2 hold 2,140, 1,985 and 2,290 "
        "singlets, with 245 doublets and 70 unassigned cells. Right, a run worth a "
        "closer look: clusters 0 and 1 hold 3,010 and 2,870 singlets, cluster 2 "
        "only 40, with 190 doublets and 1,150 unassigned cells.",
        body,
    )


def ambient_rna() -> str:
    rng = random.Random(SEED + 5)
    width, height = 720, 330
    own, soup = chapter_colors(5)["mark"], "#9a9a9a"
    body = ["<defs>", arrow_marker("arrow", EDGE), "</defs>"]

    def droplet(cx: float, cy: float, nucleus: bool, n_own: int, n_soup: int) -> None:
        body.append(f'<circle cx="{cx}" cy="{cy}" r="34" fill="#f4f8fb" stroke="{AXIS}" '
                    'stroke-width="1.2"/>')
        if nucleus:
            body.append(f'<circle cx="{cx}" cy="{cy}" r="15" fill="{chapter_colors(5)["tint"]}" '
                        f'stroke="{chapter_colors(5)["soft"]}" stroke-width="1.5"/>')
        placed: list[tuple[float, float]] = []
        for kind, n in (("own", n_own), ("soup", n_soup)):
            count = 0
            while count < n:
                a, r = rng.uniform(0, 2 * math.pi), rng.uniform(6 if kind == "own" else 19, 27)
                if kind == "own" and nucleus:
                    r = rng.uniform(2, 11)
                x, y = cx + r * math.cos(a), cy + r * math.sin(a)
                if all((x - px) ** 2 + (y - py) ** 2 > 30 for px, py in placed):
                    placed.append((x, y))
                    if kind == "own":
                        body.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.6" fill="{own}"/>')
                    else:
                        body.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.3" fill="{SURFACE}" '
                                    f'stroke="{soup}" stroke-width="1.3"/>')
                    count += 1

    titles = ((120, "In the droplets"), (360, "CellBender"), (600, "After CellBender"))
    for x, title in titles:
        body.append(text(x, 34, title, size=13.5, anchor="middle", weight=600))

    droplet(70, 105, True, 7, 4)
    droplet(170, 105, True, 6, 4)
    droplet(70, 200, False, 0, 4)
    droplet(170, 200, False, 0, 5)
    body.append(text(120, 154, "droplets with a nucleus", size=11.5, anchor="middle",
                     fill=INK_2))
    body.append(text(120, 250, "empty droplets", size=11.5, anchor="middle", fill=INK_2))

    body.append(f'<path d="M222 150 H262" stroke="{EDGE}" stroke-width="1.5" '
                'marker-end="url(#arrow)"/>')
    box_x, box_y, box_w, box_h = 270, 72, 180, 156
    body.append(f'<rect x="{box_x}" y="{box_y}" width="{box_w}" height="{box_h}" rx="12" '
                f'fill="#fafafa" stroke="#e5e5e5"/>')
    lines = ("learns the background", "from the empty droplets,", "then estimates how much",
             "of it each nucleus's", "droplet also caught")
    for i, line in enumerate(lines):
        body.append(text(360, box_y + 40 + i * 19, line, size=12, anchor="middle"))
    body.append(f'<path d="M458 150 H498" stroke="{EDGE}" stroke-width="1.5" '
                'marker-end="url(#arrow)"/>')

    droplet(552, 150, True, 7, 0)
    droplet(652, 150, True, 6, 0)
    body.append(text(600, 202, "the nucleus's own RNA stays;", size=11.5, anchor="middle",
                     fill=INK_2))
    body.append(text(600, 218, "the background is removed", size=11.5, anchor="middle",
                     fill=INK_2))

    lx = 190
    body.append(f'<circle cx="{lx}" cy="284" r="3.2" fill="{own}"/>')
    body.append(text(lx + 10, 288.5, "RNA from the nucleus itself", size=12))
    lx2 = lx + 210
    body.append(f'<circle cx="{lx2}" cy="284" r="3" fill="{SURFACE}" stroke="{soup}" '
                'stroke-width="1.4"/>')
    body.append(text(lx2 + 10, 288.5, "ambient RNA (background)", size=12))
    body.append(text(width - 12, height - 10, "Schematic - molecule counts are illustrative",
                     size=11, anchor="end", fill=INK_2, italic=True))
    return svg(
        width, height,
        "What CellBender removes",
        "Three panels. In the droplets: two droplets hold a nucleus with its own RNA plus "
        "a few background molecules; two empty droplets hold only background molecules. "
        "CellBender learns the background from the empty droplets, then estimates how "
        "much of it each nucleus's droplet also caught. After CellBender: the droplets "
        "with a nucleus keep the nucleus's own RNA and the background is removed.",
        body,
    )


def barcode_rank() -> str:
    width, height = 720, 340
    left, right, top, bottom = 84, 690, 40, 280
    x_max, y_max = 6.0, 5.0

    def px(v: float) -> float:
        return left + v / x_max * (right - left)

    def py(v: float) -> float:
        return bottom - v / y_max * (bottom - top)

    def curve(log_rank: float) -> float:
        cells, plateau_end = math.log10(6000), math.log10(60000)
        if log_rank < cells:
            return 4.25 - 0.5 * log_rank / cells
        if log_rank < cells + 0.2:
            t = (log_rank - cells) / 0.2
            return 3.75 - t * (3.75 - 1.9)
        if log_rank < plateau_end:
            return 1.9 - 0.25 * (log_rank - cells - 0.2) / (plateau_end - cells - 0.2)
        t = min(1.0, (log_rank - plateau_end) / 0.55)
        return 1.65 - t * 1.65

    c5 = chapter_colors(5)
    body = []
    body.append(f'<rect x="{px(0)}" y="{top}" width="{px(math.log10(6000)) - px(0):.1f}" '
                f'height="{bottom - top}" fill="{c5["tint"]}"/>')
    body.append(f'<rect x="{px(math.log10(6000)):.1f}" y="{top}" '
                f'width="{px(math.log10(60000)) - px(math.log10(6000)):.1f}" '
                f'height="{bottom - top}" fill="#f3f3f3"/>')
    for d in range(7):
        body.append(f'<path d="M{px(d):.1f} {top} V{bottom}" stroke="#e4e4e4"/>')
        body.append(text(px(d), bottom + 17, ("1", "10", "100", "1k", "10k", "100k", "1M")[d],
                         size=11, anchor="middle", fill=INK_2))
    for d in range(6):
        body.append(f'<path d="M{left} {py(d):.1f} H{right}" stroke="#e4e4e4"/>')
        body.append(text(left - 7, py(d) + 4, ("1", "10", "100", "1k", "10k", "100k")[d],
                         size=11, anchor="end", fill=INK_2))
    body.append(f'<rect x="{left}" y="{top}" width="{right - left}" height="{bottom - top}" '
                f'fill="none" stroke="{AXIS}"/>')
    points = []
    steps = 240
    for i in range(steps + 1):
        lr = i / steps * 5.7
        points.append(f"{px(lr):.1f},{py(curve(lr)):.1f}")
    body.append(f'<polyline points="{" ".join(points)}" fill="none" stroke="{INK}" '
                'stroke-width="2" stroke-linejoin="round"/>')

    for value, label, anchor_dx in ((6000, "expected cells", -6),
                                    (20000, "total droplets included", 6)):
        x = px(math.log10(value))
        body.append(f'<path d="M{x:.1f} {top} V{bottom}" stroke="{c5["ink"]}" '
                    'stroke-width="1.5" stroke-dasharray="5 4"/>')
        body.append(text(x + anchor_dx, top + 16, label, size=11.5, weight=600,
                         anchor="end" if anchor_dx < 0 else "start", fill=c5["ink"],
                         halo=True))
    body.append(text((px(0) + px(math.log10(6000))) / 2, py(2.6), "cells", size=12.5,
                     anchor="middle", weight=600, halo=True))
    mid_plateau = (px(math.log10(6000)) + px(math.log10(60000))) / 2
    body.append(text(mid_plateau, py(1.15), "empty droplets:", size=12, anchor="middle",
                     weight=600, halo=True))
    body.append(text(mid_plateau, py(1.15) + 15, "ambient plateau", size=12,
                     anchor="middle", weight=600, halo=True))
    body.append(text((left + right) / 2, bottom + 38, "Barcodes, ranked by RNA UMI count",
                     size=11.5, anchor="middle", fill=INK_2))
    body.append(text(26, (top + bottom) / 2, "RNA UMIs", size=11.5, anchor="middle",
                     fill=INK_2, extra=f'transform="rotate(-90 26 {(top + bottom) / 2})"'))
    body.append(simulated_label(width, height))
    return svg(
        width, height,
        "Mock barcode rank plot",
        "A log-log plot of barcodes ranked by their RNA UMI count. Barcodes up to about "
        "rank 6,000 are cells, with thousands of UMIs each, and the curve then drops "
        "steeply to a flat plateau of empty droplets with tens of UMIs, which ends "
        "around rank 60,000 before a final fall. A dashed line marks expected cells at "
        "the end of the cells, about 6,000; another marks total droplets included a "
        "little way into the plateau, about 20,000.",
        body,
    )


FIGURES = {
    "fig-0-1-roadmap.svg": roadmap,
    "fig-0-2-experiment.svg": experiment,
    "fig-0-3-umap.svg": umap,
    "fig-0-4-heatmap.svg": heatmap,
    "fig-0-5-eregulon.svg": eregulon,
    "fig-1-1-ensembl-folders.svg": ensembl_folders,
    "fig-2-1-assay.svg": assay,
    "fig-2-2-file-name.svg": filename_anatomy,
    "fig-3-1-outputs.svg": outputs_map,
    "fig-3-2-cross-sensitivity.svg": cross_sensitivity,
    "fig-4-1-genotypes.svg": genotype_grid,
    "fig-4-2-summary.svg": souporcell_summary,
    "fig-5-1-ambient.svg": ambient_rna,
    "fig-5-2-barcode-rank.svg": barcode_rank,
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, build in FIGURES.items():
        (OUT_DIR / name).write_text(build(), encoding="utf-8")


if __name__ == "__main__":
    main()
