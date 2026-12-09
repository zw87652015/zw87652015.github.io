import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))

CHAINS = {
    1: [7, 3, 5, 2, 1],
    2: [8, 10, 6, 4, 9],
}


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

    # Compute HEAD and LIST programmatically from CHAINS
    head = [CHAINS[1][0], CHAINS[2][0]]
    lst = [0] * 10
    owner = [0] * 10
    for cid, ch in CHAINS.items():
        for i, a in enumerate(ch):
            lst[a - 1] = ch[i + 1] if i + 1 < len(ch) else 0
            owner[a - 1] = cid

    # Component 1: Two directed neighbor chains (476 x 84)
    elems = []
    specs = [
        (1, "Cell I", "HEAD(1)", CHAINS[1], 28.0, "#1d4ed8", "#eff6ff"),
        (2, "Cell II", "HEAD(2)", CHAINS[2], 62.0, "#0f766e", "#f0fdfa"),
    ]
    xs = [126.0, 184.0, 242.0, 300.0, 358.0, 416.0]
    for cid, cname, hname, ch, yc, col, tint in specs:
        elems.append(f'<text x="12" y="{yc + 3:.1f}" font-size="9" font-weight="700" fill="{col}">{cname}</text>')
        elems.append(f'<rect x="52" y="{yc - 10:.1f}" width="46" height="20" rx="2" fill="{tint}" stroke="{col}" stroke-width="1.1"/>')
        elems.append(f'<text x="75" y="{yc + 3:.1f}" font-size="8" font-weight="700" text-anchor="middle" fill="{col}">{hname}</text>')
        # Arrow from HEAD box to first atom
        elems.append(f'<line x1="98" y1="{yc:.1f}" x2="{xs[0] - 16:.1f}" y2="{yc:.1f}" stroke="{col}" stroke-width="1.2"/>')
        elems.append(f'<polygon points="{xs[0] - 18:.1f},{yc - 2.6:.1f} {xs[0] - 12:.1f},{yc:.1f} {xs[0] - 18:.1f},{yc + 2.6:.1f}" fill="{col}"/>')
        for idx, atom in enumerate(ch):
            cx = xs[idx]
            elems.append(f'<circle cx="{cx:.1f}" cy="{yc:.1f}" r="11.5" fill="{tint}" stroke="{col}" stroke-width="1.3"/>')
            elems.append(f'<text x="{cx:.1f}" y="{yc + 3.3:.1f}" font-size="9" font-weight="700" text-anchor="middle" fill="#111827">{atom}</text>')
            # Arrow to next atom or 0
            nx = xs[idx + 1]
            r_next = 10.0 if idx + 1 == len(ch) else 12.0
            elems.append(f'<line x1="{cx + 12:.1f}" y1="{yc:.1f}" x2="{nx - r_next - 4:.1f}" y2="{yc:.1f}" stroke="{col}" stroke-width="1.2"/>')
            elems.append(f'<polygon points="{nx - r_next - 6:.1f},{yc - 2.6:.1f} {nx - r_next:.1f},{yc:.1f} {nx - r_next - 6:.1f},{yc + 2.6:.1f}" fill="{col}"/>')
        # End-of-list 0 marker
        ex = xs[-1]
        elems.append(f'<rect x="{ex - 9.5:.1f}" y="{yc - 9.5:.1f}" width="19" height="19" rx="2" fill="#fef2f2" stroke="#b91c1c" stroke-width="1.2"/>')
        elems.append(f'<text x="{ex:.1f}" y="{yc + 3.3:.1f}" font-size="9" font-weight="700" text-anchor="middle" fill="#b91c1c">0</text>')
        elems.append(f'<text x="{ex + 15:.1f}" y="{yc + 3:.1f}" font-size="8" fill="#b91c1c">链尾</text>')

    chains_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="476pt" height="84pt" viewBox="0 0 476 84">
  <style>text {{ font-family: Arial, "Microsoft YaHei", sans-serif; }}</style>
  <text x="238" y="10" font-size="9" font-weight="700" text-anchor="middle" fill="#111827">两晶胞内的虚线链表序列（按箭头方向依次遍历）</text>
  {"".join(elems)}
