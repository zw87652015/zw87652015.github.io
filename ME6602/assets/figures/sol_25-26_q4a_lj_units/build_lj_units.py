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

    def lx(rs):
        return 38.0 + (rs - 0.75) / 1.80 * 194.0

    def ly(pe):
        return 164.0 - (pe - (-1.25)) / 2.60 * 134.0

    pts = []
    for k in range(120):
        rs = 0.942 + (k / 119.0) * (2.50 - 0.942)
        inv6 = (1.0 / rs) ** 6
        pe = 4.0 * (inv6 * inv6 - inv6)
        if pe <= 1.28:
            pts.append(f"{lx(rs):.1f},{ly(pe):.1f}")
    lj_d = "M " + " L ".join(pts)

    r_min = 2.0 ** (1.0 / 6.0)
    x_sig, y_zero = lx(1.0), ly(0.0)
    x_min, y_min = lx(r_min), ly(-1.0)

    lj_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="250pt" height="192pt" viewBox="0 0 250 192">
  <style>text {{ font-family: Arial, "Microsoft YaHei", sans-serif; }}</style>
  <text x="128" y="13" font-size="9" font-weight="700" text-anchor="middle" fill="#111827">Lennard-Jones 势能曲线与特征尺度</text>
  <text x="128" y="24" font-size="8" text-anchor="middle" fill="#64748b">Φ(r) = 4ε₀[(σ/r)¹² − (σ/r)⁶]</text>

  <!-- Axes -->
  <line x1="38" y1="{y_zero:.1f}" x2="236" y2="{y_zero:.1f}" stroke="#475569" stroke-width="0.9"/>
  <polygon points="234,{y_zero - 2.2:.1f} 240,{y_zero:.1f} 234,{y_zero + 2.2:.1f}" fill="#475569"/>
  <text x="242" y="{y_zero + 3:.1f}" font-size="8" font-style="italic" fill="#111827">r</text>

  <line x1="38" y1="168" x2="38" y2="31" stroke="#475569" stroke-width="0.9"/>
  <polygon points="35.8,33 38,27 40.2,33" fill="#475569"/>
  <text x="44" y="37" font-size="8" fill="#475569">Φ(r)/ε₀</text>

  <!-- Y ticks -->
  <line x1="35" y1="{ly(1.0):.1f}" x2="38" y2="{ly(1.0):.1f}" stroke="#475569" stroke-width="0.8"/>
  <text x="32" y="{ly(1.0) + 3:.1f}" font-size="8" text-anchor="end" fill="#64748b">+1</text>
  <text x="32" y="{y_zero + 3:.1f}" font-size="8" text-anchor="end" fill="#64748b">0</text>
  <line x1="35" y1="{y_min:.1f}" x2="38" y2="{y_min:.1f}" stroke="#0f766e" stroke-width="0.9"/>
  <text x="32" y="{y_min + 3:.1f}" font-size="8" font-weight="700" text-anchor="end" fill="#0f766e">−1</text>

  <!-- Guide lines -->
  <line x1="{x_sig:.1f}" y1="{y_zero:.1f}" x2="{x_sig:.1f}" y2="164" stroke="#1d4ed8" stroke-width="1.0" stroke-dasharray="2.5,2"/>
  <line x1="38" y1="{y_min:.1f}" x2="{x_min:.1f}" y2="{y_min:.1f}" stroke="#0f766e" stroke-width="1.0" stroke-dasharray="2.5,2"/>

  <!-- Double arrow for well depth eps_0 at r_min -->
  <line x1="{x_min:.1f}" y1="{y_zero + 5:.1f}" x2="{x_min:.1f}" y2="{y_min - 5:.1f}" stroke="#0f766e" stroke-width="1.3"/>
  <polygon points="{x_min - 2.3:.1f},{y_zero + 7:.1f} {x_min:.1f},{y_zero + 1:.1f} {x_min + 2.3:.1f},{y_zero + 7:.1f}" fill="#0f766e"/>
  <polygon points="{x_min - 2.3:.1f},{y_min - 7:.1f} {x_min:.1f},{y_min - 1:.1f} {x_min + 2.3:.1f},{y_min - 7:.1f}" fill="#0f766e"/>

  <!-- LJ curve -->
  <path d="{lj_d}" fill="none" stroke="#111827" stroke-width="1.7"/>

  <!-- Key points -->
  <circle cx="{x_sig:.1f}" cy="{y_zero:.1f}" r="3.2" fill="#1d4ed8" stroke="#ffffff" stroke-width="0.8"/>
  <circle cx="{x_min:.1f}" cy="{y_min:.1f}" r="3.2" fill="#0f766e" stroke="#ffffff" stroke-width="0.8"/>

  <!-- Direct annotations completely clear of the curve -->
  <text x="{x_sig + 12:.1f}" y="{y_zero - 31:.1f}" font-size="8.5" font-weight="700" fill="#1d4ed8">r = σ</text>
  <text x="{x_sig + 12:.1f}" y="{y_zero - 20:.1f}" font-size="8" fill="#1d4ed8">0.3523 nm</text>

  <!-- Well depth annotation placed in wide-open lower-right whitespace with crisp horizontal pointer -->
  <line x1="{x_min + 3:.1f}" y1="{y_min:.1f}" x2="146" y2="{y_min:.1f}" stroke="#0f766e" stroke-width="0.8" stroke-dasharray="2,2"/>
  <text x="150" y="{y_min - 6:.1f}" font-size="8.5" font-weight="700" fill="#0f766e">势阱深度 ε₀</text>
  <text x="150" y="{y_min + 6:.1f}" font-size="8" fill="#0f766e">3.200×10⁻²⁰ J</text>

  <!-- X-axis ticks above zero line to stay clear of negative LJ curve -->
  <text x="{x_sig:.1f}" y="175" font-size="8" font-weight="700" text-anchor="middle" fill="#1d4ed8">σ</text>
  <line x1="{lx(1.5):.1f}" y1="{y_zero - 3:.1f}" x2="{lx(1.5):.1f}" y2="{y_zero:.1f}" stroke="#64748b" stroke-width="0.8"/>
  <text x="{lx(1.5):.1f}" y="{y_zero - 6:.1f}" font-size="8" text-anchor="middle" fill="#64748b">1.5σ</text>
  <line x1="{lx(2.0):.1f}" y1="{y_zero - 3:.1f}" x2="{lx(2.0):.1f}" y2="{y_zero:.1f}" stroke="#64748b" stroke-width="0.8"/>
  <text x="{lx(2.0):.1f}" y="{y_zero - 6:.1f}" font-size="8" text-anchor="middle" fill="#64748b">2.0σ</text>

  <text x="136" y="187" font-size="8" text-anchor="middle" fill="#475569">无量纲化：r* = r/σ，Φ* = Φ/ε₀</text>
