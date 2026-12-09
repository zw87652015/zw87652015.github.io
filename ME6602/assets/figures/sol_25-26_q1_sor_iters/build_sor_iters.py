from fractions import Fraction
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


def compute_iterations():
    w = Fraction(3, 2)
    T = [[Fraction(0) for _ in range(5)] for _ in range(5)]
    for j in range(1, 4):
        T[0][j] = Fraction(5)
    for i in range(1, 4):
        T[i][0] = Fraction(200)
        T[i][4] = Fraction(0)

    iters = []
    for _ in range(2):
        gs_grid = {}
        sor_grid = {}
        for j in range(1, 4):
            for i in range(1, 4):
                old = T[i][j]
                if i < 3:
                    gs = (T[i - 1][j] + T[i + 1][j] + T[i][j - 1] + T[i][j + 1]) / 4
                else:
                    gs = (T[2][j] + Fraction(3, 2) * T[3][j - 1] + Fraction(3, 2) * T[3][j + 1]) / 4
                new = w * gs + (1 - w) * old
                T[i][j] = new
                gs_grid[(i, j)] = gs
                sor_grid[(i, j)] = new
        iters.append((gs_grid, sor_grid))
    return iters


def render_values(gs_grid, sor_grid, ox: float, oy: float) -> str:
    # Plate cells inside plate_grid: x = 26 + (i-1)*52 + 26, y = 16 + (3-j)*45 + 22.5
    lines = []
    for j in (3, 2, 1):
        cy = oy + 16 + (3 - j) * 45 + 22.5
        for i in (1, 2, 3):
            cx = ox + 26 + (i - 1) * 52 + 26
            sor_s = f"{float(sor_grid[(i, j)]):.4f}"
            gs_s = f"{float(gs_grid[(i, j)]):.4f}"
            lines.append(f'    <text x="{cx:.1f}" y="{cy - 2.5:.1f}" font-size="8.5" font-weight="700" text-anchor="middle" fill="#111827">{sor_s}</text>')
            lines.append(f'    <text x="{cx:.1f}" y="{cy + 9.5:.1f}" font-size="8" text-anchor="middle" fill="#1d4ed8">{gs_s}</text>')
    return "\n".join(lines)


def build() -> None:
    t0_body = extract_body(os.path.join(HERE, "components", "state_t0.svg"))
    plate_body = extract_body(os.path.join(HERE, "components", "plate_grid.svg"))
    (gs1, sor1), (gs2, sor2) = compute_iterations()

    # Horizontal layout inside W = 500 pt:
    # Unit 1 (T0): x = 4..46 (w=42, h=46), y = 66..112
    # Conn 1: x = 51..79 (28 pt arrow, 5 pt gaps; centered at 65)
    # Unit 2 (T1): x = 84..270 (w=186, h=178), y = 6..184
    # Conn 2: x = 275..303 (28 pt arrow, 5 pt gaps; centered at 289)
    # Unit 3 (T2): x = 308..494 (w=186, h=178), y = 6..184
    vals1 = render_values(gs1, sor1, 84, 6)
    vals2 = render_values(gs2, sor2, 308, 6)

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="500pt" height="228pt" viewBox="0 0 500 228">
  <defs>
    <marker id="sor-arrow" viewBox="0 0 10 8" refX="8.5" refY="4" markerWidth="6.5" markerHeight="5" orient="auto">
      <path d="M 0 0.8 L 9 4 L 0 7.2 z" fill="#111827"/>
    </marker>
    <symbol id="plate-frame" viewBox="0 0 186 178">
{plate_body}
    </symbol>
  </defs>
  <style>
    text {{ font-family: Arial, "Microsoft YaHei", sans-serif; }}
    .s {{ font-size: 72%; }}
  </style>

  <!-- Unit 1: Initial state T^0 = 0 -->
  <g id="state-t0" transform="translate(4, 66)">
{t0_body}
  </g>
  <text x="23" y="126" font-size="8.5" font-weight="700" text-anchor="middle" fill="#111827">初值</text>

  <!-- Connector 1: Iter 1 -->
  <line x1="51" y1="89" x2="73" y2="89" fill="none" stroke="#111827" stroke-width="1.5"/>
  <polygon points="71.5,86 79,89 71.5,92" fill="#111827"/>
  <text x="65" y="81" font-size="8" font-weight="700" text-anchor="middle" fill="#111827">Iter 1</text>
  <text x="65" y="100" font-size="8" text-anchor="middle" fill="#475569">&#x03C9;=1.5</text>

  <!-- Unit 2: Plate T^1 -->
  <g id="plate-t1">
    <use href="#plate-frame" x="84" y="6" width="186" height="178"/>
{vals1}
  </g>
  <text x="158" y="198" font-size="9" font-weight="700" text-anchor="start" fill="#111827">第 1 次迭代 T<tspan class="s" font-size="6.5" dy="-2.8">1</tspan><tspan dy="2.8"/></text>

  <!-- Connector 2: Iter 2 -->
  <line x1="275" y1="89" x2="297" y2="89" fill="none" stroke="#111827" stroke-width="1.5"/>
  <polygon points="295.5,86 303,89 295.5,92" fill="#111827"/>
  <text x="289" y="81" font-size="8" font-weight="700" text-anchor="middle" fill="#111827">Iter 2</text>
  <text x="289" y="100" font-size="8" text-anchor="middle" fill="#475569">&#x03C9;=1.5</text>

  <!-- Unit 3: Plate T^2 -->
  <g id="plate-t2">
    <use href="#plate-frame" x="308" y="6" width="186" height="178"/>
{vals2}
  </g>
  <text x="382" y="198" font-size="9" font-weight="700" text-anchor="start" fill="#111827">第 2 次迭代 T<tspan class="s" font-size="6.5" dy="-2.8">2</tspan><tspan dy="2.8"/></text>

  <!-- Bottom semantic key (start-aligned multi-tspan for universal SVG rendering, no box) -->
  <text x="128" y="218" font-size="8" font-weight="700" text-anchor="start" fill="#111827">上行黑字：SOR 解 T<tspan class="s" font-size="5.8" dy="-2.2">l</tspan><tspan dy="2.2"> (&#x00B0;C)</tspan></text>
  <text x="252" y="218" font-size="8" text-anchor="middle" fill="#94a3b8">&#x00B7;</text>
  <text x="266" y="218" font-size="8" font-weight="600" text-anchor="start" fill="#1d4ed8">下行蓝字：GS 中间值 T<tspan class="s" font-size="5.8" dy="2">GS</tspan><tspan dy="-2"/></text>
</svg>
'''
    out = os.path.join(HERE, "sol_25-26_q1_sor_iters.svg")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    print("Built", out)


if __name__ == "__main__":
    build()