</svg>
'''
    with open(os.path.join(comp, "cell_chains.svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(chains_svg)

    # Component 2: HEAD[1..2] and LIST[1..10] array encoding (476 x 96)
    arr = []
    # HEAD array on left: x=14..86 (2 cells of 36 pt)
    hx0, hy0, hcw, ch_h = 14.0, 34.0, 36.0, 26.0
    arr.append(f'<text x="{hx0 + hcw:.1f}" y="14" font-size="9" font-weight="700" text-anchor="middle" fill="#111827">HEAD 数组</text>')
    for idx in range(2):
        cx = hx0 + idx * hcw
        col = "#1d4ed8" if idx == 0 else "#0f766e"
        tint = "#eff6ff" if idx == 0 else "#f0fdfa"
        lbl = "I (1)" if idx == 0 else "II (2)"
        arr.append(f'<text x="{cx + hcw / 2:.1f}" y="{hy0 - 5:.1f}" font-size="8" text-anchor="middle" fill="#64748b">{lbl}</text>')
        arr.append(f'<rect x="{cx:.1f}" y="{hy0:.1f}" width="{hcw:.1f}" height="{ch_h:.1f}" fill="{tint}" stroke="{col}" stroke-width="1.2"/>')
        arr.append(f'<text x="{cx + hcw / 2:.1f}" y="{hy0 + 17:.1f}" font-size="10" font-weight="700" text-anchor="middle" fill="{col}">{head[idx]}</text>')

    # LIST array on right: x=112..462 (10 cells of 35 pt)
    lx0, ly0, lcw = 112.0, 34.0, 35.0
    arr.append(f'<text x="{lx0 + 5 * lcw:.1f}" y="14" font-size="9" font-weight="700" text-anchor="middle" fill="#111827">LIST 数组（索引 i = 1, 2, …, 10）</text>')
    for i in range(10):
        cx = lx0 + i * lcw
        val = lst[i]
        is_c1 = owner[i] == 1
        col = "#1d4ed8" if is_c1 else "#0f766e"
        tint = "#eff6ff" if is_c1 else "#f0fdfa"
        val_col = "#b91c1c" if val == 0 else col
        arr.append(f'<text x="{cx + lcw / 2:.1f}" y="{ly0 - 5:.1f}" font-size="8" text-anchor="middle" fill="#64748b">{i + 1}</text>')
        arr.append(f'<rect x="{cx:.1f}" y="{ly0:.1f}" width="{lcw:.1f}" height="{ch_h:.1f}" fill="{tint}" stroke="#94a3b8" stroke-width="1.0"/>')
        arr.append(f'<text x="{cx + lcw / 2:.1f}" y="{ly0 + 17:.1f}" font-size="10" font-weight="700" text-anchor="middle" fill="{val_col}">{val}</text>')

    # Outer bold frame around LIST
    arr.append(f'<rect x="{lx0:.1f}" y="{ly0:.1f}" width="{10 * lcw:.1f}" height="{ch_h:.1f}" fill="none" stroke="#111827" stroke-width="1.2"/>')

    # Clean legend / example below arrays
    arr.append('<rect x="14" y="73" width="10" height="8" fill="#eff6ff" stroke="#1d4ed8" stroke-width="0.9"/>')
    arr.append('<text x="28" y="80" font-size="8" fill="#1d4ed8">Cell I 原子</text>')
    arr.append('<rect x="86" y="73" width="10" height="8" fill="#f0fdfa" stroke="#0f766e" stroke-width="0.9"/>')
    arr.append('<text x="100" y="80" font-size="8" fill="#0f766e">Cell II 原子</text>')
    arr.append('<text x="166" y="80" font-size="8" fill="#b91c1c">0 = 链尾终止符</text>')
    arr.append('<text x="242" y="80" font-size="8" fill="#475569">例：LIST(7)=3 (7→3)，LIST(8)=10 (8→10)</text>')

    arrays_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="476pt" height="92pt" viewBox="0 0 476 92">
  <style>text {{ font-family: Arial, "Microsoft YaHei", sans-serif; }}</style>
  {"".join(arr)}
</svg>
'''
    with open(os.path.join(comp, "head_list_arrays.svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(arrays_svg)


def build() -> None:
    write_components()
    u1 = extract_body(os.path.join(HERE, "components", "cell_chains.svg"))
    u2 = extract_body(os.path.join(HERE, "components", "head_list_arrays.svg"))

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="484pt" height="214pt" viewBox="0 0 484 214">
  <style>text {{ font-family: Arial, "Microsoft YaHei", sans-serif; }}</style>

  <g id="cell-chains" transform="translate(4, 6)">
{u1}
  </g>

  <!-- Encoding bridge -->
  <line x1="242" y1="92" x2="242" y2="111" stroke="#111827" stroke-width="1.3"/>
  <polygon points="239.2,109 242,115 244.8,109" fill="#111827"/>
  <text x="252" y="106" font-size="8" font-weight="700" fill="#475569">规则：首原子 → HEAD(c)，后继 a → b 写入 LIST(a) = b</text>

  <g id="head-list-arrays" transform="translate(4, 118)">
{u2}
  </g>
</svg>
'''
    out = os.path.join(HERE, "sol_25-26_q4b_cell_list.svg")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    print("Built", out)


if __name__ == "__main__":
    build()
