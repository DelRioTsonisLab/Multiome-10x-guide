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
        (y_ch6, "Ch 6 · Quality control", "R · Seurat + Signac", 6),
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


def qc_scatter() -> str:
    rng = random.Random(SEED + 6)
    width, height = 720, 384
    top, bottom = 52, 290
    kept, removed = chapter_colors(6)["mark"], "#b5b5b5"
    body = []

    panels = (
        (78, 338, "RNA: UMIs and genes per cell", (2.0, 5.0), (2.0, 4.5),
         "UMIs (nCount_RNA)", "Genes (nFeature_RNA)", (2.85, 4.3), (2.6, 3.75)),
        (438, 698, "Chromatin: fragments and TSS enrichment", (2.0, 5.5), (0.0, 12.0),
         "Fragments in peaks (nCount_ATAC)", "TSS.enrichment", (2.9, 4.6), (1.5, None)),
    )
    for left, right, title, xr, yr, xlab, ylab, xcut, ycut in panels:
        def px(v: float) -> float:
            return left + (v - xr[0]) / (xr[1] - xr[0]) * (right - left)

        def py(v: float) -> float:
            return bottom - (v - yr[0]) / (yr[1] - yr[0]) * (bottom - top)

        body.append(f'<rect x="{left}" y="{top}" width="{right - left}" height="{bottom - top}" '
                    f'fill="{SURFACE}" stroke="{AXIS}"/>')
        body.append(text((left + right) / 2, top - 12, title, size=13.5, anchor="middle",
                         weight=600))
        body.append(text((left + right) / 2, bottom + 36, xlab, size=11.5, anchor="middle",
                         fill=INK_2))
        ylab_x = left - 40
        body.append(text(ylab_x, (top + bottom) / 2, ylab, size=11.5, anchor="middle",
                         fill=INK_2,
                         extra=f'transform="rotate(-90 {ylab_x} {(top + bottom) / 2})"'))
        if title.startswith("RNA"):
            ticks_x = [(2, "100"), (3, "1k"), (4, "10k"), (5, "100k")]
            ticks_y = [(2, "100"), (3, "1k"), (4, "10k")]
        else:
            ticks_x = [(2, "100"), (3, "1k"), (4, "10k"), (5, "100k")]
            ticks_y = [(0, "0"), (4, "4"), (8, "8"), (12, "12")]
        for v, lab in ticks_x:
            body.append(text(px(v), bottom + 16, lab, size=11, anchor="middle", fill=INK_2))
        for v, lab in ticks_y:
            body.append(text(left - 6, py(v) + 4, lab, size=11, anchor="end", fill=INK_2))

        points = []
        for _ in range(420):
            if title.startswith("RNA"):
                x = rng.gauss(3.55, 0.33)
                y = 0.78 * x + 0.62 + rng.gauss(0, 0.08)
            else:
                x = rng.gauss(3.75, 0.38)
                y = max(0.1, rng.gauss(6.5, 1.6) - (0.9 if x < 3.1 else 0))
            points.append((x, y))
        for _ in range(45):
            if title.startswith("RNA"):
                x = rng.gauss(2.55, 0.22)
                y = 0.78 * x + 0.62 + rng.gauss(0, 0.1)
            else:
                x = rng.gauss(3.4, 0.6)
                y = abs(rng.gauss(0.9, 0.5))
            points.append((x, y))
        for _ in range(12):
            if title.startswith("RNA"):
                x = rng.gauss(4.45, 0.12)
            else:
                x = rng.gauss(4.8, 0.12)
            y = (0.78 * x + 0.62 + rng.gauss(0, 0.06)) if title.startswith("RNA") else rng.gauss(6, 1.2)
            points.append((x, y))

        def keep(x: float, y: float) -> bool:
            ok = xcut[0] < x < xcut[1]
            if ycut[0] is not None:
                ok = ok and y > ycut[0]
            if ycut[1] is not None:
                ok = ok and y < ycut[1]
            return ok

        for x, y in points:
            x = min(max(x, xr[0] + 0.03), xr[1] - 0.03)
            y = min(max(y, yr[0] + 0.05), yr[1] - 0.05)
            fill = kept if keep(x, y) else removed
            body.append(f'<circle cx="{px(x):.1f}" cy="{py(y):.1f}" r="2.4" fill="{fill}" '
                        'fill-opacity="0.85"/>')
        for xc in xcut:
            body.append(f'<path d="M{px(xc):.1f} {top} V{bottom}" stroke="{INK}" '
                        'stroke-width="1.3" stroke-dasharray="5 4"/>')
        for yc in ycut:
            if yc is not None:
                body.append(f'<path d="M{left} {py(yc):.1f} H{right}" stroke="{INK}" '
                            'stroke-width="1.3" stroke-dasharray="5 4"/>')
        if title.startswith("RNA"):
            body.append(text(px(2.45), py(2.45), "low quality", size=11.5, anchor="middle",
                             weight=600, halo=True))
            body.append(text(px(4.62), py(4.25), "possible", size=11.5, anchor="middle",
                             weight=600, halo=True))
            body.append(text(px(4.62), py(4.25) + 14, "doublets", size=11.5, anchor="middle",
                             weight=600, halo=True))
        else:
            body.append(text(px(3.75), py(0.55), "low TSS enrichment", size=11.5,
                             anchor="middle", weight=600, halo=True))
            body.append(text(px(2.45), py(10.5), "too few", size=11.5, anchor="middle",
                             weight=600, halo=True))
            body.append(text(px(2.45), py(10.5) + 14, "fragments", size=11.5,
                             anchor="middle", weight=600, halo=True))

    body.append(f'<circle cx="232" cy="358" r="4" fill="{kept}"/>')
    body.append(text(242, 362.5, "kept", size=12))
    body.append(f'<circle cx="300" cy="358" r="4" fill="{removed}"/>')
    body.append(text(310, 362.5, "removed", size=12))
    body.append(f'<path d="M386 358 H408" stroke="{INK}" stroke-width="1.3" '
                'stroke-dasharray="5 4"/>')
    body.append(text(414, 362.5, "a threshold", size=12))
    body.append(simulated_label(width, height))
    return svg(
        width, height,
        "Mock quality control plots",
        "Two scatter plots of simulated cells. Left, RNA UMIs against genes per cell on "
        "log scales, with dashed lower and upper thresholds on both: a small group at "
        "the low end is marked low quality and a few cells at the high end possible "
        "doublets; both are removed. Right, fragments in peaks on a log scale against "
        "TSS enrichment, with dashed lower and upper thresholds on fragments and a "
        "lower threshold on TSS enrichment: cells with too few fragments or low TSS "
        "enrichment are removed.",
        body,
    )


def fragment_lengths() -> str:
    width, height = 720, 320
    left, right, top, bottom = 70, 690, 40, 250
    x_max = 800
    c6 = chapter_colors(6)

    def px(v: float) -> float:
        return left + v / x_max * (right - left)

    def density(bp: float) -> float:
        free = 1.0 * math.exp(-((bp - 70) / 32) ** 2)
        mono = 0.42 * math.exp(-((bp - 200) / 38) ** 2)
        di = 0.13 * math.exp(-((bp - 390) / 50) ** 2)
        tri = 0.04 * math.exp(-((bp - 580) / 60) ** 2)
        floor = 0.03 * math.exp(-bp / 400)
        rise = 1 - math.exp(-bp / 25)
        return (free + mono + di + tri + floor) * rise

    y_max = 1.4

    def py(v: float) -> float:
        return bottom - v / y_max * (bottom - top)

    body = []
    body.append(f'<rect x="{px(0):.1f}" y="{top}" width="{px(147) - px(0):.1f}" '
                f'height="{bottom - top}" fill="{c6["tint"]}"/>')
    body.append(f'<rect x="{px(147):.1f}" y="{top}" width="{px(294) - px(147):.1f}" '
                f'height="{bottom - top}" fill="#f1f1f1"/>')
    body.append(f'<rect x="{left}" y="{top}" width="{right - left}" height="{bottom - top}" '
                f'fill="none" stroke="{AXIS}"/>')
    for v in range(0, 801, 100):
        body.append(text(px(v), bottom + 16, str(v), size=11, anchor="middle", fill=INK_2))
    pts = [f"{px(bp):.1f},{py(density(bp)):.1f}" for bp in range(0, 801, 4)]
    area = f"M{px(0):.1f},{py(0):.1f} L" + " L".join(pts) + f" L{px(800):.1f},{py(0):.1f} Z"
    body.append(f'<path d="{area}" fill="{c6["mark"]}" fill-opacity="0.18"/>')
    body.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{c6["ink"]}" '
                'stroke-width="2" stroke-linejoin="round"/>')
    for bp in (147, 294):
        body.append(f'<path d="M{px(bp):.1f} {top} V{bottom}" stroke="{INK}" '
                    'stroke-width="1.2" stroke-dasharray="5 4"/>')
    body.append(text(px(73), top + 18, "nucleosome-free", size=12, anchor="middle",
                     weight=600, halo=True))
    body.append(text(px(73), top + 33, "under 147 bp", size=11.5, anchor="middle",
                     fill=INK_2, halo=True))
    body.append(text(px(220), top + 18, "one nucleosome", size=12, anchor="middle",
                     weight=600, halo=True))
    body.append(text(px(220), top + 33, "147 to 294 bp", size=11.5, anchor="middle",
                     fill=INK_2, halo=True))
    body.append(text(px(395), py(0.13) - 10, "two", size=11.5, anchor="middle",
                     fill=INK_2, halo=True))
    body.append(text(px(580), py(0.04) - 10, "three", size=11.5, anchor="middle",
                     fill=INK_2, halo=True))
    body.append(text((left + right) / 2, bottom + 38, "Fragment length (bp)", size=11.5,
                     anchor="middle", fill=INK_2))
    body.append(text(34, (top + bottom) / 2, "Fragments", size=11.5, anchor="middle",
                     fill=INK_2, extra=f'transform="rotate(-90 34 {(top + bottom) / 2})"'))
    body.append(simulated_label(width, height))
    return svg(
        width, height,
        "Mock fragment length histogram",
        "A histogram of simulated ATAC fragment lengths from 0 to 800 bp. The tallest "
        "peak, below 147 bp, is nucleosome-free fragments; a smaller peak between 147 "
        "and 294 bp is fragments spanning one nucleosome; two further, smaller bumps "
        "around 390 and 580 bp span two and three nucleosomes.",
        body,
    )


def sequential(t: float) -> str:
    light, dark = hex_to_oklab("#e9f4ee"), hex_to_oklab(chapter_colors(6)["ink"])
    t = max(0.0, min(1.0, t))
    return oklab_to_hex(tuple(a + (b - a) * t for a, b in zip(light, dark)))


def log_axes(body: list[str], left: float, right: float, top: float, bottom: float,
             xr: tuple[float, float], yr: tuple[float, float],
             xticks: list[tuple[float, str]], yticks: list[tuple[float, str]],
             xlab: str, ylab: str) -> None:
    def px(v: float) -> float:
        return left + (v - xr[0]) / (xr[1] - xr[0]) * (right - left)

    def py(v: float) -> float:
        return bottom - (v - yr[0]) / (yr[1] - yr[0]) * (bottom - top)

    body.append(f'<rect x="{left}" y="{top}" width="{right - left}" height="{bottom - top}" '
                f'fill="{SURFACE}" stroke="{AXIS}"/>')
    for v, lab in xticks:
        body.append(f'<path d="M{px(v):.1f} {top} V{bottom}" stroke="#eeeeee"/>')
        body.append(text(px(v), bottom + 16, lab, size=11, anchor="middle", fill=INK_2))
    for v, lab in yticks:
        body.append(f'<path d="M{left} {py(v):.1f} H{right}" stroke="#eeeeee"/>')
        body.append(text(left - 6, py(v) + 4, lab, size=11, anchor="end", fill=INK_2))
    body.append(text((left + right) / 2, bottom + 36, xlab, size=11.5, anchor="middle",
                     fill=INK_2))
    ylx = left - 44
    body.append(text(ylx, (top + bottom) / 2, ylab, size=11.5, anchor="middle", fill=INK_2,
                     extra=f'transform="rotate(-90 {ylx} {(top + bottom) / 2})"'))


def rna_mt_scatter() -> str:
    rng = random.Random(SEED + 7)
    width, height = 720, 360
    left, right, top, bottom = 96, 560, 30, 290
    xr, yr = (2.0, 5.0), (2.0, 4.3)
    body: list[str] = []
    log_axes(body, left, right, top, bottom, xr, yr,
             [(2, "100"), (3, "1k"), (4, "10k"), (5, "100k")],
             [(2, "100"), (3, "1k"), (4, "10k")],
             "UMIs per cell (nCount_RNA)", "Genes per cell (nFeature_RNA)")

    def px(v: float) -> float:
        return left + (v - xr[0]) / (xr[1] - xr[0]) * (right - left)

    def py(v: float) -> float:
        return bottom - (v - yr[0]) / (yr[1] - yr[0]) * (bottom - top)

    cells = []
    for _ in range(520):
        x = rng.gauss(3.6, 0.32)
        cells.append((x, 0.78 * x + 0.6 + rng.gauss(0, 0.07), max(0.0, rng.gauss(4, 2.2))))
    for _ in range(70):
        x = rng.gauss(2.75, 0.22)
        cells.append((x, 0.72 * x + 0.62 + rng.gauss(0, 0.1), rng.gauss(24, 6)))
    cells.sort(key=lambda c: c[2])
    for x, y, mt in cells:
        x = min(max(x, xr[0] + 0.03), xr[1] - 0.03)
        y = min(max(y, yr[0] + 0.03), yr[1] - 0.03)
        body.append(f'<circle cx="{px(x):.1f}" cy="{py(y):.1f}" r="2.6" '
                    f'fill="{sequential(mt / 35)}"/>')
    body.append(text(px(2.75), py(2.25), "few UMIs, high mitochondrial share",
                     size=11.5, anchor="middle", weight=600, halo=True))

    bar_x, bar_y, bar_h = 600, 70, 150
    body.append(text(bar_x, bar_y - 14, "percent.mt", size=12, weight=600))
    for i in range(30):
        y0 = bar_y + bar_h - (i + 1) * bar_h / 30
        body.append(f'<rect x="{bar_x}" y="{y0:.1f}" width="16" height="{bar_h / 30 + 0.6:.1f}" '
                    f'fill="{sequential(i / 29)}"/>')
    for v, lab in ((0, "0"), (17.5, "17.5"), (35, "35")):
        yy = bar_y + bar_h - v / 35 * bar_h
        body.append(text(bar_x + 24, yy + 4, lab, size=11, fill=INK_2))
    body.append(simulated_label(width, height))
    return svg(
        width, height,
        "Mock RNA scatter coloured by mitochondrial share",
        "Simulated cells plotted by UMIs against genes on log scales, coloured from light "
        "to dark by their mitochondrial percentage. The main cloud is light, with a low "
        "share; a separate group with few UMIs at the lower left is dark, with a high "
        "share.",
        body,
    )


def tss_profile() -> str:
    width, height = 720, 320
    left, right, top, bottom = 84, 680, 30, 250
    body: list[str] = []
    xr, yr = (-1000.0, 1000.0), (0.0, 7.0)
    log_axes(body, left, right, top, bottom, xr, yr,
             [(-1000, "-1000"), (-500, "-500"), (0, "TSS"), (500, "500"), (1000, "1000")],
             [(0, "0"), (2, "2"), (4, "4"), (6, "6")],
             "Distance from the transcription start site (bp)",
             "Signal relative to the flanks")

    def px(v: float) -> float:
        return left + (v - xr[0]) / (xr[1] - xr[0]) * (right - left)

    def py(v: float) -> float:
        return bottom - (v - yr[0]) / (yr[1] - yr[0]) * (bottom - top)

    c6 = chapter_colors(6)
    groups = ((5.4, c6["ink"], "upper half of cells"), (2.2, "#9a9a9a", "lower half of cells"))
    for peak, color, label in groups:
        pts = []
        for d in range(-1000, 1001, 10):
            v = 1 + (peak - 1) * math.exp(-(d / 230) ** 2)
            pts.append(f"{px(d):.1f},{py(v):.1f}")
        body.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{color}" '
                    'stroke-width="2.2" stroke-linejoin="round"/>')
        body.append(text(px(300), py(peak) + 4, label, size=12, weight=600, halo=True))
    body.append(f'<path d="M{px(0):.1f} {top} V{bottom}" stroke="{INK_2}" '
                'stroke-width="1" stroke-dasharray="4 4"/>')
    body.append(simulated_label(width, height))
    return svg(
        width, height,
        "Mock TSS enrichment profile",
        "Average ATAC signal from 1,000 bp before to 1,000 bp after transcription start "
        "sites, relative to the signal at the flanks, which sits at 1. Two simulated "
        "groups of cells: the upper half by TSS enrichment peaks at about 5 at the start "
        "site; the lower half peaks at about 2. Both have a clear peak.",
        body,
    )


