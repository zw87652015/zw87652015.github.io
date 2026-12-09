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

    old = os.path.join(comp, "pdf_area.svg")
    if os.path.exists(old):
        os.remove(old)

    s_min, s_max = -1.0 / 3.0, 1.0
    s0 = 0.2
    r0 = 0.375 + s0 - 0.375 * s0 * s0  # 0.56

    # Clean single CDF plot: s in [-0.48, 1.15] -> x in [48, 266], r in [0, 1.12] -> y in [176, 24]
    def cx(s):
        return 48.0 + (s - (-0.48)) / 1.63 * 218.0

    def cy(r):
        return 176.0 - (r / 1.12) * 152.0

    cdf_pts = []
    for k in range(61):
        s = s_min + (k / 60.0) * (s_max - s_min)
        r = 0.375 + s - 0.375 * s * s
        cdf_pts.append(f"{cx(s):.1f},{cy(r):.1f}")
    cdf_d = "M " + " L ".join(cdf_pts)

    cdf_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="292pt" height="202pt" viewBox="0 0 292 202">
  <style>text {{ font-family: Arial, "Microsoft YaHei", sans-serif; }}</style>

  <!-- Axes -->
  <line x1="48" y1="{cy(0):.1f}" x2="270" y2="{cy(0):.1f}" stroke="#475569" stroke-width="0.95"/>
  <polygon points="268,{cy(0) - 2.3:.1f} 274,{cy(0):.1f} 268,{cy(0) + 2.3:.1f}" fill="#475569"/>
  <text x="278" y="{cy(0) + 3:.1f}" font-size="9" font-style="italic" fill="#111827">s</text>

  <line x1="48" y1="{cy(0):.1f}" x2="48" y2="20" stroke="#475569" stroke-width="0.95"/>
  <polygon points="45.7,22 48,16 50.3,22" fill="#475569"/>
  <text x="55" y="25" font-size="9" fill="#111827">r = Φ(s)</text>

  <!-- Subtle upper/right reference guides at r=1, s=1 -->
  <line x1="48" y1="{cy(1.0):.1f}" x2="{cx(1.0):.1f}" y2="{cy(1.0):.1f}" stroke="#cbd5e1" stroke-width="0.8" stroke-dasharray="2.5,2.5"/>
  <line x1="{cx(1.0):.1f}" y1="{cy(1.0):.1f}" x2="{cx(1.0):.1f}" y2="{cy(0):.1f}" stroke="#cbd5e1" stroke-width="0.8" stroke-dasharray="2.5,2.5"/>

  <!-- Y ticks -->
  <line x1="44.5" y1="{cy(1.0):.1f}" x2="48" y2="{cy(1.0):.1f}" stroke="#475569" stroke-width="0.85"/>
  <text x="41" y="{cy(1.0) + 3:.1f}" font-size="8.5" text-anchor="end" fill="#475569">1</text>
  <text x="41" y="{cy(0) + 3:.1f}" font-size="8.5" text-anchor="end" fill="#475569">0</text>
  <line x1="44.5" y1="{cy(r0):.1f}" x2="48" y2="{cy(r0):.1f}" stroke="#1d4ed8" stroke-width="0.95"/>
  <text x="41" y="{cy(r0) + 3:.1f}" font-size="8.5" font-weight="700" text-anchor="end" fill="#1d4ed8">r₀=0.56</text>

  <!-- X ticks -->
  <line x1="{cx(s_min):.1f}" y1="{cy(0):.1f}" x2="{cx(s_min):.1f}" y2="{cy(0) + 3.5:.1f}" stroke="#475569" stroke-width="0.85"/>
  <text x="{cx(s_min):.1f}" y="{cy(0) + 15:.1f}" font-size="8.5" text-anchor="middle" fill="#475569">−1/3</text>
  <line x1="{cx(0):.1f}" y1="{cy(0):.1f}" x2="{cx(0):.1f}" y2="{cy(0) + 3.5:.1f}" stroke="#475569" stroke-width="0.85"/>
  <text x="{cx(0):.1f}" y="{cy(0) + 15:.1f}" font-size="8.5" text-anchor="middle" fill="#475569">0</text>
  <line x1="{cx(s0):.1f}" y1="{cy(0):.1f}" x2="{cx(s0):.1f}" y2="{cy(0) + 3.5:.1f}" stroke="#1d4ed8" stroke-width="0.95"/>
  <text x="{cx(s0):.1f}" y="{cy(0) + 15:.1f}" font-size="8.5" font-weight="700" text-anchor="middle" fill="#1d4ed8">s₀=0.20</text>
  <line x1="{cx(s_max):.1f}" y1="{cy(0):.1f}" x2="{cx(s_max):.1f}" y2="{cy(0) + 3.5:.1f}" stroke="#475569" stroke-width="0.85"/>
  <text x="{cx(s_max):.1f}" y="{cy(0) + 15:.1f}" font-size="8.5" text-anchor="middle" fill="#475569">1</text>

  <!-- Exact CDF curve in crisp black -->
  <path d="{cdf_d}" fill="none" stroke="#111827" stroke-width="1.8"/>
  <circle cx="{cx(s_min):.1f}" cy="{cy(0):.1f}" r="2.7" fill="#111827"/>
  <circle cx="{cx(s_max):.1f}" cy="{cy(1.0):.1f}" r="2.7" fill="#111827"/>

  <!-- Single-accent inverse-CDF mapping arrows r0 -> curve -> s0 -->
  <line x1="48" y1="{cy(r0):.1f}" x2="{cx(s0) - 6:.1f}" y2="{cy(r0):.1f}" stroke="#1d4ed8" stroke-width="1.3" stroke-dasharray="3.5,2.5"/>
  <polygon points="{cx(s0) - 8:.1f},{cy(r0) - 2.5:.1f} {cx(s0) - 2:.1f},{cy(r0):.1f} {cx(s0) - 8:.1f},{cy(r0) + 2.5:.1f}" fill="#1d4ed8"/>

  <line x1="{cx(s0):.1f}" y1="{cy(r0):.1f}" x2="{cx(s0):.1f}" y2="{cy(0) - 6:.1f}" stroke="#1d4ed8" stroke-width="1.3" stroke-dasharray="3.5,2.5"/>
  <polygon points="{cx(s0) - 2.5:.1f},{cy(0) - 8:.1f} {cx(s0):.1f},{cy(0) - 2:.1f} {cx(s0) + 2.5:.1f},{cy(0) - 8:.1f}" fill="#1d4ed8"/>
  <circle cx="{cx(s0):.1f}" cy="{cy(r0):.1f}" r="3.2" fill="#1d4ed8" stroke="#ffffff" stroke-width="0.8"/>
</svg>
'''
    with open(os.path.join(comp, "cdf_inverse.svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(cdf_svg)


def build() -> None:
    write_components()
    body = extract_body(os.path.join(HERE, "components", "cdf_inverse.svg"))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="292pt" height="202pt" viewBox="0 0 292 202">
  <style>text {{ font-family: Arial, "Microsoft YaHei", sans-serif; }}</style>
  <g id="cdf-inverse">
{body}
  </g>
</svg>
'''
    out = os.path.join(HERE, "sol_25-26_q3a_icdf.svg")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    print("Built", out)


if __name__ == "__main__":
    build()
