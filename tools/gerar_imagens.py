#!/usr/bin/env python3
"""
Gera as imagens ilustrativas do site LBF Cosméticos (assets/images).

As ilustrações são originais (vetoriais, convertidas para WebP/JPG), sem marcas,
sem textos nas embalagens e sem produtos reais. Servem como imagens provisórias
de alta qualidade; podem ser substituídas por fotografias/imagens de IA mantendo
os mesmos nomes de arquivo.

Uso:  python3 tools/gerar_imagens.py <pasta_saida> <pasta_temporaria>
Requer: rsvg-convert e Pillow.
"""
import os
import random
import subprocess
import sys

from PIL import Image

OUT = sys.argv[1]
TMP = sys.argv[2]
os.makedirs(OUT, exist_ok=True)
os.makedirs(TMP, exist_ok=True)

FONT = "Helvetica, Arial, 'DejaVu Sans', sans-serif"


# ---------- utilidades de cor ----------
def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgb2hex(c):
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(v))) for v in c)


def mix(a, b, t):
    ra, rb = hex2rgb(a), hex2rgb(b)
    return rgb2hex([ra[i] * (1 - t) + rb[i] * t for i in range(3)])


def lighten(c, t):
    return mix(c, "#ffffff", t)


def darken(c, t):
    return mix(c, "#000000", t)


# ---------- cena ----------
class Scene:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.defs = []
        self.body = []
        self.n = 0
        for name, sd in (("b6", 6), ("b10", 10), ("b40", 40)):
            self.defs.append(
                f'<filter id="{name}" x="-60%" y="-60%" width="220%" height="220%">'
                f'<feGaussianBlur stdDeviation="{sd}"/></filter>'
            )

    def grad(self, c):
        """Gradiente horizontal com brilho (efeito de volume cilíndrico)."""
        self.n += 1
        i = f"g{self.n}"
        self.defs.append(
            f'<linearGradient id="{i}" x1="0" y1="0" x2="1" y2="0">'
            f'<stop offset="0" stop-color="{darken(c, .16)}"/>'
            f'<stop offset=".32" stop-color="{lighten(c, .3)}"/>'
            f'<stop offset=".62" stop-color="{c}"/>'
            f'<stop offset="1" stop-color="{darken(c, .3)}"/></linearGradient>'
        )
        return i

    def vgrad(self, c1, c2):
        self.n += 1
        i = f"v{self.n}"
        self.defs.append(
            f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient>'
        )
        return i

    def add(self, s):
        self.body.append(s)

    def svg(self):
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
            f'viewBox="0 0 {self.w} {self.h}"><defs>{"".join(self.defs)}</defs>{"".join(self.body)}</svg>'
        )