</svg>
'''
    with open(os.path.join(comp, "lj_curve.svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(lj_svg)

    dim_svg = '''<svg xmlns="http://www.w3.org/2000/svg" width="180pt" height="192pt" viewBox="0 0 180 192">
  <style>text { font-family: Arial, "Microsoft YaHei", sans-serif; }</style>
  <text x="90" y="13" font-size="9" font-weight="700" text-anchor="middle" fill="#111827">量纲合成：时间单位 τ</text>
  <text x="90" y="24" font-size="8" text-anchor="middle" fill="#64748b">由牛顿第二定律 m d²r/dt² = −dΦ/dr</text>

  <line x1="12" y1="36" x2="12" y2="54" stroke="#1d4ed8" stroke-width="2.5"/>
  <text x="20" y="44" font-size="8" font-weight="700" fill="#1d4ed8">长度基准 σ</text>
  <text x="20" y="55" font-size="8.5" fill="#111827">3.523 × 10⁻¹⁰ m</text>

  <line x1="12" y1="64" x2="12" y2="82" stroke="#0f766e" stroke-width="2.5"/>
  <text x="20" y="72" font-size="8" font-weight="700" fill="#0f766e">能量基准 ε₀ = 2318.8 k_B</text>
  <text x="20" y="83" font-size="8.5" fill="#111827">3.200 × 10⁻²⁰ J</text>

  <line x1="12" y1="92" x2="12" y2="110" stroke="#475569" stroke-width="2.5"/>
  <text x="20" y="100" font-size="8" font-weight="700" fill="#334155">原子质量 m = M / N_A</text>
  <text x="20" y="111" font-size="8.5" fill="#111827">9.746 × 10⁻²⁶ kg</text>

  <line x1="10" y1="122" x2="170" y2="122" stroke="#cbd5e1" stroke-width="0.9"/>
  <text x="90" y="137" font-size="8.5" text-anchor="middle" fill="#475569">令 (mσ / τ²) = (ε₀ / σ)</text>

  <text x="90" y="157" font-size="10" font-weight="700" text-anchor="middle" fill="#b91c1c">τ = σ √(m / ε₀)</text>
  <text x="90" y="173" font-size="9.5" font-weight="700" text-anchor="middle" fill="#111827">= 6.148 × 10⁻¹³ s</text>
  <text x="90" y="186" font-size="8" text-anchor="middle" fill="#64748b">(≈ 0.615 ps)</text>
</svg>
'''
    with open(os.path.join(comp, "dim_bridge.svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(dim_svg)


def build() -> None:
    write_components()
    u1 = extract_body(os.path.join(HERE, "components", "lj_curve.svg"))
    u2 = extract_body(os.path.join(HERE, "components", "dim_bridge.svg"))

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="468pt" height="200pt" viewBox="0 0 468 200">
  <style>text {{ font-family: Arial, "Microsoft YaHei", sans-serif; }}</style>
  <g id="lj-curve" transform="translate(4, 4)">
{u1}
  </g>
  <line x1="258" y1="100" x2="278" y2="100" stroke="#111827" stroke-width="1.4"/>
  <polygon points="276,97.0 283,100 276,103.0" fill="#111827"/>
  <g id="dim-bridge" transform="translate(284, 4)">
{u2}
  </g>
</svg>
'''
    out = os.path.join(HERE, "sol_25-26_q4a_lj_units.svg")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    print("Built", out)


if __name__ == "__main__":
    build()
