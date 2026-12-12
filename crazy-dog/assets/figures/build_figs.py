import pathlib, math

FIGS_ROOT = pathlib.Path(__file__).resolve().parent
STYLE = '  <style>text { font-family: Arial, "Microsoft YaHei", sans-serif; }</style>'

def arrow_line(x1, y1, x2, y2, color="#111827", sw=1.3, head_len=6.2, head_w=4.6):
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy)
    if L < 1e-6:
        return ""
    ux, uy = dx / L, dy / L
    px, py = -uy, ux
    bx, by = x2 - head_len * ux, y2 - head_len * uy
    lx, ly = x2 - (head_len - 1.2) * ux, y2 - (head_len - 1.2) * uy
    p1x, p1y = bx + 0.5 * head_w * px, by + 0.5 * head_w * py
    p2x, p2y = bx - 0.5 * head_w * px, by - 0.5 * head_w * py
    return (
        f'  <line x1="{x1:.1f}" y1="{y1:.1f}" x2="{lx:.1f}" y2="{ly:.1f}" stroke="{color}" stroke-width="{sw}"/>\n'
        f'  <polygon points="{p1x:.1f},{p1y:.1f} {x2:.1f},{y2:.1f} {p2x:.1f},{p2y:.1f}" fill="{color}"/>'
    )

def write_fig(name, w, h, components, composite_elems):
    fdir = FIGS_ROOT / name
    cdir = fdir / "components"
    cdir.mkdir(parents=True, exist_ok=True)
    for cname, (cw, ch, cbody) in components.items():
        csvg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{cw}pt" height="{ch}pt" viewBox="0 0 {cw} {ch}">\n{STYLE}\n{cbody}\n</svg>\n'
        (cdir / f"{cname}.svg").write_text(csvg, encoding="utf-8")
    out = f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}pt" height="{h}pt" viewBox="0 0 {w} {h}">\n{STYLE}\n{composite_elems}\n</svg>\n'
    (fdir / f"{name}.svg").write_text(out, encoding="utf-8")