def threshold_histograms(part: int) -> str:
    rng = random.Random(SEED + 8 + part)
    width, height = 720, 262
    c6 = chapter_colors(6)
    panels = (
        ("nCount_RNA", lambda: 10 ** rng.gauss(3.6, 0.32), (0, 22000), (900, 20000),
         ((0, "0"), (10000, "10k"), (20000, "20k"))),
        ("nFeature_RNA", lambda: 10 ** (0.78 * rng.gauss(3.6, 0.32) + 0.6), (0, 7000),
         (550, 6000), ((0, "0"), (3500, "3.5k"), (7000, "7k"))),
        ("percent.mt", lambda: abs(rng.gauss(4, 3.5)) + (rng.random() < 0.06) * 18,
         (0, 35), (None, 20), ((0, "0"), (17.5, "17.5"), (35, "35"))),
        ("nCount_ATAC", lambda: 10 ** rng.gauss(3.8, 0.35), (0, 45000), (800, 40000),
         ((0, "0"), (22500, "22.5k"), (45000, "45k"))),
        ("TSS.enrichment", lambda: max(0.1, rng.gauss(6, 1.7)), (0, 12), (1.5, None),
         ((0, "0"), (6, "6"), (12, "12"))),
        ("nucleosome_signal", lambda: max(0.05, rng.gauss(0.55, 0.18)), (0, 1.6),
         (None, 1.0), ((0, "0"), (0.8, "0.8"), (1.6, "1.6"))),
    )
    body: list[str] = []
    pw, ph, gx, gy = 188, 130, 38, 74
    for i, (name, draw, xr, cuts, ticks) in enumerate(panels[part * 3:(part + 1) * 3]):
        col, row = i % 3, i // 3
        left = 56 + col * (pw + gx)
        top = 40 + row * (ph + gy)
        bottom = top + ph
        values = [draw() for _ in range(1500)]
        bins = 40
        counts = [0] * bins
        for v in values:
            k = int((v - xr[0]) / (xr[1] - xr[0]) * bins)
            if 0 <= k < bins:
                counts[k] += 1
        peak = max(counts)
        bw = pw / bins
        body.append(f'<rect x="{left}" y="{top}" width="{pw}" height="{ph}" fill="{SURFACE}" '
                    f'stroke="{AXIS}"/>')
        for k, cnt in enumerate(counts):
            h = cnt / peak * (ph - 8)
            lo = xr[0] + k / bins * (xr[1] - xr[0])
            hi = xr[0] + (k + 1) / bins * (xr[1] - xr[0])
            inside = ((cuts[0] is None or lo >= cuts[0]) and (cuts[1] is None or hi <= cuts[1]))
            fill = c6["mark"] if inside else "#c4c4c4"
            body.append(f'<rect x="{left + k * bw + 0.5:.1f}" y="{bottom - h:.1f}" '
                        f'width="{bw - 1:.1f}" height="{h:.1f}" fill="{fill}"/>')
        for cut in cuts:
            if cut is None:
                continue
            x = left + (cut - xr[0]) / (xr[1] - xr[0]) * pw
            body.append(f'<path d="M{x:.1f} {top} V{bottom}" stroke="{INK}" stroke-width="1.4" '
                        'stroke-dasharray="5 4"/>')
        body.append(f'<text class="mono" x="{left + pw / 2}" y="{top - 9}" font-size="12" '
                    f'text-anchor="middle" fill="{INK}" font-weight="600">{escape(name)}</text>')
        for value, lab in ticks:
            x = left + (value - xr[0]) / (xr[1] - xr[0]) * pw
            body.append(text(x, bottom + 15, lab, size=10.5, anchor="middle", fill=INK_2))
    body.append(f'<rect x="232" y="{height - 40}" width="12" height="12" fill="{c6["mark"]}"/>')
    body.append(text(250, height - 30, "kept", size=12))
    body.append(f'<rect x="300" y="{height - 40}" width="12" height="12" fill="#c4c4c4"/>')
    body.append(text(318, height - 30, "outside a threshold", size=12))
    body.append(f'<path d="M452 {height - 34} H474" stroke="{INK}" stroke-width="1.4" '
                'stroke-dasharray="5 4"/>')
    body.append(text(480, height - 30, "your threshold", size=12))
    body.append(simulated_label(width, height))
    return svg(
        width, height,
        ("Mock histograms of the RNA QC metrics with thresholds", "Mock histograms of the "
         "chromatin QC metrics with thresholds")[part],
        ("Three histograms of simulated cells: RNA UMIs, genes and mitochondrial "
         "percentage.", "Three histograms of simulated cells: ATAC fragments in peaks, "
         "TSS enrichment and nucleosome signal.")[part]
        + " Dashed lines mark the thresholds; each cuts off a thin tail, and the bulk "
        "of every distribution lies on the kept side.",
        body,
    )


def joint_counts() -> str:
    rng = random.Random(SEED + 9)
    width, height = 720, 360
    left, right, top, bottom = 96, 520, 30, 290
    xr, yr = (2.0, 5.0), (2.0, 5.2)
    body: list[str] = []
    log_axes(body, left, right, top, bottom, xr, yr,
             [(2, "100"), (3, "1k"), (4, "10k"), (5, "100k")],
             [(2, "100"), (3, "1k"), (4, "10k"), (5, "100k")],
             "UMIs per cell (nCount_RNA)", "Fragments in peaks (nCount_ATAC)")

    def px(v: float) -> float:
        return left + (v - xr[0]) / (xr[1] - xr[0]) * (right - left)

    def py(v: float) -> float:
        return bottom - (v - yr[0]) / (yr[1] - yr[0]) * (bottom - top)

    kept, removed = chapter_colors(6)["mark"], "#b5b5b5"
    pts = []
    for _ in range(460):
        x = rng.gauss(3.6, 0.3)
        pts.append((x, 0.7 * x + 1.25 + rng.gauss(0, 0.18), True))
    for _ in range(35):
        pts.append((rng.gauss(3.5, 0.3), rng.gauss(2.55, 0.15), False))
    for _ in range(10):
        x = rng.gauss(4.5, 0.1)
        pts.append((x, 0.7 * x + 1.35 + rng.gauss(0, 0.1), False))
    for x, y, ok in pts:
        x = min(max(x, xr[0] + 0.03), xr[1] - 0.03)
        y = min(max(y, yr[0] + 0.03), yr[1] - 0.03)
        body.append(f'<circle cx="{px(x):.1f}" cy="{py(y):.1f}" r="2.5" '
                    f'fill="{kept if ok else removed}" fill-opacity="0.9"/>')
    notes = ((3.5, 2.28, "good RNA, too few fragments"), (4.55, 4.95, "too many fragments"))
    for x, y, label in notes:
        body.append(text(px(x), py(y), label, size=11.5, anchor="middle", weight=600,
                         halo=True))
    body.append(f'<circle cx="566" cy="120" r="4" fill="{kept}"/>')
    body.append(text(576, 124.5, "passes the chromatin", size=12))
    body.append(text(576, 139.5, "thresholds too", size=12))
    body.append(f'<circle cx="566" cy="166" r="4" fill="{removed}"/>')
    body.append(text(576, 170.5, "fails a chromatin", size=12))
    body.append(text(576, 185.5, "threshold", size=12))
    body.append(simulated_label(width, height))
    return svg(
        width, height,
        "Mock RNA against chromatin counts",
        "Simulated cells that passed the RNA checks, plotted by RNA UMIs against ATAC "
        "fragments in peaks, both on log scales. Most form a diagonal cloud and pass the "
        "chromatin thresholds too. Two groups fail: cells with normal RNA but too few "
        "fragments, and a few cells with too many fragments.",
        body,
    )


def junk_umap() -> str:
    rng = random.Random(SEED + 10)
    width, height = 720, 360
    left, right, top, bottom = 40, 520, 30, 320
    blobs = (
        (0.25, 0.65, 0.09, 150, 0.6, "1"),
        (0.55, 0.75, 0.08, 120, 0.5, "2"),
        (0.45, 0.35, 0.10, 170, 0.7, "3"),
        (0.75, 0.45, 0.07, 100, 0.4, "4"),
        (0.85, 0.85, 0.035, 26, 22.0, "5"),
    )
    body: list[str] = []
    body.append(f'<rect x="{left}" y="{top}" width="{right - left}" height="{bottom - top}" '
                f'fill="{SURFACE}" stroke="{AXIS}"/>')
    cells = []
    for cx, cy, sd, n, blood, label in blobs:
        for _ in range(n):
            x = cx + rng.gauss(0, sd)
            y = cy + rng.gauss(0, sd * 0.8)
            value = max(0.0, rng.gauss(blood, blood * 0.3))
            cells.append((x, y, value))
    cells.sort(key=lambda c: c[2])
    for x, y, value in cells:
        px = left + x * (right - left)
        py = bottom - y * (bottom - top)
        body.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="2.6" '
                    f'fill="{sequential(0.15 + 0.85 * value / 30)}"/>')
    for cx, cy, sd, n, blood, label in blobs:
        px = left + cx * (right - left)
        py = bottom - (cy + sd * 1.6 + 0.03) * (bottom - top)
        body.append(text(px, py, f"cluster {label}", size=11.5, anchor="middle", weight=600,
                         halo=True))
    body.append(text(left + 0.85 * (right - left) - 70, bottom - 0.85 * (bottom - top) + 4,
                     "junk?", size=12, anchor="end", weight=700, halo=True))
    body.append(text((left + right) / 2, bottom + 22, "UMAP 1", size=11.5, anchor="middle",
                     fill=INK_2))
    body.append(text(left - 14, (top + bottom) / 2, "UMAP 2", size=11.5, anchor="middle",
                     fill=INK_2,
                     extra=f'transform="rotate(-90 {left - 14} {(top + bottom) / 2})"'))
    bar_x, bar_y, bar_h = 580, 80, 150
    body.append(text(bar_x, bar_y - 14, "percent.blood", size=12, weight=600))
    for i in range(30):
        y0 = bar_y + bar_h - (i + 1) * bar_h / 30
        body.append(f'<rect x="{bar_x}" y="{y0:.1f}" width="16" height="{bar_h / 30 + 0.6:.1f}" '
                    f'fill="{sequential(0.15 + 0.85 * i / 29)}"/>')
    for v, lab in ((0, "0"), (15, "15"), (30, "30")):
        yy = bar_y + bar_h - v / 30 * bar_h
        body.append(text(bar_x + 24, yy + 4, lab, size=11, fill=INK_2))
    body.append(simulated_label(width, height))
    return svg(
        width, height,
        "Mock quick-clustering map coloured by hemoglobin share",
        "A UMAP of simulated cells in five clusters, coloured from light to dark by the "
        "share of hemoglobin RNA. Clusters 1 to 4 are light throughout. Cluster 5, small "
        "and set apart at the upper right, is dark, marked as a possible junk cluster.",
        body,
    )


def violin_path(cx: float, values: list[float], lo: float, hi: float, top: float,
                bottom: float, half_width: float) -> str:
    steps = 60
    bw = (hi - lo) / 18
    grid = [lo + (hi - lo) * i / steps for i in range(steps + 1)]
    vmin, vmax = min(values), max(values)
    dens = []
    for g in grid:
        if g < vmin - bw * 0.5 or g > vmax + bw * 0.5:
            dens.append(0.0)
            continue
        dens.append(sum(math.exp(-((g - v) / bw) ** 2 / 2) for v in values))
    peak = max(dens) or 1.0

    def y(v: float) -> float:
        return bottom - (v - lo) / (hi - lo) * (bottom - top)

    right = [(cx + d / peak * half_width, y(g)) for g, d in zip(grid, dens)]
    left = [(cx - d / peak * half_width, y(g)) for g, d in zip(grid, dens)][::-1]
    pts = right + left
    return "M" + " L".join(f"{px:.1f},{py:.1f}" for px, py in pts) + " Z"


def qc_violins(part: int) -> str:
    rng = random.Random(SEED + 11 + part)
    width, height = 720, 262
    c6 = chapter_colors(6)
    before_col, after_col = "#c9c9c9", c6["mark"]
    rows = (
        ("RNA (expression)", (
            ("nCount_RNA", lambda: rng.gauss(3.6, 0.32) + (rng.random() < 0.04) * 0.9,
             (2.0, 5.0), (2.9, 4.3), "log10"),
            ("nFeature_RNA", lambda: 0.78 * rng.gauss(3.6, 0.32) + 0.6 + (rng.random() < 0.04) * 0.6,
             (2.0, 4.3), (2.65, 3.75), "log10"),
            ("percent.mt", lambda: abs(rng.gauss(4, 3)) + (rng.random() < 0.07) * 20,
             (0.0, 35.0), (0.0, 20.0), ""),
        )),
        ("Chromatin (TSS and nucleosomes)", (
            ("nCount_ATAC", lambda: rng.gauss(3.75, 0.35) + (rng.random() < 0.04) * 0.9,
             (2.0, 5.3), (2.9, 4.6), "log10"),
            ("TSS.enrichment", lambda: max(0.1, rng.gauss(6, 1.6) - (rng.random() < 0.07) * 5),
             (0.0, 12.0), (1.5, 12.0), ""),
            ("nucleosome_signal", lambda: max(0.05, rng.gauss(0.55, 0.16) + (rng.random() < 0.05) * 0.7),
             (0.0, 1.8), (0.0, 1.0), ""),
        )),
    )
    body: list[str] = []
    pw, ph, gx = 196, 150, 36
    for r, (row_title, panels) in enumerate(rows[part:part + 1]):
        top0 = 40 + r * 205
        body.append(text(20, top0 - 14, row_title, size=13.5, weight=600))
        for i, (name, draw, rng_y, keep, scale) in enumerate(panels):
            left = 54 + i * (pw + gx)
            top, bottom = top0 + 8, top0 + 8 + ph
            values = [draw() for _ in range(700)]
            kept = [v for v in values if keep[0] < v < keep[1]]
            body.append(f'<rect x="{left}" y="{top}" width="{pw}" height="{ph}" fill="{SURFACE}" '
                        f'stroke="{AXIS}"/>')
            body.append(f'<text class="mono" x="{left + pw / 2}" y="{top - 6}" font-size="11.5" '
                        f'text-anchor="middle" fill="{INK}" font-weight="600">{escape(name)}</text>')
            for k, (vals, col, label) in enumerate(((values, before_col, "before"),
                                                     (kept, after_col, "after"))):
                cx = left + pw * (0.3 + 0.4 * k)
                body.append(f'<path d="{violin_path(cx, vals, rng_y[0], rng_y[1], top + 4, bottom - 4, 34)}" '
                            f'fill="{col}" stroke="{INK_2}" stroke-width="0.6"/>')
                body.append(text(cx, bottom + 15, label, size=11, anchor="middle", fill=INK_2))
            def nice(v: float) -> str:
                if not scale:
                    return f"{v:g}"
                raw = 10 ** v
                digits = int(math.floor(math.log10(raw)))
                return f"{round(raw, -digits):,.0f}"

            lo_lab, hi_lab = nice(rng_y[0]), nice(rng_y[1])
            body.append(text(left - 5, bottom - 2, lo_lab, size=10, anchor="end", fill=INK_2))
            body.append(text(left - 5, top + 9, hi_lab, size=10, anchor="end", fill=INK_2))
    body.append(simulated_label(width, height))
    return svg(
        width, height,
        ("Mock RNA QC violin plots before and after filtering",
         "Mock chromatin QC violin plots before and after filtering")[part],
        ("Violin plots of simulated cells for UMIs, genes and mitochondrial percentage.",
         "Violin plots of simulated cells for fragments in peaks, TSS enrichment and "
         "nucleosome signal.")[part]
        + " Each panel shows a grey violin before filtering, with long thin tails, next "
        "to a coloured violin after filtering, whose body is the same but whose tails are "
        "trimmed.",
        body,
    )


def pca_qc() -> str:
    rng = random.Random(SEED + 12)
    width, height = 720, 360
    body: list[str] = []
    panels = ((60, 330, "coloured by individual"), (410, 680, "coloured by UMIs"))
    cells = []
    for _ in range(520):
        pc1 = rng.gauss(0, 1)
        pc2 = rng.gauss(0, 0.8)
        umis = 3.6 + 0.32 * pc1 + rng.gauss(0, 0.12)
        cells.append((pc1, pc2, rng.randrange(3), umis))
    for left, right, title in panels:
        top, bottom = 50, 290

        def px(v: float) -> float:
            return left + (v + 3.2) / 6.4 * (right - left)

        def py(v: float) -> float:
            return bottom - (v + 2.6) / 5.2 * (bottom - top)

        body.append(f'<rect x="{left}" y="{top}" width="{right - left}" height="{bottom - top}" '
                    f'fill="{SURFACE}" stroke="{AXIS}"/>')
        body.append(text((left + right) / 2, top - 12, title, size=13.5, anchor="middle",
                         weight=600))
        body.append(text((left + right) / 2, bottom + 20, "PC 1", size=11.5, anchor="middle",
                         fill=INK_2))
        body.append(text(left - 12, (top + bottom) / 2, "PC 2", size=11.5, anchor="middle",
                         fill=INK_2,
                         extra=f'transform="rotate(-90 {left - 12} {(top + bottom) / 2})"'))
        for pc1, pc2, ind, umis in cells:
            pc1 = min(max(pc1, -3.1), 3.1)
            pc2 = min(max(pc2, -2.5), 2.5)
            if title.endswith("individual"):
                fill = SERIES[ind]
            else:
                fill = sequential(0.1 + 0.9 * (umis - 2.9) / 1.4)
            body.append(f'<circle cx="{px(pc1):.1f}" cy="{py(pc2):.1f}" r="2.4" fill="{fill}" '
                        'fill-opacity="0.85"/>')
    for k in range(3):
        x = 120 + k * 90
        body.append(f'<circle cx="{x}" cy="326" r="4" fill="{SERIES[k]}"/>')
        body.append(text(x + 9, 330.5, f"cluster{k}", size=12))
    body.append(text(470, 330.5, "fewer UMIs", size=12, anchor="end", fill=INK_2))
    for i in range(20):
        body.append(f'<rect x="{476 + i * 6}" y="320" width="6.5" height="12" '
                    f'fill="{sequential(0.1 + 0.9 * i / 19)}"/>')
    body.append(text(602, 330.5, "more UMIs", size=12, fill=INK_2))
    body.append(simulated_label(width, height))
    return svg(
        width, height,
        "Mock PCA plots for quality control",
        "Two plots of the same simulated cells on the first two principal components. "
        "Left, coloured by individual: the three individuals overlap evenly. Right, "
        "coloured by UMIs: the colour changes smoothly from left to right along PC 1, so "
        "PC 1 follows each cell's UMI count.",
        body,
    )


def seq7(t: float) -> str:
    light, dark = hex_to_oklab("#eef6ef"), hex_to_oklab(chapter_colors(7)["ink"])
    t = max(0.0, min(1.0, t))
    return oklab_to_hex(tuple(a + (b - a) * t for a, b in zip(light, dark)))


