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

    old = os.path.join(comp, "centroid_interp.svg")
    if os.path.exists(old):
        os.remove(old)

    p1 = (0.2, 0.9)
    p2 = (0.9, 0.5)
    p3 = (0.1, 0.3)
    pc = ((p1[0] + p2[0] + p3[0]) / 3.0, (p1[1] + p2[1] + p3[1]) / 3.0)

    # Pure axes with ticks only (NO gridlines, NO fills, NO title, NO bottom sentence)
    ox, oy, side = 36.0, 206.0, 178.0

    def to_xy(p):
        return (ox + p[0] * side, oy - p[1] * side)

    v1, v2, v3, vc = to_xy(p1), to_xy(p2), to_xy(p3), to_xy(pc)

    ticks = []
    for k in range(6):
        val = k * 0.2
        gx = ox + val * side
        gy = oy - val * side
        ticks.append(f'<line x1="{gx:.1f}" y1="{oy:.1f}" x2="{gx:.1f}" y2="{oy + 3.5:.1f}" stroke="#475569" stroke-width="0.85"/>')
        ticks.append(f'<text x="{gx:.1f}" y="{oy + 14:.1f}" font-size="8" text-anchor="middle" fill="#64748b">{val:.1f}</text>')
        if k > 0:
            ticks.append(f'<line x1="{ox - 3.5:.1f}" y1="{gy:.1f}" x2="{ox:.1f}" y2="{gy:.1f}" stroke="#475569" stroke-width="0.85"/>')
            ticks.append(f'<text x="{ox - 6:.1f}" y="{gy + 3:.1f}" font-size="8" text-anchor="end" fill="#64748b">{val:.1f}</text>')

    # Sub-triangle C-2-3 centroid for single example label N₁ = A₁/A = 1/3
    c1 = ((vc[0] + v2[0] + v3[0]) / 3.0, (vc[1] + v2[1] + v3[1]) / 3.0)

    tri_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="268pt" height="232pt" viewBox="0 0 268 232">
  <style>text {{ font-family: Arial, "Microsoft YaHei", sans-serif; }}</style>

  <!-- Minimal x, y axes (ticks only) -->
  <line x1="{ox:.1f}" y1="{oy:.1f}" x2="{ox + side + 12:.1f}" y2="{oy:.1f}" stroke="#475569" stroke-width="0.95"/>
  <polygon points="{ox + side + 10:.1f},{oy - 2.3:.1f} {ox + side + 16:.1f},{oy:.1f} {ox + side + 10:.1f},{oy + 2.3:.1f}" fill="#475569"/>
  <text x="{ox + side + 20:.1f}" y="{oy + 3:.1f}" font-size="9" font-style="italic" fill="#111827">x</text>

  <line x1="{ox:.1f}" y1="{oy:.1f}" x2="{ox:.1f}" y2="{oy - side - 12:.1f}" stroke="#475569" stroke-width="0.95"/>
  <polygon points="{ox - 2.3:.1f},{oy - side - 10:.1f} {ox:.1f},{oy - side - 16:.1f} {ox + 2.3:.1f},{oy - side - 10:.1f}" fill="#475569"/>
  <text x="{ox:.1f}" y="{oy - side - 19:.1f}" font-size="9" font-style="italic" text-anchor="middle" fill="#111827">y</text>
  {"".join(ticks)}

  <!-- Pure line-art triangle -->
  <polygon points="{v1[0]:.1f},{v1[1]:.1f} {v2[0]:.1f},{v2[1]:.1f} {v3[0]:.1f},{v3[1]:.1f}" fill="none" stroke="#111827" stroke-width="1.5"/>

  <!-- Thin lines from centroid C to vertices -->
  <line x1="{vc[0]:.1f}" y1="{vc[1]:.1f}" x2="{v1[0]:.1f}" y2="{v1[1]:.1f}" stroke="#64748b" stroke-width="0.85" stroke-dasharray="3.5,2.5"/>
  <line x1="{vc[0]:.1f}" y1="{vc[1]:.1f}" x2="{v2[0]:.1f}" y2="{v2[1]:.1f}" stroke="#64748b" stroke-width="0.85" stroke-dasharray="3.5,2.5"/>
  <line x1="{vc[0]:.1f}" y1="{vc[1]:.1f}" x2="{v3[0]:.1f}" y2="{v3[1]:.1f}" stroke="#64748b" stroke-width="0.85" stroke-dasharray="3.5,2.5"/>

  <!-- Single example area-coordinate label in sub-triangle C-2-3 -->
  <text x="{c1[0] + 9:.1f}" y="{c1[1] - 1.5:.1f}" font-size="8.5" font-weight="700" text-anchor="middle" fill="#1d4ed8">N₁ = A₁/A = 1/3</text>

  <!-- Vertices (uniform ink, zero color clutter) -->
  <circle cx="{v1[0]:.1f}" cy="{v1[1]:.1f}" r="3.2" fill="#111827"/>
  <text x="{v1[0] + 7:.1f}" y="{v1[1] - 4:.1f}" font-size="8.5" font-weight="700" fill="#111827">1 (0.2, 0.9)</text>

  <circle cx="{v2[0]:.1f}" cy="{v2[1]:.1f}" r="3.2" fill="#111827"/>
  <text x="{v2[0] + 4:.1f}" y="{v2[1] + 15:.1f}" font-size="8.5" font-weight="700" text-anchor="middle" fill="#111827">2 (0.9, 0.5)</text>

  <circle cx="{v3[0]:.1f}" cy="{v3[1]:.1f}" r="3.2" fill="#111827"/>
  <text x="{v3[0] + 6:.1f}" y="{v3[1] + 14:.1f}" font-size="8.5" font-weight="700" fill="#111827">3 (0.1, 0.3)</text>

  <!-- Centroid C (single accent) -->
  <circle cx="{vc[0]:.1f}" cy="{vc[1]:.1f}" r="3.5" fill="#1d4ed8" stroke="#ffffff" stroke-width="0.8"/>
  <polyline points="{vc[0] + 3:.1f},{vc[1] - 3:.1f} 162,56 174,56" fill="none" stroke="#1d4ed8" stroke-width="0.85"/>
  <text x="177" y="59" font-size="8.5" font-weight="700" fill="#1d4ed8">C (0.4, 0.567)</text>
</svg>
'''
    with open(os.path.join(comp, "tri_area_coords.svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(tri_svg)


def build() -> None:
    write_components()
    body = extract_body(os.path.join(HERE, "components", "tri_area_coords.svg"))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="268pt" height="232pt" viewBox="0 0 268 232">
  <style>text {{ font-family: Arial, "Microsoft YaHei", sans-serif; }}</style>
  <g id="tri-area-coords">
{body}
  </g>
</svg>
'''
    out = os.path.join(HERE, "sol_25-26_q2b_fem.svg")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    print("Built", out)


if __name__ == "__main__":
    build()