def build_all():
    # 1. t3_ex: Endoreversible Carnot heat engine
    u_src = '  <rect x="1" y="1" width="118" height="26" rx="4" fill="#ffffff" stroke="#b91c1c" stroke-width="1.4"/>\n  <text x="60" y="17.5" font-size="9.5" text-anchor="middle" fill="#111827">Heat source<tspan dx="3.5" font-style="italic">T</tspan><tspan font-size="7" dy="2.5">H</tspan></text>'
    u_ths = '  <rect x="1" y="1" width="94" height="24" fill="#ffffff" stroke="#111827" stroke-width="1.3"/>\n  <text x="48" y="16.5" font-size="9.5" text-anchor="middle" fill="#111827"><tspan font-style="italic">T</tspan><tspan font-size="7" dy="2.5">H</tspan><tspan dx="0.8" font-size="7.5" dy="-6">*</tspan></text>'
    u_eng = '  <rect x="1" y="1" width="62" height="26" rx="13" fill="#dae3f3" stroke="#2f528f" stroke-width="1.4"/>\n  <text x="32" y="17.5" font-size="9" text-anchor="middle" fill="#111827">Engine</text>'
    u_tls = '  <rect x="1" y="1" width="94" height="24" fill="#ffffff" stroke="#111827" stroke-width="1.3"/>\n  <text x="48" y="16.5" font-size="9.5" text-anchor="middle" fill="#111827"><tspan font-style="italic">T</tspan><tspan font-size="7" dy="2.5">L</tspan><tspan dx="0.8" font-size="7.5" dy="-6">*</tspan></text>'
    u_snk = '  <rect x="1" y="1" width="118" height="26" rx="4" fill="#ffffff" stroke="#2f528f" stroke-width="1.4"/>\n  <text x="60" y="17.5" font-size="9.5" text-anchor="middle" fill="#111827">Heat sink<tspan dx="3.5" font-style="italic">T</tspan><tspan font-size="7" dy="2.5">L</tspan></text>'

    t3_comp = "\n".join([
        f'  <g id="u-source" transform="translate(46, 10)">\n{u_src}\n  </g>',
        arrow_line(106, 42, 106, 68, "#b91c1c", 1.3),
        '  <text x="116" y="58" font-size="9" fill="#b91c1c"><tspan font-style="italic">Q</tspan><tspan font-size="6.8" dy="2.5">H</tspan></text>',
        f'  <g id="u-ths" transform="translate(58, 72)">\n{u_ths}\n  </g>',
        arrow_line(106, 102, 106, 122, "#b91c1c", 1.3),
        f'  <g id="u-eng" transform="translate(74, 126)">\n{u_eng}\n  </g>',
        arrow_line(142, 140, 180, 140, "#1d4ed8", 1.3),
        '  <text x="185" y="143" font-size="9" fill="#1d4ed8"><tspan font-style="italic">W</tspan><tspan font-size="6.8" dy="2.5">net</tspan></text>',
        arrow_line(106, 158, 106, 178, "#b91c1c", 1.3),
        f'  <g id="u-tls" transform="translate(58, 182)">\n{u_tls}\n  </g>',
        arrow_line(106, 212, 106, 238, "#b91c1c", 1.3),
        '  <text x="116" y="228" font-size="9" fill="#b91c1c"><tspan font-style="italic">Q</tspan><tspan font-size="6.8" dy="2.5">L</tspan></text>',
        f'  <g id="u-sink" transform="translate(46, 242)">\n{u_snk}\n  </g>',
    ])
    write_fig("t3_ex", 236, 280, {"source": (120, 28, u_src), "th_star": (96, 26, u_ths), "engine": (64, 28, u_eng), "tl_star": (96, 26, u_tls), "sink": (120, 28, u_snk)}, t3_comp)

    # 2. t4_ex: Vertical wall falling oil film
    pts_oil = " ".join(f"{76 + 70*(k/20):.1f},{68 + 46*(k/20)*(2 - k/20):.1f}" for k in range(21))
    vecs_oil = "\n".join(arrow_line(76 + 70*s, 68, 76 + 70*s, 68 + 46*s*(2 - s), "#1d4ed8", 1.1, 5.2, 4.0) for s in [0.25, 0.5, 0.75, 1.0])
    t4_ex = "\n".join([
        '  <rect x="76" y="36" width="70" height="142" fill="#dae3f3" stroke="none"/>',
        '  <rect x="62" y="36" width="14" height="142" fill="#e2e8f0" stroke="#111827" stroke-width="1.3"/>',
        '  <line x1="76" y1="36" x2="76" y2="178" stroke="#111827" stroke-width="1.4"/>',
        '  <line x1="146" y1="36" x2="146" y2="178" stroke="#475569" stroke-width="1.0" stroke-dasharray="4,3"/>',
        arrow_line(76, 36, 76, 12, "#111827", 1.1, 5.5, 4.2),
        arrow_line(76, 36, 104, 36, "#111827", 1.1, 5.5, 4.2),
        '  <text x="67" y="16" font-size="9" font-style="italic" fill="#111827">z</text>',
        '  <text x="108" y="33" font-size="9" font-style="italic" fill="#111827">x</text>',
        '  <line x1="76" y1="68" x2="146" y2="68" stroke="#64748b" stroke-width="0.9"/>',
        f'  <polyline points="{pts_oil}" fill="none" stroke="#1d4ed8" stroke-width="1.4"/>',
        vecs_oil,
        '  <text x="102" y="131" font-size="9" fill="#1d4ed8"><tspan font-style="italic">w</tspan>(<tspan font-style="italic">x</tspan>)</text>',
        arrow_line(98, 164, 77, 164, "#475569", 0.9, 4.8, 3.6),
        arrow_line(124, 164, 145, 164, "#475569", 0.9, 4.8, 3.6),
        '  <text x="111" y="167" font-size="9" font-style="italic" text-anchor="middle" fill="#111827">h</text>',
        '  <text x="56" y="102" font-size="8.5" text-anchor="end" fill="#111827">Fixed</text>',
        '  <text x="56" y="114" font-size="8.5" text-anchor="end" fill="#111827">wall</text>',
        '  <text x="154" y="56" font-size="8.5" fill="#111827">Air, <tspan font-style="italic">P</tspan><tspan font-size="6.5" dy="2.5">atm</tspan></text>',
        '  <text x="154" y="118" font-size="8.5" fill="#111827">Free surface</text>',
        arrow_line(196, 74, 196, 104, "#b91c1c", 1.3),
        '  <text x="204" y="93" font-size="9.5" font-style="italic" fill="#b91c1c">g</text>',
    ])
    write_fig("t4_ex", 242, 192, {"oil_film": (242, 192, t4_ex)}, t4_ex)

    # 3. t4_v1: Round pipe Poiseuille flow
    pts_pipe = " ".join(f"{146 + 54*(1 - (k/20)**2):.1f},{80 + 42*(k/20):.1f}" for k in range(-20, 21))
    vecs_pipe = "\n".join(arrow_line(146, 80 + 42*s, 146 + 54*(1 - s*s), 80 + 42*s, "#1d4ed8", 1.1, 5.2, 3.8) for s in [-0.75, -0.5, -0.25, 0.0, 0.25, 0.5, 0.75])
    t4_v1 = "\n".join([
        '  <rect x="44" y="38" width="242" height="84" fill="#dae3f3" stroke="none"/>',
        '  <rect x="44" y="30" width="242" height="8" fill="#e2e8f0" stroke="#111827" stroke-width="1.3"/>',
        '  <rect x="44" y="122" width="242" height="8" fill="#e2e8f0" stroke="#111827" stroke-width="1.3"/>',
        '  <line x1="34" y1="80" x2="300" y2="80" stroke="#475569" stroke-width="0.9" stroke-dasharray="5,3"/>',
        '  <line x1="82" y1="38" x2="82" y2="122" stroke="#475569" stroke-width="0.9" stroke-dasharray="3.5,2.5"/>',
        '  <line x1="250" y1="38" x2="250" y2="122" stroke="#475569" stroke-width="0.9" stroke-dasharray="3.5,2.5"/>',
        '  <text x="82" y="146" font-size="8.5" text-anchor="middle" fill="#111827"><tspan font-style="italic">x</tspan><tspan font-size="6.5" dy="2.5">1</tspan><tspan dx="1.5" dy="-2.5">,</tspan><tspan dx="3.5" font-style="italic">P</tspan><tspan font-size="6.5" dy="2.5">1</tspan></text>',
        '  <text x="250" y="146" font-size="8.5" text-anchor="middle" fill="#111827"><tspan font-style="italic">x</tspan><tspan font-size="6.5" dy="2.5">2</tspan><tspan dx="1.5" dy="-2.5">,</tspan><tspan dx="3.5" font-style="italic">P</tspan><tspan font-size="6.5" dy="2.5">2</tspan></text>',
        '  <line x1="146" y1="38" x2="146" y2="122" stroke="#64748b" stroke-width="0.9"/>',
        f'  <polyline points="{pts_pipe}" fill="none" stroke="#1d4ed8" stroke-width="1.4"/>',
        vecs_pipe,
        '  <text x="206" y="72" font-size="9" fill="#1d4ed8"><tspan font-style="italic">u</tspan><tspan font-size="6.8" dy="2.5">x</tspan><tspan dy="-2.5">(</tspan><tspan font-style="italic">r</tspan>)</text>',
        arrow_line(112, 80, 112, 42, "#111827", 1.1, 5.2, 4.0),
        arrow_line(112, 80, 136, 80, "#111827", 1.1, 5.2, 4.0),
        '  <text x="103" y="58" font-size="9" font-style="italic" fill="#111827">r</text>',
        '  <text x="132" y="92" font-size="9" font-style="italic" fill="#111827">x</text>',
        arrow_line(58, 80, 58, 121, "#475569", 0.9, 4.8, 3.6),
        '  <text x="63" y="105" font-size="9" font-style="italic" fill="#111827">R</text>',
        '  <text x="165" y="22" font-size="8.5" text-anchor="middle" fill="#111827">Pipe wall</text>',
    ])
    write_fig("t4_v1", 322, 158, {"pipe": (322, 158, t4_v1)}, t4_v1)

    # 4. t4_v2: Parallel-plate Couette shear flow
    vecs_cou = "\n".join(arrow_line(114, 114 - 70*s, 114 + 62*s, 114 - 70*s, "#1d4ed8", 1.1, 5.2, 3.8) for s in [0.25, 0.5, 0.75, 1.0])
    t4_v2 = "\n".join([
        '  <rect x="44" y="44" width="206" height="70" fill="#dae3f3" stroke="none"/>',
        '  <rect x="44" y="36" width="206" height="8" fill="#e2e8f0" stroke="#111827" stroke-width="1.3"/>',
        '  <rect x="44" y="114" width="206" height="8" fill="#e2e8f0" stroke="#111827" stroke-width="1.3"/>',
        arrow_line(110, 24, 168, 24, "#b91c1c", 1.3),
        '  <text x="174" y="27.5" font-size="8.5" fill="#b91c1c">Moving plate, <tspan font-style="italic">V</tspan></text>',
        '  <text x="147" y="138" font-size="8.5" text-anchor="middle" fill="#111827">Fixed plate</text>',
        '  <line x1="114" y1="44" x2="114" y2="114" stroke="#64748b" stroke-width="0.9"/>',
        '  <line x1="114" y1="114" x2="176" y2="44" stroke="#1d4ed8" stroke-width="1.4"/>',
        vecs_cou,
        '  <text x="164" y="88" font-size="9" fill="#1d4ed8"><tspan font-style="italic">u</tspan>(<tspan font-style="italic">y</tspan>)</text>',
        arrow_line(62, 70, 62, 45, "#475569", 0.9, 4.8, 3.6),
        arrow_line(62, 88, 62, 113, "#475569", 0.9, 4.8, 3.6),
        '  <text x="62" y="82" font-size="9" font-style="italic" text-anchor="middle" fill="#111827">h</text>',
        arrow_line(224, 114, 224, 88, "#111827", 1.1, 5.2, 4.0),
        arrow_line(224, 114, 254, 114, "#111827", 1.1, 5.2, 4.0),
        '  <text x="216" y="93" font-size="9" font-style="italic" fill="#111827">y</text>',
        '  <text x="258" y="117" font-size="9" font-style="italic" fill="#111827">x</text>',
    ])
    write_fig("t4_v2", 286, 148, {"couette": (286, 148, t4_v2)}, t4_v2)

    # 5. t4_v3: Parallel-plate Couette-Poiseuille flow
    pts_cp = " ".join(f"{118 + 42*(k/20) + 106*(k/20)*(1 - k/20):.1f},{114 - 70*(k/20):.1f}" for k in range(21))
    vecs_cp = "\n".join(arrow_line(118, 114 - 70*s, 118 + 42*s + 106*s*(1 - s), 114 - 70*s, "#1d4ed8", 1.1, 5.2, 3.8) for s in [0.25, 0.5, 0.75, 1.0])
    t4_v3 = "\n".join([
        '  <rect x="44" y="44" width="228" height="70" fill="#dae3f3" stroke="none"/>',
        '  <rect x="44" y="36" width="228" height="8" fill="#e2e8f0" stroke="#111827" stroke-width="1.3"/>',
        '  <rect x="44" y="114" width="228" height="8" fill="#e2e8f0" stroke="#111827" stroke-width="1.3"/>',
        '  <line x1="76" y1="44" x2="76" y2="114" stroke="#475569" stroke-width="0.9" stroke-dasharray="3.5,2.5"/>',
        '  <line x1="236" y1="44" x2="236" y2="114" stroke="#475569" stroke-width="0.9" stroke-dasharray="3.5,2.5"/>',
        '  <text x="76" y="138" font-size="8.5" text-anchor="middle" fill="#111827"><tspan font-style="italic">x</tspan><tspan font-size="6.5" dy="2.5">1</tspan><tspan dx="1.5" dy="-2.5">,</tspan><tspan dx="3.5" font-style="italic">P</tspan><tspan font-size="6.5" dy="2.5">1</tspan></text>',
        '  <text x="236" y="138" font-size="8.5" text-anchor="middle" fill="#111827"><tspan font-style="italic">x</tspan><tspan font-size="6.5" dy="2.5">2</tspan><tspan dx="1.5" dy="-2.5">,</tspan><tspan dx="3.5" font-style="italic">P</tspan><tspan font-size="6.5" dy="2.5">2</tspan></text>',
        arrow_line(114, 24, 160, 24, "#b91c1c", 1.3),
        '  <text x="166" y="27.5" font-size="8.5" fill="#b91c1c">Moving plate, <tspan font-style="italic">V</tspan></text>',
        '  <text x="156" y="150" font-size="8.5" text-anchor="middle" fill="#111827">Fixed plate</text>',
        '  <line x1="118" y1="44" x2="118" y2="114" stroke="#64748b" stroke-width="0.9"/>',
        '  <line x1="118" y1="114" x2="160" y2="44" stroke="#94a3b8" stroke-width="0.9" stroke-dasharray="3,2.5"/>',
        f'  <polyline points="{pts_cp}" fill="none" stroke="#1d4ed8" stroke-width="1.4"/>',
        vecs_cp,
        '  <text x="176" y="80" font-size="9" fill="#1d4ed8"><tspan font-style="italic">u</tspan>(<tspan font-style="italic">y</tspan>)</text>',
        arrow_line(58, 70, 58, 45, "#475569", 0.9, 4.8, 3.6),
        arrow_line(58, 88, 58, 113, "#475569", 0.9, 4.8, 3.6),
        '  <text x="58" y="82" font-size="9" font-style="italic" text-anchor="middle" fill="#111827">h</text>',
        arrow_line(252, 114, 252, 88, "#111827", 1.1, 5.2, 4.0),
        arrow_line(252, 114, 280, 114, "#111827", 1.1, 5.2, 4.0),
        '  <text x="244" y="93" font-size="9" font-style="italic" fill="#111827">y</text>',
        '  <text x="284" y="117" font-size="9" font-style="italic" fill="#111827">x</text>',
    ])
    write_fig("t4_v3", 308, 158, {"couette_poiseuille": (308, 158, t4_v3)}, t4_v3)

if __name__ == "__main__":
    build_all()
