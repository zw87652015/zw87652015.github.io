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

    # Component 1: Cubic Andersen piston box + thermostat heat bath (212 x 204)
    hatches = []
    for k in range(11):
        hx = 36 + k * 10
        hatches.append(f'<line x1="{hx}" y1="68" x2="{hx + 7}" y2="59" stroke="#64748b" stroke-width="0.7"/>')

    atoms = [
        (56, 108), (88, 102), (118, 118),
        (66, 138), (100, 148), (124, 155), (52, 160),
    ]
    atom_svg = []
    for idx, (ax, ay) in enumerate(atoms):
        col = "#1d4ed8" if idx == 1 else "#334155"
        atom_svg.append(f'<circle cx="{ax}" cy="{ay}" r="4.8" fill="{col}" fill-opacity="0.16" stroke="{col}" stroke-width="1.2"/>')

    piston_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="212pt" height="204pt" viewBox="0 0 212 204">
  <style>text {{ font-family: Arial, "Microsoft YaHei", sans-serif; }}</style>
  <text x="106" y="13" font-size="9" font-weight="700" text-anchor="middle" fill="#111827">Andersen 立方活塞箱与热浴</text>
  <text x="106" y="24" font-size="8" text-anchor="middle" fill="#64748b">各向同性缩放：r_i = s_i · V^(1/3)</text>

  <!-- External pressure P pushing down -->
  <line x1="88" y1="31" x2="88" y2="51" stroke="#b91c1c" stroke-width="1.5"/>
  <polygon points="84.8,49 88,56 91.2,49" fill="#b91c1c"/>
  <text x="95" y="42" font-size="8.5" font-weight="700" fill="#b91c1c">外压 P</text>

  <!-- Movable piston bar (mass Q) -->
  <rect x="34" y="59" width="108" height="10" fill="#f1f5f9" stroke="#111827" stroke-width="1.3"/>
  {"".join(hatches)}
  <text x="148" y="67" font-size="8" font-weight="700" fill="#111827">活塞质量 Q</text>

  <!-- Cubic box walls -->
  <line x1="34" y1="69" x2="34" y2="174" stroke="#111827" stroke-width="1.4"/>
  <line x1="34" y1="174" x2="142" y2="174" stroke="#111827" stroke-width="1.4"/>
  <line x1="142" y1="69" x2="142" y2="174" stroke="#0f766e" stroke-width="1.4" stroke-dasharray="3.5,2.5"/>

  <!-- Internal virial pressure Tr(T) pushing up (cleanly inside box, no combining diacritic) -->
  <line x1="76" y1="88" x2="76" y2="75" stroke="#1d4ed8" stroke-width="1.4"/>
  <polygon points="73.2,77 76,71 78.8,77" fill="#1d4ed8"/>
  <text x="84" y="84" font-size="8" font-weight="700" fill="#1d4ed8">内压 Tr(T)</text>

  <!-- Atoms inside box -->
  {"".join(atom_svg)}
  <!-- Force vector on highlighted atom -->
  <line x1="93" y1="104" x2="111" y2="110" stroke="#1d4ed8" stroke-width="1.2"/>
  <polygon points="108.5,111.8 115,111.5 110.5,107.2" fill="#1d4ed8"/>
  <text x="117" y="110" font-size="8" font-weight="700" fill="#1d4ed8">f_i</text>

  <!-- Side length dimension -->
  <line x1="22" y1="72" x2="22" y2="171" stroke="#64748b" stroke-width="0.9"/>
  <polygon points="19.8,74 22,69 24.2,74" fill="#64748b"/>
  <polygon points="19.8,169 22,174 24.2,169" fill="#64748b"/>
  <text x="17" y="124" font-size="8" text-anchor="end" fill="#475569">V¹/³</text>

  <!-- Thermostat / Heat bath on right side (clean white fill + teal stroke) -->
  <rect x="155" y="92" width="54" height="68" rx="2" fill="#ffffff" stroke="#0f766e" stroke-width="1.2"/>
  <text x="182" y="114" font-size="8.5" font-weight="700" text-anchor="middle" fill="#0f766e">恒温热浴</text>
  <text x="182" y="128" font-size="8" text-anchor="middle" fill="#0f766e">目标 T₀</text>
  <text x="182" y="143" font-size="8" text-anchor="middle" fill="#475569">控温变量 s_N</text>

  <!-- Heat exchange arrows -->
  <line x1="136" y1="120" x2="151" y2="120" stroke="#0f766e" stroke-width="1.1"/>
  <polygon points="149,117.7 155,120 149,122.3" fill="#0f766e"/>
  <line x1="155" y1="131" x2="140" y2="131" stroke="#0f766e" stroke-width="1.1"/>
  <polygon points="142,128.7 136,131 142,133.3" fill="#0f766e"/>

  <text x="104" y="191" font-size="8" text-anchor="middle" fill="#475569">压浴采样 NPH，耦合热浴控温得 NPT</text>
