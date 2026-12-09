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

    s_min, s_max = -1.0 / 3.0, 1.0
    s0 = 0.2
    r0 = 0.375 + s0 - 0.375 * s0 * s0
    p_smin = (4.0 - 3.0 * s_min) / 4.0
    p_s0 = (4.0 - 3.0 * s0) / 4.0
    p_smax = (4.0 - 3.0 * s_max) / 4.0

    # Place P(s) axis cleanly on left at s = -0.50 so shaded region [-1/3, s0] is unobstructed
    def px(s):
        return 30.0 + (s - (-0.50)) / 1.95 * 166.0

    def py(p):
        return 164.0 - (p / 1.45) * 130.0

    pdf_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="212pt" height="198pt" viewBox="0 0 212 198">
  <style>text {{ font-family: Arial, "Microsoft YaHei", sans-serif; }}</style>
  <text x="108" y="13" font-size="9" font-weight="700" text-anchor="middle" fill="#111827">归一化概率密度 P(s) = (4−3s)/4</text>
  <text x="108" y="24" font-size="8" text-anchor="middle" fill="#64748b">支撑区间 [−1/3, 1]，总面积 = 1</text>

  <polygon points="{px(s_min):.1f},{py(0):.1f} {px(s_min):.1f},{py(p_smin):.1f} {px(s0):.1f},{py(p_s0):.1f} {px(s0):.1f},{py(0):.1f}" fill="#dbeafe" stroke="none"/>
  <polygon points="{px(s0):.1f},{py(0):.1f} {px(s0):.1f},{py(p_s0):.1f} {px(s_max):.1f},{py(p_smax):.1f} {px(s_max):.1f},{py(0):.1f}" fill="#f8fafc" stroke="none"/>

  <!-- Left vertical P(s) axis and bottom s axis -->
  <line x1="30" y1="{py(0):.1f}" x2="198" y2="{py(0):.1f}" stroke="#475569" stroke-width="0.9"/>
  <polygon points="196,{py(0) - 2.2:.1f} 202,{py(0):.1f} 196,{py(0) + 2.2:.1f}" fill="#475569"/>
  <text x="204" y="{py(0) + 3:.1f}" font-size="8.5" font-style="italic" fill="#111827">s</text>

  <line x1="30" y1="{py(0):.1f}" x2="30" y2="33" stroke="#475569" stroke-width="0.9"/>
  <polygon points="27.8,35 30,29 32.2,35" fill="#475569"/>
  <text x="36" y="38" font-size="8" fill="#475569">P(s)</text>

  <!-- Faint tick at s=0 -->
  <line x1="{px(0):.1f}" y1="{py(0):.1f}" x2="{px(0):.1f}" y2="{py(0) + 3:.1f}" stroke="#475569" stroke-width="0.8"/>

  <!-- Support boundary verticals -->
  <line x1="{px(s_min):.1f}" y1="{py(0):.1f}" x2="{px(s_min):.1f}" y2="{py(p_smin):.1f}" stroke="#1d4ed8" stroke-width="1.0" stroke-dasharray="2.5,2"/>
  <line x1="{px(s_max):.1f}" y1="{py(0):.1f}" x2="{px(s_max):.1f}" y2="{py(p_smax):.1f}" stroke="#1d4ed8" stroke-width="1.0" stroke-dasharray="2.5,2"/>
  <line x1="{px(s0):.1f}" y1="{py(0):.1f}" x2="{px(s0):.1f}" y2="{py(p_s0):.1f}" stroke="#b91c1c" stroke-width="1.1" stroke-dasharray="2.5,2"/>

  <!-- PDF line segment -->
  <line x1="{px(s_min):.1f}" y1="{py(p_smin):.1f}" x2="{px(s_max):.1f}" y2="{py(p_smax):.1f}" stroke="#1d4ed8" stroke-width="1.8"/>
  <line x1="{px(s_max):.1f}" y1="{py(p_smax):.1f}" x2="{px(4.0 / 3.0):.1f}" y2="{py(0):.1f}" stroke="#94a3b8" stroke-width="0.9" stroke-dasharray="2,2"/>

  <circle cx="{px(s_min):.1f}" cy="{py(p_smin):.1f}" r="2.6" fill="#1d4ed8"/>
  <text x="{px(s_min) + 6:.1f}" y="{py(p_smin) - 3:.1f}" font-size="8" fill="#1d4ed8">5/4</text>
  <circle cx="{px(s_max):.1f}" cy="{py(p_smax):.1f}" r="2.6" fill="#1d4ed8"/>
  <text x="{px(s_max) + 4:.1f}" y="{py(p_smax) - 5:.1f}" font-size="8" fill="#1d4ed8">1/4</text>

  <!-- Unobstructed shaded area label -->
  <text x="{(px(s_min) + px(s0)) / 2:.1f}" y="{py(0.45):.1f}" font-size="8.5" font-weight="700" text-anchor="middle" fill="#1d4ed8">r₀ = 0.56</text>

  <text x="{px(s_min):.1f}" y="{py(0) + 13:.1f}" font-size="8" text-anchor="middle" fill="#1d4ed8">−1/3</text>
  <text x="{px(0):.1f}" y="{py(0) + 13:.1f}" font-size="8" text-anchor="middle" fill="#475569">0</text>
  <text x="{px(s0):.1f}" y="{py(0) + 13:.1f}" font-size="8" font-weight="700" text-anchor="middle" fill="#b91c1c">s₀</text>
  <text x="{px(s_max):.1f}" y="{py(0) + 13:.1f}" font-size="8" text-anchor="middle" fill="#1d4ed8">1</text>
  <text x="{px(4.0 / 3.0):.1f}" y="{py(0) + 13:.1f}" font-size="8" text-anchor="middle" fill="#94a3b8">4/3</text>

  <text x="108" y="191" font-size="8" text-anchor="middle" fill="#475569">令累积面积 ∫ P(t)dt = r</text>