def wnn_schematic() -> str:
    rng = random.Random(SEED + 20)
    width, height = 720, 352
    c7 = chapter_colors(7)
    body: list[str] = []
    panels = ((20, "RNA neighbours", "similar expression"),
              (250, "Chromatin neighbours", "similar open regions"),
              (480, "Weighted neighbours (WNN)", "both, weighted per cell"))
    pw, ph, top = 220, 200, 56
    dots = [(rng.uniform(20, pw - 20), rng.uniform(20, ph - 20)) for _ in range(28)]
    focal = (pw / 2, ph / 2)

    def nearest(wx: float, wy: float) -> list[int]:
        return sorted(range(len(dots)), key=lambda i: wx * (dots[i][0] - focal[0]) ** 2
                      + wy * (dots[i][1] - focal[1]) ** 2)[:5]

    rna, chrom = nearest(1.0, 6.0), nearest(6.0, 1.0)
    wnn = nearest(3.0, 4.0)
    for k, (left, title, sub) in enumerate(panels):
        body.append(f'<rect x="{left}" y="{top}" width="{pw}" height="{ph}" rx="12" '
                    f'fill="#fafafa" stroke="#e5e5e5"/>')
        body.append(text(left + pw / 2, top - 26, title, size=13.5, anchor="middle", weight=600))
        body.append(text(left + pw / 2, top - 10, sub, size=11.5, anchor="middle", fill=INK_2))
        near = (rna, chrom, wnn)[k]
        for i in near:
            x, y = dots[i]
            weight = 1.3
            body.append(f'<path d="M{left + focal[0]:.1f} {top + focal[1]:.1f} L{left + x:.1f} '
                        f'{top + y:.1f}" stroke="{c7["mark"]}" stroke-width="{weight}"/>')
        for i, (x, y) in enumerate(dots):
            fill = c7["mark"] if i in near else "#c9c9c9"
            body.append(f'<circle cx="{left + x:.1f}" cy="{top + y:.1f}" r="4" fill="{fill}"/>')
        body.append(f'<circle cx="{left + focal[0]:.1f}" cy="{top + focal[1]:.1f}" r="6.5" '
                    f'fill="{SURFACE}" stroke="{INK}" stroke-width="2.4"/>')
    body.append(text(width / 2, top + ph + 32, "WNN gives each cell its own weight for RNA "
                     "and for chromatin and picks its neighbours from both.",
                     size=12, anchor="middle"))
    body.append(text(width / 2, top + ph + 50, "The combined neighbours make one graph, which "
                     "the clustering and the UMAP both use.", size=12, anchor="middle"))
    body.append(f'<circle cx="252" cy="{height - 16}" r="5.5" fill="{SURFACE}" stroke="{INK}" '
                'stroke-width="2"/>')
    body.append(text(262, height - 11.5, "one cell", size=11.5, fill=INK_2))
    body.append(f'<circle cx="334" cy="{height - 16}" r="4" fill="{c7["mark"]}"/>')
    body.append(text(343, height - 11.5, "its nearest neighbours", size=11.5, fill=INK_2))
    body.append(text(width - 12, height - 11.5, "Schematic", size=11, anchor="end", fill=INK_2,
                     italic=True))
    return svg(
        width, height,
        "How weighted nearest neighbours combines RNA and chromatin",
        "Three panels of the same cells. In the first, a cell is linked to its five nearest "
        "neighbours by RNA expression; in the second, by open chromatin, which picks partly "
        "different neighbours. In the third, WNN picks the cell's neighbours from a weighted "
        "mix of the two, and the combined neighbours make the one graph that the clustering "
        "and the UMAP both use.",
        body,
    )


def depth_cor_mock() -> str:
    rng = random.Random(SEED + 21)
    width, height = 720, 300
    left, right, top, bottom = 80, 690, 30, 230
    body: list[str] = []
    n = 30
    vals = [-0.93] + [rng.gauss(0, 0.12) for _ in range(n - 1)]

    def px(i: int) -> float:
        return left + (i - 0.5) / n * (right - left)

    def py(v: float) -> float:
        return bottom - (v + 1) / 2 * (bottom - top)

    body.append(f'<rect x="{left}" y="{top}" width="{right - left}" height="{bottom - top}" '
                f'fill="{SURFACE}" stroke="{AXIS}"/>')
    for v in (-1, -0.5, 0, 0.5, 1):
        body.append(f'<path d="M{left} {py(v):.1f} H{right}" stroke="#eeeeee"/>')
        body.append(text(left - 6, py(v) + 4, f"{v:g}", size=11, anchor="end", fill=INK_2))
    for i in (1, 5, 10, 15, 20, 25, 30):
        body.append(text(px(i), bottom + 16, str(i), size=11, anchor="middle", fill=INK_2))
    for i, v in enumerate(vals, start=1):
        fill = chapter_colors(7)["ink"] if i == 1 else "#8f8f8f"
        body.append(f'<circle cx="{px(i):.1f}" cy="{py(v):.1f}" r="4.5" fill="{fill}"/>')
    body.append(text(px(1) + 12, py(-0.93) + 4, "component 1 follows depth: leave it out",
                     size=12, weight=600, halo=True))
    body.append(text((left + right) / 2, bottom + 36, "LSI component", size=11.5,
                     anchor="middle", fill=INK_2))
    body.append(text(30, (top + bottom) / 2, "Correlation with depth", size=11.5,
                     anchor="middle", fill=INK_2,
                     extra=f'transform="rotate(-90 30 {(top + bottom) / 2})"'))
    body.append(simulated_label(width, height))
    return svg(
        width, height,
        "Mock depth correlation of LSI components",
        "Correlation with sequencing depth for simulated LSI components 1 to 30. Component "
        "1 sits near minus 0.9, labelled as following depth and to be left out; all other "
        "components sit close to zero.",
        body,
    )


def three_umaps() -> str:
    rng = random.Random(SEED + 22)
    width, height = 720, 300
    body: list[str] = []
    layouts = (
        ("RNA only", ((0.3, 0.65), (0.65, 0.4), (0.68, 0.45))),
        ("Chromatin only", ((0.35, 0.45), (0.4, 0.5), (0.72, 0.55))),
        ("WNN, both", ((0.25, 0.7), (0.7, 0.72), (0.5, 0.25))),
    )
    pw, ph, top = 210, 210, 40
    for k, (title, centres) in enumerate(layouts):
        left = 20 + k * (pw + 25)
        body.append(f'<rect x="{left}" y="{top}" width="{pw}" height="{ph}" fill="{SURFACE}" '
                    f'stroke="{AXIS}"/>')
        body.append(text(left + pw / 2, top - 10, title, size=13.5, anchor="middle", weight=600))
        pts = []
        for t, (cx, cy) in enumerate(centres):
            for _ in range(70):
                pts.append((cx + rng.gauss(0, 0.07), cy + rng.gauss(0, 0.07), t))
        rng.shuffle(pts)
        for x, y, t in pts:
            x, y = min(max(x, 0.03), 0.97), min(max(y, 0.03), 0.97)
            body.append(f'<circle cx="{left + x * pw:.1f}" cy="{top + (1 - y) * ph:.1f}" r="2.4" '
                        f'fill="{SERIES[t]}" fill-opacity="0.85"/>')
    for t, name in enumerate(CELL_TYPES):
        x = 200 + t * 120
        body.append(f'<circle cx="{x}" cy="{height - 22}" r="4.5" fill="{SERIES[t]}"/>')
        body.append(text(x + 10, height - 17.5, name, size=12))
    body.append(simulated_label(width, height))
    return svg(
        width, height,
        "Mock UMAPs from RNA, chromatin and both",
        "Three UMAPs of the same simulated cells of three types. From RNA only, cell types B "
        "and C overlap. From chromatin only, types A and B overlap. From WNN, which uses "
        "both, all three types are separate.",
        body,
    )


def clustree_mock() -> str:
    width, height = 720, 352
    body: list[str] = []
    c7 = chapter_colors(7)
    levels = (
        ("0.4", [("0", 900), ("1", 700), ("2", 400)]),
        ("0.8", [("0", 520), ("1", 380), ("2", 700), ("3", 400)]),
        ("1.2", [("0", 520), ("1", 380), ("2", 400), ("3", 300), ("4", 230), ("5", 170)]),
        ("1.6", [("0", 300), ("1", 220), ("2", 380), ("3", 400), ("4", 300), ("5", 230), ("6", 170)]),
    )
    edges = ((0, 0, 0), (0, 1, 0), (1, 2, 0), (2, 3, 0),
             (0, 0, 1), (1, 1, 1), (2, 2, 1), (2, 3, 1), (3, 4, 1), (3, 5, 1),
             (0, 0, 2), (0, 1, 2), (1, 2, 2), (2, 3, 2), (3, 4, 2), (4, 5, 2), (5, 6, 2), (3, 6, 2))
    xs = {}
    for r, (res, nodes) in enumerate(levels):
        y = 50 + r * 75
        n = len(nodes)
        for i, (lab, size) in enumerate(nodes):
            xs[(r, i)] = (120 + (i + 0.5) * (540 / n), y)
    for a, b, r in edges:
        x1, y1 = xs[(r, a)]
        x2, y2 = xs[(r + 1, b)]
        cross = (r, a, b) == (2, 3, 6)
        colour = "#c0392b" if cross else EDGE
        stroke_w = 1.2 if cross else 2.4
        dash = ' stroke-dasharray="4 3"' if cross else ""
        body.append(f'<path d="M{x1:.1f} {y1 + 14} L{x2:.1f} {y2 - 14}" '
                    f'stroke="{colour}" stroke-width="{stroke_w}"{dash}/>')
    for r, (res, nodes) in enumerate(levels):
        y = 50 + r * 75
        body.append(text(70, y + 4, f"res {res}", size=12, anchor="end", fill=INK_2))
        for i, (lab, size) in enumerate(nodes):
            x, _ = xs[(r, i)]
            rad = 7 + size / 90
            body.append(f'<circle cx="{x:.1f}" cy="{y}" r="{rad:.1f}" fill="{c7["tint"]}" '
                        f'stroke="{c7["ink"]}" stroke-width="1.4"/>')
            body.append(text(x, y + 4, lab, size=11, anchor="middle", weight=600))
    body.append(text(700, 312, "dashed: cells moving between branches", size=11.5,
                     anchor="end", fill="#c0392b"))
    body.append(text(width - 12, height - 10, "Schematic - cluster sizes are illustrative",
                     size=11, anchor="end", fill=INK_2, italic=True))
    return svg(
        width, height,
        "Mock clustering tree across resolutions",
        "A tree of clusters at four resolutions, 0.4, 0.8, 1.2 and 1.6, top to bottom. Lines "
        "show where each cluster's cells go at the next resolution. Most clusters split "
        "cleanly into one or two children; one dashed red line marks cells moving between "
        "branches between resolutions 1.2 and 1.6.",
        body,
    )


def dot_plot_mock() -> str:
    width, height = 720, 330
    genes = ["geneA", "geneB", "geneC", "geneD", "geneE", "geneF"]
    clusters = ["0", "1", "2", "3", "4", "5"]
    owner = {0: 0, 1: 0, 2: 1, 3: 1, 4: 2, 5: 2}
    cluster_type = {"0": 0, "1": 0, "2": 1, "3": 1, "4": 2, "5": 2}
    left, top, cw, ch = 150, 40, 62, 38
    body: list[str] = []
    for j, g in enumerate(genes):
        body.append(f'<text class="mono" x="{left + j * cw + cw / 2:.1f}" y="{top + len(clusters) * ch + 18}" '
                    f'font-size="11.5" text-anchor="middle" fill="{INK}">{g}</text>')
    for i, c in enumerate(clusters):
        y = top + i * ch + ch / 2
        body.append(text(left - 12, y + 4, f"cluster {c}", size=12, anchor="end"))
        for j, g in enumerate(genes):
            match = owner[j] == cluster_type[c]
            pct = 0.85 if match else (0.18 if abs(owner[j] - cluster_type[c]) == 1 else 0.06)
            avg = 0.9 if match else 0.15
            if match and j % 2 == 1 and c in ("1", "3", "5"):
                pct, avg = 0.55, 0.6
            r = 3 + pct * 13
            body.append(f'<circle cx="{left + j * cw + cw / 2:.1f}" cy="{y:.1f}" r="{r:.1f}" '
                        f'fill="{seq7(avg)}" stroke="{INK_2}" stroke-width="0.4"/>')
    lx = 560
    body.append(text(lx, 60, "% of cells", size=12, weight=600))
    for k, p in enumerate((0.25, 0.5, 0.85)):
        y = 82 + k * 30
        body.append(f'<circle cx="{lx + 12}" cy="{y}" r="{3 + p * 13:.1f}" fill="#d9d9d9" '
                    f'stroke="{INK_2}" stroke-width="0.4"/>')
        body.append(text(lx + 34, y + 4, f"{int(p * 100)}%", size=11, fill=INK_2))
    body.append(text(lx, 190, "average expression", size=12, weight=600))
    for i in range(20):
        body.append(f'<rect x="{lx + i * 6}" y="200" width="6.5" height="12" '
                    f'fill="{seq7(i / 19)}"/>')
    body.append(text(lx, 228, "low", size=11, fill=INK_2))
    body.append(text(lx + 120, 228, "high", size=11, anchor="end", fill=INK_2))
    body.append(simulated_label(width, height))
    return svg(
        width, height,
        "Mock marker dot plot",
        "A dot plot of six simulated marker genes, geneA to geneF, across clusters 0 to 5. "
        "Dot size is the share of cells expressing the gene and colour its average "
        "expression. Large dark dots form three blocks: geneA and geneB in clusters 0 and 1, "
        "geneC and geneD in clusters 2 and 3, geneE and geneF in clusters 4 and 5.",
        body,
    )


def annotated_umap() -> str:
    rng = random.Random(SEED + 23)
    width, height = 720, 330
    left, right, top, bottom = 40, 520, 20, 310
    body: list[str] = []
    body.append(f'<rect x="{left}" y="{top}" width="{right - left}" height="{bottom - top}" '
                f'fill="{SURFACE}" stroke="{AXIS}"/>')
    groups = (((0.22, 0.68), (0.32, 0.58), 0, ("0", "1")),
              ((0.68, 0.72), (0.78, 0.62), 1, ("2", "3")),
              ((0.45, 0.25), (0.58, 0.22), 2, ("4", "5")))
    for (ax, ay), (bx, by), t, labs in groups:
        for cx, cy, lab in ((ax, ay, labs[0]), (bx, by, labs[1])):
            for _ in range(80):
                x, y = cx + rng.gauss(0, 0.05), cy + rng.gauss(0, 0.05)
                body.append(f'<circle cx="{left + x * (right - left):.1f}" '
                            f'cy="{bottom - y * (bottom - top):.1f}" r="2.4" fill="{SERIES[t]}" '
                            'fill-opacity="0.85"/>')
            body.append(text(left + cx * (right - left), bottom - cy * (bottom - top) + 4, lab,
                             size=11, anchor="middle", weight=700, halo=True))
        mx, my = (ax + bx) / 2, max(ay, by) + 0.13
        body.append(text(left + mx * (right - left), bottom - my * (bottom - top),
                         CELL_TYPES[t], size=13, anchor="middle", weight=700, halo=True))
    for t, name in enumerate(CELL_TYPES):
        y = 90 + t * 28
        body.append(f'<circle cx="566" cy="{y}" r="5" fill="{SERIES[t]}"/>')
        body.append(text(578, y + 4.5, name, size=12))
    body.append(text(560, 200, "numbers: clusters", size=11.5, fill=INK_2))
    body.append(text(560, 216, "names: cell types", size=11.5, fill=INK_2))
    body.append(simulated_label(width, height))
    return svg(
        width, height,
        "Mock annotated UMAP",
        "A UMAP of simulated cells in six clusters, numbered 0 to 5, coloured and labelled by "
        "cell type: clusters 0 and 1 are cell type A, clusters 2 and 3 cell type B, and "
        "clusters 4 and 5 cell type C.",
        body,
    )


def marker_umaps() -> str:
    rng = random.Random(SEED + 24)
    width, height = 720, 330
    body: list[str] = []
    centres = ((0.25, 0.68), (0.72, 0.7), (0.5, 0.25))
    cells = []
    for t, (cx, cy) in enumerate(centres):
        for _ in range(110):
            cells.append((cx + rng.gauss(0, 0.07), cy + rng.gauss(0, 0.07), t))
    panels = (("geneA: a good marker", lambda t: rng.gauss(0.85, 0.1) if t == 0 else abs(rng.gauss(0.03, 0.05))),
              ("geneB: expressed everywhere", lambda t: rng.gauss(0.55, 0.18)))
    pw, ph, top = 300, 240, 40
    for k, (title, value) in enumerate(panels):
        left = 30 + k * (pw + 40)
        body.append(f'<rect x="{left}" y="{top}" width="{pw}" height="{ph}" fill="{SURFACE}" '
                    f'stroke="{AXIS}"/>')
        body.append(text(left + pw / 2, top - 12, title, size=13.5, anchor="middle", weight=600))
        pts = [(x, y, max(0.0, min(1.0, value(t)))) for x, y, t in cells]
        pts.sort(key=lambda p: p[2])
        for x, y, v in pts:
            x, y = min(max(x, 0.03), 0.97), min(max(y, 0.03), 0.97)
            body.append(f'<circle cx="{left + x * pw:.1f}" cy="{top + (1 - y) * ph:.1f}" r="2.5" '
                        f'fill="{seq7(0.08 + 0.92 * v)}"/>')
    body.append(text(250, height - 18, "expression:", size=12, fill=INK_2))
    body.append(text(320, height - 18, "low", size=11, fill=INK_2))
    for i in range(20):
        body.append(f'<rect x="{348 + i * 6}" y="{height - 29}" width="6.5" height="12" '
                    f'fill="{seq7(0.08 + 0.92 * i / 19)}"/>')
    body.append(text(474, height - 18, "high", size=11, fill=INK_2))
    body.append(simulated_label(width, height))
    return svg(
        width, height,
        "Mock marker expression on the UMAP",
        "Two copies of the same simulated UMAP with three groups of cells, coloured by "
        "expression. Left, geneA is high in one group only and low elsewhere, a good marker. "
        "Right, geneB is at medium levels in all three groups, which makes it useless for "
        "telling them apart.",
        body,
    )


