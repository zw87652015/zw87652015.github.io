import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))

STYLE = '<style>text { font-family: Arial, "Microsoft YaHei", sans-serif; }</style>'


def write_svg(name: str, w: int, h: int, body: str) -> str:
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}pt" height="{h}pt" viewBox="0 0 {w} {h}">\n'
        f"  {STYLE}\n"
        f"{body}\n"
        f"</svg>\n"
    )
    out = os.path.join(HERE, name)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    return out


# ---------------------------------------------------------------------------
# Type 1: 4x4 interval 2D square plate with insulated right boundary
# ---------------------------------------------------------------------------
def build_t1(name: str, span: str, top: str, left: str, bottom: str) -> str:
    w, h = 286, 236
    x0, y0, step = 52.0, 198.0, 40.0
    side = 4 * step

    def pt(i, j):
        return (x0 + i * step, y0 - j * step)

    el = []
    # Axes extending slightly past square
    el.append(f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x0 + side + 28:.1f}" y2="{y0:.1f}" stroke="#475569" stroke-width="1.0"/>')
    el.append(f'<polygon points="{x0 + side + 26:.1f},{y0 - 2.5:.1f} {x0 + side + 33:.1f},{y0:.1f} {x0 + side + 26:.1f},{y0 + 2.5:.1f}" fill="#475569"/>')
    el.append(f'<text x="{x0 + side + 38:.1f}" y="{y0 + 3.2:.1f}" font-size="9" font-style="italic" fill="#111827">x</text>')

    el.append(f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x0:.1f}" y2="{y0 - side - 20:.1f}" stroke="#475569" stroke-width="1.0"/>')
    el.append(f'<polygon points="{x0 - 2.5:.1f},{y0 - side - 18:.1f} {x0:.1f},{y0 - side - 25:.1f} {x0 + 2.5:.1f},{y0 - side - 18:.1f}" fill="#475569"/>')
    el.append(f'<text x="{x0:.1f}" y="{y0 - side - 29:.1f}" font-size="9" font-style="italic" text-anchor="middle" fill="#111827">y</text>')

    # Interior gridlines
    for k in range(1, 4):
        p1, p2 = pt(k, 0), pt(k, 4)
        el.append(f'<line x1="{p1[0]:.1f}" y1="{p1[1]:.1f}" x2="{p2[0]:.1f}" y2="{p2[1]:.1f}" stroke="#cbd5e1" stroke-width="0.85" stroke-dasharray="3,2.5"/>')
        p3, p4 = pt(0, k), pt(4, k)
        el.append(f'<line x1="{p3[0]:.1f}" y1="{p3[1]:.1f}" x2="{p4[0]:.1f}" y2="{p4[1]:.1f}" stroke="#cbd5e1" stroke-width="0.85" stroke-dasharray="3,2.5"/>')

    # Square plate boundary
    tl, br = pt(0, 4), pt(4, 0)
    el.append(f'<rect x="{tl[0]:.1f}" y="{tl[1]:.1f}" width="{side:.1f}" height="{side:.1f}" fill="none" stroke="#111827" stroke-width="1.4"/>')

    # Insulation hatch along right wall
    rx = br[0]
    for k in range(15):
        hy = tl[1] + 5 + k * 10.5
        if hy <= br[1] - 3:
            el.append(f'<line x1="{rx:.1f}" y1="{hy:.1f}" x2="{rx + 5.5:.1f}" y2="{hy - 4.5:.1f}" stroke="#64748b" stroke-width="0.75"/>')

    # Origin & span labels
    el.append(f'<text x="{x0 - 8:.1f}" y="{y0 + 11:.1f}" font-size="8.5" text-anchor="end" fill="#475569">0</text>')
    el.append(f'<text x="{br[0]:.1f}" y="{y0 + 14:.1f}" font-size="8.5" text-anchor="middle" fill="#475569">{span}</text>')
    el.append(f'<text x="{x0 - 8:.1f}" y="{tl[1] + 3:.1f}" font-size="8.5" text-anchor="end" fill="#475569">{span}</text>')

    # Boundary conditions
    el.append(f'<text x="{pt(2, 4)[0]:.1f}" y="{tl[1] - 9:.1f}" font-size="9" font-weight="700" text-anchor="middle" fill="#111827">{top}</text>')
    el.append(f'<text x="{pt(2, 0)[0]:.1f}" y="{br[1] + 16:.1f}" font-size="9" font-weight="700" text-anchor="middle" fill="#111827">{bottom}</text>')
    el.append(f'<text x="{tl[0] - 10:.1f}" y="{pt(0, 2)[1] + 3:.1f}" font-size="9" font-weight="700" text-anchor="end" fill="#111827">{left}</text>')
    el.append(f'<text x="{rx + 12:.1f}" y="{pt(4, 2)[1] + 3:.1f}" font-size="9" fill="#111827">∂T/∂x = 0</text>')

    # 9 interior nodes with (i,j) labels
    for i in range(1, 4):
        for j in range(1, 4):
            px, py = pt(i, j)
            el.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="2.8" fill="#111827"/>')
            el.append(f'<text x="{px:.1f}" y="{py - 6.5:.1f}" font-size="8" text-anchor="middle" fill="#334155">({i},{j})</text>')

    return write_svg(name, w, h, "  " + "\n  ".join(el))


