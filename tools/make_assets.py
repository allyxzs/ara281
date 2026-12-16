#!/usr/bin/env python3
"""Gera print.png, demo.gif e logo.svg do ARA 281 (mural índigo/lima)."""
import os

from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
FUNDO, LIMA, INDIGO, TEXTO, SUAVE = "#171233", "#b6f09c", "#4338ca", "#f4f2ff", "#a5a0d8"


def fonte(tamanho, negrito=False):
    nomes = ["DejaVuSans-Bold.ttf" if negrito else "DejaVuSans.ttf"]
    for nome in nomes:
        for base in ("/usr/share/fonts/truetype/dejavu/", "/usr/share/fonts/"):
            caminho = base + nome
            if os.path.exists(caminho):
                return ImageFont.truetype(caminho, tamanho)
    return ImageFont.load_default()


def quadro(progresso=1.0, resolvidas=0):
    img = Image.new("RGB", (1200, 750), FUNDO)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([760, -260, 1420, 300], fill=(67, 56, 202, 90))
    d.ellipse([-220, 470, 360, 900], fill=(101, 163, 13, 60))
    # pílulas
    x = 48
    for i, rotulo in enumerate(["Mural de dúvidas", "Projetos", "Turmas"]):
        larg = 34 + len(rotulo) * 9
        cor = LIMA if i == 0 else (255, 255, 255, 28)
        d.rounded_rectangle([x, 36, x + larg, 72], 18, fill=cor)
        d.text((x + 17, 45), rotulo, font=fonte(16, i == 0),
               fill="#1a2e05" if i == 0 else TEXTO)
        x += larg + 12
    d.text((48, 92), "Alunos ", font=fonte(46, True), fill=TEXTO)
    d.text((48 + d.textlength("Alunos ", font=fonte(46, True)), 92),
           "Conectados", font=fonte(46, True), fill=LIMA)
    d.text((48, 152), "Turmas, dúvidas e projetos entre estudantes — local e privado.",
           font=fonte(19), fill=SUAVE)
    numeros = [("85", "alunos · 3 turmas"), (str(5 - resolvidas), "dúvidas abertas"),
               (str(3 - resolvidas), "sem resposta"), ("37,5%", "resolução")]
    for i, (valor, rotulo) in enumerate(numeros):
        x = 48 + i * 278
        d.rounded_rectangle([x, 196, x + 258, 312], 24, fill=(255, 255, 255, 22),
                            outline=(255, 255, 255, 46))
        d.text((x + 22, 214), valor, font=fonte(44, True),
               fill=LIMA if i % 2 else TEXTO)
        d.text((x + 22, 272), rotulo, font=fonte(16), fill=SUAVE)
    d.text((48, 340), "Responder primeiro", font=fonte(23, True), fill=TEXTO)
    cartoes = [("MATEMÁTICA", "Bhaskara quando o\ndelta é negativo?", "9º A · Rui", 5),
               ("MATEMÁTICA", "Frações equivalentes\nsem calculadora", "9º B · Ana", 4),
               ("MATEMÁTICA", "Função afim: ler o\ngráfico sem decorar", "1º EM · Bia", 3)]
    for i, (tema, titulo, quem, urg) in enumerate(cartoes):
        x = 48 + i * 368
        feito = i < resolvidas
        d.rounded_rectangle([x, 382, x + 348, 552], 22,
                            fill=(54, 83, 20, 235) if feito else (34, 26, 77, 245),
                            outline=(182, 240, 156, 120) if feito else (255, 255, 255, 36))
        d.text((x + 20, 400), tema, font=fonte(14, True), fill=LIMA)
        d.rounded_rectangle([x + 238, 396, x + 328, 426], 15,
                            fill="#65a30d" if feito else "#f43f5e")
        d.text((x + 252, 402), "resolvida" if feito else f"urgência {urg}",
               font=fonte(13, True), fill="white")
        d.multiline_text((x + 20, 440), titulo, font=fonte(21, True), fill=TEXTO, spacing=6)
        d.text((x + 20, 516), quem, font=fonte(15), fill=SUAVE)
    # projeto com barra animada
    d.rounded_rectangle([48, 582, 1152, 700], 22, fill=(255, 255, 255, 18),
                        outline=(255, 255, 255, 40))
    d.text((72, 600), "Jornal mural digital — 9º B", font=fonte(20, True), fill=TEXTO)
    d.rounded_rectangle([72, 644, 980, 666], 11, fill=(255, 255, 255, 36))
    d.rounded_rectangle([72, 644, 72 + int(908 * 0.35 * progresso), 666], 11, fill=LIMA)
    d.text((996, 640), f"{int(35 * progresso)}%", font=fonte(22, True), fill=LIMA)
    return img


def main():
    os.makedirs(RAIZ, exist_ok=True)
    quadro().save(os.path.join(RAIZ, "print.png"))
    quadros = [quadro(p / 6, 0) for p in range(7)] + \
              [quadro(1, 1)] * 3 + [quadro(1, 2)] * 3 + [quadro(1, 3)] * 4
    quadros[0].save(os.path.join(RAIZ, "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=260, loop=0)
    logo = """<svg xmlns="http://www.w3.org/2000/svg" width="120" height="120" viewBox="0 0 120 120">
<rect width="120" height="120" rx="28" fill="#171233"/>
<rect x="18" y="24" width="52" height="40" rx="10" fill="#4338ca"/>
<rect x="50" y="52" width="52" height="40" rx="10" fill="#b6f09c"/>
<circle cx="34" cy="40" r="5" fill="#f4f2ff"/><circle cx="50" cy="40" r="5" fill="#f4f2ff"/>
<text x="60" y="112" text-anchor="middle" font-family="sans-serif" font-size="15"
 font-weight="700" fill="#f4f2ff">281</text></svg>
"""
    with open(os.path.join(RAIZ, "logo.svg"), "w", encoding="utf-8") as fh:
        fh.write(logo)
    print("assets gerados: print.png, demo.gif, logo.svg")


if __name__ == "__main__":
    main()
