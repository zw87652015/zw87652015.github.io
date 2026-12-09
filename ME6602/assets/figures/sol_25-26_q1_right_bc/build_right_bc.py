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


def build() -> None:
    u1 = extract_body(os.path.join(HERE, "components", "before_elim.svg"))
    u2 = extract_body(os.path.join(HERE, "components", "after_elim.svg"))

    # Unit 1: x = 10..146 (w=136), wall at 126, hatch to 131
    # Connector: x = 152..204 (52 pt span, arrow 156..200 = 44 pt)
    # Unit 2: x = 210..346 (w=136)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="356pt" height="156pt" viewBox="0 0 356 156">
  <defs>
    <marker id="rbc-arrow" viewBox="0 0 10 8" refX="8.5" refY="4" markerWidth="7" markerHeight="5.5" orient="auto-start-reverse">
      <path d="M 0 0.8 L 9 4 L 0 7.2 z" fill="#111827"/>
    </marker>
  </defs>
  <style>
    text {{ font-family: Arial, "Microsoft YaHei", sans-serif; }}
    .s {{ font-size: 72%; }}
  </style>

  <!-- Unit 1: original 5-point stencil + insulated right wall -->
  <g id="before-elim" transform="translate(10, 10)">
{u1}
  </g>
  <text x="78" y="148" font-size="8.5" font-weight="700" text-anchor="middle" fill="#111827">原五点模板 + 绝热壁</text>

  <!-- Process connector -->
  <line x1="158" y1="75" x2="195" y2="75" fill="none" stroke="#111827" stroke-width="1.5"/>
  <polygon points="193,71.8 201,75 193,78.2" fill="#111827"/>
  <text x="180" y="66" font-size="8.5" font-weight="700" text-anchor="middle" fill="#0f766e">代入 T(4,j)</text>
  <text x="180" y="88" font-size="8" text-anchor="middle" fill="#475569">消去边界点</text>

  <!-- Unit 2: eliminated asymmetric stencil at i = 3 -->
  <g id="after-elim" transform="translate(210, 10)">
{u2}
  </g>
  <text x="278" y="148" font-size="8.5" font-weight="700" text-anchor="middle" fill="#111827">i = 3 消元后模板</text>
</svg>
'''
    out = os.path.join(HERE, "sol_25-26_q1_right_bc.svg")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    print("Built", out)


if __name__ == "__main__":
    build()
