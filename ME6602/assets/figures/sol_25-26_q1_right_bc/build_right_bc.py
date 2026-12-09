import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))


def extract_body(svg_path: str) -> str:
    with open(svg_path, "r", encoding="utf-8") as f:
        text = f.read()
    text = re.sub(r"<style>.*?</style>", "", text, flags=re.S)
    m = re.search(r"<svg[^>]*>(.*)</svg>", text, flags=re.S)
    assert m, f"Invalid SVG: {svg_path}"
    return m.group(1).strip()


def write_components() -> None:
    comp = os.path.join(HERE, "components")
    os.makedirs(comp, exist_ok=True)

    # Remove legacy 2-panel component files if present
    for old in ("before_elim.svg", "after_elim.svg"):
        p = os.path.join(comp, old)
        if os.path.exists(p):
            os.remove(p)

    # True square 5x5 grid: i=0..4, j=0..4, step=44 pt
    # Origin (0,0) at (42, 212), top-right (4,4) at (218, 36)
    x0, y0, step = 42.0, 212.0, 44.0

    def pt(i, j):
        return (x0 + i * step, y0 - j * step)

    elems = []
    # Interior dashed/light gridlines
    for k in range(1, 4):
        p1, p2 = pt(k, 0), pt(k, 4)
        elems.append(f'<line x1="{p1[0]:.1f}" y1="{p1[1]:.1f}" x2="{p2[0]:.1f}" y2="{p2[1]:.1f}" stroke="#cbd5e1" stroke-width="0.8"/>')
        p3, p4 = pt(0, k), pt(4, k)
        elems.append(f'<line x1="{p3[0]:.1f}" y1="{p3[1]:.1f}" x2="{p4[0]:.1f}" y2="{p4[1]:.1f}" stroke="#cbd5e1" stroke-width="0.8"/>')

    # Outer square boundary (true square)
    tl, br = pt(0, 4), pt(4, 0)
    elems.append(f'<rect x="{tl[0]:.1f}" y="{tl[1]:.1f}" width="{4 * step:.1f}" height="{4 * step:.1f}" fill="none" stroke="#111827" stroke-width="1.4"/>')

    # Insulation hatch along right wall i=4
    rx = pt(4, 0)[0]
    for k in range(16):
        hy = tl[1] + 5 + k * 11
        if hy <= br[1] - 3:
            elems.append(f'<line x1="{rx:.1f}" y1="{hy:.1f}" x2="{rx + 6:.1f}" y2="{hy - 5:.1f}" stroke="#64748b" stroke-width="0.75"/>')

    # Boundary temperature labels directly on edges
    elems.append(f'<text x="{pt(2, 4)[0]:.1f}" y="{tl[1] - 9:.1f}" font-size="9" text-anchor="middle" fill="#111827">0°C</text>')
    elems.append(f'<text x="{pt(2, 0)[0]:.1f}" y="{br[1] + 16:.1f}" font-size="9" text-anchor="middle" fill="#111827">200°C</text>')
    elems.append(f'<text x="{tl[0] - 10:.1f}" y="{pt(0, 2)[1] + 3:.1f}" font-size="9" text-anchor="end" fill="#111827">5°C</text>')
    elems.append(f'<text x="{rx + 12:.1f}" y="{tl[1] + 10:.1f}" font-size="8.5" fill="#475569">∂T/∂x = 0</text>')

    # Eliminated 4-point stencil at (3,2) in ONE accent color (#1d4ed8)
    c = pt(3, 2)
    l_nb, d_nb, u_nb, r_nb = pt(2, 2), pt(3, 1), pt(3, 3), pt(4, 2)
    for nb in (l_nb, d_nb, u_nb):
        elems.append(f'<line x1="{c[0]:.1f}" y1="{c[1]:.1f}" x2="{nb[0]:.1f}" y2="{nb[1]:.1f}" stroke="#1d4ed8" stroke-width="1.6"/>')
    # Dotted stub to eliminated boundary node (4,2)
    elems.append(f'<line x1="{c[0]:.1f}" y1="{c[1]:.1f}" x2="{r_nb[0]:.1f}" y2="{r_nb[1]:.1f}" stroke="#94a3b8" stroke-width="1.0" stroke-dasharray="3,2.5"/>')

    # Stencil weights (all in one accent color, clean 1/4 and 3/8)
    elems.append(f'<text x="{(c[0] + l_nb[0]) / 2:.1f}" y="{c[1] - 6:.1f}" font-size="8.5" font-weight="700" text-anchor="middle" fill="#1d4ed8">1/4</text>')
    elems.append(f'<text x="{c[0] + 7:.1f}" y="{(c[1] + u_nb[1]) / 2 + 3:.1f}" font-size="8.5" font-weight="700" fill="#1d4ed8">3/8</text>')
    elems.append(f'<text x="{c[0] + 7:.1f}" y="{(c[1] + d_nb[1]) / 2 + 3:.1f}" font-size="8.5" font-weight="700" fill="#1d4ed8">3/8</text>')

    # 9 unknown interior nodes
    for i in range(1, 4):
        for j in range(1, 4):
            px, py = pt(i, j)
            is_c = (i == 3 and j == 2)
            col = "#1d4ed8" if is_c else "#111827"
            r = "3.6" if is_c else "2.9"
            elems.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{r}" fill="{col}"/>')

    # Label only corner indices (1,1), (3,3) and stencil center (3,2)
    p11, p33 = pt(1, 1), pt(3, 3)
    elems.append(f'<text x="{p11[0] - 5:.1f}" y="{p11[1] + 13:.1f}" font-size="8" text-anchor="middle" fill="#64748b">(1,1)</text>')
    elems.append(f'<text x="{p33[0] - 12:.1f}" y="{p33[1] - 7:.1f}" font-size="8" text-anchor="middle" fill="#64748b">(3,3)</text>')
    elems.append(f'<text x="{c[0] - 13:.1f}" y="{c[1] + 13:.1f}" font-size="8" font-weight="700" text-anchor="middle" fill="#1d4ed8">(3,2)</text>')

    # i=4 hollow circles along insulated wall
    for j in range(1, 4):
        px, py = pt(4, j)
        elems.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3.4" fill="#ffffff" stroke="#111827" stroke-width="1.2"/>')

    # Clean single formula callout aligned horizontally with fraction bar next to (4,2)
    fx, fy = rx + 12, pt(4, 2)[1]
    elems.append(f'<text x="{fx:.1f}" y="{fy + 3:.1f}" font-size="8.5" fill="#111827">T(4,j) =</text>')
    elems.append(f'<text x="{fx + 74:.1f}" y="{fy - 4:.1f}" font-size="8.5" text-anchor="middle" fill="#111827">4T(3,j) − T(2,j)</text>')
    elems.append(f'<line x1="{fx + 35:.1f}" y1="{fy:.1f}" x2="{fx + 113:.1f}" y2="{fy:.1f}" stroke="#111827" stroke-width="0.85"/>')
    elems.append(f'<text x="{fx + 74:.1f}" y="{fy + 11:.1f}" font-size="8.5" text-anchor="middle" fill="#111827">3</text>')

    # Clean x, y axis labels at corners
    elems.append(f'<text x="{br[0] + 6:.1f}" y="{br[1] + 4:.1f}" font-size="8.5" font-style="italic" fill="#475569">x</text>')
    elems.append(f'<text x="{tl[0]:.1f}" y="{tl[1] - 9:.1f}" font-size="8.5" font-style="italic" text-anchor="middle" fill="#475569">y</text>')

    grid_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="356pt" height="244pt" viewBox="0 0 356 244">
  <style>text {{ font-family: Arial, "Microsoft YaHei", sans-serif; }}</style>
  {"".join(elems)}
</svg>
'''
    with open(os.path.join(comp, "insulated_grid.svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(grid_svg)


def build() -> None:
    write_components()
    body = extract_body(os.path.join(HERE, "components", "insulated_grid.svg"))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="356pt" height="244pt" viewBox="0 0 356 244">
  <style>text {{ font-family: Arial, "Microsoft YaHei", sans-serif; }}</style>
  <g id="insulated-grid">
{body}
  </g>
</svg>
'''
    out = os.path.join(HERE, "sol_25-26_q1_right_bc.svg")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    print("Built", out)


if __name__ == "__main__":
    build()
