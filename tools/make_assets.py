#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif (1080x640) da saída real da demo."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from bemestar import core  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

W, H = 1080, 640
MADEIRA, MADEIRA_ESC, PAPEL, PAPEL2, TINTA = (
    (122, 82, 48), (93, 59, 32), (248, 239, 219), (246, 234, 210), (61, 42, 24))
TERRA, OLIVA, CREME = (179, 84, 46), (122, 106, 47), (243, 227, 194)


def fonte(tamanho, negrito=False):
    caminho = ("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf" if negrito
               else "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf")
    if os.path.exists(caminho):
        return ImageFont.truetype(caminho, tamanho)
    return ImageFont.load_default()


def mesa(d):
    d.rectangle([0, 0, W, H], fill=MADEIRA)
    for x in range(0, W, 150):  # tábuas
        d.line([x, 0, x, H], fill=(86, 56, 32), width=3)
    for y in range(14, H, 46):  # veios
        d.line([0, y, W, y + 6], fill=(132, 92, 56), width=1)


def vela(d, cx, base, tremor=0.0):
    # halo, chama, pavio, cera com escorridos, pires
    for r in range(86, 20, -8):
        tom = int(28 * (86 - r) / 66)
        d.ellipse([cx - r, base - 268 - r, cx + r, base - 268 + r],
                  fill=(MADEIRA[0] + tom, MADEIRA[1] + tom // 2, MADEIRA[2]))
    fx = cx + int(4 * math.sin(tremor))
    altura = 58 + int(5 * math.cos(tremor * 1.7))
    d.polygon([(fx - 13, base - 238), (fx, base - 238 - altura),
               (fx + 13, base - 238)], fill=(224, 123, 36))
    d.ellipse([fx - 13, base - 252, fx + 13, base - 224], fill=(255, 201, 77))
    d.ellipse([fx - 6, base - 246, fx + 6, base - 226], fill=(255, 246, 216))
    d.line([cx, base - 238, cx, base - 226], fill=(44, 28, 14), width=3)
    d.rounded_rectangle([cx - 38, base - 226, cx + 38, base - 8], 8,
                        fill=(246, 234, 205), outline=(203, 178, 127), width=2)
    d.rectangle([cx - 38, base - 226, cx - 22, base - 8], fill=(232, 217, 184))
    d.rounded_rectangle([cx - 30, base - 226, cx - 19, base - 158], 6,
                        fill=(251, 243, 221))
    d.rounded_rectangle([cx + 14, base - 226, cx + 23, base - 182], 5,
                        fill=(241, 226, 194))
    d.ellipse([cx - 62, base - 18, cx + 62, base + 8], fill=(110, 74, 40))
    d.ellipse([cx - 48, base - 15, cx + 48, base + 2], fill=(154, 106, 62))


def incenso(d, cx, base, fase=0.0):
    # fumaça em espiral subindo (pontos ao longo de uma senoide)
    for i in range(46):
        t = i / 45
        x = cx + 26 + int(24 * math.sin(t * 5.2 - fase))
        y = base - 236 - int(t * 238)
        r = 2 + int(5 * t)
        if (i + int(fase * 3)) % 3:
            d.ellipse([x - r, y - r, x + r, y + r], fill=(226, 218, 204))
    d.ellipse([cx + 20, base - 244, cx + 32, base - 232], fill=(255, 122, 51))
    d.line([cx + 26, base - 238, cx - 8, base - 30], fill=(138, 74, 42), width=5)
    d.line([cx + 8, base - 128, cx - 8, base - 30], fill=(201, 160, 106), width=5)
    d.rounded_rectangle([cx - 54, base - 34, cx + 54, base], 12,
                        fill=(124, 82, 40), outline=(86, 56, 32), width=2)
    d.text((cx, base - 17), "I N C E N S O", font=fonte(11, True),
           fill=CREME, anchor="mm")


def caderno(d, demo, linhas_visiveis=99):
    x0, y0, x1, y1 = 238, 118, 842, 566
    d.rounded_rectangle([x0 - 10, y0 - 8, x1 + 10, y1 + 10], 10, fill=MADEIRA_ESC)
    meio = (x0 + x1) // 2
    d.rectangle([x0, y0, meio, y1], fill=PAPEL)
    d.rectangle([meio, y0, x1, y1], fill=PAPEL2)
    for x in range(meio - 26, meio):  # sombra da lombada
        tom = int(46 * (x - (meio - 26)) / 26)
        d.line([x, y0, x, y1], fill=(PAPEL[0] - tom, PAPEL[1] - tom, PAPEL[2] - tom))
    for y in range(y0 + 58, y1 - 12, 30):  # pauta
        d.line([x0 + 16, y, meio - 14, y], fill=(196, 172, 138), width=1)
        d.line([meio + 14, y, x1 - 16, y], fill=(196, 172, 138), width=1)
    d.text((x0 + 22, y0 + 16), "Diário de reflexões", font=fonte(20),
           fill=(110, 63, 29))
    d.line([x0 + 22, y0 + 46, meio - 20, y0 + 46], fill=TERRA, width=2)
    d.text((meio + 22, y0 + 16), "Rotina da semana", font=fonte(20),
           fill=(110, 63, 29))
    d.line([meio + 22, y0 + 46, x1 - 20, y0 + 46], fill=TERRA, width=2)

    entradas = list(reversed(demo["diario"]["entradas"]))[:3]
    y = y0 + 62
    for e in entradas:
        d.text((x0 + 22, y), f'{e["data"]}  {e["titulo"]}', font=fonte(14, True),
               fill=(138, 74, 31))
        texto = e["texto"]
        for i in range(0, min(len(texto), 102), 34):
            y += 24
            d.text((x0 + 22, y), texto[i:i + 34], font=fonte(13), fill=TINTA)
        y += 26
        d.text((x0 + 22, y), " ".join("#" + t for t in e["temas"]),
               font=fonte(12), fill=OLIVA)
        y += 38

    r, p = demo["rotina"], demo["praticas"]
    linhas = [
        (f'{r["sequencia"]["atual_dias"]} dias seguidos de prática', True),
        (f'semana: {r["dias_ativos_7d"]}/{r["meta_semanal_dias"]} dias '
         f'· {r["minutos_7d"]} min', False),
        (f'equilíbrio entre práticas: {r["equilibrio"]["indice"]}/100', False),
        ("", False),
    ] + [(f'{t["tipo"]}: {t["sessoes"]}x · {t["minutos"]} min', False)
         for t in p["por_tipo"]]
    y = y0 + 64
    for i, (texto, forte) in enumerate(linhas):
        if i >= linhas_visiveis:
            break
        if texto:
            d.text((meio + 22, y), texto, font=fonte(15 if i < 4 else 13.5, forte),
                   fill=TERRA if forte else TINTA)
            if i >= 4:  # check desenhado (a fonte não tem o glifo)
                d.line([x1 - 42, y + 10, x1 - 36, y + 16], fill=OLIVA, width=3)
                d.line([x1 - 36, y + 16, x1 - 26, y + 2], fill=OLIVA, width=3)
        y += 30
    # mini barras dos 7 dias
    max_dia = max(x["minutos"] for x in r["por_dia"]) or 1
    bx = meio + 26
    for dia in r["por_dia"]:
        h = max(4, int(52 * dia["minutos"] / max_dia))
        d.rectangle([bx, y1 - 44 - h, bx + 24, y1 - 44], fill=OLIVA)
        d.text((bx + 12, y1 - 36), dia["data"][8:], font=fonte(11),
               fill=(122, 92, 62), anchor="ma")
        bx += 36


def cena(demo, tremor=0.0, fase=0.0, linhas=99):
    im = Image.new("RGB", (W, H), MADEIRA)
    d = ImageDraw.Draw(im)
    mesa(d)
    d.text((W // 2, 36), "ARA 595 · Esoterismo & Bem-estar", font=fonte(30, True),
           fill=CREME, anchor="mm")
    d.text((W // 2, 70), "rituais, autoconhecimento e práticas — só na sua mesa",
           font=fonte(16), fill=(228, 205, 161), anchor="mm")
    vela(d, 118, 560, tremor)
    caderno(d, demo, linhas)
    incenso(d, 962, 560, fase)
    d.text((W // 2, H - 26),
           "sem promessa de efeito · não substitui cuidado de saúde/profissional",
           font=fonte(14), fill=(233, 214, 174), anchor="mm")
    return im


def main():
    demo = core.demo()
    raiz = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
    os.makedirs(raiz, exist_ok=True)
    cena(demo).save(os.path.join(raiz, "print.png"))
    quadros = []
    for i in range(14):  # chama tremula, fumaça sobe, linhas surgem no caderno
        quadros.append(cena(demo, tremor=i * 0.9, fase=i * 0.55,
                            linhas=2 + i))
    quadros[0].save(os.path.join(raiz, "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=260, loop=0)
    print("assets/print.png e assets/demo.gif gerados")


if __name__ == "__main__":
    main()
