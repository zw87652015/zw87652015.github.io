import os
import re
import math

HERE = os.path.dirname(os.path.abspath(__file__))


def extract_body(svg_path: str) -> str:
    with open(svg_path, "r", encoding="utf-8") as f:
        text = f.read()
    text = re.sub(r"<style>.*?</style>", "", text, flags=re.S)
    m = re.search(r"<svg[^>]*>(.*)</svg>", text, flags=re.S)
    assert m, f"Invalid SVG: {svg_path}"
    return m.group(1).strip()


def spin_glyph(cx, cy, s, color="#111827"):
    if s == -1:
        return f'<polygon points="{cx:.1f},{cy - 5.6:.1f} {cx - 5.4:.1f},{cy + 4.6:.1f} {cx + 5.4:.1f},{cy + 4.6:.1f}" fill="{color}" stroke="{color}" stroke-width="0.7"/>'
    if s == 0:
        return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="5.0" fill="#ffffff" stroke="{color}" stroke-width="1.3"/>'
    return f'<rect x="{cx - 4.8:.1f}" y="{cy - 4.8:.1f}" width="9.6" height="9.6" fill="#ffffff" stroke="{color}" stroke-width="1.3"/>'


def dashed_circle_paths(cx, cy, r, n=12, frac=0.55, stroke="#475569", sw=1.15):
    """Explicit arc dashes so dashes render identically in browsers, PDFs, and PyMuPDF."""
    out = []
    step = 2.0 * math.pi / n
    for k in range(n):
        a0 = k * step
        a1 = a0 + step * frac
        x0, y0 = cx + r * math.cos(a0), cy + r * math.sin(a0)
        x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
        out.append(f'<path d="M {x0:.2f} {y0:.2f} A {r:.1f} {r:.1f} 0 0 1 {x1:.2f} {y1:.2f}" fill="none" stroke="{stroke}" stroke-width="{sw}"/>')
    return "".join(out)


def dashed_rect_paths(cx, cy, half, segs_per_side=4, frac=0.58, stroke="#475569", sw=1.15):
    """Explicit segment dashes for an unmistakable dashed square across all renderers."""
    corners = [
        (cx - half, cy - half),
        (cx + half, cy - half),
        (cx + half, cy + half),
        (cx - half, cy + half),
    ]
    out = []
    for idx in range(4):
        p0, p1 = corners[idx], corners[(idx + 1) % 4]
        for k in range(segs_per_side):
            t0 = (k + (1.0 - frac) * 0.5) / segs_per_side
            t1 = t0 + frac / segs_per_side
            x0 = p0[0] + (p1[0] - p0[0]) * t0
            y0 = p0[1] + (p1[1] - p0[1]) * t0
            x1 = p0[0] + (p1[0] - p0[0]) * t1
            y1 = p0[1] + (p1[1] - p0[1]) * t1
            out.append(f'<line x1="{x0:.2f}" y1="{y0:.2f}" x2="{x1:.2f}" y2="{y1:.2f}" stroke="{stroke}" stroke-width="{sw}"/>')
    return "".join(out)


def dashed_line_paths(x0, y0, x1, y1, n=5, frac=0.55, stroke="#64748b", sw=1.05):
    out = []
    for k in range(n):
        t0 = k / n
        t1 = min(1.0, t0 + frac / n)
        ax, ay = x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0
        bx, by = x0 + (x1 - x0) * t1, y0 + (y1 - y0) * t1
        out.append(f'<line x1="{ax:.2f}" y1="{ay:.2f}" x2="{bx:.2f}" y2="{by:.2f}" stroke="{stroke}" stroke-width="{sw}"/>')
    return "".join(out)


