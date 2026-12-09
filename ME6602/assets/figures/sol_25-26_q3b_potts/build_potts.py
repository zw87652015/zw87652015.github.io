import os
import re
import math

HERE = os.path.dirname(os.path.abspath(__file__))

GRID = [
    [-1, -1,  0, -1, -1],
    [+1, +1, -1,  0, -1],
    [-1, -1, +1, -1,  0],
    [ 0, -1, -1, +1, -1],
    [-1, +1, +1, +1, -1],
]


def extract_body(svg_path: str) -> str:
    with open(svg_path, "r", encoding="utf-8") as f:
        text = f.read()
    text = re.sub(r"<style>.*?</style>", "", text, flags=re.S)
    m = re.search(r"<svg[^>]*>(.*)</svg>", text, flags=re.S)
    assert m, f"Invalid SVG: {svg_path}"
    return m.group(1).strip()


def spin_glyph(cx, cy, s, stroke="#1e293b", fill_tri="#334155"):
    if s == -1:
        return f'<polygon points="{cx:.1f},{cy - 5.2:.1f} {cx - 5.0:.1f},{cy + 4.2:.1f} {cx + 5.0:.1f},{cy + 4.2:.1f}" fill="{fill_tri}" stroke="{stroke}" stroke-width="0.6"/>'
    if s == 0:
        return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="4.5" fill="#ffffff" stroke="{stroke}" stroke-width="1.2"/>'
    return f'<rect x="{cx - 4.4:.1f}" y="{cy - 4.4:.1f}" width="8.8" height="8.8" fill="#ffffff" stroke="{stroke}" stroke-width="1.2"/>'


def write_components() -> None:
    comp = os.path.join(HERE, "components")
    os.makedirs(comp, exist_ok=True)

    x0, y0, step = 42.0, 42.0, 34.0

    def pos(r, c):
        return (x0 + c * step, y0 + r * step)

    lines = []
    for k in range(5):
        p_a, p_b = pos(k, 0), pos(k, 4)
        lines.append(f'<line x1="{p_a[0]:.1f}" y1="{p_a[1]:.1f}" x2="{p_b[0]:.1f}" y2="{p_b[1]:.1f}" stroke="#cbd5e1" stroke-width="0.8"/>')
        p_c, p_d = pos(0, k), pos(4, k)
        lines.append(f'<line x1="{p_c[0]:.1f}" y1="{p_c[1]:.1f}" x2="{p_d[0]:.1f}" y2="{p_d[1]:.1f}" stroke="#cbd5e1" stroke-width="0.8"/>')
        lines.append(f'<text x="{p_c[0]:.1f}" y="27" font-size="8" text-anchor="middle" fill="#64748b">{k + 1}</text>')
        lines.append(f'<text x="20" y="{p_a[1] + 3:.1f}" font-size="8" text-anchor="end" fill="#64748b">{k + 1}</text>')

    p_cir = pos(1, 0)
    for nr, nc in [(0, 0), (2, 0)]:
        pn = pos(nr, nc)
        lines.append(f'<line x1="{p_cir[0]:.1f}" y1="{p_cir[1]:.1f}" x2="{pn[0]:.1f}" y2="{pn[1]:.1f}" stroke="#93c5fd" stroke-width="1.6"/>')
    p_cm = pos(1, 1)
    lines.append(f'<line x1="{p_cir[0]:.1f}" y1="{p_cir[1]:.1f}" x2="{p_cm[0]:.1f}" y2="{p_cm[1]:.1f}" stroke="#1d4ed8" stroke-width="2.4"/>')
    p_wrap = pos(1, 4)
    lines.append(f'<line x1="{p_cir[0] - 6:.1f}" y1="{p_cir[1]:.1f}" x2="24" y2="{p_cir[1]:.1f}" stroke="#1d4ed8" stroke-width="1.3" stroke-dasharray="2.5,2"/>')
    lines.append(f'<polygon points="26,{p_cir[1] - 2.4:.1f} 20,{p_cir[1]:.1f} 26,{p_cir[1] + 2.4:.1f}" fill="#1d4ed8"/>')
    lines.append(f'<line x1="196" y1="{p_wrap[1]:.1f}" x2="{p_wrap[0] + 7:.1f}" y2="{p_wrap[1]:.1f}" stroke="#1d4ed8" stroke-width="1.3" stroke-dasharray="2.5,2"/>')
    lines.append(f'<polygon points="{p_wrap[0] + 9:.1f},{p_wrap[1] - 2.4:.1f} {p_wrap[0] + 4:.1f},{p_wrap[1]:.1f} {p_wrap[0] + 9:.1f},{p_wrap[1] + 2.4:.1f}" fill="#1d4ed8"/>')
    lines.append(f'<text x="200" y="{p_wrap[1] - 6:.1f}" font-size="8" font-weight="700" fill="#1d4ed8">PBC</text>')

    p_sqr = pos(3, 2)
    for nr, nc in [(2, 2), (4, 2), (3, 3)]:
        pn = pos(nr, nc)
        lines.append(f'<line x1="{p_sqr[0]:.1f}" y1="{p_sqr[1]:.1f}" x2="{pn[0]:.1f}" y2="{pn[1]:.1f}" stroke="#fca5a5" stroke-width="1.6"/>')
    p_sm = pos(3, 1)
    lines.append(f'<line x1="{p_sqr[0]:.1f}" y1="{p_sqr[1]:.1f}" x2="{p_sm[0]:.1f}" y2="{p_sm[1]:.1f}" stroke="#b91c1c" stroke-width="2.4"/>')

    lines.append(f'<circle cx="{p_cir[0]:.1f}" cy="{p_cir[1]:.1f}" r="11.5" fill="#eff6ff" stroke="#1d4ed8" stroke-width="1.4" stroke-dasharray="3,2"/>')
    lines.append(f'<rect x="{p_sqr[0] - 11:.1f}" y="{p_sqr[1] - 11:.1f}" width="22" height="22" fill="#fef2f2" stroke="#b91c1c" stroke-width="1.4" stroke-dasharray="3,2"/>')

    glyphs = []
    for r in range(5):
        for c in range(5):
            cx, cy = pos(r, c)
            st = "#1d4ed8" if (r, c) in [(1, 0), (1, 1)] else ("#b91c1c" if (r, c) in [(3, 2), (3, 1)] else "#334155")
            ft = "#b91c1c" if (r, c) in [(3, 2), (3, 1)] else "#334155"
            glyphs.append(spin_glyph(cx, cy, GRID[r][c], stroke=st, fill_tri=ft))

    # δ=1 tags placed cleanly away from the dashed circle & square corners
    lines.append(f'<text x="{(p_cir[0] + p_cm[0]) / 2 + 2:.1f}" y="{p_cir[1] + 15:.1f}" font-size="8" font-weight="700" text-anchor="middle" fill="#1d4ed8">δ=1</text>')
    lines.append(f'<text x="{(p_sqr[0] + p_sm[0]) / 2 - 2:.1f}" y="{p_sqr[1] + 16:.1f}" font-size="8" font-weight="700" text-anchor="middle" fill="#b91c1c">δ=1</text>')

    leg_y = 205
    legend = (
        spin_glyph(36, leg_y, -1) + f'<text x="45" y="{leg_y + 3}" font-size="8" fill="#334155">S=−1</text>' +
        spin_glyph(92, leg_y, 0) + f'<text x="101" y="{leg_y + 3}" font-size="8" fill="#334155">S=0</text>' +
        spin_glyph(142, leg_y, +1) + f'<text x="151" y="{leg_y + 3}" font-size="8" fill="#334155">S=+1</text>'
    )

    lat_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="228pt" height="220pt" viewBox="0 0 228 220">
  <style>text {{ font-family: Arial, "Microsoft YaHei", sans-serif; }}</style>
  <text x="110" y="13" font-size="9" font-weight="700" text-anchor="middle" fill="#111827">5×5 晶格近邻与周期边界 (PBC)</text>
  {"".join(lines)}
  {"".join(glyphs)}
  {legend}