# ---------------------------------------------------------------------------
# Type 3: 10x10 coordinate grid with 1 or 2 linear triangular elements
# ---------------------------------------------------------------------------
def build_t3(
    name: str,
    span: float,
    vertices: dict,
    edges: list,
    v_labels: dict,
    extra_pts: dict,
) -> str:
    w, h = 264, 240
    ox, oy, side = 40.0, 210.0, 180.0
    step = side / 10.0

    def to_xy(p):
        return (ox + (p[0] / span) * side, oy - (p[1] / span) * side)

    el = []
    # 10x10 crisp gridlines
    for k in range(11):
        gx = ox + k * step
        gy = oy - k * step
        sw = "0.95" if k in (0, 10) else "0.65"
        col = "#94a3b8" if k in (0, 10) else "#cbd5e1"
        el.append(f'<line x1="{gx:.1f}" y1="{oy:.1f}" x2="{gx:.1f}" y2="{oy - side:.1f}" stroke="{col}" stroke-width="{sw}"/>')
        el.append(f'<line x1="{ox:.1f}" y1="{gy:.1f}" x2="{ox + side:.1f}" y2="{gy:.1f}" stroke="{col}" stroke-width="{sw}"/>')

    # Axes
    el.append(f'<line x1="{ox:.1f}" y1="{oy:.1f}" x2="{ox + side + 20:.1f}" y2="{oy:.1f}" stroke="#334155" stroke-width="1.05"/>')
    el.append(f'<polygon points="{ox + side + 18:.1f},{oy - 2.4:.1f} {ox + side + 24:.1f},{oy:.1f} {ox + side + 18:.1f},{oy + 2.4:.1f}" fill="#334155"/>')
    el.append(f'<text x="{ox + side + 28:.1f}" y="{oy + 3.2:.1f}" font-size="9" font-style="italic" fill="#111827">x</text>')

    el.append(f'<line x1="{ox:.1f}" y1="{oy:.1f}" x2="{ox:.1f}" y2="{oy - side - 16:.1f}" stroke="#334155" stroke-width="1.05"/>')
    el.append(f'<polygon points="{ox - 2.4:.1f},{oy - side - 14:.1f} {ox:.1f},{oy - side - 20:.1f} {ox + 2.4:.1f},{oy - side - 14:.1f}" fill="#334155"/>')
    el.append(f'<text x="{ox:.1f}" y="{oy - side - 24:.1f}" font-size="9" font-style="italic" text-anchor="middle" fill="#111827">y</text>')

    # Tick labels every 2 grid cells (0, 0.2, ..., 1.0 or 0, 0.4, ..., 2.0)
    for k in range(0, 11, 2):
        val = span * k / 10.0
        lbl = f"{val:g}"
        gx = ox + k * step
        gy = oy - k * step
        el.append(f'<text x="{gx:.1f}" y="{oy + 13:.1f}" font-size="8" text-anchor="middle" fill="#475569">{lbl}</text>')
        if k > 0:
            el.append(f'<text x="{ox - 6:.1f}" y="{gy + 3:.1f}" font-size="8" text-anchor="end" fill="#475569">{lbl}</text>')

    # Element edges
    for a, b in edges:
        pa, pb = to_xy(vertices[a]), to_xy(vertices[b])
        el.append(f'<line x1="{pa[0]:.1f}" y1="{pa[1]:.1f}" x2="{pb[0]:.1f}" y2="{pb[1]:.1f}" stroke="#111827" stroke-width="1.6"/>')

    # Vertices
    for vid, pos in vertices.items():
        px, py = to_xy(pos)
        el.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3.4" fill="#111827"/>')
        dx, dy, anchor, text = v_labels[vid]
        el.append(f'<text x="{px + dx:.1f}" y="{py + dy:.1f}" font-size="8.5" font-weight="700" text-anchor="{anchor}" fill="#111827">{text}</text>')

    # Interior query points A, B
    for pid, (pos, dx, dy, anchor) in extra_pts.items():
        px, py = to_xy(pos)
        el.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3.2" fill="#1d4ed8"/>')
        el.append(f'<text x="{px + dx:.1f}" y="{py + dy:.1f}" font-size="8.5" font-weight="700" text-anchor="{anchor}" fill="#1d4ed8">{pid}</text>')

    return write_svg(name, w, h, "  " + "\n  ".join(el))


