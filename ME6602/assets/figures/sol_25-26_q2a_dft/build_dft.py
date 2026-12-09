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


def write_components() -> None:
    comp = os.path.join(HERE, "components")
    os.makedirs(comp, exist_ok=True)

    # Component 1: Physical space u(x_j, t) + 3 RHS PDE terms (164 x 176)
    x0, x1 = 16.0, 146.0
    yc = 54.0
    pts = []
    for k in range(65):
        s = k / 64.0
        x = x0 + s * (x1 - x0)
        val = 14.0 * math.sin(2 * math.pi * s) + 5.0 * math.cos(4 * math.pi * s - 0.5)
        pts.append(f"{x:.1f},{yc - val:.1f}")
    wave_d = "M " + " L ".join(pts)

    n_vis = 8
    dots = []
    ticks = []
    for j in range(n_vis + 1):
        s = j / n_vis
        x = x0 + s * (x1 - x0)
        val = 14.0 * math.sin(2 * math.pi * s) + 5.0 * math.cos(4 * math.pi * s - 0.5)
        y = yc - val
        ticks.append(f'<line x1="{x:.1f}" y1="74" x2="{x:.1f}" y2="78" stroke="#64748b" stroke-width="0.8"/>')
        if j < n_vis:
            dots.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.3" fill="#1d4ed8" stroke="#ffffff" stroke-width="0.7"/>')
        else:
            dots.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.3" fill="#ffffff" stroke="#1d4ed8" stroke-width="1.1"/>')

    phys_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="164pt" height="176pt" viewBox="0 0 164 176">
  <style>text {{ font-family: Arial, "Microsoft YaHei", sans-serif; }}</style>
  <text x="82" y="12" font-size="9" font-weight="700" text-anchor="middle" fill="#111827">物理空间 u(x, t)</text>
  <text x="82" y="23" font-size="8" text-anchor="middle" fill="#64748b">周期网格 x_j = j/N, j = 0..N−1</text>

  <line x1="12" y1="76" x2="152" y2="76" stroke="#475569" stroke-width="0.9"/>
  <polygon points="150,73.8 156,76 150,78.2" fill="#475569"/>
  <text x="158" y="79" font-size="8" font-style="italic" fill="#475569">x</text>
  {"".join(ticks)}
  <text x="16" y="88" font-size="8" text-anchor="middle" fill="#475569">0</text>
  <text x="81" y="88" font-size="8" text-anchor="middle" fill="#475569">Δx = 1/N</text>
  <text x="146" y="88" font-size="8" text-anchor="middle" fill="#475569">1</text>

  <path d="{wave_d}" fill="none" stroke="#1d4ed8" stroke-width="1.4"/>
  {"".join(dots)}
  <path d="M 146 39 C 146 27, 16 27, 16 39" fill="none" stroke="#94a3b8" stroke-width="0.8" stroke-dasharray="2.5,2"/>

  <line x1="10" y1="98" x2="154" y2="98" stroke="#cbd5e1" stroke-width="0.8"/>

  <text x="14" y="116" font-size="8.5" fill="#64748b">线性项</text>
  <text x="150" y="116" font-size="9.5" font-weight="700" text-anchor="end" fill="#111827">−0.5 u</text>

  <text x="14" y="140" font-size="8.5" fill="#64748b">非线性</text>
  <text x="150" y="140" font-size="9.5" font-weight="700" text-anchor="end" fill="#0f766e">+ u³</text>

  <text x="14" y="164" font-size="8.5" fill="#64748b">二阶导</text>
  <text x="150" y="164" font-size="9.5" font-weight="700" text-anchor="end" fill="#b91c1c">−0.01 ∂²u/∂x²</text>
