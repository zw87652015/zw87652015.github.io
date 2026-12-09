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

    old = os.path.join(comp, "head_list_arrays.svg")
    if os.path.exists(old):
        os.remove(old)

    # Pure minimal 2-row linked-list diagram (304 x 122 pt, W:H = 2.49 <= 2.5)
    # No title, no fills, no "链尾", no rule sentence, no bottom array drawing
    elems = []
    specs = [
        ("I", "HEAD(1)", CHAINS[1], 36.0, "#1d4ed8"),
        ("II", "HEAD(2)", CHAINS[2], 88.0, "#0f766e"),
    ]
    xs = [96.0, 134.0, 172.0, 210.0, 248.0, 284.0]
    for label, hname, ch, yc, col in specs:
        elems.append(f'<text x="12" y="{yc + 3.2:.1f}" font-size="9" font-weight="700" fill="{col}">{label}</text>')
        elems.append(f'<rect x="27" y="{yc - 10:.1f}" width="44" height="20" rx="2" fill="none" stroke="{col}" stroke-width="1.1"/>')
        elems.append(f'<text x="49" y="{yc + 3.2:.1f}" font-size="8" font-weight="700" text-anchor="middle" fill="{col}">{hname}</text>')
        # Arrow HEAD -> first atom
        elems.append(f'<line x1="71" y1="{yc:.1f}" x2="{xs[0] - 15:.1f}" y2="{yc:.1f}" stroke="{col}" stroke-width="1.1"/>')
        elems.append(f'<polygon points="{xs[0] - 16.5:.1f},{yc - 2.3:.1f} {xs[0] - 11.5:.1f},{yc:.1f} {xs[0] - 16.5:.1f},{yc + 2.3:.1f}" fill="{col}"/>')

        for idx, atom in enumerate(ch):
            cx = xs[idx]
            elems.append(f'<circle cx="{cx:.1f}" cy="{yc:.1f}" r="10.5" fill="none" stroke="{col}" stroke-width="1.15"/>')
            elems.append(f'<text x="{cx:.1f}" y="{yc + 3.2:.1f}" font-size="8.5" font-weight="700" text-anchor="middle" fill="#111827">{atom}</text>')
            nx = xs[idx + 1]
            r_next = 9.0 if idx + 1 == len(ch) else 11.0
            elems.append(f'<line x1="{cx + 11:.1f}" y1="{yc:.1f}" x2="{nx - r_next - 3.5:.1f}" y2="{yc:.1f}" stroke="{col}" stroke-width="1.1"/>')
            elems.append(f'<polygon points="{nx - r_next - 5:.1f},{yc - 2.3:.1f} {nx - r_next:.1f},{yc:.1f} {nx - r_next - 5:.1f},{yc + 2.3:.1f}" fill="{col}"/>')

        # Minimal end-of-list 0 (dashed circle, no fill, no redundant text)
        ex = xs[-1]
        elems.append(f'<circle cx="{ex:.1f}" cy="{yc:.1f}" r="8.5" fill="none" stroke="#64748b" stroke-width="1.0" stroke-dasharray="2.5,2"/>')
        elems.append(f'<text x="{ex:.1f}" y="{yc + 3.1:.1f}" font-size="8.5" font-weight="700" text-anchor="middle" fill="#475569">0</text>')

    chains_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="304pt" height="122pt" viewBox="0 0 304 122">
  <style>text {{ font-family: Arial, "Microsoft YaHei", sans-serif; }}</style>
  {"".join(elems)}
</svg>
'''
    with open(os.path.join(comp, "cell_chains.svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(chains_svg)


def build() -> None:
    write_components()
    body = extract_body(os.path.join(HERE, "components", "cell_chains.svg"))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="304pt" height="122pt" viewBox="0 0 304 122">
  <style>text {{ font-family: Arial, "Microsoft YaHei", sans-serif; }}</style>
  <g id="cell-chains">
{body}
  </g>
</svg>
'''
    out = os.path.join(HERE, "sol_25-26_q4b_cell_list.svg")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    print("Built", out)


if __name__ == "__main__":
    build()