# ---------------------------------------------------------------------------
# Type 5: 5x5 Potts spin lattice with explicit dash circle & square
# ---------------------------------------------------------------------------
def spin_glyph(cx: float, cy: float, kind: str) -> str:
    if kind == "T":
        return f'<polygon points="{cx:.1f},{cy - 5.6:.1f} {cx - 5.4:.1f},{cy + 4.6:.1f} {cx + 5.4:.1f},{cy + 4.6:.1f}" fill="#111827" stroke="#111827" stroke-width="0.7"/>'
    if kind == "O":
        return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="5.1" fill="#ffffff" stroke="#111827" stroke-width="1.3"/>'
    return f'<rect x="{cx - 4.8:.1f}" y="{cy - 4.8:.1f}" width="9.6" height="9.6" fill="#ffffff" stroke="#111827" stroke-width="1.3"/>'


def dashed_circle_paths(cx: float, cy: float, r: float, n: int = 12, frac: float = 0.56) -> str:
    out = []
    step = 2.0 * math.pi / n
    for k in range(n):
        a0 = k * step
        a1 = a0 + step * frac
        x0, y0 = cx + r * math.cos(a0), cy + r * math.sin(a0)
        x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
        out.append(f'<path d="M {x0:.2f} {y0:.2f} A {r:.1f} {r:.1f} 0 0 1 {x1:.2f} {y1:.2f}" fill="none" stroke="#1d4ed8" stroke-width="1.25"/>')
    return "\n  ".join(out)


def dashed_rect_paths(cx: float, cy: float, half: float, segs: int = 4, frac: float = 0.58) -> str:
    corners = [
        (cx - half, cy - half),
        (cx + half, cy - half),
        (cx + half, cy + half),
        (cx - half, cy + half),
    ]
    out = []
    for idx in range(4):
        p0, p1 = corners[idx], corners[(idx + 1) % 4]
        for k in range(segs):
            t0 = (k + (1.0 - frac) * 0.5) / segs
            t1 = t0 + frac / segs
            x0 = p0[0] + (p1[0] - p0[0]) * t0
            y0 = p0[1] + (p1[1] - p0[1]) * t0
            x1 = p0[0] + (p1[0] - p0[0]) * t1
            y1 = p0[1] + (p1[1] - p0[1]) * t1
            out.append(f'<line x1="{x0:.2f}" y1="{y0:.2f}" x2="{x1:.2f}" y2="{y1:.2f}" stroke="#1d4ed8" stroke-width="1.25"/>')
    return "\n  ".join(out)