</svg>
'''
    with open(os.path.join(comp, "potts_lattice.svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(lat_svg)

    w0 = math.exp(-0.5)
    w_cir = math.exp(-0.55)
    w_sqr = math.exp(-0.45)

    bx0, bw = 62.0, 126.0

    def bx(w):
        return bx0 + (w / 0.80) * bw

    bars_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="248pt" height="220pt" viewBox="0 0 248 220">
  <style>text {{ font-family: Arial, "Microsoft YaHei", sans-serif; }}</style>
  <text x="124" y="13" font-size="9" font-weight="700" text-anchor="middle" fill="#111827">翻转为 S′=0 的能量差与接受概率</text>
  <text x="124" y="24" font-size="8" text-anchor="middle" fill="#64748b">k_B T = 2J，两格点均断 1 条同自旋键 (n: 1→0)</text>

  <text x="10" y="45" font-size="8.5" font-weight="700" fill="#1d4ed8">虚圆 (2,1)</text>
  <text x="64" y="45" font-size="8" fill="#334155">□(+1)→○(0)，ΔS = −1</text>
  <text x="10" y="59" font-size="8.5" font-weight="700" fill="#b91c1c">虚框 (4,3)</text>
  <text x="64" y="59" font-size="8" fill="#334155">▲(−1)→○(0)，ΔS = +1</text>

  <line x1="10" y1="68" x2="238" y2="68" stroke="#cbd5e1" stroke-width="0.8"/>

  <text x="10" y="83" font-size="8.5" font-weight="700" fill="#111827">接受概率 w′ = exp(−ΔE / 2J)</text>

  <line x1="{bx0:.1f}" y1="92" x2="{bx0:.1f}" y2="184" stroke="#475569" stroke-width="0.9"/>
  <line x1="{bx0:.1f}" y1="184" x2="{bx0 + bw + 6:.1f}" y2="184" stroke="#475569" stroke-width="0.9"/>
  <!-- Reference line drawn lightly behind bars -->
  <line x1="{bx(w0):.1f}" y1="92" x2="{bx(w0):.1f}" y2="184" stroke="#94a3b8" stroke-width="0.9" stroke-dasharray="2.5,2"/>

  <!-- Bar 1: h=0 -->
  <text x="{bx0 - 6:.1f}" y="106" font-size="8" font-weight="700" text-anchor="end" fill="#334155">h = 0</text>
  <text x="{bx0 - 6:.1f}" y="116" font-size="8" text-anchor="end" fill="#64748b">两格点同</text>
  <rect x="{bx0:.1f}" y="98" width="{bx(w0) - bx0:.1f}" height="15" fill="#475569"/>
  <text x="{bx(w0) + 5:.1f}" y="105" font-size="8" font-weight="700" fill="#111827">0.6065</text>
  <text x="{bx(w0) + 5:.1f}" y="115" font-size="8" fill="#64748b">ΔE=1.0J</text>

  <!-- Bar 2: h/J=0.1 dashed circle (white backing behind label so reference line never crosses text) -->
  <text x="{bx0 - 6:.1f}" y="138" font-size="8" font-weight="700" text-anchor="end" fill="#1d4ed8">h/J = 0.1</text>
  <text x="{bx0 - 6:.1f}" y="148" font-size="8" text-anchor="end" fill="#1d4ed8">虚圆 (2,1)</text>
  <rect x="{bx0:.1f}" y="130" width="{bx(w_cir) - bx0:.1f}" height="15" fill="#1d4ed8"/>
  <rect x="{bx(w_cir) + 2:.1f}" y="128" width="44" height="22" fill="#ffffff" stroke="none"/>
  <text x="{bx(w_cir) + 5:.1f}" y="137" font-size="8" font-weight="700" fill="#1d4ed8">0.5769 ↓</text>
  <text x="{bx(w_cir) + 5:.1f}" y="147" font-size="8" fill="#475569">ΔE=1.1J</text>

  <!-- Bar 3: h/J=0.1 dashed square -->
  <text x="{bx0 - 6:.1f}" y="168" font-size="8" font-weight="700" text-anchor="end" fill="#b91c1c">h/J = 0.1</text>
  <text x="{bx0 - 6:.1f}" y="178" font-size="8" text-anchor="end" fill="#b91c1c">虚框 (4,3)</text>
  <rect x="{bx0:.1f}" y="160" width="{bx(w_sqr) - bx0:.1f}" height="15" fill="#b91c1c"/>
  <text x="{bx(w_sqr) + 5:.1f}" y="167" font-size="8" font-weight="700" fill="#b91c1c">0.6376 ↑</text>
  <text x="{bx(w_sqr) + 5:.1f}" y="177" font-size="8" fill="#475569">ΔE=0.9J</text>

  <line x1="{bx(0):.1f}" y1="184" x2="{bx(0):.1f}" y2="188" stroke="#475569" stroke-width="0.8"/>
  <text x="{bx(0):.1f}" y="198" font-size="8" text-anchor="middle" fill="#64748b">0</text>
  <line x1="{bx(0.2):.1f}" y1="184" x2="{bx(0.2):.1f}" y2="188" stroke="#475569" stroke-width="0.8"/>
  <text x="{bx(0.2):.1f}" y="198" font-size="8" text-anchor="middle" fill="#64748b">0.2</text>
  <line x1="{bx(0.4):.1f}" y1="184" x2="{bx(0.4):.1f}" y2="188" stroke="#475569" stroke-width="0.8"/>
  <text x="{bx(0.4):.1f}" y="198" font-size="8" text-anchor="middle" fill="#64748b">0.4</text>
  <line x1="{bx(0.6):.1f}" y1="184" x2="{bx(0.6):.1f}" y2="188" stroke="#475569" stroke-width="0.8"/>
  <text x="{bx(0.6):.1f}" y="198" font-size="8" text-anchor="middle" fill="#64748b">0.6</text>
  <line x1="{bx(0.8):.1f}" y1="184" x2="{bx(0.8):.1f}" y2="188" stroke="#475569" stroke-width="0.8"/>
  <text x="{bx(0.8):.1f}" y="198" font-size="8" text-anchor="middle" fill="#64748b">0.8</text>

  <text x="124" y="213" font-size="8" text-anchor="middle" fill="#475569">正外场 h 保护 +1 态、促退 −1 态</text>
</svg>
'''
    with open(os.path.join(comp, "potts_bars.svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(bars_svg)


def build() -> None:
    write_components()
    u1 = extract_body(os.path.join(HERE, "components", "potts_lattice.svg"))
    u2 = extract_body(os.path.join(HERE, "components", "potts_bars.svg"))

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="488pt" height="228pt" viewBox="0 0 488 228">
  <style>text {{ font-family: Arial, "Microsoft YaHei", sans-serif; }}</style>
  <g id="potts-lattice" transform="translate(4, 4)">
{u1}
  </g>
  <line x1="235" y1="16" x2="235" y2="212" stroke="#e2e8f0" stroke-width="0.8"/>
  <g id="potts-bars" transform="translate(238, 4)">
{u2}
  </g>
</svg>
'''
    out = os.path.join(HERE, "sol_25-26_q3b_potts.svg")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    print("Built", out)


if __name__ == "__main__":
    build()