</svg>
'''
    with open(os.path.join(comp, "pdf_area.svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(pdf_svg)

    def cx(s):
        return 40.0 + (s - (-0.50)) / 1.65 * 166.0

    def cy(r):
        return 164.0 - (r / 1.15) * 130.0

    cdf_pts = []
    for k in range(51):
        s = s_min + (k / 50.0) * (s_max - s_min)
        r = 0.375 + s - 0.375 * s * s
        cdf_pts.append(f"{cx(s):.1f},{cy(r):.1f}")
    cdf_d = "M " + " L ".join(cdf_pts)

    cdf_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="224pt" height="198pt" viewBox="0 0 224 198">
  <style>text {{ font-family: Arial, "Microsoft YaHei", sans-serif; }}</style>
  <text x="116" y="13" font-size="9" font-weight="700" text-anchor="middle" fill="#111827">反函数映射 r → s = Φ⁻¹(r)</text>
  <text x="116" y="24" font-size="8" text-anchor="middle" fill="#64748b">取单调递增支 s ≤ 4/3</text>

  <rect x="28" y="{cy(1.0):.1f}" width="5" height="{cy(0) - cy(1.0):.1f}" fill="#fee2e2" stroke="#b91c1c" stroke-width="0.7"/>
  <text x="24" y="{cy(1.0) + 3:.1f}" font-size="8" text-anchor="end" fill="#475569">1</text>
  <text x="24" y="{cy(0) + 3:.1f}" font-size="8" text-anchor="end" fill="#475569">0</text>
  <text x="25" y="{cy(r0) + 3:.1f}" font-size="8" font-weight="700" text-anchor="end" fill="#b91c1c">r₀</text>

  <line x1="33" y1="{cy(0):.1f}" x2="210" y2="{cy(0):.1f}" stroke="#475569" stroke-width="0.9"/>
  <polygon points="208,{cy(0) - 2.2:.1f} 214,{cy(0):.1f} 208,{cy(0) + 2.2:.1f}" fill="#475569"/>
  <text x="216" y="{cy(0) + 3:.1f}" font-size="8.5" font-style="italic" fill="#111827">s</text>

  <line x1="33" y1="{cy(0):.1f}" x2="33" y2="33" stroke="#475569" stroke-width="0.9"/>
  <polygon points="30.8,35 33,29 35.2,35" fill="#475569"/>
  <text x="39" y="38" font-size="8" fill="#475569">r = Φ(s)</text>

  <line x1="33" y1="{cy(1.0):.1f}" x2="{cx(1.0):.1f}" y2="{cy(1.0):.1f}" stroke="#cbd5e1" stroke-width="0.7" stroke-dasharray="2,2"/>
  <line x1="{cx(1.0):.1f}" y1="{cy(1.0):.1f}" x2="{cx(1.0):.1f}" y2="{cy(0):.1f}" stroke="#cbd5e1" stroke-width="0.7" stroke-dasharray="2,2"/>

  <path d="{cdf_d}" fill="none" stroke="#0f766e" stroke-width="1.8"/>
  <circle cx="{cx(s_min):.1f}" cy="{cy(0):.1f}" r="2.5" fill="#0f766e"/>
  <circle cx="{cx(s_max):.1f}" cy="{cy(1.0):.1f}" r="2.5" fill="#0f766e"/>

  <line x1="33" y1="{cy(r0):.1f}" x2="{cx(s0) - 5:.1f}" y2="{cy(r0):.1f}" stroke="#b91c1c" stroke-width="1.2" stroke-dasharray="3,2"/>
  <polygon points="{cx(s0) - 7:.1f},{cy(r0) - 2.4:.1f} {cx(s0) - 1:.1f},{cy(r0):.1f} {cx(s0) - 7:.1f},{cy(r0) + 2.4:.1f}" fill="#b91c1c"/>

  <line x1="{cx(s0):.1f}" y1="{cy(r0):.1f}" x2="{cx(s0):.1f}" y2="{cy(0) - 5:.1f}" stroke="#b91c1c" stroke-width="1.2" stroke-dasharray="3,2"/>
  <polygon points="{cx(s0) - 2.4:.1f},{cy(0) - 7:.1f} {cx(s0):.1f},{cy(0) - 1:.1f} {cx(s0) + 2.4:.1f},{cy(0) - 7:.1f}" fill="#b91c1c"/>
  <circle cx="{cx(s0):.1f}" cy="{cy(r0):.1f}" r="3.0" fill="#b91c1c" stroke="#ffffff" stroke-width="0.8"/>

  <text x="{cx(s_min):.1f}" y="{cy(0) + 13:.1f}" font-size="8" text-anchor="middle" fill="#0f766e">−1/3</text>
  <text x="{cx(s0):.1f}" y="{cy(0) + 13:.1f}" font-size="8" font-weight="700" text-anchor="middle" fill="#b91c1c">s₀=0.20</text>
  <text x="{cx(s_max):.1f}" y="{cy(0) + 13:.1f}" font-size="8" text-anchor="middle" fill="#0f766e">1</text>

  <!-- Formula placed cleanly in whitespace between s0=0.20 (x=110) and s=1 (x=191) -->
  <text x="150" y="131" font-size="8" font-weight="700" text-anchor="middle" fill="#0f766e">s = [4 − √(25−24r)]</text>
  <text x="150" y="142" font-size="8" font-weight="700" text-anchor="middle" fill="#0f766e">/ 3</text>
  <text x="122" y="191" font-size="8" text-anchor="middle" fill="#475569">均匀抽样 r ∈ (0,1] → 目标分布 s ∈ (−1/3, 1]</text>
</svg>
'''
    with open(os.path.join(comp, "cdf_inverse.svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(cdf_svg)


def build() -> None:
    write_components()
    u1 = extract_body(os.path.join(HERE, "components", "pdf_area.svg"))
    u2 = extract_body(os.path.join(HERE, "components", "cdf_inverse.svg"))

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="478pt" height="206pt" viewBox="0 0 478 206">
  <style>text {{ font-family: Arial, "Microsoft YaHei", sans-serif; }}</style>
  <g id="pdf-area" transform="translate(4, 4)">
{u1}
  </g>
  <line x1="220" y1="100" x2="244" y2="100" stroke="#111827" stroke-width="1.3"/>
  <polygon points="242,97.2 249,100 242,102.8" fill="#111827"/>
  <text x="234" y="92" font-size="8" font-weight="700" text-anchor="middle" fill="#0f766e">求逆</text>
  <g id="cdf-inverse" transform="translate(250, 4)">
{u2}
  </g>
</svg>
'''
    out = os.path.join(HERE, "sol_25-26_q3a_icdf.svg")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    print("Built", out)


if __name__ == "__main__":
    build()