# ---------- cenário ----------
def background(sc, c1, c2, seed=1, dark=False):
    g = sc.vgrad(c1, c2)
    sc.add(f'<rect width="{sc.w}" height="{sc.h}" fill="url(#{g})"/>')
    rnd = random.Random(seed)
    for _ in range(14):
        cx = rnd.randint(0, sc.w)
        cy = rnd.randint(0, int(sc.h * 0.7))
        r = rnd.randint(18, 70)
        op = rnd.uniform(.12, .3) if dark else rnd.uniform(.35, .65)
        col = "#6fb1e6" if dark else "#ffffff"
        sc.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{col}" opacity="{op:.2f}" filter="url(#b10)"/>')


def glow(sc, cx, cy, r, color="#ffffff", op=.7):
    sc.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}" opacity="{op}" filter="url(#b40)"/>')


def podium(sc, cx, cy, w, h, color="#f1f6fb"):
    g = sc.grad(color)
    ry = w * 0.12
    sc.add(f'<ellipse cx="{cx}" cy="{cy + h + 14}" rx="{w * .52}" ry="{ry * .9}" fill="#0b2036" opacity=".18" filter="url(#b10)"/>')
    sc.add(f'<ellipse cx="{cx}" cy="{cy + h}" rx="{w / 2}" ry="{ry}" fill="{darken(color, .14)}"/>')
    sc.add(f'<rect x="{cx - w / 2}" y="{cy}" width="{w}" height="{h}" fill="url(#{g})"/>')
    sc.add(f'<ellipse cx="{cx}" cy="{cy}" rx="{w / 2}" ry="{ry}" fill="{lighten(color, .45)}"/>')
    sc.add(f'<ellipse cx="{cx}" cy="{cy}" rx="{w / 2 - 6}" ry="{ry - 4}" fill="none" stroke="#ffffff" stroke-opacity=".6" stroke-width="2"/>')


def leaves(sc, x, y, length, angle, color="#9db9c9", n=7, flip=1):
    parts = [f'<g transform="translate({x},{y}) rotate({angle})" opacity=".9">']
    parts.append(f'<path d="M0 0 Q {10 * flip} {-length / 2} 0 {-length}" fill="none" stroke="{darken(color, .15)}" stroke-width="4" stroke-linecap="round"/>')
    for i in range(n):
        t = (i + 1) / (n + 1)
        py = -length * t
        px = 8 * flip * (1 - abs(2 * t - 1) * .2)
        sz = 46 * (1 - t * .45)
        for side in (-1, 1):
            col = color if side == 1 else lighten(color, .12)
            parts.append(
                f'<ellipse cx="{px + side * sz * .55}" cy="{py}" rx="{sz * .55}" ry="{sz * .22}" fill="{col}" '
                f'transform="rotate({side * -32} {px} {py})"/>'
            )
    parts.append("</g>")
    sc.add("".join(parts))


# ---------- produtos (sem textos, sem marcas) ----------
def shadow(w=95):
    return f'<ellipse cx="0" cy="8" rx="{w}" ry="14" fill="#0b2036" opacity=".28" filter="url(#b6)"/>'


def serum(sc, x, y, s=1.0, liquid="#E6CF9C", cap="#102B46"):
    gl, lq, mt, cp = sc.grad("#dcebf8"), sc.grad(liquid), sc.grad("#c9d2dc"), sc.grad(cap)
    sc.add(
        f'<g transform="translate({x},{y}) scale({s})">{shadow()}'
        f'<rect x="-60" y="-220" width="120" height="220" rx="20" fill="url(#{gl})" opacity=".97"/>'
        f'<rect x="-52" y="-150" width="104" height="142" rx="14" fill="url(#{lq})" opacity=".88"/>'
        f'<rect x="-34" y="-252" width="68" height="40" rx="6" fill="url(#{mt})"/>'
        f'<path d="M-24 -252 V-302 a24 24 0 0 1 48 0 V-252 Z" fill="url(#{cp})"/>'
        f'<rect x="-50" y="-205" width="10" height="190" rx="5" fill="#fff" opacity=".6"/>'
        f'<rect x="-34" y="-248" width="68" height="4" fill="#fff" opacity=".45"/></g>'
    )


def jar(sc, x, y, s=1.0, body="#EAF2FA", lid="#102B46"):
    bg, lg, mt = sc.grad(body), sc.grad(lid), sc.grad("#d5dde6")
    sc.add(
        f'<g transform="translate({x},{y}) scale({s})">{shadow(115)}'
        f'<rect x="-90" y="-112" width="180" height="112" rx="24" fill="url(#{bg})"/>'
        f'<rect x="-96" y="-124" width="192" height="14" rx="5" fill="url(#{mt})"/>'
        f'<rect x="-94" y="-170" width="188" height="52" rx="14" fill="url(#{lg})"/>'
        f'<rect x="-80" y="-102" width="9" height="86" rx="4" fill="#fff" opacity=".7"/>'
        f'<rect x="-78" y="-160" width="8" height="30" rx="4" fill="#fff" opacity=".35"/></g>'
    )


def tube(sc, x, y, s=1.0, color="#1769AA", cap="#EAF2FA"):
    bg, cg, mt = sc.grad(color), sc.grad(cap), sc.grad("#c9d2dc")
    ridges = "".join(f'<rect x="-40" y="{-290 + i * 4}" width="80" height="1.5" fill="#000" opacity=".18"/>' for i in range(4))
    sc.add(
        f'<g transform="translate({x},{y}) scale({s})">{shadow(70)}'
        f'<rect x="-34" y="-72" width="68" height="72" rx="10" fill="url(#{cg})"/>'
        f'<path d="M-34 -72 Q-46 -82 -46 -112 V-282 H46 V-112 Q46 -82 34 -72 Z" fill="url(#{bg})"/>'
        f'<rect x="-42" y="-296" width="84" height="16" rx="2" fill="url(#{mt})"/>{ridges}'
        f'<rect x="-34" y="-270" width="8" height="170" rx="4" fill="#fff" opacity=".5"/></g>'
    )


def pump(sc, x, y, s=1.0, body="#EAF2FA", head="#102B46"):
    bg, hg, mt = sc.grad(body), sc.grad(head), sc.grad("#c9d2dc")
    sc.add(
        f'<g transform="translate({x},{y}) scale({s})">{shadow(80)}'
        f'<rect x="-55" y="-210" width="110" height="210" rx="18" fill="url(#{bg})"/>'
        f'<rect x="-55" y="-130" width="110" height="60" fill="{mix(body, "#1769AA", .12)}" opacity=".6"/>'
        f'<rect x="-20" y="-236" width="40" height="30" rx="4" fill="url(#{mt})"/>'
        f'<rect x="-14" y="-276" width="28" height="44" rx="6" fill="url(#{hg})"/>'
        f'<path d="M-14 -276 H44 a8 8 0 0 1 8 8 v6 a8 8 0 0 1 -8 8 H-14 Z" fill="url(#{hg})"/>'
        f'<rect x="-46" y="-196" width="9" height="180" rx="4" fill="#fff" opacity=".6"/></g>'
    )


def lipstick(sc, x, y, s=1.0, color="#B24A62"):
    bg, mt, cg = sc.grad("#143a5c"), sc.grad("#d9dfe6"), sc.grad(color)
    sc.add(
        f'<g transform="translate({x},{y}) scale({s})">{shadow(50)}'
        f'<rect x="-30" y="-92" width="60" height="92" rx="5" fill="url(#{bg})"/>'
        f'<rect x="-27" y="-112" width="54" height="20" rx="3" fill="url(#{mt})"/>'
        f'<path d="M-23 -112 V-170 Q-23 -182 -10 -188 L21 -204 Q25 -196 23 -176 V-112 Z" fill="url(#{cg})"/>'
        f'<rect x="-22" y="-84" width="6" height="70" rx="3" fill="#fff" opacity=".35"/></g>'
    )


def compact(sc, x, y, s=1.0, powder="#E3C7B4"):
    mt, mg = sc.grad("#dfe5ec"), sc.grad("#b8c3cf")
    sc.add(
        f'<g transform="translate({x},{y}) scale({s})">{shadow(120)}'
        f'<ellipse cx="0" cy="-8" rx="100" ry="30" fill="{darken("#b8c3cf", .1)}"/>'
        f'<rect x="-100" y="-40" width="200" height="32" fill="url(#{mg})"/>'
        f'<ellipse cx="0" cy="-40" rx="100" ry="30" fill="url(#{mt})"/>'
        f'<ellipse cx="0" cy="-40" rx="80" ry="22" fill="{powder}"/>'
        f'<ellipse cx="-20" cy="-46" rx="40" ry="8" fill="#fff" opacity=".35"/></g>'
    )


def brush(sc, x, y, s=1.0, rot=0):
    hg, mt, bg = sc.grad("#143a5c"), sc.grad("#d9dfe6"), sc.grad("#E8D8C8")
    sc.add(
        f'<g transform="translate({x},{y}) rotate({rot}) scale({s})">'
        f'<ellipse cx="0" cy="6" rx="14" ry="5" fill="#0b2036" opacity=".3" filter="url(#b6)"/>'
        f'<rect x="-8" y="-300" width="16" height="300" rx="8" fill="url(#{hg})"/>'
        f'<rect x="-12" y="-340" width="24" height="44" rx="3" fill="url(#{mt})"/>'
        f'<path d="M-12 -340 C-26 -392 -10 -424 0 -436 C10 -424 26 -392 12 -340 Z" fill="url(#{bg})"/></g>'
    )


def soap(sc, x, y, s=1.0, color="#DCEBF8"):
    fg, tg = sc.grad(color), sc.grad(lighten(color, .35))
    sc.add(
        f'<g transform="translate({x},{y}) scale({s})">{shadow(110)}'
        f'<rect x="-90" y="-56" width="180" height="56" rx="16" fill="url(#{fg})"/>'
        f'<rect x="-90" y="-68" width="180" height="28" rx="14" fill="url(#{tg})"/>'
        f'<rect x="-70" y="-62" width="90" height="6" rx="3" fill="#fff" opacity=".6"/></g>'
    )


def towels(sc, x, y, s=1.0):
    parts = [f'<g transform="translate({x},{y}) scale({s})">{shadow(130)}']
    cols = ["#FFFFFF", "#DCEBF8", "#FFFFFF", "#CFE3F5"]
    for i, c in enumerate(cols):
        yy = -30 * (i + 1)
        off = (-1) ** i * 4
        parts.append(f'<rect x="{-110 + off}" y="{yy}" width="220" height="30" rx="9" fill="{c}"/>')
        parts.append(f'<rect x="{-110 + off}" y="{yy + 24}" width="220" height="6" rx="3" fill="#0b2036" opacity=".08"/>')
        parts.append(f'<path d="M{-100 + off} {yy + 12} H{100 + off}" stroke="#1769AA" stroke-opacity=".12" stroke-width="2"/>')
    parts.append("</g>")
    sc.add("".join(parts))


# ---------- exportação ----------
def render(sc, name, fmt="webp", quality=84):
    svg_path = os.path.join(TMP, name + ".svg")
    png_path = os.path.join(TMP, name + ".png")
    with open(svg_path, "w", encoding="utf-8") as f:
        f.write(sc.svg())
    subprocess.run(["rsvg-convert", "-w", str(sc.w), svg_path, "-o", png_path], check=True)
    img = Image.open(png_path).convert("RGB")
    dest = os.path.join(OUT, f"{name}.{fmt}")
    if fmt == "webp":
        img.save(dest, "WEBP", quality=quality, method=6)
    else:
        img.save(dest, "JPEG", quality=88, optimize=True, progressive=True)
    print("ok", dest, os.path.getsize(dest) // 1024, "KB")


# ---------- imagens ----------
def hero():
    sc = Scene(1200, 1200)
    background(sc, "#F2F8FD", "#C9DFF3", seed=3)
    glow(sc, 640, 520, 380, "#ffffff", .8)
    leaves(sc, 1010, 900, 420, 14, n=7)
    leaves(sc, 150, 840, 340, -16, "#a8c3d2", n=6, flip=-1)
    podium(sc, 420, 830, 560, 170)
    podium(sc, 890, 900, 380, 110, "#e6eff8")
    serum(sc, 600, 826, .95, liquid="#9CC7EC")
    jar(sc, 280, 840, 1.2)
    serum(sc, 470, 842, 1.15)
    tube(sc, 790, 912, 1.0)
    pump(sc, 940, 914, 1.05)
    sc.add('<circle cx="1050" cy="300" r="10" fill="#fff" opacity=".8"/><circle cx="170" cy="380" r="7" fill="#fff" opacity=".8"/>')
    render(sc, "hero-cosmeticos")


def about():
    sc = Scene(1200, 900)
    background(sc, "#F7F9FC", "#DDEAF6", seed=5)
    glow(sc, 600, 400, 330, "#ffffff", .8)
    leaves(sc, 240, 640, 360, -20, n=6, flip=-1)
    leaves(sc, 990, 650, 400, 18, "#a8c3d2", n=7)
    podium(sc, 600, 640, 900, 70, "#eef4fa")
    brush(sc, 900, 668, .95, 16)
    jar(sc, 360, 664, 1.15)
    serum(sc, 560, 672, 1.2, liquid="#BBD9F2")
    tube(sc, 720, 676, 1.0, color="#EAF2FA", cap="#1769AA")
    render(sc, "sobre-lbf")


def card_skin():
    sc = Scene(800, 1000)
    background(sc, "#EEF6FC", "#C4DCF1", seed=11)
    glow(sc, 400, 420, 260)
    leaves(sc, 620, 740, 300, 16, n=5)
    podium(sc, 400, 740, 600, 150)
    serum(sc, 410, 728, .85, liquid="#9CC7EC")
    serum(sc, 270, 750, 1.35)
    jar(sc, 520, 758, 1.15)
    render(sc, "card-cuidados-pele")


def card_makeup():
    sc = Scene(800, 1000)
    background(sc, "#F5F4F8", "#D3E1F1", seed=13)
    glow(sc, 400, 430, 250, "#ffffff", .8)
    leaves(sc, 150, 740, 280, -18, "#a8c3d2", n=5, flip=-1)
    podium(sc, 400, 740, 600, 150, "#f4f6fa")
    brush(sc, 160, 760, .9, -10)
    lipstick(sc, 270, 760, 1.35, "#B24A62")
    lipstick(sc, 360, 760, 1.35, "#D98A8F")
    lipstick(sc, 450, 760, 1.35, "#8E3B52")
    compact(sc, 590, 770, 1.0)
    render(sc, "card-maquiagem")


def card_cosmeticos():
    sc = Scene(800, 1000)
    background(sc, "#EAF2FA", "#BFD8EE", seed=17)
    glow(sc, 400, 420, 260)
    podium(sc, 400, 740, 600, 150, "#edf3f9")
    tube(sc, 240, 770, 1.25, color="#1769AA")
    tube(sc, 340, 780, 1.1, color="#EAF2FA", cap="#102B46")
    pump(sc, 460, 776, 1.3)
    jar(sc, 590, 786, .85, lid="#1769AA")
    render(sc, "card-cosmeticos")


def card_care():
    sc = Scene(800, 1000)
    background(sc, "#F3F7FB", "#CDE1F3", seed=19)
    glow(sc, 400, 430, 260, "#ffffff", .8)
    leaves(sc, 660, 740, 300, 14, n=5)
    podium(sc, 400, 740, 600, 150, "#f2f6fb")
    towels(sc, 250, 770, 1.0)
    soap(sc, 250, 650, .95, "#CFE3F5")
    pump(sc, 520, 780, 1.45, body="#DCEBF8")
    render(sc, "card-cuidados-pessoais")


def cta():
    sc = Scene(1400, 800)
    background(sc, "#0B2036", "#1B4F7C", seed=23, dark=True)
    glow(sc, 1010, 380, 300, "#5fa8e0", .35)
    leaves(sc, 1250, 640, 330, 16, "#4f7a99", n=6)
    podium(sc, 1000, 560, 640, 140, "#25506f")
    jar(sc, 840, 590, 1.2, body="#EAF2FA", lid="#1769AA")
    serum(sc, 1000, 600, 1.2, liquid="#BBD9F2", cap="#EAF2FA")
    tube(sc, 1140, 606, 1.0, color="#EAF2FA", cap="#1769AA")
    render(sc, "chamada-whatsapp")


def og():
    sc = Scene(1200, 630)
    background(sc, "#0B2036", "#1B4F7C", seed=29, dark=True)
    glow(sc, 900, 300, 240, "#5fa8e0", .35)
    sc.add(
        f'<text x="70" y="270" font-family="{FONT}" font-size="76" font-weight="700" fill="#ffffff" letter-spacing="3">LBF</text>'
        f'<text x="70" y="345" font-family="{FONT}" font-size="46" font-weight="600" fill="#EAF4FC" letter-spacing="8">COSMÉTICOS</text>'
        f'<rect x="72" y="378" width="120" height="5" rx="2" fill="#1769AA"/>'
        f'<text x="70" y="440" font-family="{FONT}" font-size="30" fill="#CFE3F5">Cosméticos e Beleza em São Paulo</text>'
    )
    podium(sc, 900, 440, 420, 90, "#25506f")
    jar(sc, 790, 460, .85, body="#EAF2FA", lid="#1769AA")
    serum(sc, 910, 466, .9, liquid="#BBD9F2", cap="#EAF2FA")
    tube(sc, 1010, 470, .75, color="#EAF2FA", cap="#1769AA")
    render(sc, "og-lbf-cosmeticos", fmt="jpg")


def favicon():
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">'
        '<defs><linearGradient id="f" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1769AA"/><stop offset="1" stop-color="#102B46"/></linearGradient></defs>'
        '<rect width="256" height="256" rx="56" fill="url(#f)"/>'
        f'<text x="128" y="150" text-anchor="middle" font-family="{FONT}" font-size="112" font-weight="700" fill="#ffffff" letter-spacing="-2">LBF</text>'
        '<rect x="78" y="176" width="100" height="10" rx="5" fill="#EAF4FC"/></svg>'
    )
    svg_path = os.path.join(TMP, "favicon.svg")
    with open(svg_path, "w", encoding="utf-8") as f:
        f.write(svg)
    root = os.path.dirname(OUT.rstrip("/").rstrip(os.sep))  # .../assets
    root = os.path.dirname(root)  # raiz do projeto
    with open(os.path.join(root, "favicon.svg"), "w", encoding="utf-8") as f:
        f.write(svg)
    png = os.path.join(TMP, "favicon-256.png")
    subprocess.run(["rsvg-convert", "-w", "256", svg_path, "-o", png], check=True)
    img = Image.open(png).convert("RGBA")
    img.save(os.path.join(root, "favicon.ico"), sizes=[(16, 16), (32, 32), (48, 48), (64, 64)])
    img.resize((180, 180), Image.LANCZOS).save(os.path.join(root, "apple-touch-icon.png"))
    print("ok favicon.ico / favicon.svg / apple-touch-icon.png em", root)


if __name__ == "__main__":
    hero()
    about()
    card_skin()
    card_makeup()
    card_cosmeticos()
    card_care()
    cta()
    og()
    favicon()