</svg>
'''
    with open(os.path.join(comp, "piston_box.svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(piston_svg)

    # Component 2: Clean typographic coupled equations (white bg + left accent bars, zero combining diacritics!)
    loop_svg = '''<svg xmlns="http://www.w3.org/2000/svg" width="256pt" height="204pt" viewBox="0 0 256 204">
  <style>text { font-family: Arial, "Microsoft YaHei", sans-serif; }</style>
  <text x="128" y="13" font-size="9" font-weight="700" text-anchor="middle" fill="#111827">NPT 扩展系统耦合动力学方程</text>
  <text x="128" y="24" font-size="8" text-anchor="middle" fill="#64748b">L = K + (Q/2)(dV/dt)² − U(sV¹/³) − PV</text>

  <!-- Block 1: Scaled atomic coordinates (clean white frame + blue left accent) -->
  <rect x="10" y="34" width="236" height="44" fill="#ffffff" stroke="#cbd5e1" stroke-width="0.9"/>
  <rect x="10" y="34" width="3.2" height="44" fill="#1d4ed8"/>
  <text x="20" y="48" font-size="8.5" font-weight="700" fill="#1d4ed8">① 原子缩放坐标（v_i = V¹/³ ds_i/dt）</text>
  <text x="130" y="67" font-size="9" font-weight="700" text-anchor="middle" fill="#111827">d²s_i/dt² = f_i/(mV¹/³) − (2/3)(ds_i/dt)(dV/dt)/V</text>

  <!-- Bidirectional coupling arrows between Atoms and Piston -->
  <line x1="74" y1="78" x2="74" y2="95" stroke="#1d4ed8" stroke-width="1.2"/>
  <polygon points="71.4,93 74,99 76.6,93" fill="#1d4ed8"/>
  <text x="68" y="92" font-size="8" text-anchor="end" fill="#1d4ed8">瞬时内压 Tr(T)</text>

  <line x1="182" y1="99" x2="182" y2="82" stroke="#b91c1c" stroke-width="1.2"/>
  <polygon points="179.4,84 182,78 184.6,84" fill="#b91c1c"/>
  <text x="188" y="92" font-size="8" fill="#b91c1c">缩放阻尼 (dV/dt)/V</text>

  <!-- Block 2: Volume piston dynamics (clean white frame + red left accent) -->
  <rect x="10" y="99" width="236" height="38" fill="#ffffff" stroke="#cbd5e1" stroke-width="0.9"/>
  <rect x="10" y="99" width="3.2" height="38" fill="#b91c1c"/>
  <text x="20" y="113" font-size="8.5" font-weight="700" fill="#b91c1c">② 体积活塞动力学（恒压压浴）</text>
  <text x="130" y="129" font-size="9.5" font-weight="700" text-anchor="middle" fill="#111827">d²V / dt² = [ Tr(T) − P ] / Q</text>

  <!-- Coupling arrow to Thermostat -->
  <line x1="128" y1="137" x2="128" y2="152" stroke="#0f766e" stroke-width="1.2" stroke-dasharray="2.5,2"/>
  <polygon points="125.4,150 128,156 130.6,150" fill="#0f766e"/>

  <!-- Block 3: Thermostat temperature control (clean white frame + teal left accent) -->
  <rect x="10" y="156" width="236" height="40" fill="#ffffff" stroke="#cbd5e1" stroke-width="0.9"/>
  <rect x="10" y="156" width="3.2" height="40" fill="#0f766e"/>
  <text x="20" y="170" font-size="8.5" font-weight="700" fill="#0f766e">③ 恒温控制（E_k = Σ ½mv_i² = (3/2) N k_B T）</text>
  <text x="130" y="187" font-size="8.5" text-anchor="middle" fill="#111827">速度标定 / Nosé–Hoover 扩展热浴 / Andersen 随机碰撞</text>
</svg>
'''
    with open(os.path.join(comp, "npt_coupling.svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(loop_svg)


def build() -> None:
    write_components()
    u1 = extract_body(os.path.join(HERE, "components", "piston_box.svg"))
    u2 = extract_body(os.path.join(HERE, "components", "npt_coupling.svg"))

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="484pt" height="212pt" viewBox="0 0 484 212">
  <style>text {{ font-family: Arial, "Microsoft YaHei", sans-serif; }}</style>
  <g id="piston-box" transform="translate(4, 4)">
{u1}
  </g>
  <line x1="220" y1="16" x2="220" y2="196" stroke="#e2e8f0" stroke-width="0.8"/>
  <g id="npt-coupling" transform="translate(224, 4)">
{u2}
  </g>
</svg>
'''
    out = os.path.join(HERE, "sol_25-26_q4c_andersen.svg")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    print("Built", out)


if __name__ == "__main__":
    build()
