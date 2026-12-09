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

    p1 = (0.2, 0.9)
    p2 = (0.9, 0.5)
    p3 = (0.1, 0.3)
    pc = ((p1[0] + p2[0] + p3[0]) / 3.0, (p1[1] + p2[1] + p3[1]) / 3.0)

    ox, oy, side = 34.0, 182.0, 152.0

    def to_xy(p):
        return (ox + p[0] * side, oy - p[1] * side)

    v1, v2, v3, vc = to_xy(p1), to_xy(p2), to_xy(p3), to_xy(pc)

    grid = []
    for k in range(6):
        val = k * 0.2
        gx = ox + val * side
        gy = oy - val * side
        col = "#475569" if k == 0 else "#e2e8f0"
        sw = "0.9" if k == 0 else "0.6"
        grid.append(f'<line x1="{gx:.1f}" y1="{oy:.1f}" x2="{gx:.1f}" y2="{oy - side:.1f}" stroke="{col}" stroke-width="{sw}"/>')
        grid.append(f'<line x1="{ox:.1f}" y1="{gy:.1f}" x2="{ox + side:.1f}" y2="{gy:.1f}" stroke="{col}" stroke-width="{sw}"/>')
        grid.append(f'<text x="{gx:.1f}" y="{oy + 12:.1f}" font-size="8" text-anchor="middle" fill="#64748b">{val:.1f}</text>')
        if k > 0:
            grid.append(f'<text x="{ox - 5:.1f}" y="{gy + 3:.1f}" font-size="8" text-anchor="end" fill="#64748b">{val:.1f}</text>')

    # Sub-triangle centroids slightly nudged into clearest interior
    def tri_c(a, b, c):
        return ((a[0] + b[0] + c[0]) / 3.0, (a[1] + b[1] + c[1]) / 3.0)

    c1 = tri_c(vc, v2, v3)  # opposite node 1 (bottom)
    c2 = tri_c(vc, v3, v1)  # opposite node 2 (left)
    c3 = tri_c(vc, v1, v2)  # opposite node 3 (top-right)

    tri_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="232pt" height="214pt" viewBox="0 0 232 214">
  <style>text {{ font-family: Arial, "Microsoft YaHei", sans-serif; }}</style>
  <text x="112" y="13" font-size="9" font-weight="700" text-anchor="middle" fill="#111827">三角形单元与形心面积坐标</text>

  {"".join(grid)}
  <text x="{ox + side + 11:.1f}" y="{oy + 3:.1f}" font-size="8.5" font-style="italic" fill="#111827">x</text>
  <text x="{ox - 2:.1f}" y="{oy - side - 7:.1f}" font-size="8.5" font-style="italic" text-anchor="middle" fill="#111827">y</text>

  <polygon points="{vc[0]:.1f},{vc[1]:.1f} {v2[0]:.1f},{v2[1]:.1f} {v3[0]:.1f},{v3[1]:.1f}" fill="#eff6ff" stroke="none"/>
  <polygon points="{vc[0]:.1f},{vc[1]:.1f} {v3[0]:.1f},{v3[1]:.1f} {v1[0]:.1f},{v1[1]:.1f}" fill="#f0fdfa" stroke="none"/>
  <polygon points="{vc[0]:.1f},{vc[1]:.1f} {v1[0]:.1f},{v1[1]:.1f} {v2[0]:.1f},{v2[1]:.1f}" fill="#fef2f2" stroke="none"/>

  <polygon points="{v1[0]:.1f},{v1[1]:.1f} {v2[0]:.1f},{v2[1]:.1f} {v3[0]:.1f},{v3[1]:.1f}" fill="none" stroke="#111827" stroke-width="1.5"/>

  <line x1="{vc[0]:.1f}" y1="{vc[1]:.1f}" x2="{v1[0]:.1f}" y2="{v1[1]:.1f}" stroke="#64748b" stroke-width="0.9" stroke-dasharray="3,2"/>
  <line x1="{vc[0]:.1f}" y1="{vc[1]:.1f}" x2="{v2[0]:.1f}" y2="{v2[1]:.1f}" stroke="#64748b" stroke-width="0.9" stroke-dasharray="3,2"/>
  <line x1="{vc[0]:.1f}" y1="{vc[1]:.1f}" x2="{v3[0]:.1f}" y2="{v3[1]:.1f}" stroke="#64748b" stroke-width="0.9" stroke-dasharray="3,2"/>

  <!-- Area coordinate labels placed cleanly inside each sub-triangle with zero edge crossing -->
  <text x="{c1[0] + 2:.1f}" y="{c1[1] - 1:.1f}" font-size="8" font-weight="700" text-anchor="middle" fill="#1d4ed8">N₁=1/3</text>
  <text x="{c2[0] + 6:.1f}" y="{c2[1] + 5:.1f}" font-size="8" font-weight="700" text-anchor="middle" fill="#0f766e">N₂=1/3</text>
  <text x="{c3[0] + 14:.1f}" y="{c3[1] + 12:.1f}" font-size="8" font-weight="700" text-anchor="middle" fill="#b91c1c">N₃=1/3</text>

  <circle cx="{v1[0]:.1f}" cy="{v1[1]:.1f}" r="3.4" fill="#1d4ed8" stroke="#ffffff" stroke-width="0.9"/>
  <text x="{v1[0] + 7:.1f}" y="{v1[1] - 3:.1f}" font-size="8.5" font-weight="700" fill="#1d4ed8">1 (0.2, 0.9)</text>

  <circle cx="{v2[0]:.1f}" cy="{v2[1]:.1f}" r="3.4" fill="#0f766e" stroke="#ffffff" stroke-width="0.9"/>
  <text x="{v2[0] + 2:.1f}" y="{v2[1] + 15:.1f}" font-size="8.5" font-weight="700" text-anchor="middle" fill="#0f766e">2 (0.9, 0.5)</text>

  <circle cx="{v3[0]:.1f}" cy="{v3[1]:.1f}" r="3.4" fill="#b91c1c" stroke="#ffffff" stroke-width="0.9"/>
  <text x="{v3[0] + 6:.1f}" y="{v3[1] + 13:.1f}" font-size="8.5" font-weight="700" fill="#b91c1c">3 (0.1, 0.3)</text>

  <!-- Centroid C callout routed cleanly to upper-right without touching N3 -->
  <circle cx="{vc[0]:.1f}" cy="{vc[1]:.1f}" r="3.4" fill="#111827" stroke="#ffffff" stroke-width="0.9"/>
  <polyline points="{vc[0] + 3:.1f},{vc[1] - 3:.1f} 135,54 148,54" fill="none" stroke="#111827" stroke-width="0.8"/>
  <text x="150" y="52" font-size="8" font-weight="700" fill="#111827">形心 C</text>
  <text x="150" y="63" font-size="8" fill="#475569">(0.4, 0.567)</text>

  <text x="112" y="208" font-size="8" text-anchor="middle" fill="#475569">Δ = −0.46，面积 A = 0.23，三子三角形等面积</text>