def stacked_violins() -> str:
    rng = random.Random(SEED + 25)
    width, height = 720, 380
    genes = ["geneA", "geneB", "geneC", "geneD", "geneE", "geneF"]
    owner = [0, 0, 1, 1, 2, 2]
    clusters = ["0", "1", "2", "3", "4", "5"]
    ctype = [0, 0, 1, 1, 2, 2]
    left, top, cw, rh = 120, 30, 88, 50
    body: list[str] = []
    for g, gene in enumerate(genes):
        y0 = top + g * rh
        body.append(f'<path d="M{left} {y0 + rh} H{left + cw * len(clusters)}" stroke="#e6e6e6"/>')
        body.append(f'<text class="mono" x="{left - 12}" y="{y0 + rh / 2 + 4}" font-size="11.5" '
                    f'text-anchor="end" fill="{INK}">{gene}</text>')
        for c in range(len(clusters)):
            high = owner[g] == ctype[c]
            centre = 0.7 if high else 0.08
            vals = [max(0.0, rng.gauss(centre, 0.12 if high else 0.05)) for _ in range(160)]
            if not high:
                vals = [v if rng.random() < 0.4 else 0.0 for v in vals]
            cx = left + c * cw + cw / 2
            path = violin_path(cx, vals, 0.0, 1.1, y0 + 4, y0 + rh - 2, 26)
            fill = SERIES[ctype[c]]
            body.append(f'<path d="{path}" fill="{fill}" fill-opacity="0.85" stroke="{INK_2}" '
                        'stroke-width="0.5"/>')
    for c, lab in enumerate(clusters):
        body.append(text(left + c * cw + cw / 2, top + len(genes) * rh + 18, f"cluster {lab}",
                         size=11.5, anchor="middle"))
    body.append(simulated_label(width, height))
    return svg(
        width, height,
        "Mock stacked violin plot of markers",
        "Stacked violins of six simulated marker genes, one row per gene, across clusters 0 "
        "to 5. Each pair of genes is high in two clusters and near zero elsewhere: geneA and "
        "geneB in clusters 0 and 1, geneC and geneD in clusters 2 and 3, geneE and geneF in "
        "clusters 4 and 5.",
        body,
    )


def coverage_mock() -> str:
    width, height = 720, 300
    c7 = chapter_colors(7)
    left, right, top, rh = 110, 560, 30, 56
    clusters = ["cluster 0", "cluster 1", "cluster 2", "cluster 3"]
    body: list[str] = []

    def px(v: float) -> float:
        return left + v * (right - left)

    def signal(x: float, k: int) -> float:
        base = 0.08 + 0.05 * math.sin(x * 40 + k)
        promoter = (0.85 if k == 2 else 0.12) * math.exp(-((x - 0.3) / 0.02) ** 2)
        enhancer = (0.55 if k == 2 else 0.05) * math.exp(-((x - 0.62) / 0.018) ** 2)
        shared = 0.35 * math.exp(-((x - 0.85) / 0.02) ** 2)
        return base + promoter + enhancer + shared

    for k, name in enumerate(clusters):
        y0 = top + k * rh
        body.append(text(left - 10, y0 + rh / 2 + 4, name, size=12, anchor="end"))
        pts = [(px(i / 300), y0 + rh - 4 - signal(i / 300, k) * (rh - 10)) for i in range(301)]
        d = f"M{px(0):.1f},{y0 + rh - 4:.1f} " + " ".join(f"L{x:.1f},{y:.1f}" for x, y in pts) \
            + f" L{px(1):.1f},{y0 + rh - 4:.1f} Z"
        body.append(f'<path d="{d}" fill="{SERIES[k % 3] if k < 3 else "#9a9a9a"}" fill-opacity="0.75"/>')
        body.append(f'<path d="M{left} {y0 + rh - 4} H{right}" stroke="#dddddd"/>')
    gy = top + len(clusters) * rh + 22
    body.append(f'<path d="M{px(0.3):.1f} {gy} H{px(0.75):.1f}" stroke="{INK}" stroke-width="2"/>')
    for x0, x1 in ((0.3, 0.34), (0.45, 0.48), (0.58, 0.6), (0.7, 0.75)):
        body.append(f'<rect x="{px(x0):.1f}" y="{gy - 6}" width="{px(x1) - px(x0):.1f}" height="12" '
                    f'fill="{INK}"/>')
    for x in (0.38, 0.52, 0.66):
        body.append(f'<path d="M{px(x):.1f} {gy - 4} l6 4 l-6 4" fill="none" stroke="{INK}" '
                    'stroke-width="1.2"/>')
    body.append(f'<text class="mono" x="{px(0.52):.1f}" y="{gy + 24}" font-size="11.5" '
                f'text-anchor="middle" fill="{INK}">geneA</text>')
    body.append(text(left - 10, gy + 4, "gene", size=12, anchor="end"))
    body.append(text(px(0.3), top - 10, "promoter", size=11.5, anchor="middle", fill=INK_2))
    body.append(text(px(0.62), top - 10, "enhancer?", size=11.5, anchor="middle", fill=INK_2))
    body.append(text(px(0.85), top - 10, "open in all", size=11.5, anchor="middle", fill=INK_2))
    vx = 600
    body.append(text(vx + 45, top - 10, "expression", size=11.5, anchor="middle", fill=INK_2))
    for k in range(len(clusters)):
        y0 = top + k * rh
        high = k == 2
        w = 34 if high else 8
        body.append(f'<path d="M{vx + 45 - w} {y0 + rh / 2} Q{vx + 45} {y0 + 6} {vx + 45 + w} '
                    f'{y0 + rh / 2} Q{vx + 45} {y0 + rh - 6} {vx + 45 - w} {y0 + rh / 2} Z" '
                    f'fill="{SERIES[k % 3] if k < 3 else "#9a9a9a"}" fill-opacity="0.75"/>')
    body.append(simulated_label(width, height))
    return svg(
        width, height,
        "Mock coverage plot at a marker gene",
        "Chromatin signal around simulated geneA for clusters 0 to 3, one track per "
        "cluster, above the gene's exons. Cluster 2 has a tall peak at the promoter and "
        "another at a possible enhancer inside the gene; the other clusters are low there. "
        "A peak further right is open in every cluster. A side panel shows geneA "
        "expression, high only in cluster 2.",
        body,
    )


VIRIDIS = ("#440154", "#3b528b", "#21918c", "#5ec962", "#fde725")


def viridis(t: float) -> str:
    t = max(0.0, min(1.0, t)) * (len(VIRIDIS) - 1)
    i = min(int(t), len(VIRIDIS) - 2)
    a, b = hex_to_oklab(VIRIDIS[i]), hex_to_oklab(VIRIDIS[i + 1])
    f = t - i
    return oklab_to_hex(tuple(x + (y - x) * f for x, y in zip(a, b)))


def axis_frame(body: list[str], left: float, right: float, top: float, bottom: float,
               xlabel: str, ylabel: str) -> None:
    body.append(f'<rect x="{left}" y="{top}" width="{right - left}" height="{bottom - top}" '
                f'fill="{SURFACE}" stroke="{AXIS}"/>')
    body.append(text((left + right) / 2, bottom + 34, xlabel, size=11.5, anchor="middle",
                     fill=INK_2))
    cy = (top + bottom) / 2
    body.append(text(left - 34, cy, ylabel, size=11.5, anchor="middle", fill=INK_2,
                     extra=f'transform="rotate(-90 {left - 34} {cy})"'))


def pseudobulk_schematic() -> str:
    rng = random.Random(SEED + 30)
    width, height = 720, 330
    c8 = chapter_colors(8)
    body: list[str] = [arrow_marker("arrow8", INK_2)]
    body.append(text(130, 26, "Cells of one library", size=13.5, anchor="middle", weight=600))
    for k in range(3):
        y0 = 44 + k * 88
        body.append(f'<rect x="20" y="{y0}" width="220" height="76" rx="8" fill="{NEUTRAL_FILL}" '
                    f'stroke="{AXIS}"/>')
        body.append(text(30, y0 + 16, f"individual {k + 1}", size=11.5, weight=600))
        for t in range(2):
            for _ in range(9 + rng.randint(0, 5)):
                x = 40 + t * 100 + rng.uniform(0, 80)
                y = y0 + 28 + rng.uniform(0, 40)
                body.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{SERIES[t]}" '
                            'fill-opacity="0.85"/>')
    body.append(f'<path d="M248 175 H284" stroke="{INK_2}" stroke-width="1.6" '
                'marker-end="url(#arrow8)"/>')
    body.append(text(266, 150, "add up", size=11, anchor="middle", fill=INK_2))
    body.append(text(266, 164, "counts", size=11, anchor="middle", fill=INK_2))
    body.append(text(435, 26, "Pseudobulk samples", size=13.5, anchor="middle", weight=600))
    genes = ["geneA", "geneB", "geneC", "geneD"]
    cols = [(k, t) for k in range(3) for t in range(2)]
    cw, rh, left, top = 30, 30, 345, 90
    for j, (k, t) in enumerate(cols):
        x = left + j * cw
        body.append(f'<rect x="{x + 3}" y="{top - 30}" width="{cw - 6}" height="10" rx="2" '
                    f'fill="{SERIES[t]}"/>')
        body.append(text(x + cw / 2, top - 6, f"ind {k + 1}", size=9.5, anchor="middle",
                         fill=INK_2))
    for g, gene in enumerate(genes):
        y = top + g * rh
        body.append(f'<text class="mono" x="{left - 8}" y="{y + rh / 2 + 4}" font-size="11" '
                    f'text-anchor="end" fill="{INK}">{gene}</text>')
        for j, (k, t) in enumerate(cols):
            high = (g < 2) == (t == 0)
            level = (0.75 if high else 0.15) + rng.uniform(-0.1, 0.1)
            body.append(f'<rect x="{left + j * cw + 1}" y="{y + 1}" width="{cw - 2}" '
                        f'height="{rh - 2}" fill="{seq7(level)}"/>')
    body.append(text(left + 3 * cw, top + 4 * rh + 20, "one column per individual and cell type",
                     size=11, anchor="middle", fill=INK_2))
    body.append(f'<path d="M537 175 H588" stroke="{INK_2}" stroke-width="1.6" '
                'marker-end="url(#arrow8)"/>')
    body.append(f'<rect x="595" y="110" width="110" height="130" rx="9" fill="{c8["tint"]}" '
                f'stroke="{c8["soft"]}"/>')
    body.append(text(650, 138, "DESeq2", size=13.5, anchor="middle", weight=700, fill=c8["ink"]))
    body.append(text(650, 162, "cell type A", size=11.5, anchor="middle"))
    body.append(text(650, 178, "vs cell type B", size=11.5, anchor="middle"))
    body.append(text(650, 202, "replicates:", size=11, anchor="middle", fill=INK_2))
    body.append(text(650, 218, "3 individuals", size=11, anchor="middle", fill=INK_2))
    for t, name in enumerate(CELL_TYPES[:2]):
        x = 230 + t * 140
        body.append(f'<circle cx="{x}" cy="{height - 20}" r="4.5" fill="{SERIES[t]}"/>')
        body.append(text(x + 10, height - 15.5, name, size=12))
    return svg(
        width, height,
        "How pseudobulk samples are made",
        "Cells of cell types A and B from three individuals are grouped by individual and cell "
        "type. The counts of each group are added up into one column, giving six pseudobulk "
        "samples, three of cell type A and three of cell type B, one pair per individual. "
        "DESeq2 then compares cell type A with cell type B, using the three individuals as "
        "replicates.",
        body,
    )


def volcano_mock() -> str:
    rng = random.Random(SEED + 31)
    width, height = 720, 360
    left, right, top, bottom = 90, 690, 24, 296
    body: list[str] = []
    axis_frame(body, left, right, top, bottom, "log2 fold change, cell type A vs cell type B",
               "-log10 adjusted p-value")

    def px(v: float) -> float:
        return left + (v + 4) / 8 * (right - left)

    def py(v: float) -> float:
        return bottom - v / 26 * (bottom - top)

    for v in (-4, -2, 0, 2, 4):
        body.append(text(px(v), bottom + 16, f"{v:g}", size=11, anchor="middle", fill=INK_2))
    for v in (0, 5, 10, 15, 20, 25):
        body.append(text(left - 8, py(v) + 4, f"{v:g}", size=11, anchor="end", fill=INK_2))
    for x in (-0.5, 0.5):
        body.append(f'<path d="M{px(x):.1f} {top} V{bottom}" stroke="{INK_2}" '
                    'stroke-dasharray="4 4"/>')
    body.append(f'<path d="M{left} {py(1.3):.1f} H{right}" stroke="{INK_2}" '
                'stroke-dasharray="4 4"/>')
    genes = []
    for _ in range(650):
        fc = rng.gauss(0, 0.45)
        sig = max(0.0, abs(fc) * rng.uniform(0.5, 2.5) + rng.gauss(0, 0.4))
        genes.append((fc, sig))
    for _ in range(45):
        side = rng.choice((-1, 1))
        fc = side * rng.uniform(0.7, 3.4)
        genes.append((fc, abs(fc) * rng.uniform(2.5, 5.5)))
    labelled = [(2.9, 23.0, "geneA"), (2.2, 19.0, "geneB"), (3.3, 15.5, "geneC"),
                (-2.6, 21.0, "geneD"), (-3.1, 14.0, "geneE")]
    for fc, sig in genes:
        red = abs(fc) >= 0.5 and sig > 1.3
        body.append(f'<circle cx="{px(fc):.1f}" cy="{py(min(sig, 25.5)):.1f}" r="2.3" '
                    f'fill="{"#c0392b" if red else "#b5b5b5"}" fill-opacity="0.8"/>')
    for fc, sig, name in labelled:
        body.append(f'<circle cx="{px(fc):.1f}" cy="{py(sig):.1f}" r="3.2" fill="#c0392b"/>')
        body.append(f'<text class="mono" x="{px(fc) + 7:.1f}" y="{py(sig) + 4:.1f}" '
                    f'font-size="11" fill="{INK}" stroke="{SURFACE}" stroke-width="3" '
                    f'paint-order="stroke">{name}</text>')
    body.append(text(px(-3.9), top + 18, "higher in cell type B", size=12, weight=600, halo=True))
    body.append(text(px(3.9), top + 18, "higher in cell type A", size=12, anchor="end",
                     weight=600, halo=True))
    body.append(simulated_label(width, height))
    return svg(
        width, height,
        "Mock volcano plot",
        "A volcano plot of simulated genes: log2 fold change on the horizontal axis, minus "
        "log10 adjusted p-value on the vertical. Most genes sit low near zero in grey. Red "
        "genes past the dashed lines at plus and minus 0.5 and above the significance line "
        "spread up to the left, labelled geneD and geneE, higher in cell type B, and up to the "
        "right, labelled geneA, geneB and geneC, higher in cell type A.",
        body,
    )


def links_mock() -> str:
    width, height = 720, 330
    left, right, top, rh = 110, 560, 40, 52
    body: list[str] = []

    def px(v: float) -> float:
        return left + v * (right - left)

    peaks = ((0.12, (0.75, 0.10, 0.08)), (0.47, (0.85, 0.15, 0.12)),
             (0.86, (0.45, 0.42, 0.48)))

    def signal(x: float, k: int) -> float:
        value = 0.05 + 0.03 * math.sin(x * 37 + k)
        for centre, heights in peaks:
            value += heights[k] * math.exp(-((x - centre) / 0.016) ** 2)
        return value

    for k, name in enumerate(CELL_TYPES):
        y0 = top + k * rh
        body.append(text(left - 10, y0 + rh / 2 + 4, name, size=12, anchor="end"))
        pts = [(px(i / 300), y0 + rh - 4 - signal(i / 300, k) * (rh - 10)) for i in range(301)]
        d = f"M{px(0):.1f},{y0 + rh - 4:.1f} " + " ".join(f"L{x:.1f},{y:.1f}" for x, y in pts) \
            + f" L{px(1):.1f},{y0 + rh - 4:.1f} Z"
        body.append(f'<path d="{d}" fill="{SERIES[k]}" fill-opacity="0.75"/>')
        body.append(f'<path d="M{left} {y0 + rh - 4} H{right}" stroke="#dddddd"/>')
    py_peaks = top + 3 * rh + 14
    body.append(text(left - 10, py_peaks + 4, "peaks", size=12, anchor="end"))
    for centre, _ in peaks:
        body.append(f'<rect x="{px(centre) - 7:.1f}" y="{py_peaks - 4}" width="14" height="8" '
                    f'fill="{INK_2}"/>')
    gy = py_peaks + 28
    body.append(text(left - 10, gy + 4, "gene", size=12, anchor="end"))
    body.append(f'<path d="M{px(0.53):.1f} {gy} H{px(0.78):.1f}" stroke="{INK}" stroke-width="2"/>')
    for x0, x1 in ((0.53, 0.56), (0.62, 0.64), (0.7, 0.72), (0.75, 0.78)):
        body.append(f'<rect x="{px(x0):.1f}" y="{gy - 6}" width="{px(x1) - px(x0):.1f}" '
                    f'height="12" fill="{INK}"/>')
    body.append(f'<text class="mono" x="{px(0.655):.1f}" y="{gy + 22}" font-size="11.5" '
                f'text-anchor="middle" fill="{INK}">geneA</text>')
    ly = gy + 40
    body.append(text(left - 10, ly + 4, "links", size=12, anchor="end"))
    tss = px(0.53)
    c8 = chapter_colors(8)
    for centre, strength in ((0.12, 2.6), (0.47, 2.2)):
        x = px(centre)
        depth = max(8.0, abs(tss - x) * 0.18)
        body.append(f'<path d="M{x:.1f} {ly} Q{(x + tss) / 2:.1f} {ly + depth * 2:.1f} '
                    f'{tss:.1f} {ly}" fill="none" stroke="{c8["mark"]}" '
                    f'stroke-width="{strength}"/>')
    body.append(text(px(0.12), top - 8, "distant enhancer?", size=11.5, anchor="middle",
                     fill=INK_2))
    body.append(text(px(0.86), top - 8, "open in all: no link", size=11.5, anchor="middle",
                     fill=INK_2))
    vx = 600
    body.append(text(vx + 45, top - 8, "expression", size=11.5, anchor="middle", fill=INK_2))
    for k in range(3):
        y0 = top + k * rh
        w = 34 if k == 0 else 7
        body.append(f'<path d="M{vx + 45 - w} {y0 + rh / 2} Q{vx + 45} {y0 + 6} {vx + 45 + w} '
                    f'{y0 + rh / 2} Q{vx + 45} {y0 + rh - 6} {vx + 45 - w} {y0 + rh / 2} Z" '
                    f'fill="{SERIES[k]}" fill-opacity="0.75"/>')
    body.append(simulated_label(width, height))
    return svg(
        width, height,
        "Mock peak-gene links",
        "Chromatin signal around simulated geneA for cell types A, B and C, one track per cell "
        "type. Below the tracks are the peaks, the gene, and arcs from linked peaks to the "
        "gene's start. Two linked peaks, one far upstream, are open mainly in cell type A, "
        "which also expresses geneA; a peak open in every cell type has no arc.",
        body,
    )