def build_t5(name: str, grid: list, circle_rc: tuple, square_rc: tuple) -> str:
    w, h = 236, 224
    x0, y0, step = 42.0, 32.0, 38.0
    el = []

    # Row / column index headers (1..5) for effortless reading
    for idx in range(5):
        cx = x0 + idx * step
        cy = y0 + idx * step
        el.append(f'<text x="{cx:.1f}" y="{y0 - 17:.1f}" font-size="8" text-anchor="middle" fill="#64748b">{idx + 1}</text>')
        el.append(f'<text x="{x0 - 20:.1f}" y="{cy + 3:.1f}" font-size="8" text-anchor="end" fill="#64748b">{idx + 1}</text>')

    # Lattice bond lines
    for i in range(5):
        y = y0 + i * step
        x = x0 + i * step
        el.append(f'<line x1="{x0:.1f}" y1="{y:.1f}" x2="{x0 + 4 * step:.1f}" y2="{y:.1f}" stroke="#94a3b8" stroke-width="0.9"/>')
        el.append(f'<line x1="{x:.1f}" y1="{y0:.1f}" x2="{x:.1f}" y2="{y0 + 4 * step:.1f}" stroke="#94a3b8" stroke-width="0.9"/>')

    # Spin glyphs
    for r in range(5):
        for c in range(5):
            cx = x0 + c * step
            cy = y0 + r * step
            el.append(spin_glyph(cx, cy, grid[r][c]))

    # Dashed circle & dashed square markers (1-indexed r, c)
    cr, cc = circle_rc
    el.append(dashed_circle_paths(x0 + (cc - 1) * step, y0 + (cr - 1) * step, 13.5))
    sr, sc = square_rc
    el.append(dashed_rect_paths(x0 + (sc - 1) * step, y0 + (sr - 1) * step, 13.5))

    return write_svg(name, w, h, "  " + "\n  ".join(el))