</svg>
'''
    with open(os.path.join(comp, "tri_area_coords.svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(tri_svg)

    bx0, bw = 52.0, 114.0

    def bx(v):
        return bx0 + (v / 0.020) * bw

    u_vals = [("节点 1", 0.015, "#1d4ed8"), ("节点 2", 0.010, "#0f766e"), ("节点 3", 0.010, "#b91c1c")]
    v_vals = [("节点 1", 0.015, "#1d4ed8"), ("节点 2", 0.020, "#0f766e"), ("节点 3", 0.010, "#b91c1c")]
    uc = (0.015 + 0.010 + 0.010) / 3.0
    vc_val = (0.015 + 0.020 + 0.010) / 3.0

    bars = []
    # Group 1: u-displacement
    bars.append('<text x="10" y="39" font-size="8.5" font-weight="700" fill="#111827">x 向位移 u（等权均值）</text>')
    # Draw average reference line BEHIND bars
    bars.append(f'<line x1="{bx(uc):.1f}" y1="43" x2="{bx(uc):.1f}" y2="103" stroke="#94a3b8" stroke-width="1.0" stroke-dasharray="2.5,2"/>')
    y = 46
    for lbl, val, col in u_vals:
        w = bx(val) - bx0
        bars.append(f'<text x="{bx0 - 6:.1f}" y="{y + 8:.1f}" font-size="8" text-anchor="end" fill="#475569">{lbl}</text>')
        bars.append(f'<rect x="{bx0:.1f}" y="{y:.1f}" width="{w:.1f}" height="10" fill="{col}" fill-opacity="0.88"/>')
        # Put value cleanly inside right end of bar when bar < avg line (avoids avg line clash)
        if val < uc:
            bars.append(f'<text x="{bx0 + w - 4:.1f}" y="{y + 8:.1f}" font-size="8" font-weight="700" text-anchor="end" fill="#ffffff">{val:.3f}</text>')
        else:
            bars.append(f'<text x="{bx0 + w + 4:.1f}" y="{y + 8:.1f}" font-size="8" fill="#111827">{val:.3f}</text>')
        y += 14
    bars.append(f'<text x="{bx0 - 6:.1f}" y="{y + 8:.1f}" font-size="8" font-weight="700" text-anchor="end" fill="#111827">形心 u_c</text>')
    bars.append(f'<rect x="{bx0:.1f}" y="{y:.1f}" width="{bx(uc) - bx0:.1f}" height="11" fill="#111827"/>')
    bars.append(f'<text x="{bx(uc) + 4:.1f}" y="{y + 8.5:.1f}" font-size="8" font-weight="700" fill="#111827">0.0117 (7/600)</text>')

    # Group 2: v-displacement
    bars.append('<text x="10" y="119" font-size="8.5" font-weight="700" fill="#111827">y 向位移 v（等权均值）</text>')
    bars.append(f'<line x1="{bx(vc_val):.1f}" y1="123" x2="{bx(vc_val):.1f}" y2="183" stroke="#94a3b8" stroke-width="1.0" stroke-dasharray="2.5,2"/>')
    y = 126
    for lbl, val, col in v_vals:
        w = bx(val) - bx0
        bars.append(f'<text x="{bx0 - 6:.1f}" y="{y + 8:.1f}" font-size="8" text-anchor="end" fill="#475569">{lbl}</text>')
        bars.append(f'<rect x="{bx0:.1f}" y="{y:.1f}" width="{w:.1f}" height="10" fill="{col}" fill-opacity="0.88"/>')
        if val < vc_val:
            bars.append(f'<text x="{bx0 + w - 4:.1f}" y="{y + 8:.1f}" font-size="8" font-weight="700" text-anchor="end" fill="#ffffff">{val:.3f}</text>')
        else:
            bars.append(f'<text x="{bx0 + w + 4:.1f}" y="{y + 8:.1f}" font-size="8" fill="#111827">{val:.3f}</text>')
        y += 14
    bars.append(f'<text x="{bx0 - 6:.1f}" y="{y + 8:.1f}" font-size="8" font-weight="700" text-anchor="end" fill="#111827">形心 v_c</text>')
    bars.append(f'<rect x="{bx0:.1f}" y="{y:.1f}" width="{bx(vc_val) - bx0:.1f}" height="11" fill="#111827"/>')
    bars.append(f'<text x="{bx(vc_val) + 4:.1f}" y="{y + 8.5:.1f}" font-size="8" font-weight="700" fill="#111827">0.0150</text>')

    ticks = []
    for v_t in [0.0, 0.005, 0.010, 0.015, 0.020]:
        tx = bx(v_t)
        ticks.append(f'<line x1="{tx:.1f}" y1="186" x2="{tx:.1f}" y2="190" stroke="#475569" stroke-width="0.8"/>')
        ticks.append(f'<text x="{tx:.1f}" y="200" font-size="8" text-anchor="middle" fill="#64748b">{v_t:.3f}</text>')

    interp_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="232pt" height="214pt" viewBox="0 0 232 214">
  <style>text {{ font-family: Arial, "Microsoft YaHei", sans-serif; }}</style>
  <text x="116" y="13" font-size="9" font-weight="700" text-anchor="middle" fill="#111827">形心位移线性插值（权重均 1/3）</text>
  <text x="116" y="24" font-size="8" text-anchor="middle" fill="#64748b">U_c = (U₁ + U₂ + U₃) / 3</text>

  <line x1="{bx0:.1f}" y1="42" x2="{bx0:.1f}" y2="186" stroke="#475569" stroke-width="0.9"/>
  <line x1="{bx0:.1f}" y1="186" x2="{bx0 + bw + 4:.1f}" y2="186" stroke="#475569" stroke-width="0.9"/>
  {"".join(ticks)}
  {"".join(bars)}
</svg>
'''
    with open(os.path.join(comp, "centroid_interp.svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(interp_svg)


def build() -> None:
    write_components()
    u1 = extract_body(os.path.join(HERE, "components", "tri_area_coords.svg"))
    u2 = extract_body(os.path.join(HERE, "components", "centroid_interp.svg"))

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="482pt" height="222pt" viewBox="0 0 482 222">
  <style>text {{ font-family: Arial, "Microsoft YaHei", sans-serif; }}</style>
  <g id="tri-area-coords" transform="translate(4, 4)">
{u1}
  </g>
  <line x1="242" y1="18" x2="242" y2="206" stroke="#e2e8f0" stroke-width="0.8"/>
  <g id="centroid-interp" transform="translate(246, 4)">
{u2}
  </g>
</svg>
'''
    out = os.path.join(HERE, "sol_25-26_q2b_fem.svg")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    print("Built", out)


if __name__ == "__main__":
    build()