def motif_umaps() -> str:
    rng = random.Random(SEED + 32)
    width, height = 720, 330
    body: list[str] = []
    centres = ((0.25, 0.68), (0.72, 0.7), (0.5, 0.25))
    cells = []
    for t, (cx, cy) in enumerate(centres):
        for _ in range(110):
            cells.append((cx + rng.gauss(0, 0.07), cy + rng.gauss(0, 0.07), t))
    panels = (("TF1 motif", 0), ("TF2 motif", 2))
    pw, ph, top = 300, 240, 40
    for k, (title, owner) in enumerate(panels):
        left = 30 + k * (pw + 40)
        body.append(f'<rect x="{left}" y="{top}" width="{pw}" height="{ph}" fill="{SURFACE}" '
                    f'stroke="{AXIS}"/>')
        body.append(text(left + pw / 2, top - 12, title, size=13.5, anchor="middle", weight=600))
        pts = [(x, y, rng.gauss(2.0, 0.5) if t == owner else rng.gauss(-0.8, 0.6))
               for x, y, t in cells]
        pts.sort(key=lambda p: abs(p[2]))
        for x, y, z in pts:
            x, y = min(max(x, 0.03), 0.97), min(max(y, 0.03), 0.97)
            body.append(f'<circle cx="{left + x * pw:.1f}" cy="{top + (1 - y) * ph:.1f}" r="2.5" '
                        f'fill="{diverging(z)}"/>')
        for t, (cx, cy) in enumerate(centres):
            body.append(text(left + cx * pw, top + (1 - cy - 0.17) * ph, CELL_TYPES[t],
                             size=11, anchor="middle", weight=600, halo=True))
    body.append(text(222, height - 18, "z-score:", size=12, fill=INK_2))
    body.append(text(300, height - 18, f"-{Z_MAX:g}", size=11, anchor="end", fill=INK_2))
    for i in range(20):
        z = -Z_MAX + 2 * Z_MAX * i / 19
        body.append(f'<rect x="{306 + i * 6}" y="{height - 29}" width="6.5" height="12" '
                    f'fill="{diverging(z)}"/>')
    body.append(text(432, height - 18, f"+{Z_MAX:g}", size=11, fill=INK_2))
    body.append(simulated_label(width, height))
    return svg(
        width, height,
        "Mock motif activity on the UMAP",
        "Two copies of the same simulated UMAP with three groups of cells, coloured by "
        "chromVAR deviation z-score from blue, below 0, through grey to red, above 0. Left, "
        "the TF1 motif is red in cell type A and blue elsewhere. Right, the TF2 motif is red "
        "in cell type C.",
        body,
    )