# ---------------------------------------------------------------------------
# Type 7: Two adjacent cells I & II with 5 atoms each and dashed curved arrows
# ---------------------------------------------------------------------------
def curved_dashed_arrow(p0: tuple, p1: tuple, ctrl: tuple, r_start: float, r_end: float) -> str:
    """Quadratic Bezier from p0 to p1 trimmed at circle radii, drawn with explicit dashes + arrowhead."""
    # Sample curve densely and trim endpoints
    pts = []
    steps = 60
    for k in range(steps + 1):
        t = k / steps
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * ctrl[0] + t ** 2 * p1[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * ctrl[1] + t ** 2 * p1[1]
        pts.append((x, y))

    # Find first index outside r_start from p0 and last outside r_end from p1
    i0 = 0
    for idx, (x, y) in enumerate(pts):
        if math.hypot(x - p0[0], y - p0[1]) >= r_start:
            i0 = idx
            break
    i1 = len(pts) - 1
    for idx in range(len(pts) - 1, -1, -1):
        if math.hypot(pts[idx][0] - p1[0], pts[idx][1] - p1[1]) >= r_end:
            i1 = idx
            break
    seg = pts[i0 : i1 + 1]
    if len(seg) < 4:
        return ""

    # Compute cumulative arc length for explicit dashes
    cum = [0.0]
    for k in range(1, len(seg)):
        cum.append(cum[-1] + math.hypot(seg[k][0] - seg[k - 1][0], seg[k][1] - seg[k - 1][1]))
    total = cum[-1]

    def interp(s):
        for k in range(1, len(cum)):
            if cum[k] >= s:
                u = (s - cum[k - 1]) / max(1e-6, cum[k] - cum[k - 1])
                return (
                    seg[k - 1][0] + u * (seg[k][0] - seg[k - 1][0]),
                    seg[k - 1][1] + u * (seg[k][1] - seg[k - 1][1]),
                )
        return seg[-1]

    out = []
    dash_len, gap_len = 4.2, 3.0
    s = 0.0
    end_s = max(0.0, total - 4.5)
    while s < end_s:
        a = interp(s)
        b = interp(min(end_s, s + dash_len))
        out.append(f'<line x1="{a[0]:.2f}" y1="{a[1]:.2f}" x2="{b[0]:.2f}" y2="{b[1]:.2f}" stroke="#1d4ed8" stroke-width="1.15"/>')
        s += dash_len + gap_len

    # Arrowhead at seg[-1] tangent
    tip = seg[-1]
    prev = interp(max(0.0, total - 6.0))
    ang = math.atan2(tip[1] - prev[1], tip[0] - prev[0])
    alen, awid = 6.2, 2.6
    bx, by = tip[0] - alen * math.cos(ang), tip[1] - alen * math.sin(ang)
    lx, ly = bx - awid * math.sin(ang), by + awid * math.cos(ang)
    rx, ry = bx + awid * math.sin(ang), by - awid * math.cos(ang)
    out.append(f'<polygon points="{tip[0]:.2f},{tip[1]:.2f} {lx:.2f},{ly:.2f} {rx:.2f},{ry:.2f}" fill="#1d4ed8"/>')
    return "\n  ".join(out)


def build_t7(name: str, cell1: list, cell2: list) -> str:
    w, h = 340, 168
    bx, by, cw, ch = 16.0, 26.0, 154.0, 128.0
    el = []

    # Two adjacent square-ish cells
    el.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{2 * cw:.1f}" height="{ch:.1f}" fill="none" stroke="#111827" stroke-width="1.35"/>')
    el.append(f'<line x1="{bx + cw:.1f}" y1="{by:.1f}" x2="{bx + cw:.1f}" y2="{by + ch:.1f}" stroke="#111827" stroke-width="1.35"/>')

    # Cell labels in calm neutral gray in the center of each cell
    el.append(f'<text x="{bx + cw * 0.52:.1f}" y="{by + ch * 0.50:.1f}" font-size="16" font-weight="700" text-anchor="middle" fill="#cbd5e1">I</text>')
    el.append(f'<text x="{bx + cw * 1.52:.1f}" y="{by + ch * 0.50:.1f}" font-size="16" font-weight="700" text-anchor="middle" fill="#cbd5e1">II</text>')

    # Relative positions for the 5 atoms inside a cell (matching U-shaped flow)
    rel_pos = [
        (36.0, 30.0),   # 0: top-left (head)
        (24.0, 76.0),   # 1: mid-left
        (58.0, 106.0),  # 2: bottom-mid
        (114.0, 96.0),  # 3: bottom-right
        (124.0, 40.0),  # 4: top-right (tail)
    ]
    # Control point offsets for smooth outward bends between consecutive atoms
    ctrl_rel = [
        (20.0, 52.0),   # 0 -> 1
        (30.0, 102.0),  # 1 -> 2
        (88.0, 118.0),  # 2 -> 3
        (136.0, 68.0),  # 3 -> 4
    ]

    r_atom = 11.5
    for c_idx, atoms in enumerate((cell1, cell2)):
        ox = bx + c_idx * cw
        pts = [(ox + rx, by + ry) for rx, ry in rel_pos]
        # Entry arrow from above top edge into first atom
        entry_start = (pts[0][0] - 4.0, by - 18.0)
        entry_ctrl = (pts[0][0] - 4.0, by - 4.0)
        el.append(curved_dashed_arrow(entry_start, pts[0], entry_ctrl, 0.0, r_atom + 2.0))

        # Arrows between atoms
        for k in range(4):
            ctrl = (ox + ctrl_rel[k][0], by + ctrl_rel[k][1])
            el.append(curved_dashed_arrow(pts[k], pts[k + 1], ctrl, r_atom + 1.5, r_atom + 2.0))

        # Atom circles & numbers
        for k, aid in enumerate(atoms):
            px, py = pts[k]
            el.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{r_atom:.1f}" fill="#ffffff" stroke="#111827" stroke-width="1.25"/>')
            el.append(f'<text x="{px:.1f}" y="{py + 3.2:.1f}" font-size="9" font-weight="700" text-anchor="middle" fill="#111827">{aid}</text>')

    return write_svg(name, w, h, "  " + "\n  ".join(el))


def build_all() -> list:
    built = []
    # Type 1
    built.append(build_t1("t1_ex.svg", "1", "0°C", "5°C", "200°C"))
    built.append(build_t1("t1_v1.svg", "1", "200°C", "10°C", "50°C"))
    built.append(build_t1("t1_v2.svg", "2", "0°C", "5°C", "200°C"))
    built.append(build_t1("t1_v3.svg", "1", "100°C", "75°C", "0°C"))

    # Type 3
    built.append(
        build_t3(
            "t3_ex.svg",
            1.0,
            {1: (0.2, 0.9), 2: (0.9, 0.5), 3: (0.1, 0.3)},
            [(1, 2), (2, 3), (3, 1)],
            {
                1: (10, -5, "start", "1 (U₁)"),
                2: (0, 15, "middle", "2 (U₂)"),
                3: (6, 14, "start", "3 (U₃)"),
            },
            {},
        )
    )
    built.append(
        build_t3(
            "t3_v1.svg",
            2.0,
            {1: (0.6, 1.6), 2: (1.6, 0.6), 3: (0.2, 0.8)},
            [(1, 2), (2, 3), (3, 1)],
            {
                1: (0, -9, "middle", "1 (T₁)"),
                2: (4, 15, "middle", "2 (T₂)"),
                3: (6, 14, "start", "3 (T₃)"),
            },
            {"A": ((0.6, 1.2), -9, 4, "end"), "B": ((1.2, 0.8), 0, -8, "middle")},
        )
    )
    built.append(
        build_t3(
            "t3_v2.svg",
            2.0,
            {1: (0.4, 1.0), 2: (1.6, 0.8), 3: (0.8, 0.2), 4: (0.6, 1.6)},
            [(1, 2), (2, 3), (3, 1), (1, 4), (4, 2)],
            {
                1: (-9, 4, "end", "1"),
                2: (9, 4, "start", "2"),
                3: (9, 6, "start", "3"),
                4: (8, -6, "start", "4"),
            },
            {"A": ((0.8, 0.6), 9, 3, "start"), "B": ((0.6, 1.2), 9, 3, "start")},
        )
    )
    built.append(
        build_t3(
            "t3_v3.svg",
            2.0,
            {1: (0.4, 1.0), 2: (1.8, 1.2), 3: (1.0, 0.4), 4: (1.0, 1.8)},
            [(1, 2), (2, 3), (3, 1), (1, 4), (4, 2)],
            {
                1: (-9, 4, "end", "1"),
                2: (8, 4, "start", "2"),
                3: (9, 6, "start", "3"),
                4: (8, -5, "start", "4"),
            },
            {"A": ((1.0, 0.8), -9, 4, "end"), "B": ((1.4, 1.4), -9, 4, "end")},
        )
    )

    # Type 5
    built.append(
        build_t5(
            "t5_ex.svg",
            [
                ["T", "T", "O", "T", "T"],
                ["S", "S", "T", "O", "T"],
                ["T", "T", "S", "T", "O"],
                ["O", "T", "T", "S", "T"],
                ["T", "S", "S", "S", "T"],
            ],
            circle_rc=(2, 1),
            square_rc=(4, 3),
        )
    )
    grid_v12 = [
        ["O", "T", "O", "T", "T"],
        ["T", "S", "T", "O", "O"],
        ["O", "T", "S", "T", "O"],
        ["O", "T", "O", "S", "T"],
        ["T", "S", "S", "S", "T"],
    ]
    built.append(build_t5("t5_v1.svg", grid_v12, circle_rc=(2, 5), square_rc=(3, 3)))
    built.append(build_t5("t5_v2.svg", grid_v12, circle_rc=(4, 4), square_rc=(3, 1)))
    built.append(
        build_t5(
            "t5_v3.svg",
            [
                ["O", "S", "O", "T", "O"],
                ["T", "S", "O", "T", "T"],
                ["O", "T", "S", "T", "O"],
                ["T", "O", "O", "T", "S"],
                ["T", "S", "S", "T", "T"],
            ],
            circle_rc=(1, 2),
            square_rc=(4, 3),
        )
    )

    # Type 7
    built.append(build_t7("t7_ex.svg", [7, 3, 5, 2, 1], [8, 10, 6, 4, 9]))
    built.append(build_t7("t7_v1.svg", [2, 5, 3, 1, 7], [4, 9, 10, 8, 6]))
    built.append(build_t7("t7_v2.svg", [1, 7, 3, 2, 5], [8, 6, 10, 4, 9]))
    built.append(build_t7("t7_v3.svg", [5, 2, 8, 10, 3], [4, 9, 1, 6, 7]))
    return built


if __name__ == "__main__":
    files = build_all()
    print(f"Built {len(files)} problem SVGs")