def write_components() -> None:
    comp = os.path.join(HERE, "components")
    os.makedirs(comp, exist_ok=True)

    arm = 44.0
    elems = []

    # --- Left cross: dashed circle at (2,1), S=+1 (□) ---
    cx1, cy1 = 94.0, 72.0
    elems.append(f'<line x1="{cx1:.1f}" y1="{cy1:.1f}" x2="{cx1:.1f}" y2="{cy1 - arm:.1f}" stroke="#94a3b8" stroke-width="1.0"/>')
    elems.append(f'<line x1="{cx1:.1f}" y1="{cy1:.1f}" x2="{cx1:.1f}" y2="{cy1 + arm:.1f}" stroke="#94a3b8" stroke-width="1.0"/>')
    # Explicitly dashed PBC bond from circle edge to left neighbor (2,5)
    elems.append(dashed_line_paths(cx1 - 15.0, cy1, cx1 - arm + 6.0, cy1, n=4, frac=0.55, stroke="#64748b", sw=1.05))
    # Single matching bond to right neighbor (2,2) in bold accent blue
    elems.append(f'<line x1="{cx1:.1f}" y1="{cy1:.1f}" x2="{cx1 + arm:.1f}" y2="{cy1:.1f}" stroke="#1d4ed8" stroke-width="2.4"/>')

    # White disk behind center glyph so bonds stop cleanly at dashed circle boundary
    elems.append(f'<circle cx="{cx1:.1f}" cy="{cy1:.1f}" r="14.5" fill="#ffffff" stroke="none"/>')
    elems.append(dashed_circle_paths(cx1, cy1, 14.5, n=12, frac=0.55, stroke="#475569", sw=1.15))

    elems.append(spin_glyph(cx1, cy1, +1, "#1d4ed8"))
    elems.append(spin_glyph(cx1, cy1 - arm, -1, "#334155"))
    elems.append(spin_glyph(cx1, cy1 + arm, -1, "#334155"))
    elems.append(spin_glyph(cx1 - arm, cy1, -1, "#334155"))
    elems.append(spin_glyph(cx1 + arm, cy1, +1, "#1d4ed8"))

    elems.append(f'<text x="{cx1 - 15:.1f}" y="{cy1 - 16:.1f}" font-size="8.5" font-weight="700" text-anchor="end" fill="#111827">(2,1)</text>')
    elems.append(f'<text x="{cx1 - arm - 10:.1f}" y="{cy1 + 3:.1f}" font-size="8" text-anchor="end" fill="#475569">(2,5)</text>')
    elems.append(f'<text x="{cx1 - arm - 10:.1f}" y="{cy1 + 14:.1f}" font-size="8" text-anchor="end" fill="#64748b">PBC</text>')

    # Subtle vertical separator
    elems.append('<line x1="176" y1="22" x2="176" y2="124" stroke="#e2e8f0" stroke-width="0.9"/>')

    # --- Right cross: dashed square at (4,3), S=-1 (▲) ---
    cx2, cy2 = 256.0, 72.0
    elems.append(f'<line x1="{cx2:.1f}" y1="{cy2:.1f}" x2="{cx2:.1f}" y2="{cy2 - arm:.1f}" stroke="#94a3b8" stroke-width="1.0"/>')
    elems.append(f'<line x1="{cx2:.1f}" y1="{cy2:.1f}" x2="{cx2:.1f}" y2="{cy2 + arm:.1f}" stroke="#94a3b8" stroke-width="1.0"/>')
    elems.append(f'<line x1="{cx2:.1f}" y1="{cy2:.1f}" x2="{cx2 + arm:.1f}" y2="{cy2:.1f}" stroke="#94a3b8" stroke-width="1.0"/>')
    elems.append(f'<line x1="{cx2:.1f}" y1="{cy2:.1f}" x2="{cx2 - arm:.1f}" y2="{cy2:.1f}" stroke="#1d4ed8" stroke-width="2.4"/>')

    elems.append(f'<rect x="{cx2 - 14.5:.1f}" y="{cy2 - 14.5:.1f}" width="29" height="29" fill="#ffffff" stroke="none"/>')
    elems.append(dashed_rect_paths(cx2, cy2, 14.5, segs_per_side=4, frac=0.58, stroke="#475569", sw=1.15))

    elems.append(spin_glyph(cx2, cy2, -1, "#1d4ed8"))
    elems.append(spin_glyph(cx2, cy2 - arm, +1, "#334155"))
    elems.append(spin_glyph(cx2, cy2 + arm, +1, "#334155"))
    elems.append(spin_glyph(cx2 + arm, cy2, +1, "#334155"))
    elems.append(spin_glyph(cx2 - arm, cy2, -1, "#1d4ed8"))

    elems.append(f'<text x="{cx2 + 17:.1f}" y="{cy2 - 16:.1f}" font-size="8.5" font-weight="700" fill="#111827">(4,3)</text>')

    cross_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="340pt" height="144pt" viewBox="0 0 340 144">
  <style>text {{ font-family: Arial, "Microsoft YaHei", sans-serif; }}</style>
  {"".join(elems)}
</svg>
'''
    with open(os.path.join(comp, "potts_crosses.svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(cross_svg)


def build() -> None:
    write_components()
    body = extract_body(os.path.join(HERE, "components", "potts_crosses.svg"))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="340pt" height="144pt" viewBox="0 0 340 144">
  <style>text {{ font-family: Arial, "Microsoft YaHei", sans-serif; }}</style>
  <g id="potts-crosses">
{body}
  </g>
</svg>
'''
    out = os.path.join(HERE, "sol_25-26_q3b_potts.svg")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    print("Built", out)


if __name__ == "__main__":
    build()