</svg>
'''
    with open(os.path.join(comp, "physical_space.svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(phys_svg)

    # Component 2: Fourier mode space (184 x 176)
    modes = [(-3, 7), (-2, 16), (-1, 30), (0, 12), (1, 30), (2, 16), (3, 7)]
    stems = []
    for m, h in modes:
        mx = 92 + m * 20
        col = "#1d4ed8" if abs(m) == 1 else ("#0f766e" if abs(m) == 2 else "#475569")
        stems.append(f'<line x1="{mx}" y1="76" x2="{mx}" y2="{76 - h}" stroke="{col}" stroke-width="1.5"/>')
        stems.append(f'<circle cx="{mx}" cy="{76 - h}" r="2.4" fill="{col}"/>')

    four_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="184pt" height="176pt" viewBox="0 0 184 176">
  <style>text {{ font-family: Arial, "Microsoft YaHei", sans-serif; }}</style>
  <text x="92" y="12" font-size="9" font-weight="700" text-anchor="middle" fill="#111827">Fourier 模态空间 û_n(t)</text>
  <text x="92" y="23" font-size="8" text-anchor="middle" fill="#64748b">k_n = 2πn（−N/2 &lt; n &lt; N/2）</text>

  <line x1="16" y1="76" x2="168" y2="76" stroke="#475569" stroke-width="0.9"/>
  <polygon points="166,73.8 172,76 166,78.2" fill="#475569"/>
  <text x="174" y="79" font-size="8" font-style="italic" fill="#475569">n</text>
  <line x1="92" y1="76" x2="92" y2="33" stroke="#94a3b8" stroke-width="0.7" stroke-dasharray="2,2"/>
  {"".join(stems)}
  <text x="52" y="88" font-size="8" text-anchor="middle" fill="#475569">−2</text>
  <text x="72" y="88" font-size="8" text-anchor="middle" fill="#475569">−1</text>
  <text x="92" y="88" font-size="8" text-anchor="middle" fill="#475569">0</text>
  <text x="112" y="88" font-size="8" text-anchor="middle" fill="#475569">+1</text>
  <text x="132" y="88" font-size="8" text-anchor="middle" fill="#475569">+2</text>

  <line x1="10" y1="98" x2="174" y2="98" stroke="#cbd5e1" stroke-width="0.8"/>

  <text x="14" y="116" font-size="9.5" font-weight="700" fill="#111827">−0.5 û_n</text>

  <text x="14" y="140" font-size="9.5" font-weight="700" fill="#0f766e">+ DFT[u³]_n</text>
  <text x="82" y="140" font-size="8" fill="#64748b">伪谱非线性项</text>

  <text x="14" y="164" font-size="9.5" font-weight="700" fill="#b91c1c">+ 0.04π²n² û_n</text>
  <text x="106" y="164" font-size="8" fill="#b91c1c">符号反转</text>
</svg>
'''
    with open(os.path.join(comp, "fourier_space.svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(four_svg)


def build() -> None:
    write_components()
    u1 = extract_body(os.path.join(HERE, "components", "physical_space.svg"))
    u2 = extract_body(os.path.join(HERE, "components", "fourier_space.svg"))

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="476pt" height="208pt" viewBox="0 0 476 208">
  <style>text {{ font-family: Arial, "Microsoft YaHei", sans-serif; }}</style>

  <g id="physical-space" transform="translate(8, 6)">
{u1}
  </g>

  <line x1="178" y1="60" x2="272" y2="60" stroke="#111827" stroke-width="1.5"/>
  <polygon points="270,56.8 278,60 270,63.2" fill="#111827"/>
  <text x="228" y="49" font-size="9" font-weight="700" text-anchor="middle" fill="#1d4ed8">离散 Fourier 变换</text>
  <text x="228" y="73" font-size="8" text-anchor="middle" fill="#475569">Σ u(x_j,t) e^(−i2πnx_j)</text>

  <line x1="178" y1="119" x2="276" y2="119" stroke="#475569" stroke-width="1.0"/>
  <polygon points="274,116.5 280,119 274,121.5" fill="#475569"/>
  <text x="228" y="114" font-size="8" text-anchor="middle" fill="#475569">线性保持</text>

  <line x1="178" y1="143" x2="276" y2="143" stroke="#0f766e" stroke-width="1.0"/>
  <polygon points="274,140.5 280,143 274,145.5" fill="#0f766e"/>
  <text x="228" y="138" font-size="8" text-anchor="middle" fill="#0f766e">逐点立方再变换</text>

  <line x1="178" y1="167" x2="276" y2="167" stroke="#b91c1c" stroke-width="1.2"/>
  <polygon points="274,164.3 280,167 274,169.7" fill="#b91c1c"/>
  <text x="228" y="162" font-size="8" font-weight="700" text-anchor="middle" fill="#b91c1c">× (i2πn)² = −4π²n²</text>

  <g id="fourier-space" transform="translate(284, 6)">
{u2}
  </g>

  <line x1="18" y1="184" x2="458" y2="184" stroke="#94a3b8" stroke-width="0.8"/>
  <text x="238" y="200" font-size="9.5" font-weight="700" text-anchor="middle" fill="#111827">谱空间控制方程：dû_n / dt = (−0.5 + 0.04π²n²) û_n + DFT[u³]_n</text>
</svg>
'''
    out = os.path.join(HERE, "sol_25-26_q2a_dft.svg")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    print("Built", out)


if __name__ == "__main__":
    build()