def trajectory_mock() -> str:
    rng = random.Random(SEED + 33)
    width, height = 720, 330
    left, right, top, bottom = 40, 520, 20, 310
    body: list[str] = []
    body.append(f'<rect x="{left}" y="{top}" width="{right - left}" height="{bottom - top}" '
                f'fill="{SURFACE}" stroke="{AXIS}"/>')
    trunk = [(0.1 + 0.35 * s, 0.5 + 0.03 * math.sin(s * 3)) for s in [i / 20 for i in range(21)]]
    branch1 = [(0.45 + 0.42 * s, 0.5 + 0.35 * s ** 0.8) for s in [i / 20 for i in range(21)]]
    branch2 = [(0.45 + 0.45 * s, 0.5 - 0.32 * s ** 0.9) for s in [i / 20 for i in range(21)]]

    def px(x: float) -> float:
        return left + x * (right - left)

    def py(y: float) -> float:
        return bottom - y * (bottom - top)

    cells = []
    for path, t0 in ((trunk, 0.0), (branch1, 0.4), (branch2, 0.4)):
        for _ in range(130):
            s = rng.random()
            i = min(int(s * 20), 19)
            f = s * 20 - i
            x = path[i][0] + (path[i + 1][0] - path[i][0]) * f + rng.gauss(0, 0.025)
            y = path[i][1] + (path[i + 1][1] - path[i][1]) * f + rng.gauss(0, 0.03)
            cells.append((x, y, t0 + (0.4 if t0 == 0 else 0.6) * s))
    for x, y, t in cells:
        body.append(f'<circle cx="{px(x):.1f}" cy="{py(y):.1f}" r="2.6" fill="{viridis(t)}"/>')
    for path in (trunk, branch1, branch2):
        d = "M" + " L".join(f"{px(x):.1f},{py(y):.1f}" for x, y in path)
        body.append(f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="2"/>')
    body.append(f'<circle cx="{px(0.12):.1f}" cy="{py(0.5):.1f}" r="16" fill="none" '
                f'stroke="{INK}" stroke-width="2"/>')
    body.append(text(px(0.12), py(0.5) - 24, "start cluster", size=12, anchor="middle",
                     weight=600, halo=True))
    body.append(text(px(0.88), py(0.88) - 6, "lineage 1", size=12, anchor="middle", weight=600,
                     halo=True))
    body.append(text(px(0.9), py(0.15) + 22, "lineage 2", size=12, anchor="middle", weight=600,
                     halo=True))
    body.append(text(560, 110, "pseudotime", size=12, weight=600))
    for i in range(20):
        body.append(f'<rect x="560" y="{122 + i * 6}" width="14" height="6.5" '
                    f'fill="{viridis(i / 19)}"/>')
    body.append(text(582, 132, "0, start", size=11, fill=INK_2))
    body.append(text(582, 240, "end", size=11, fill=INK_2))
    body.append(simulated_label(width, height))
    return svg(
        width, height,
        "Mock trajectory",
        "A simulated UMAP of one lineage. Cells form a path that starts at the start cluster, "
        "marked with a black ring, and splits into two branches. A curve runs through each "
        "branch. Cells are coloured by pseudotime, from dark purple at the start to yellow at "
        "the ends of both branches, labelled lineage 1 and lineage 2.",
        body,
    )


def phase_portrait_mock() -> str:
    rng = random.Random(SEED + 34)
    width, height = 720, 340
    left, right, top, bottom = 90, 520, 24, 280
    body: list[str] = []
    axis_frame(body, left, right, top, bottom, "spliced geneA", "unspliced geneA")

    def px(v: float) -> float:
        return left + v * (right - left)

    def py(v: float) -> float:
        return bottom - v * (bottom - top)

    gamma = 0.55
    body.append(f'<path d="M{px(0):.1f} {py(0):.1f} L{px(1):.1f} {py(gamma):.1f}" '
                f'stroke="{INK}" stroke-width="1.6" stroke-dasharray="6 4"/>')
    groups = []
    for _ in range(90):
        groups.append((abs(rng.gauss(0.05, 0.04)), abs(rng.gauss(0.03, 0.025)), 0))
    for _ in range(90):
        s = rng.uniform(0.55, 0.95)
        groups.append((s, gamma * s + rng.gauss(0, 0.035), 1))
    for _ in range(90):
        s = rng.uniform(0.12, 0.45)
        groups.append((s, gamma * s + rng.uniform(0.18, 0.4), 2))
    rng.shuffle(groups)
    for s, u, t in groups:
        body.append(f'<circle cx="{px(min(s, 0.99)):.1f}" cy="{py(min(max(u, 0.01), 0.99)):.1f}" '
                    f'r="2.8" fill="{SERIES[t]}" fill-opacity="0.85"/>')
    body.append(text(px(0.3), py(0.72), "above the line: switching on", size=12,
                     anchor="middle", weight=600, halo=True))
    body.append(text(px(0.7), py(0.12), "below the line: switching off", size=12,
                     anchor="middle", fill=INK_2, halo=True))
    for t, name in enumerate(CELL_TYPES):
        y = 100 + t * 28
        body.append(f'<circle cx="{566}" cy="{y}" r="5" fill="{SERIES[t]}"/>')
        body.append(text(578, y + 4.5, name, size=12))
    body.append(f'<path d="M558 188 H576" stroke="{INK}" stroke-width="1.6" '
                'stroke-dasharray="6 4"/>')
    body.append(text(582, 192.5, "steady state", size=12))
    body.append(simulated_label(width, height))
    return svg(
        width, height,
        "Mock phase portrait",
        "A phase portrait of simulated geneA: spliced RNA on the horizontal axis, unspliced on "
        "the vertical. Cells of cell type A lie low on both axes, near zero. Cells of cell type "
        "B lie along a dashed steady-state line at high levels. Cells of cell type C lie above "
        "the line, with more unspliced RNA than the line predicts, and are labelled switching "
        "on.",
        body,
    )


def cellchat_mock() -> str:
    width, height = 720, 330
    body: list[str] = []
    nodes = {0: (160, 110, 34), 1: (430, 110, 24), 2: (295, 245, 18)}
    for t, color in enumerate(SERIES):
        body.append(
            f'<marker id="cc{t}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="13" '
            'markerHeight="13" markerUnits="userSpaceOnUse" orient="auto-start-reverse">'
            f'<path d="M0,0 L10,5 L0,10 z" fill="{color}"/></marker>'
        )

    def edge(a: int, b: int, w: float, bend: float) -> None:
        (x1, y1, r1), (x2, y2, r2) = nodes[a], nodes[b]
        dx, dy = x2 - x1, y2 - y1
        dist = math.hypot(dx, dy)
        ux, uy = dx / dist, dy / dist
        sx, sy = x1 + ux * (r1 + 4), y1 + uy * (r1 + 4)
        ex, ey = x2 - ux * (r2 + 3), y2 - uy * (r2 + 3)
        mx, my = (sx + ex) / 2 - uy * bend, (sy + ey) / 2 + ux * bend
        body.append(f'<path d="M{sx:.1f} {sy:.1f} Q{mx:.1f} {my:.1f} {ex:.1f} {ey:.1f}" '
                    f'fill="none" stroke="{SERIES[a]}" stroke-width="{w}" stroke-opacity="0.75" '
                    f'marker-end="url(#cc{a})"/>')

    edge(0, 1, 9, -24)
    edge(1, 2, 4, -20)
    edge(0, 2, 2, 20)
    x, y, r = nodes[2]
    body.append(f'<path d="M{x + 12} {y + 13} C{x + 60} {y + 60} {x + 75} {y - 30} '
                f'{x + r + 3} {y - 3}" fill="none" stroke="{SERIES[2]}" stroke-width="2" '
                f'stroke-opacity="0.75" marker-end="url(#cc2)"/>')
    for t, (x, y, r) in nodes.items():
        body.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{SERIES[t]}"/>')
        dy = -r - 10 if t < 2 else r + 20
        body.append(text(x, y + dy, CELL_TYPES[t], size=12.5, anchor="middle", weight=600,
                         halo=True))
    body.append(text(520, 120, "circle size:", size=12, weight=600))
    body.append(text(520, 138, "number of cells", size=12, fill=INK_2))
    body.append(text(520, 172, "arrow width:", size=12, weight=600))
    body.append(text(520, 190, "number or strength", size=12, fill=INK_2))
    body.append(text(520, 206, "of interactions", size=12, fill=INK_2))
    body.append(simulated_label(width, height))
    return svg(
        width, height,
        "Mock CellChat circle plot",
        "A simulated CellChat circle plot with cell types A, B and C as circles of different "
        "sizes. A thick arrow runs from cell type A to cell type B, a thinner one from B to C, "
        "a thin one from A to C, and a thin loop from C back to itself. Side notes explain "
        "circle size and arrow width.",
        body,
    )


def upset_mock() -> str:
    width, height = 720, 350
    c8 = chapter_colors(8)
    dark, light = c8["ink"], c8["soft"]
    sets = CELL_TYPES
    inter = (((0,), 42, 0.6), ((1,), 33, 0.5), ((2,), 27, 0.55), ((0, 1), 12, 0.4),
             ((1, 2), 8, 0.35), ((0, 1, 2), 5, 0.2))
    left, cw, bar_bottom, bar_top = 250, 62, 200, 30
    row_top, rh = 222, 26
    body: list[str] = []
    scale = (bar_bottom - bar_top) / 45
    body.append(f'<path d="M{left - 10} {bar_bottom} H{left + cw * len(inter)}" stroke="{AXIS}"/>')
    for j, (members, size, frac) in enumerate(inter):
        x = left + j * cw + 14
        h = size * scale
        hd = h * frac
        body.append(f'<rect x="{x}" y="{bar_bottom - h:.1f}" width="34" height="{h - hd:.1f}" '
                    f'fill="{light}"/>')
        body.append(f'<rect x="{x}" y="{bar_bottom - hd:.1f}" width="34" height="{hd:.1f}" '
                    f'fill="{dark}"/>')
        body.append(text(x + 17, bar_bottom - h - 6, str(size), size=11, anchor="middle",
                         fill=INK_2))
        ys = []
        for s in range(len(sets)):
            y = row_top + s * rh + rh / 2
            on = s in members
            body.append(f'<circle cx="{x + 17}" cy="{y}" r="6" '
                        f'fill="{INK if on else "#dddddd"}"/>')
            if on:
                ys.append(y)
        if len(ys) > 1:
            body.append(f'<path d="M{x + 17} {min(ys)} V{max(ys)}" stroke="{INK}" '
                        'stroke-width="2.5"/>')
    body.append(text(left - 34, (bar_top + bar_bottom) / 2, "marker genes", size=11.5,
                     anchor="middle", fill=INK_2,
                     extra=f'transform="rotate(-90 {left - 34} {(bar_top + bar_bottom) / 2})"'))
    totals = [sum(size for members, size, _ in inter if s in members) for s in range(len(sets))]
    for s, name in enumerate(sets):
        y = row_top + s * rh + rh / 2
        body.append(text(left - 20, y + 4, name, size=12, anchor="end"))
        w = totals[s] * 1.4
        body.append(f'<rect x="{150 - w:.1f}" y="{y - 7}" width="{w:.1f}" height="14" '
                    f'fill="#9a9a9a"/>')
        body.append(text(150 - w - 6, y + 4, str(totals[s]), size=11, anchor="end", fill=INK_2))
    for k, (label, color) in enumerate((("DAR nearby", dark), ("no DAR nearby", light))):
        y = 50 + k * 24
        body.append(f'<rect x="{left + cw * 4 + 20}" y="{y - 10}" width="14" height="14" '
                    f'fill="{color}"/>')
        body.append(text(left + cw * 4 + 40, y + 2, label, size=12))
    body.append(simulated_label(width, height))
    return svg(
        width, height,
        "Mock UpSet plot of marker genes",
        "A simulated UpSet plot of marker genes for cell types A, B and C. Bars of intersection "
        "size above a dot matrix: the tallest bars are the genes specific to cell type A, B or "
        "C, with smaller bars for genes shared by A and B, by B and C, and by all three. Each "
        "bar is split into genes with a DAR nearby, darker, and without, lighter.",
        body,
    )


def file_chip(x: float, y: float, w: float, name: str, note: str) -> list[str]:
    return [
        f'<rect x="{x}" y="{y}" width="{w}" height="40" rx="6" fill="{SURFACE}" '
        f'stroke="{EDGE}"/>',
        f'<text class="mono" x="{x + 10}" y="{y + 17}" font-size="11.5" fill="{INK}">'
        f"{escape(name)}</text>",
        text(x + 10, y + 32, note, size=10.5, fill=INK_2),
    ]


def handoff_map() -> str:
    width, height = 720, 290
    c9 = chapter_colors(9)
    body: list[str] = [arrow_marker("arrow9", INK_2)]
    body += chapter_box(16, 72, 196, 56, "Chapter 7 · Annotation", "cells and labels", 7)
    body += chapter_box(16, 206, 196, 56, "Chapter 3 · Cell Ranger ARC",
                        "the cells' counts", 3)
    body.append(f'<rect x="248" y="14" width="232" height="262" rx="10" fill="{c9["tint"]}" '
                f'stroke="{c9["soft"]}"/>')
    body.append(text(364, 36, "Chapter 9 · Hand-off", size=13.5, anchor="middle", weight=700,
                     fill=c9["ink"]))
    body.append(text(262, 58, "in R", size=11.5, weight=600, fill=INK_2))
    body += file_chip(262, 66, 204, "sample1_barcodes.txt", "one barcode per line")
    body += file_chip(262, 116, 204, "sample1_cell_metadata.csv", "barcode, sample, cell type...")
    body.append(f'<path d="M262 178 H466" stroke="{c9["soft"]}" stroke-dasharray="5 4"/>')
    body.append(text(262, 198, "in Python", size=11.5, weight=600, fill=INK_2))
    body += file_chip(262, 214, 204, "sample1_rna.h5ad", "counts, labels and map")
    body += chapter_box(510, 66, 196, 56, "Chapter 10 · Topics", "barcodes, cell types", 10)
    body += chapter_box(510, 206, 196, 56, "Chapter 12 · SCENIC+", "RNA, cell types", 12)

    def arrow(d: str, dashed: bool = False) -> None:
        dash = ' stroke-dasharray="5 4"' if dashed else ""
        body.append(f'<path d="{d}" fill="none" stroke="{INK_2}" stroke-width="1.5"{dash} '
                    'marker-end="url(#arrow9)"/>')

    arrow("M212 100 C236 100 236 86 258 86")
    arrow("M212 100 C236 100 236 136 258 136")
    arrow("M212 234 H258")
    arrow("M364 156 V210", dashed=True)
    arrow("M466 86 C488 86 488 94 506 94")
    arrow("M466 136 C488 136 488 100 506 100")
    arrow("M466 234 H506")
    body.append(text(370, 186, "joined", size=10.5, fill=INK_2))
    return svg(
        width, height,
        "How the hand-off connects R and Python",
        "Chapter 7's annotated object feeds two files written in R: sample1_barcodes.txt, one "
        "barcode per line, and sample1_cell_metadata.csv, with each cell's barcode, sample and "
        "cell type. In Python, Cell Ranger ARC's counts from Chapter 3 are joined with the "
        "metadata into sample1_rna.h5ad. The barcodes and metadata go on to Chapter 10, "
        "chromatin topics; the h5ad file goes to Chapter 12, SCENIC+.",
        body,
    )


def anndata_anatomy() -> str:
    width, height = 720, 320
    c9 = chapter_colors(9)
    body: list[str] = []
    mx, my, mw, mh = 300, 96, 250, 150
    body.append(f'<rect x="{mx + 14}" y="{my - 14}" width="{mw}" height="{mh}" fill="{NEUTRAL_FILL}" '
                f'stroke="{EDGE}"/>')
    body.append(f'<text class="mono" x="{mx + mw + 24}" y="{my + 2}" font-size="12" fill="{INK}">'
                "raw</text>")
    body.append(text(mx + mw + 24, my + 18, "the counts,", size=11, fill=INK_2))
    body.append(text(mx + mw + 24, my + 32, "read by SCENIC+", size=11, fill=INK_2))
    body.append(f'<rect x="{mx}" y="{my}" width="{mw}" height="{mh}" fill="{c9["tint"]}" '
                f'stroke="{c9["mark"]}" stroke-width="1.5"/>')
    for i in range(1, 6):
        body.append(f'<path d="M{mx + i * mw / 6:.1f} {my} V{my + mh}" stroke="{c9["soft"]}"/>')
    for i in range(1, 5):
        body.append(f'<path d="M{mx} {my + i * mh / 5:.1f} H{mx + mw}" stroke="{c9["soft"]}"/>')
    body.append(f'<text class="mono" x="{mx + mw / 2}" y="{my + mh / 2 - 4}" font-size="14" '
                f'text-anchor="middle" font-weight="700" fill="{c9["ink"]}">X</text>')
    body.append(text(mx + mw / 2, my + mh / 2 + 14, "log-normalised expression", size=11.5,
                     anchor="middle", halo=True))
    body.append(text(mx + mw / 2, my + mh / 2 + 29, "cells x genes", size=11, anchor="middle",
                     fill=INK_2, halo=True))
    body.append(f'<rect x="{mx}" y="30" width="{mw}" height="34" fill="{SURFACE}" stroke="{EDGE}"/>')
    body.append(f'<text class="mono" x="{mx + 8}" y="51" font-size="12" fill="{INK}">var</text>')
    body.append(text(mx + 40, 51, "one row per gene: gene_ids, ...", size=11, fill=INK_2))
    body.append(f'<rect x="40" y="{my}" width="236" height="{mh}" fill="{SURFACE}" '
                f'stroke="{EDGE}"/>')
    body.append(f'<text class="mono" x="50" y="{my + 20}" font-size="12" fill="{INK}">obs</text>')
    body.append(text(82, my + 20, "one row per cell:", size=11, fill=INK_2))
    for k, col in enumerate(("sample_id", "celltype", "cluster", "individual", "umap_1, umap_2")):
        body.append(f'<text class="mono" x="58" y="{my + 44 + k * 20}" font-size="11.5" '
                    f'fill="{INK}">{col}</text>')
    body.append(f'<rect x="{mx}" y="{my + mh + 20}" width="{mw}" height="34" fill="{SURFACE}" '
                f'stroke="{EDGE}"/>')
    body.append(f'<text class="mono" x="{mx + 8}" y="{my + mh + 41}" font-size="12" '
                f'fill="{INK}">obsm["X_umap"]</text>')
    body.append(text(mx + 118, my + mh + 41, "the WNN map from R", size=11, fill=INK_2))
    body.append(text(158, my + mh + 18, "its rows are the rows of X", size=11, anchor="middle",
                     fill=INK_2))
    return svg(
        width, height,
        "The parts of the AnnData object",
        "An AnnData object drawn as a grid, X, holding log-normalised expression with one row "
        "per cell and one column per gene. Behind it sits raw, the counts SCENIC+ reads. To the "
        "left, obs holds one row per cell with sample_id, celltype, cluster, individual and "
        "the UMAP coordinates; above, var holds one row per gene; below, obsm X_umap holds the "
        "WNN map from R.",
        body,
    )


TOPIC_COLORS = (SERIES[0], SERIES[1], SERIES[2], TF_COLOR)


def topics_schematic() -> str:
    rng = random.Random(SEED + 40)
    width, height = 720, 330
    body: list[str] = [arrow_marker("arrow10", INK_2)]
    n_cells, n_regions = 12, 16
    region_topic = [r % 4 for r in range(n_regions)]
    rng.shuffle(region_topic)
    cell_mix = []
    for c in range(n_cells):
        main = 0 if c < 4 else (1 if c < 8 else 2)
        mix = [0.08, 0.08, 0.08, 0.2]
        mix[main] += 0.56
        cell_mix.append(mix)
    left, top, cw, rh = 40, 70, 13, 17
    body.append(text(left + n_regions * cw / 2, 40, "Open regions in each cell", size=13.5,
                     anchor="middle", weight=600))
    body.append(text(left + n_regions * cw / 2, 58, "regions", size=11, anchor="middle",
                     fill=INK_2))
    body.append(text(left - 10, top + n_cells * rh / 2, "cells", size=11, anchor="middle",
                     fill=INK_2, extra=f'transform="rotate(-90 {left - 10} {top + n_cells * rh / 2})"'))
    for c in range(n_cells):
        for r in range(n_regions):
            x, y = left + r * cw, top + c * rh
            body.append(f'<rect x="{x}" y="{y}" width="{cw - 1}" height="{rh - 1}" '
                        f'fill="{NEUTRAL_FILL}"/>')
            if rng.random() < cell_mix[c][region_topic[r]] * 1.2:
                body.append(f'<circle cx="{x + cw / 2 - 0.5}" cy="{y + rh / 2 - 0.5}" r="3.6" '
                            f'fill="{INK}"/>')
    body.append(f'<path d="M262 170 H330" stroke="{INK_2}" stroke-width="1.6" '
                'marker-end="url(#arrow10)"/>')
    body.append(text(296, 160, "topic model", size=11, anchor="middle", fill=INK_2))
    tx = 350
    body.append(text(tx, 40, "Topics: regions open together", size=13.5, weight=600))
    for t in range(4):
        y = 58 + t * 24
        body.append(text(tx, y + 13, f"Topic {t + 1}", size=12, weight=600, fill=TOPIC_COLORS[t]))
        regions = [r for r in range(n_regions) if region_topic[r] == t]
        for k, r in enumerate(regions):
            body.append(f'<rect x="{tx + 70 + k * 24}" y="{y + 2}" width="20" height="14" rx="2" '
                        f'fill="{TOPIC_COLORS[t]}" fill-opacity="0.85"/>')
            body.append(f'<text class="mono" x="{tx + 80 + k * 24}" y="{y + 13}" font-size="8.5" '
                        f'text-anchor="middle" fill="{SURFACE}">r{r + 1}</text>')
    body.append(text(tx, 182, "Cells: mixtures of topics", size=13.5, weight=600))
    for k, c in enumerate((0, 1, 4, 5, 8, 9)):
        y = 196 + k * 20
        x = tx + 70
        label = ("cell type A", "cell type B", "cell type C")[c // 4]
        body.append(text(tx, y + 12, f"cell {k + 1}", size=11.5, fill=INK_2))
        total = sum(cell_mix[c])
        for t in range(4):
            w = 220 * cell_mix[c][t] / total
            body.append(f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="14" '
                        f'fill="{TOPIC_COLORS[t]}" fill-opacity="0.85"/>')
            x += w
        body.append(text(tx + 300, y + 12, label, size=11, fill=INK_2))
    return svg(
        width, height,
        "What a topic model finds",
        "Left, a grid of cells by regions with a dot where a region is open in a cell. A topic "
        "model turns it into two things. Topics, top right: four topics, each a set of regions "
        "that tend to be open together. Cells, bottom right: each cell is a mixture of topics, "
        "drawn as a bar split by topic; cells of the same cell type share a main topic, and "
        "topic 4 is present in all of them.",
        body,
    )


def consensus_schematic() -> str:
    width, height = 720, 300
    body: list[str] = []
    left, right = 140, 690

    def px(v: float) -> float:
        return left + v * (right - left)

    tracks = (
        ("cell type A", 0, ((0.18, 0.9), (0.47, 0.5), (0.74, 0.35))),
        ("cell type B", 1, ((0.21, 0.55), (0.5, 0.95))),
        ("cell type C", 2, ((0.48, 0.4), (0.76, 0.8), (0.9, 0.6))),
    )
    half = 0.045
    for k, (name, t, summits) in enumerate(tracks):
        y0 = 40 + k * 62
        body.append(text(left - 12, y0 + 32, name, size=12, anchor="end"))
        body.append(f'<path d="M{left} {y0 + 44} H{right}" stroke="#dddddd"/>')
        for x, sig in summits:
            h = 34 * sig
            body.append(f'<rect x="{px(x - half):.1f}" y="{y0 + 44 - h:.1f}" '
                        f'width="{px(x + half) - px(x - half):.1f}" height="{h:.1f}" '
                        f'fill="{SERIES[t]}" fill-opacity="0.35"/>')
            body.append(f'<path d="M{px(x):.1f} {y0 + 44} V{y0 + 44 - h:.1f}" '
                        f'stroke="{SERIES[t]}" stroke-width="2.5"/>')
    yc = 40 + 3 * 62 + 10
    body.append(text(left - 12, yc + 18, "consensus", size=12, anchor="end", weight=600))
    body.append(f'<path d="M{left} {yc + 24} H{right}" stroke="#dddddd"/>')
    kept = ((0.18, 0), (0.5, 1), (0.76, 2), (0.9, 2))
    for x, t in kept:
        body.append(f'<rect x="{px(x - half):.1f}" y="{yc + 6}" width="{px(x + half) - px(x - half):.1f}" '
                    f'height="18" fill="{SERIES[t]}"/>')
    body.append(text(px(0.18), yc + 46, "A's summit wins", size=11, anchor="middle", fill=INK_2))
    body.append(text(px(0.5), yc + 46, "B's summit wins", size=11, anchor="middle", fill=INK_2))
    body.append(text(px(0.83), yc + 46, "C's two regions", size=11, anchor="middle", fill=INK_2))
    body.append(text(left, 22, "line: summit, height = significance; box: summit \u00b1 250 bp",
                     size=11.5, fill=INK_2))
    return svg(
        width, height,
        "How consensus peaks are built",
        "Three tracks, one per cell type, each with peak summits drawn as lines whose height is "
        "the peak's significance, and a box of 250 bases on either side of each summit. Where "
        "boxes from different cell types overlap, only the most significant one is kept in the "
        "consensus track at the bottom: cell type A's summit on the left, cell type B's in the "
        "middle, and two regions from cell type C on the right.",
        body,
    )


def model_selection_mock() -> str:
    width, height = 720, 320
    left, right, top, bottom = 80, 560, 24, 260
    body: list[str] = []
    axis_frame(body, left, right, top, bottom, "number of topics", "rescaled metric")
    ks = [2, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50]

    def px(k: float) -> float:
        return left + (k - 2) / 48 * (right - left)

    def py(v: float) -> float:
        return bottom - v * (bottom - top)

    curves = {
        "Mimno_2011": [0.0, 0.25, 0.55, 0.75, 0.86, 0.94, 1.0, 0.92, 0.8, 0.7, 0.6],
        "Loglikelihood": [0.0, 0.3, 0.55, 0.7, 0.8, 0.88, 0.93, 0.96, 0.98, 0.99, 1.0],
        "Inv_Cao_Juan_2009": [0.2, 0.45, 0.7, 0.85, 0.95, 1.0, 0.97, 0.85, 0.7, 0.55, 0.4],
        "Inv_Arun_2010": [0.0, 0.2, 0.45, 0.62, 0.78, 0.9, 1.0, 0.86, 0.66, 0.42, 0.2],
    }
    for v in (0, 0.25, 0.5, 0.75, 1):
        body.append(text(left - 8, py(v) + 4, f"{v:g}", size=11, anchor="end", fill=INK_2))
    for k in (2, 10, 20, 30, 40, 50):
        body.append(text(px(k), bottom + 16, str(k), size=11, anchor="middle", fill=INK_2))
    colors = (SERIES[0], SERIES[1], SERIES[2], TF_COLOR)
    for (name, vals), color in zip(curves.items(), colors):
        d = "M" + " L".join(f"{px(k):.1f},{py(v):.1f}" for k, v in zip(ks, vals))
        body.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="2" '
                    'stroke-dasharray="5 3"/>')
        for k, v in zip(ks, vals):
            body.append(f'<circle cx="{px(k):.1f}" cy="{py(v):.1f}" r="3.2" fill="{color}"/>')
    body.append(f'<path d="M{px(30):.1f} {top} V{bottom}" stroke="{INK_2}" stroke-width="1.5" '
                'stroke-dasharray="6 4"/>')
    body.append(text(px(30) + 6, bottom - 12, "chosen: 30 topics", size=12, weight=600, halo=True))
    for i, (name, color) in enumerate(zip(curves, colors)):
        y = 60 + i * 26
        body.append(f'<circle cx="582" cy="{y}" r="4.5" fill="{color}"/>')
        body.append(text(592, y + 4.5, name, size=11.5))
    body.append(simulated_label(width, height))
    return svg(
        width, height,
        "Mock model selection plot",
        "Four model-quality metrics for simulated topic models with 2 to 50 topics, each "
        "rescaled from 0 to 1 so that higher is better: Mimno_2011, Loglikelihood, "
        "Inv_Cao_Juan_2009 and Inv_Arun_2010. Three of them peak around 25 to 30 topics while "
        "the log-likelihood keeps rising slowly. A dashed line marks the chosen model, 30 "
        "topics, where they are highest together.",
        body,
    )


def cell_topic_heatmap_mock() -> str:
    rng = random.Random(SEED + 41)
    width, height = 720, 320
    left, top, cell_w, row_h = 110, 52, 9, 34
    n_per = 18
    groups = ("cell type A", "cell type B", "cell type C")
    owners = {"Topic 1": 0, "Topic 2": 0, "Topic 3": 1, "Topic 4": 2, "Topic 5": None,
              "Topic 6": 2}
    body: list[str] = []
    for g, name in enumerate(groups):
        x0 = left + g * n_per * cell_w
        body.append(f'<rect x="{x0}" y="{top - 16}" width="{n_per * cell_w - 2}" height="10" '
                    f'fill="{SERIES[g]}"/>')
        body.append(text(x0 + n_per * cell_w / 2, top - 22, name, size=11.5, anchor="middle"))
    for r, (topic, owner) in enumerate(owners.items()):
        y = top + r * row_h
        body.append(text(left - 10, y + row_h / 2 + 4, topic, size=12, anchor="end"))
        for g in range(3):
            for c in range(n_per):
                if owner is None:
                    v = rng.uniform(0.35, 0.55)
                else:
                    v = rng.uniform(0.65, 0.95) if owner == g else rng.uniform(0.0, 0.18)
                x = left + (g * n_per + c) * cell_w
                body.append(f'<rect x="{x}" y="{y}" width="{cell_w}" height="{row_h - 2}" '
                            f'fill="{viridis(v)}"/>')
    lx = left + 3 * n_per * cell_w + 30
    body.append(text(lx, top + 6, "topic in cell", size=11.5, fill=INK_2))
    for i in range(20):
        body.append(f'<rect x="{lx}" y="{top + 16 + i * 7}" width="14" height="7.5" '
                    f'fill="{viridis(1 - i / 19)}"/>')
    body.append(text(lx + 20, top + 26, "high", size=11, fill=INK_2))
    body.append(text(lx + 20, top + 158, "low", size=11, fill=INK_2))
    body.append(text(left, top + 6 * row_h + 22, "cells, grouped by cell type", size=11.5,
                     fill=INK_2))
    body.append(simulated_label(width, height))
    return svg(
        width, height,
        "Mock cell-topic heat map",
        "A heat map with one column per simulated cell, grouped into cell types A, B and C, and "
        "one row per topic. Topics 1 and 2 are high only in cell type A, topic 3 only in B, "
        "topics 4 and 6 only in C, and topic 5 is at a medium level in every cell.",
        body,
    )


def motif_db_schematic() -> str:
    width, height = 720, 320
    c11 = chapter_colors(11)
    body: list[str] = [arrow_marker("arrow11", INK_2)]
    body.append(text(20, 34, "Regions, with padding", size=13.5, weight=600))
    for k in range(3):
        y = 52 + k * 34
        body.append(f'<rect x="20" y="{y}" width="200" height="16" fill="{NEUTRAL_FILL}" '
                    f'stroke="{AXIS}"/>')
        body.append(f'<rect x="95" y="{y}" width="50" height="16" fill="{c11["mark"]}"/>')
        body.append(f'<text class="mono" x="228" y="{y + 12}" font-size="11" fill="{INK}">'
                    f"region{k + 1}</text>")
    body.append(text(20, 170, "grey: background only", size=11, fill=INK_2))
    body.append(text(20, 205, "Motifs", size=13.5, weight=600))
    for k in range(3):
        x = 20 + k * 92
        body.append(f'<rect x="{x}" y="220" width="80" height="34" rx="5" fill="{SURFACE}" '
                    f'stroke="{EDGE}"/>')
        heights = ((24, 6, 8, 20), (6, 26, 22, 4), (14, 8, 26, 12))[k]
        for j, (h, col) in enumerate(zip(heights, (SERIES[0], SERIES[2], SERIES[1], TF_COLOR))):
            body.append(f'<rect x="{x + 8 + j * 17}" y="{248 - h}" width="13" height="{h}" '
                        f'fill="{col}" fill-opacity="0.8"/>')
        body.append(f'<text class="mono" x="{x + 40}" y="270" font-size="11" text-anchor="middle" '
                    f'fill="{INK}">motif{k + 1}</text>')
    body.append(f'<path d="M300 150 H360" stroke="{INK_2}" stroke-width="1.6" '
                'marker-end="url(#arrow11)"/>')
    body.append(text(330, 126, "Cluster-Buster", size=11, anchor="middle", fill=INK_2))
    body.append(text(330, 140, "scores each pair", size=11, anchor="middle", fill=INK_2))
    scores = ((8.1, 0.4, 2.2), (0.9, 6.7, 1.5), (3.3, 0.2, 7.9))
    left, top, cw, rh = 430, 70, 62, 34
    body.append(text(left + 1.5 * cw, 34, "Scores database", size=13.5, anchor="middle",
                     weight=600))
    body.append(text(left + 1.5 * cw, 52, "(used by DEM)", size=11, anchor="middle", fill=INK_2))
    for j in range(3):
        body.append(f'<text class="mono" x="{left + j * cw + cw / 2}" y="{top - 6}" font-size="10.5" '
                    f'text-anchor="middle" fill="{INK_2}">motif{j + 1}</text>')
    for i in range(3):
        body.append(f'<text class="mono" x="{left - 8}" y="{top + i * rh + 21}" font-size="10.5" '
                    f'text-anchor="end" fill="{INK_2}">region{i + 1}</text>')
        for j in range(3):
            v = scores[i][j]
            body.append(f'<rect x="{left + j * cw}" y="{top + i * rh}" width="{cw - 2}" '
                        f'height="{rh - 2}" fill="{seq7(v / 9)}"/>')
            body.append(text(left + j * cw + cw / 2, top + i * rh + 21, f"{v:.1f}", size=11.5,
                             anchor="middle", fill=SURFACE if v > 4 else INK))
    rtop = 200
    body.append(text(left + 1.5 * cw, rtop - 4, "Rankings database", size=13.5, anchor="middle",
                     weight=600))
    body.append(text(left + 1.5 * cw, rtop + 12, "(used by cisTarget)", size=11, anchor="middle",
                     fill=INK_2))
    for i in range(3):
        for j in range(3):
            col = [scores[r][j] for r in range(3)]
            rank = sorted(col, reverse=True).index(scores[i][j]) + 1
            body.append(f'<rect x="{left + j * cw}" y="{rtop + 22 + i * 26}" width="{cw - 2}" '
                        f'height="24" fill="{NEUTRAL_FILL}"/>')
            body.append(text(left + j * cw + cw / 2, rtop + 39 + i * 26, f"rank {rank}", size=11,
                             anchor="middle"))
    return svg(
        width, height,
        "How a motif database is built",
        "Left, three regions, each a coloured core with grey padding on both sides that serves "
        "only as background, and three motifs. Cluster-Buster scores every region for every "
        "motif. Right, the scores database, a grid of regions by motifs with one score each, "
        "used by DEM; below it the rankings database, where each motif's scores are turned "
        "into ranks of the regions, used by cisTarget.",
        body,
    )


def recovery_curve_mock() -> str:
    width, height = 720, 320
    left, right, top, bottom = 80, 560, 24, 262
    body: list[str] = []
    axis_frame(body, left, right, top, bottom, "regions ranked by motif score, best first",
               "region-set regions found")

    def px(v: float) -> float:
        return left + v * (right - left)

    def py(v: float) -> float:
        return bottom - v * (bottom - top)

    cut = 0.6
    xs = [i / 100 for i in range(101)]
    enriched = [min(1.0, 1 - (1 - x) ** 3.2) * 0.92 for x in xs]
    average = [x * 0.42 for x in xs]
    band_hi = [x * 0.56 for x in xs]
    band_lo = [x * 0.28 for x in xs]
    area = (f"M{px(0):.1f},{py(0):.1f} " + " ".join(f"L{px(x):.1f},{py(v):.1f}"
            for x, v in zip(xs, enriched) if x <= cut) + f" L{px(cut):.1f},{py(0):.1f} Z")
    body.append(f'<path d="{area}" fill="{SERIES[0]}" fill-opacity="0.15"/>')
    band = (" ".join(f"L{px(x):.1f},{py(v):.1f}" for x, v in zip(xs, band_hi))
            + " " + " ".join(f"L{px(x):.1f},{py(v):.1f}" for x, v in zip(reversed(xs), reversed(band_lo))))
    body.append(f'<path d="M{band[1:]} Z" fill="#9a9a9a" fill-opacity="0.25"/>')
    body.append('<path d="M' + " L".join(f"{px(x):.1f},{py(v):.1f}" for x, v in zip(xs, average))
                + f'" fill="none" stroke="#7a7a7a" stroke-width="2" stroke-dasharray="6 4"/>')
    body.append('<path d="M' + " L".join(f"{px(x):.1f},{py(v):.1f}" for x, v in zip(xs, enriched))
                + f'" fill="none" stroke="{SERIES[0]}" stroke-width="2.5"/>')
    body.append(f'<path d="M{px(cut):.1f} {top} V{bottom}" stroke="{INK_2}" stroke-dasharray="4 4"/>')
    body.append(text(px(cut) + 6, top + 14, "AUC threshold", size=11.5, fill=INK_2))
    body.append(text(px(0.22), py(0.86), "motif A: enriched", size=12, weight=600, fill=SERIES[0],
                     halo=True))
    body.append(text(px(0.72), py(0.22), "all motifs: average", size=12, fill=INK_2, halo=True))
    body.append(text(px(0.3), py(0.5), "area: AUC", size=11.5, fill=SERIES[0], halo=True))
    body.append(text(590, 80, "NES: how far motif A's", size=11.5, fill=INK_2))
    body.append(text(590, 96, "area lies above the", size=11.5, fill=INK_2))
    body.append(text(590, 112, "average, in standard", size=11.5, fill=INK_2))
    body.append(text(590, 128, "deviations", size=11.5, fill=INK_2))
    body.append(simulated_label(width, height))
    return svg(
        width, height,
        "Mock cisTarget recovery curve",
        "Regions ranked by a motif's score, best first, on the horizontal axis, against how many "
        "regions of a region set have been found so far. The curve of an enriched motif, motif A, "
        "rises steeply at the start, well above the dashed average curve of all motifs and its "
        "grey band. The shaded area under motif A's curve up to the AUC threshold is its AUC; how "
        "far it lies above the average, in standard deviations, is the NES.",
        body,
    )


def dem_mock() -> str:
    rng = random.Random(SEED + 50)
    width, height = 720, 300
    top, bottom = 40, 240
    body: list[str] = []
    body.append(f'<path d="M90 {bottom} H520" stroke="{AXIS}"/>')
    body.append(f'<path d="M90 {top} V{bottom}" stroke="{AXIS}"/>')
    body.append(text(56, (top + bottom) / 2, "motif score", size=11.5, anchor="middle",
                     fill=INK_2, extra=f'transform="rotate(-90 56 {(top + bottom) / 2})"'))
    groups = (("regions of a topic", 0.62, SERIES[0], 190), ("background regions", 0.28, "#9a9a9a", 410))
    for name, centre, color, cx in groups:
        vals = [min(0.98, max(0.02, rng.gauss(centre, 0.15))) for _ in range(300)]
        path = violin_path(cx, vals, 0.0, 1.0, top, bottom, 60)
        body.append(f'<path d="{path}" fill="{color}" fill-opacity="0.65"/>')
        med = sorted(vals)[len(vals) // 2]
        y = bottom - med * (bottom - top)
        body.append(f'<path d="M{cx - 30} {y:.1f} H{cx + 30}" stroke="{INK}" stroke-width="2"/>')
        body.append(text(cx, bottom + 20, name, size=12, anchor="middle"))
    body.append(text(560, 110, "Higher scores in the", size=11.5, fill=INK_2))
    body.append(text(560, 126, "topic: the motif is", size=11.5, fill=INK_2))
    body.append(text(560, 142, "differentially enriched", size=11.5, fill=INK_2))
    body.append(text(560, 166, "tested with a log2 fold", size=11.5, fill=INK_2))
    body.append(text(560, 182, "change and a Wilcoxon test", size=11.5, fill=INK_2))
    body.append(simulated_label(width, height))
    return svg(
        width, height,
        "Mock DEM comparison",
        "Two violins of one motif's scores: on the left, the regions of a topic, with a median "
        "high on the scale; on the right, background regions, with a lower median. Higher scores "
        "in the topic mean the motif is differentially enriched there, tested with a log2 fold "
        "change and a Wilcoxon test.",
        body,
    )


def evidence_schematic() -> str:
    width, height = 720, 340
    body: list[str] = [arrow_marker("ev-motif", TF_COLOR), arrow_marker("ev-link", INK_2)]
    body.append(f'<path d="M150 150 H294" stroke="{TF_COLOR}" stroke-width="2.2" '
                'marker-end="url(#ev-motif)"/>')
    body.append(f'<path d="M420 150 H564" stroke="{INK_2}" stroke-width="1.8" '
                'marker-end="url(#ev-link)"/>')
    body.append(f'<path d="M95 172 C140 272 580 272 622 171" fill="none" stroke="{INK_2}" '
                'stroke-width="1.8" stroke-dasharray="6 4" marker-end="url(#ev-link)"/>')
    body.append(f'<rect x="40" y="128" width="110" height="44" rx="22" fill="{TF_COLOR}"/>')
    body.append(text(95, 156, "TF1", size=15, anchor="middle", weight=700, fill=SURFACE))
    body.append(f'<rect x="300" y="131" width="120" height="38" rx="6" fill="{NEUTRAL_FILL}" '
                f'stroke="{AXIS}"/>')
    body.append(text(348, 155, "region1", size=13, anchor="middle"))
    body.append(f'<rect x="396" y="139" width="7" height="22" rx="2" fill="{TF_COLOR}"/>')
    body.append(f'<rect x="570" y="133" width="110" height="34" rx="6" fill="{SURFACE}" '
                f'stroke="{INK}" stroke-width="1.2"/>')
    body.append(text(625, 155, "geneA", size=13, anchor="middle", italic=True))
    blocks = (
        (222, 150, 58, "1", "Motif", ("region1 carries TF1's motif,",
                                       "enriched in its region set")),
        (492, 150, 58, "2", "Region to gene", ("region1 is open in the cells",
                                                "where geneA is expressed")),
        (360, 247, 286, "3", "TF to gene", ("TF1 and geneA are expressed",
                                            "in the same cells")),
    )
    for bx, by, ty, number, title, lines in blocks:
        color = TF_COLOR if number == "1" else INK_2
        body.append(f'<circle cx="{bx}" cy="{by}" r="11" fill="{color}" stroke="{SURFACE}" '
                    'stroke-width="2"/>')
        body.append(text(bx, by + 4.5, number, size=12, anchor="middle", weight=700,
                         fill=SURFACE))
        body.append(text(bx, ty, title, size=13, anchor="middle", weight=600))
        for k, line in enumerate(lines):
            body.append(text(bx, ty + 18 + k * 16, line, size=11.5, anchor="middle",
                             fill=INK_2))
    return svg(
        width, height,
        "The three kinds of evidence behind one link",
        "TF1, region1 and geneA in a row. Arrow 1, from TF1 to region1: region1 carries TF1's "
        "motif, enriched in its region set. Arrow 2, from region1 to geneA: region1 is open in "
        "the cells where geneA is expressed. Dashed arrow 3, from TF1 to geneA: TF1 and geneA "
        "are expressed in the same cells.",
        body,
    )


def scenicplus_workflow() -> str:
    width, height = 720, 380
    c12 = chapter_colors(12)
    body: list[str] = [arrow_marker("arrow12", INK_2)]

    def step(x: float, y: float, w: float, title: str, output: str,
             final: bool = False) -> None:
        fill = c12["tint"] if final else SURFACE
        stroke = c12["mark"] if final else c12["soft"]
        body.append(f'<rect x="{x}" y="{y}" width="{w}" height="50" rx="8" fill="{fill}" '
                    f'stroke="{stroke}" stroke-width="1.4"/>')
        body.append(text(x + 12, y + 20, title, size=13, weight=600))
        body.append(f'<text class="mono" x="{x + 12}" y="{y + 38}" font-size="10.5" '
                    f'fill="{INK_2}">{escape(output)}</text>')

    def arrow(d: str) -> None:
        body.append(f'<path d="{d}" fill="none" stroke="{INK_2}" stroke-width="1.4" '
                    'marker-end="url(#arrow12)"/>')

    body += chapter_box(12, 20, 172, 50, "Chapter 9 · Hand-off", "sample1_rna.h5ad", 9)
    body += chapter_box(12, 110, 172, 50, "Chapter 10 · Topics", "object, region sets", 10)
    body += chapter_box(12, 200, 172, 50, "Chapter 11 · Motifs", "motif database", 11)
    body += chapter_box(12, 290, 172, 50, "Chapter 1 · Setup", "motif table, genes", 1)
    step(222, 20, 150, "Prepare data", "ACC_GEX.h5mu")
    step(222, 160, 150, "Motif enrichment", "ctx and dem results")
    step(222, 300, 150, "Search space", "search_space.tsv")
    step(404, 20, 164, "TF to gene", "tf_to_gene_adj.tsv")
    step(404, 110, 164, "Region to gene", "region_to_gene_adj.tsv")
    step(404, 230, 164, "Cistromes", "cistromes_*.h5ad")
    step(588, 70, 126, "eRegulons", "eRegulon*.tsv")
    step(588, 170, 126, "AUCell", "AUCell_*.h5mu")
    step(588, 290, 126, "All in one", "scplusmdata.h5mu", final=True)
    arrow("M184 45 H218")
    arrow("M184 128 C200 128 204 60 218 54")
    arrow("M184 140 C202 140 202 178 218 180")
    arrow("M184 225 C202 225 202 190 218 188")
    arrow("M184 308 C202 308 202 202 218 196")
    arrow("M184 322 H218")
    arrow("M372 45 H400")
    arrow("M372 52 C388 52 388 128 400 130")
    arrow("M372 318 C392 318 388 150 400 146")
    arrow("M372 192 C388 192 388 252 400 254")
    arrow("M568 45 C580 45 576 86 584 90")
    arrow("M568 135 C576 135 576 98 584 96")
    arrow("M568 255 C580 255 574 110 584 104")
    arrow("M651 120 V166")
    arrow("M651 220 V286")
    return svg(
        width, height,
        "The steps of the SCENIC+ workflow",
        "On the left, the inputs: sample1_rna.h5ad from Chapter 9, the cisTopic object and "
        "region sets from Chapter 10, the motif database from Chapter 11, and the motif table "
        "and gene annotation from Chapter 1. The RNA and the cisTopic object go to Prepare "
        "data, which writes ACC_GEX.h5mu; the region sets, motif database and motif table go "
        "to Motif enrichment; the gene annotation goes to Search space. Prepare data feeds TF "
        "to gene and Region to gene, and the search space feeds Region to gene. Motif "
        "enrichment gives the cistromes. TF to gene, Region to gene and the cistromes are "
        "combined into eRegulons, which AUCell scores in every cell, and everything ends in "
        "one file, scplusmdata.h5mu.",
        body,
    )


def gsea_mock() -> str:
    rng = random.Random(SEED + 60)
    width, height = 720, 280
    c12 = chapter_colors(12)
    n = 300
    hits = {min(n - 1, int(rng.expovariate(1 / 40))) for _ in range(34)}
    hits |= {rng.randrange(n) for _ in range(8)}
    hit_step, miss_step = 1 / len(hits), 1 / (n - len(hits))
    scores = [0.0]
    for i in range(n):
        scores.append(scores[-1] + (hit_step if i in hits else -miss_step))
    peak = max(range(n + 1), key=lambda i: scores[i])
    left, right, top, mid = 70, 560, 30, 170
    hi, lo = max(scores), min(scores)

    def px(i: float) -> float:
        return left + i / n * (right - left)

    def py(v: float) -> float:
        return mid - (v - lo) / (hi - lo) * (mid - top)

    body: list[str] = []
    body.append(f'<rect x="{left}" y="{top - 6}" width="{px(peak) - left:.1f}" '
                f'height="{224 - top}" fill="{c12["tint"]}"/>')
    body.append(f'<path d="M{left} {py(0):.1f} H{right}" stroke="{AXIS}"/>')
    body.append(f'<path d="M{left} {top - 6} V{mid}" stroke="{AXIS}"/>')
    body.append('<path d="M' + " L".join(f"{px(i):.1f},{py(v):.1f}"
                                         for i, v in enumerate(scores))
                + f'" fill="none" stroke="{TF_COLOR}" stroke-width="2.2"/>')
    body.append(f'<path d="M{px(peak):.1f} {top - 6} V218" stroke="{INK_2}" '
                'stroke-dasharray="4 4"/>')
    for i in sorted(hits):
        color = TF_COLOR if i < peak else EDGE
        body.append(f'<path d="M{px(i + 0.5):.1f} 190 V214" stroke="{color}" '
                    'stroke-width="1.6"/>')
    body.append(f'<path d="M{left} 218 H{right}" stroke="{AXIS}"/>')
    body.append(text(40, (top + mid) / 2, "running score", size=11.5, anchor="middle",
                     fill=INK_2, extra=f'transform="rotate(-90 40 {(top + mid) / 2})"'))
    body.append(text((left + right) / 2, 240, "TF1's genes, ranked by TF-to-gene importance, "
                     "highest first", size=11.5, anchor="middle", fill=INK_2))
    body.append(text(px(peak) + 8, mid - 8, "peak", size=11.5, fill=INK_2))
    body.append(text(580, 198, "Ticks: genes linked", size=11.5, fill=INK_2))
    body.append(text(580, 214, "to TF1's regions", size=11.5, fill=INK_2))
    body.append(text(580, 50, "Leading edge:", size=12, weight=600, fill=c12["ink"]))
    body.append(text(580, 68, "the linked genes ranked", size=11.5, fill=INK_2))
    body.append(text(580, 84, "before the peak become", size=11.5, fill=INK_2))
    body.append(text(580, 100, "TF1's target genes", size=11.5, fill=INK_2))
    body.append(text(580, 134, "The others are", size=11.5, fill=INK_2))
    body.append(text(580, 150, "dropped", size=11.5, fill=INK_2))
    body.append(simulated_label(width, height))
    return svg(
        width, height,
        "Mock GSEA of one factor's linked genes",
        "All of TF1's genes ranked by TF-to-gene importance, highest first, on the horizontal "
        "axis, with a tick for each gene linked to one of TF1's regions. Most ticks sit near "
        "the start. A running score climbs at each tick and falls slowly between them, "
        "peaking early; the shaded leading edge before the peak holds the linked genes that "
        "become TF1's target genes, and the ticks after it are dropped.",
        body,
    )


def auc_umap_mock() -> str:
    rng = random.Random(SEED + 70)
    width, height = 720, 340
    centres = ((0.25, 0.70), (0.72, 0.66), (0.48, 0.24))
    cells = [(t, cx + rng.gauss(0, 0.07), cy + rng.gauss(0, 0.06))
             for t, (cx, cy) in enumerate(centres) for _ in range(90)]
    body: list[str] = []
    panels = ((20, "coloured by cell type"), (370, "coloured by TF1_direct_+/+_(32g)"))
    top, size = 44, 250
    for k, (left, title) in enumerate(panels):
        body.append(f'<rect x="{left}" y="{top}" width="{size}" height="{size}" '
                    f'fill="{SURFACE}" stroke="{AXIS}"/>')
        body.append(text(left + size / 2, top - 12, title, size=12.5, anchor="middle",
                         weight=600))
        for t, x, y in cells:
            if k == 0:
                color = SERIES[t]
            else:
                auc = (0.75 + rng.uniform(-0.2, 0.25)) if t == 0 else rng.uniform(0, 0.15)
                color = viridis(min(1.0, max(0.0, auc)))
            body.append(f'<circle cx="{left + x * size:.1f}" cy="{top + size - y * size:.1f}" '
                        f'r="2.4" fill="{color}" fill-opacity="0.9"/>')
    for t, name in enumerate(CELL_TYPES):
        x = 30 + t * 92
        body.append(f'<circle cx="{x}" cy="{top + size + 22}" r="5" fill="{SERIES[t]}"/>')
        body.append(text(x + 10, top + size + 26.5, name, size=11.5))
    bar_x = 636
    for i in range(50):
        body.append(f'<rect x="{bar_x}" y="{top + 200 - i * 4}" width="14" height="4.5" '
                    f'fill="{viridis(i / 49)}"/>')
    body.append(text(bar_x + 20, top + 10, "high", size=11, fill=INK_2))
    body.append(text(bar_x + 20, top + 204, "low", size=11, fill=INK_2))
    body.append(text(bar_x + 20, top + 106, "AUC", size=11, fill=INK_2))
    body.append(simulated_label(width, height))
    return svg(
        width, height,
        "Mock map of eRegulon activity",
        "Two copies of the same UMAP of simulated cells, laid out by their eRegulon activity. "
        "On the left the cells are coloured by cell type and form three separate groups, cell "
        "types A, B and C. On the right they are coloured by the gene-based AUC of one "
        "eRegulon, TF1_direct_+/+, which is high only in the cells of cell type A.",
        body,
    )


def rss_mock() -> str:
    rng = random.Random(SEED + 71)
    width, height = 720, 300
    left, right, top, bottom = 80, 520, 30, 250
    n = 40
    values = sorted((0.62 * math.exp(-i / 5) + 0.18 + rng.uniform(-0.01, 0.01)
                     for i in range(n)), reverse=True)
    lo, hi = 0.15, 0.85
    body: list[str] = []
    axis_frame(body, left, right, top, bottom, "eRegulon rank, most specific first",
               "specificity (RSS)")

    def px(i: int) -> float:
        return left + 10 + i / (n - 1) * (right - left - 20)

    def py(v: float) -> float:
        return bottom - (v - lo) / (hi - lo) * (bottom - top)

    labels = ("TF1_direct_+/+_(32g)", "TF4_direct_+/+_(57g)", "TF6_extended_-/+_(14g)")
    for i, v in enumerate(values):
        color = TF_COLOR if i < 3 else EDGE
        body.append(f'<circle cx="{px(i):.1f}" cy="{py(v):.1f}" r="3.6" fill="{color}"/>')
        if i < 3:
            body.append(f'<text class="mono" x="{px(i) + 10:.1f}" y="{py(v) + 4:.1f}" '
                        f'font-size="11" fill="{INK}">{escape(labels[i])}</text>')
    body.append(text((left + right) / 2, 22, "Cell type A", size=13, anchor="middle", weight=600))
    body.append(text(548, 80, "One panel per cell type.", size=11.5, fill=INK_2))
    body.append(text(548, 104, "The eRegulons at the", size=11.5, fill=INK_2))
    body.append(text(548, 120, "top left are the most", size=11.5, fill=INK_2))
    body.append(text(548, 136, "specific to this cell type", size=11.5, fill=INK_2))
    body.append(simulated_label(width, height))
    return svg(
        width, height,
        "Mock regulon specificity plot",
        "The panel for cell type A: forty eRegulons ranked by their specificity score for "
        "cell type A, highest first. Three eRegulons at the top stand clearly above the rest "
        "and are labelled TF1_direct_+/+, TF4_direct_+/+ and TF6_extended_-/+; the scores of "
        "the others fall off to a low plateau.",
        body,
    )


def dotplot_mock() -> str:
    width, height = 720, 300
    eregulons = (("TF1_direct_+/+", (1.0, 0.1, 0.0), (0.9, 0.15, 0.05)),
                 ("TF4_direct_+/+", (0.8, 0.3, 0.0), (1.0, 0.2, 0.1)),
                 ("TF2_direct_+/+", (0.0, 1.0, 0.2), (0.05, 0.25, 0.1)),
                 ("TF3_extended_+/+", (0.1, 0.0, 1.0), (0.0, 0.1, 0.95)),
                 ("TF6_extended_-/+", (0.9, 0.0, 0.4), (1.0, 0.0, 0.3)))
    left, top, cw, rh = 140, 46, 72, 54
    body: list[str] = []
    for r, name in enumerate(CELL_TYPES):
        body.append(text(left - 10, top + r * rh + rh / 2 + 4, name, size=12, anchor="end"))
    for c, (name, colors, sizes) in enumerate(eregulons):
        x = left + c * cw + (14 if c == 4 else 0)
        for r in range(3):
            y = top + r * rh
            body.append(f'<rect x="{x}" y="{y}" width="{cw - 2}" height="{rh - 2}" '
                        f'fill="{diverging(colors[r] * 2 * Z_MAX - Z_MAX)}"/>')
            body.append(f'<circle cx="{x + cw / 2 - 1}" cy="{y + rh / 2 - 1}" '
                        f'r="{2 + sizes[r] * 13:.1f}" fill="{INK}"/>')
        body.append(f'<text class="mono" x="{x + cw / 2}" y="{top + 3 * rh + 14}" '
                    f'font-size="9.5" text-anchor="end" fill="{INK}" '
                    f'transform="rotate(-30 {x + cw / 2} {top + 3 * rh + 14})">'
                    f"{escape(name)}</text>")
    body.append(text(left + 2 * cw, top - 12, "activators", size=12, anchor="middle",
                     weight=600))
    body.append(text(left + 4 * cw + 14 + cw / 2, top - 12, "repressors", size=12,
                     anchor="middle", weight=600))
    lx = 540
    body.append(text(lx, 54, "colour: gene-based AUC", size=11.5, fill=INK_2))
    for i in range(40):
        body.append(f'<rect x="{lx + i * 3.5}" y="62" width="3.6" height="12" '
                    f'fill="{diverging(i / 39 * 2 * Z_MAX - Z_MAX)}"/>')
    body.append(text(lx, 88, "low", size=11, fill=INK_2))
    body.append(text(lx + 140, 88, "high", size=11, anchor="end", fill=INK_2))
    body.append(text(lx, 122, "dot: region-based AUC", size=11.5, fill=INK_2))
    for k, s in enumerate((0.1, 0.5, 1.0)):
        body.append(f'<circle cx="{lx + 12 + k * 44}" cy="146" r="{2 + s * 13:.1f}" '
                    f'fill="{INK}"/>')
    body.append(text(lx, 178, "each scaled per eRegulon", size=11, fill=INK_2))
    body.append(text(lx, 194, "across cell types", size=11, fill=INK_2))
    body.append(simulated_label(width, height))
    return svg(
        width, height,
        "Mock heatmap-dotplot of eRegulons",
        "A grid with cell types A, B and C as rows and five eRegulons as columns, four "
        "activators and one repressor. Each tile's colour is the eRegulon's gene-based AUC in "
        "that cell type, from blue for low to red for high, and the dot on it is the "
        "region-based AUC. TF1 and TF4 are red with large dots in cell type A, TF3 in cell "
        "type C, and the repressor TF6 in cell type A. TF2 is red in cell type B but its dot "
        "there is small: its target genes are on, but its regions are not clearly open.",
        body,
    )


def network_mock() -> str:
    rng = random.Random(SEED + 72)
    width, height = 720, 330
    tf_fill = {"TF1": TF_COLOR, "TF2": SERIES[1]}
    centres = {"TF1": (190, 180), "TF2": (420, 190)}
    body: list[str] = []
    edges: list[str] = []
    nodes: list[str] = []
    genes: list[tuple[float, float, float]] = []

    def gene_node(x: float, y: float, value: float) -> None:
        genes.append((x, y, value))

    shared_region = (305, 140)
    for tf, (cx, cy) in centres.items():
        n = 6
        for k in range(n):
            angle = 2 * math.pi * k / n + (0.3 if tf == "TF2" else 0)
            rx, ry = cx + 62 * math.cos(angle), cy + 55 * math.sin(angle)
            if tf == "TF1" and k == 0 or tf == "TF2" and k == 3:
                rx, ry = shared_region
            edges.append(f'<path d="M{cx} {cy} L{rx:.1f} {ry:.1f}" stroke="{tf_fill[tf]}" '
                         'stroke-width="1.6"/>')
            for j in range(rng.choice((1, 2))):
                ga = angle + (j - 0.5) * 0.45
                gx, gy = cx + 128 * math.cos(ga), cy + 118 * math.sin(ga)
                weight = rng.uniform(0.3, 1.0)
                edges.append(f'<path d="M{rx:.1f} {ry:.1f} L{gx:.1f} {gy:.1f}" '
                             f'stroke="{viridis(weight)}" stroke-width="{0.8 + weight * 1.6:.1f}"/>')
                value = rng.uniform(0.6, 1.0) * Z_MAX if tf == "TF1" else rng.uniform(-1.0, 0.3) * Z_MAX
                gene_node(gx, gy, value)
            nodes.append(f'<rect x="{rx - 5:.1f}" y="{ry - 5:.1f}" width="10" height="10" '
                         f'transform="rotate(45 {rx:.1f} {ry:.1f})" fill="{EDGE}"/>')
    body += edges
    for i, (gx, gy, value) in enumerate(genes):
        body.append(f'<circle cx="{gx:.1f}" cy="{gy:.1f}" r="7" fill="{diverging(value)}" '
                    f'stroke="{SURFACE}" stroke-width="1"/>')
        if i % 3 == 0:
            body.append(text(gx + 9, gy + 4, f"gene{'ABCDEFGHIJKLMNOP'[i // 3]}", size=10.5,
                             fill=INK_2, halo=True))
    body += nodes
    for tf, (cx, cy) in centres.items():
        body.append(f'<circle cx="{cx}" cy="{cy}" r="20" fill="{tf_fill[tf]}"/>')
        body.append(text(cx, cy + 4.5, tf, size=12.5, anchor="middle", weight=700, fill=SURFACE))
    lx = 580
    body.append(f'<circle cx="{lx + 8}" cy="60" r="8" fill="{TF_COLOR}"/>')
    body.append(text(lx + 22, 64, "factor, own colour", size=11.5))
    body.append(f'<rect x="{lx + 3}" y="91" width="10" height="10" transform="rotate(45 {lx + 8} 96)" '
                f'fill="{EDGE}"/>')
    body.append(text(lx + 22, 100, "region", size=11.5))
    body.append(text(lx, 136, "target genes, coloured by", size=11.5))
    body.append(text(lx, 152, "log2 fold change in one", size=11.5))
    body.append(text(lx, 168, "cell type:", size=11.5))
    for k, value in enumerate((-Z_MAX, -Z_MAX / 2, 0, Z_MAX / 2, Z_MAX)):
        body.append(f'<circle cx="{lx + 8 + k * 22}" cy="186" r="7" fill="{diverging(value)}"/>')
    body.append(text(lx, 212, "lower", size=10.5, fill=INK_2))
    body.append(text(lx + 104, 212, "higher", size=10.5, anchor="end", fill=INK_2))
    body.append(text(lx, 244, "region to gene: thicker", size=11.5))
    body.append(text(lx, 260, "and brighter when the", size=11.5))
    body.append(text(lx, 276, "link is stronger", size=11.5))
    body.append(simulated_label(width, height))
    return svg(
        width, height,
        "Mock eRegulon network",
        "Two factors, TF1 in purple and TF2 in orange, each linked to six regions drawn as grey "
        "diamonds, one region shared by both. Each region is linked to one or two target genes "
        "drawn as circles. The genes of TF1 are red, higher in the chosen cell type; those of "
        "TF2 are mostly blue, lower there. Region-to-gene links are thicker and brighter when "
        "they are stronger.",
        body,
    )


def perturbation_mock() -> str:
    width, height = 720, 330
    body: list[str] = [arrow_marker("arrow13", INK_2)]
    cols = (40, 150, 260)
    for x, title in zip(cols, ("knock-out", "round 1", "round 2")):
        body.append(text(x + 40, 34, title, size=12.5, anchor="middle", weight=600))

    def node(x: float, y: float, label: str, fill: str, change: str = "") -> None:
        body.append(f'<rect x="{x}" y="{y}" width="80" height="34" rx="17" fill="{fill}"/>')
        ink = SURFACE if fill not in (NEUTRAL_FILL, SURFACE) else INK
        body.append(text(x + 40, y + 22, label + change, size=12, anchor="middle", weight=600,
                         fill=ink))

    def arrow(x1: float, y1: float, x2: float, y2: float) -> None:
        body.append(f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{INK_2}" stroke-width="1.5" '
                    'marker-end="url(#arrow13)"/>')

    node(cols[0], 130, "TF1 = 0", INK_2)
    node(cols[1], 80, "geneA", diverging(-2.0), " ↓")
    node(cols[1], 180, "TF2", diverging(-1.6), " ↓")
    node(cols[2], 130, "geneB", diverging(-1.8), " ↓")
    node(cols[2], 230, "geneC", diverging(1.8), " ↑")
    arrow(120, 140, 148, 104)
    arrow(120, 154, 148, 190)
    arrow(230, 190, 258, 156)
    arrow(230, 204, 258, 240)
    body.append(text(40, 286, "Each arrow is a gene's model: when its factors", size=11, fill=INK_2))
    body.append(text(40, 302, "change, the model predicts how it changes.", size=11, fill=INK_2))

    left, right, top, bottom = 430, 690, 50, 250
    axis_frame(body, left, right, top, bottom, "round of spreading", "log2 fold change")

    def px(r: float) -> float:
        return left + 15 + r / 5 * (right - left - 30)

    def py(v: float) -> float:
        return top + (1.5 - v) / 3.5 * (bottom - top)

    body.append(f'<path d="M{left} {py(0):.1f} H{right}" stroke="{INK}" stroke-width="1"/>')
    body.append(text(left - 6, py(0) + 4, "0", size=10.5, anchor="end", fill=INK_2))
    series = (("geneA", (0, -1.7, -1.7, -1.7, -1.7, -1.7), SERIES[0]),
              ("geneB", (0, 0, -1.2, -1.3, -1.3, -1.3), TF_COLOR),
              ("geneC", (0, 0, 0.9, 1.0, 1.0, 1.0), SERIES[1]))
    for name, values, color in series:
        body.append('<path d="M' + " L".join(f"{px(r):.1f},{py(v):.1f}" for r, v in enumerate(values))
                    + f'" fill="none" stroke="{color}" stroke-width="2.2"/>')
        for r, v in enumerate(values):
            body.append(f'<circle cx="{px(r):.1f}" cy="{py(v):.1f}" r="3.2" fill="{color}"/>')
        body.append(text(px(5) - 4, py(values[-1]) - 8, name, size=11.5, anchor="end",
                         weight=600, fill=color, halo=True))
    for r in range(6):
        body.append(text(px(r), bottom + 16, str(r), size=10.5, anchor="middle", fill=INK_2))
    body.append(text((left + right) / 2, 30, "in one cell type", size=12, anchor="middle",
                     weight=600))
    body.append(simulated_label(width, height))
    return svg(
        width, height,
        "Mock knock-out simulation",
        "Left, a knock-out spreading through gene models: TF1 is set to 0; in round 1 its "
        "targets geneA and TF2 fall; in round 2, through TF2's model, geneB falls and geneC "
        "rises. Right, a mock plot of log2 fold change against round of spreading in one cell "
        "type: geneA drops in round 1, geneB drops and geneC rises in round 2, and all three "
        "stay level afterwards.",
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
    "fig-6-1-qc-scatter.svg": qc_scatter,
    "fig-6-2-fragment-lengths.svg": fragment_lengths,
    "fig-6-3-violins-rna.svg": lambda: qc_violins(0),
    "fig-6-4-rna-mt.svg": rna_mt_scatter,
    "fig-6-5-thresholds-rna.svg": lambda: threshold_histograms(0),
    "fig-6-6-pca.svg": pca_qc,
    "fig-6-7-junk-umap.svg": junk_umap,
    "fig-6-8-violins-atac.svg": lambda: qc_violins(1),
    "fig-6-9-tss-profile.svg": tss_profile,
    "fig-6-10-thresholds-atac.svg": lambda: threshold_histograms(1),
    "fig-6-11-rna-vs-atac.svg": joint_counts,
    "fig-7-1-wnn.svg": wnn_schematic,
    "fig-7-2-depth-cor.svg": depth_cor_mock,
    "fig-7-3-three-umaps.svg": three_umaps,
    "fig-7-4-clustree.svg": clustree_mock,
    "fig-7-5-dot-plot.svg": dot_plot_mock,
    "fig-7-6-marker-umaps.svg": marker_umaps,
    "fig-7-7-stacked-violins.svg": stacked_violins,
    "fig-7-8-coverage.svg": coverage_mock,
    "fig-7-9-annotated-umap.svg": annotated_umap,
    "fig-8-1-pseudobulk.svg": pseudobulk_schematic,
    "fig-8-2-volcano.svg": volcano_mock,
    "fig-8-3-links.svg": links_mock,
    "fig-8-4-motif-activity.svg": motif_umaps,
    "fig-8-5-trajectory.svg": trajectory_mock,
    "fig-8-6-phase-portrait.svg": phase_portrait_mock,
    "fig-8-7-cellchat.svg": cellchat_mock,
    "fig-8-8-upset.svg": upset_mock,
    "fig-9-1-handoff.svg": handoff_map,
    "fig-9-2-anndata.svg": anndata_anatomy,
    "fig-10-1-topics.svg": topics_schematic,
    "fig-10-2-consensus.svg": consensus_schematic,
    "fig-10-3-model-selection.svg": model_selection_mock,
    "fig-10-4-cell-topic.svg": cell_topic_heatmap_mock,
    "fig-11-1-motif-database.svg": motif_db_schematic,
    "fig-11-2-recovery-curve.svg": recovery_curve_mock,
    "fig-11-3-dem.svg": dem_mock,
    "fig-12-1-evidence.svg": evidence_schematic,
    "fig-12-2-workflow.svg": scenicplus_workflow,
    "fig-12-3-gsea.svg": gsea_mock,
    "fig-13-1-auc-umap.svg": auc_umap_mock,
    "fig-13-2-rss.svg": rss_mock,
    "fig-13-3-dotplot.svg": dotplot_mock,
    "fig-13-4-network.svg": network_mock,
    "fig-13-5-perturbation.svg": perturbation_mock,
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, build in FIGURES.items():
        (OUT_DIR / name).write_text(build(), encoding="utf-8")


if __name__ == "__main__":
    main()
