"""Generate the profile banner: my name read as a peptide.

Each letter of MUHAMMAD DANDY NUGRAHA is a valid one-letter amino-acid code
(U = selenocysteine). Residues are coloured by side-chain class (Lehninger)
and the track underneath is Kyte-Doolittle hydropathy. U has no KD value,
so it borrows cysteine's (2.5), its closest chemical relative.

Run:  python tools/make_header.py   -> assets/header-light.svg, assets/header-dark.svg
"""
from pathlib import Path

NAME = ["MUHAMMAD", "DANDY", "NUGRAHA"]
KD = {"A": 1.8, "R": -4.5, "N": -3.5, "D": -3.5, "C": 2.5, "U": 2.5, "Q": -3.5, "E": -3.5,
      "G": -0.4, "H": -3.2, "I": 4.5, "L": 3.8, "K": -3.9, "M": 1.9, "F": 2.8, "P": -1.6,
      "S": -0.8, "T": -0.7, "W": -0.9, "Y": -1.3, "V": 4.2}
CLASS = {**{c: "aliphatic" for c in "GAVLIMP"}, **{c: "aromatic" for c in "FYW"},
         **{c: "polar" for c in "STCNQU"}, **{c: "positive" for c in "KRH"},
         **{c: "negative" for c in "DE"}}
LABEL = {"aliphatic": "nonpolar", "aromatic": "aromatic", "polar": "polar",
         "positive": "positive", "negative": "negative"}

THEMES = {
    "light": dict(bg="#f7f5f0", ink="#1f2328", muted="#6e7781", rule="#d0d7de", track="#eae6dc", bar="#8c959f",
                  aliphatic="#d9a23a", aromatic="#7b68c9", polar="#2f9c8a",
                  positive="#3874cb", negative="#cf4a45", on="#ffffff", on_light="#1f2328"),
    "dark": dict(bg="#0d1117", ink="#e6edf3", muted="#8b949e", rule="#30363d", track="#161b22", bar="#6e7681",
                 aliphatic="#e3b154", aromatic="#9d8cf0", polar="#45c2ab",
                 positive="#5b9bf0", negative="#f0706a", on="#0d1117", on_light="#0d1117"),
}

W, H = 1200, 340
CELL, GAP, WORD_GAP = 44, 6, 30
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"


def build(theme: str) -> str:
    t = THEMES[theme]
    seq = "".join(NAME)
    n_cells = len(seq)
    row_w = n_cells * CELL + (n_cells - len(NAME)) * GAP + (len(NAME) - 1) * WORD_GAP
    x0 = (W - row_w) / 2
    y_cells = 118

    # x position of every residue (words separated by an alignment gap)
    xs, x = [], x0
    for wi, word in enumerate(NAME):
        for ci, _ in enumerate(word):
            xs.append(x)
            x += CELL + (GAP if ci < len(word) - 1 else 0)
        x += WORD_GAP
    gravy = sum(KD[c] for c in seq) / len(seq)

    o = []
    o.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
             f'role="img" aria-label="Muhammad Dandy Nugraha, written as a peptide sequence">')
    o.append(f'<rect width="{W}" height="{H}" fill="{t["bg"]}"/>')

    # FASTA-style header line
    o.append(f'<text x="{x0}" y="54" font-family="{MONO}" font-size="15" fill="{t["muted"]}">'
             f'&gt;dandynugraha|IPB_BIOINF  Muhammad Dandy Nugraha  OS=Homo sapiens  OX=9606</text>')

    # ruler: tick every residue, number every 5
    y_r = 92
    o.append(f'<line x1="{x0}" y1="{y_r}" x2="{x0 + row_w}" y2="{y_r}" stroke="{t["rule"]}" stroke-width="1"/>')
    for i, xi in enumerate(xs, start=1):
        cx = xi + CELL / 2
        tall = i % 5 == 0 or i == 1
        o.append(f'<line x1="{cx}" y1="{y_r}" x2="{cx}" y2="{y_r - (7 if tall else 3)}" stroke="{t["rule"]}" stroke-width="1"/>')
        if tall:
            o.append(f'<text x="{cx}" y="{y_r - 12}" text-anchor="middle" font-family="{MONO}" '
                     f'font-size="12" fill="{t["muted"]}">{i}</text>')

    # residue cells
    for c, xi in zip(seq, xs):
        cls = CLASS[c]
        fg = t["on_light"] if cls == "aliphatic" else t["on"]
        o.append(f'<rect x="{xi}" y="{y_cells}" width="{CELL}" height="{CELL + 8}" rx="7" fill="{t[cls]}"/>')
        o.append(f'<text x="{xi + CELL / 2}" y="{y_cells + CELL / 2 + 13}" text-anchor="middle" '
                 f'font-family="{MONO}" font-size="28" font-weight="700" fill="{fg}">{c}</text>')

    # hydropathy track
    base = 236
    scale = 9.0
    o.append(f'<rect x="{x0 - 10}" y="{base - 44}" width="{row_w + 20}" height="88" rx="8" fill="{t["track"]}"/>')
    o.append(f'<line x1="{x0}" y1="{base}" x2="{x0 + row_w}" y2="{base}" stroke="{t["rule"]}" stroke-width="1" stroke-dasharray="3 4"/>')
    for c, xi in zip(seq, xs):
        v = KD[c]; h = abs(v) * scale
        y = base - h if v > 0 else base
        o.append(f'<rect x="{xi + 12}" y="{y:.1f}" width="{CELL - 24}" height="{h:.1f}" rx="2" fill="{t["bar"]}"/>')
    o.append(f'<text x="{x0}" y="{base - 49}" font-family="{MONO}" font-size="11" fill="{t["muted"]}">'
             f'Kyte–Doolittle hydropathy   ▲ hydrophobic   ▼ hydrophilic</text>')

    # footer: subtitle (left) + legend (right)
    y_f = 312
    o.append(f'<text x="{x0}" y="{y_f}" font-family="{MONO}" font-size="15" fill="{t["ink"]}">'
             f'Bioinformatics · IPB University</text>')
    o.append(f'<text x="{x0 + 318}" y="{y_f}" font-family="{MONO}" font-size="13" fill="{t["muted"]}">'
             f'GRAVY {gravy:+.2f}</text>')
    lx = x0 + row_w
    for cls in ["negative", "positive", "polar", "aromatic", "aliphatic"]:
        label = LABEL[cls]
        wlab = len(label) * 7.8
        lx -= wlab + 26
        o.append(f'<rect x="{lx}" y="{y_f - 11}" width="12" height="12" rx="3" fill="{t[cls]}"/>')
        o.append(f'<text x="{lx + 17}" y="{y_f}" font-family="{MONO}" font-size="13" fill="{t["muted"]}">{label}</text>')
    o.append("</svg>")
    return "\n".join(o), gravy


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "assets"
    out.mkdir(exist_ok=True)
    for th in THEMES:
        svg, g = build(th)
        (out / f"header-{th}.svg").write_text(svg, encoding="utf-8")
    print(f"written to {out}  (GRAVY {g:+.3f})")
