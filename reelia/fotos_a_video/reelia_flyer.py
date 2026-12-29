#!/usr/bin/env python3
"""
Video/FlyersLabs — Flyers de propiedades (imagen fija 1080 x 1300 px, PNG).

Diseño: logo de la inmobiliaria arriba, sello en la esquina (ej. "APTO CRÉDITO"),
foto principal con cinta destacada opcional (ej. "OPORTUNIDAD"), franja con
"CASA EN VENTA" + ubicación, precio (con precio anterior tachado si hay rebaja),
características con íconos y pie con WhatsApp y asesor.

Uso:
  python3 reelia_flyer.py --datos propiedad.json --foto foto.jpg --salida flyer.png
"""
import argparse
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageOps

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reelia_fotos as rf  # noqa: E402  (fuentes, precios, características)

W, H = 1080, 1300
DIR_FUENTES = os.path.dirname(rf.FUENTE_BOLD)
NEGRO = (22, 22, 26)
GRIS = (90, 90, 98)


def f(peso, tam):
    rutas = {"black": "Inter-Black.otf", "xbold": "Inter-ExtraBold.otf", "bold": "Inter-Bold.otf",
             "semi": "Inter-SemiBold.otf", "reg": "Inter-Regular.otf",
             "black_it": "Inter-BlackItalic.otf", "xbold_it": "Inter-ExtraBoldItalic.otf"}
    return rf.fuente(os.path.join(DIR_FUENTES, rutas[peso]), tam)


def ajustar(dr, texto, peso, tam, ancho, minimo=20):
    """Fuente lo más grande posible (hasta `tam`) para que el texto entre en `ancho`."""
    fu = f(peso, tam)
    while dr.textlength(texto, font=fu) > ancho and tam > minimo:
        tam -= 2
        fu = f(peso, tam)
    return fu


def oscurecer(rgb, factor=0.72):
    return tuple(int(c * factor) for c in rgb)


# --------------------------------------------------------------------- íconos
def icono(nombre, color, tam=78):
    """Íconos de línea simples, dibujados a 4x y achicados para que queden suaves."""
    k = 4
    t = tam * k
    im = Image.new("RGBA", (t, t), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    g = int(t * 0.075)  # grosor del trazo
    c = color + (255,)

    def caja(x0, y0, x1, y1, r=0.06):
        d.rounded_rectangle((x0 * t, y0 * t, x1 * t, y1 * t), radius=r * t, outline=c, width=g)

    def linea(*pts):
        d.line([(x * t, y * t) for x, y in pts], fill=c, width=g, joint="curve")

    if nombre == "superficie":
        caja(0.1, 0.1, 0.9, 0.9)
        linea((0.3, 0.7), (0.7, 0.3))
        linea((0.45, 0.3), (0.7, 0.3), (0.7, 0.55))
        linea((0.3, 0.45), (0.3, 0.7), (0.55, 0.7))
    elif nombre == "casa":
        linea((0.08, 0.5), (0.5, 0.12), (0.92, 0.5))
        linea((0.2, 0.4), (0.2, 0.88), (0.8, 0.88), (0.8, 0.4))
        caja(0.4, 0.6, 0.6, 0.88, 0.02)
    elif nombre == "cama":
        linea((0.08, 0.25), (0.08, 0.82))
        linea((0.92, 0.5), (0.92, 0.82))
        linea((0.08, 0.68), (0.92, 0.68))
        caja(0.08, 0.5, 0.92, 0.68, 0.03)
        caja(0.16, 0.36, 0.38, 0.5, 0.05)
    elif nombre == "bano":
        linea((0.06, 0.5), (0.94, 0.5))
        d.rounded_rectangle((0.12 * t, 0.5 * t, 0.88 * t, 0.78 * t), radius=0.12 * t,
                            outline=c, width=g)
        linea((0.25, 0.78), (0.2, 0.9))
        linea((0.75, 0.78), (0.8, 0.9))
        linea((0.22, 0.5), (0.22, 0.18), (0.4, 0.18), (0.4, 0.26))
        for i in range(3):
            d.ellipse(((0.34 + i * 0.07) * t, 0.31 * t, (0.37 + i * 0.07) * t, 0.34 * t), fill=c)
    elif nombre == "auto":
        d.rounded_rectangle((0.08 * t, 0.42 * t, 0.92 * t, 0.72 * t), radius=0.08 * t,
                            outline=c, width=g)
        linea((0.18, 0.42), (0.28, 0.22), (0.72, 0.22), (0.82, 0.42))
        for cx in (0.27, 0.73):
            d.ellipse(((cx - 0.08) * t, 0.66 * t, (cx + 0.08) * t, 0.82 * t), outline=c, width=g)
        linea((0.4, 0.57), (0.6, 0.57))
    elif nombre == "ambientes":
        caja(0.1, 0.1, 0.9, 0.9)
        linea((0.5, 0.1), (0.5, 0.62))
        linea((0.1, 0.5), (0.36, 0.5))
        linea((0.64, 0.5), (0.9, 0.5))
    else:  # "check": círculo con tilde
        d.ellipse((0.1 * t, 0.1 * t, 0.9 * t, 0.9 * t), outline=c, width=g)
        linea((0.3, 0.52), (0.45, 0.66), (0.72, 0.36))
    return im.resize((tam, tam), Image.LANCZOS)


def items_ficha(d):
    """[(ícono, título, valor)] a partir de la ficha técnica."""
    items = []
    if d.get("m2_totales"):
        items.append(("superficie", "Superficie", f"{d['m2_totales']} m²"))
    if d.get("ambientes"):
        items.append(("ambientes", f"{d['ambientes']} ambientes", None))
    if d.get("dormitorios"):
        n = d["dormitorios"]
        items.append(("cama", f"{n} dormitorio{'s' if n != 1 else ''}", None))
    if d.get("banos"):
        n = d["banos"]
        items.append(("bano", f"{n} baño{'s' if n != 1 else ''}", None))
    if d.get("cochera"):
        items.append(("auto", "Cochera", None))
    for extra in str(d.get("texto_extra") or "").replace("|", "·").split("·"):
        extra = " ".join(extra.split())
        if extra:
            items.append(("check", extra[:40], None))
    return items[:9]


# --------------------------------------------------------------------- flyer
def flyer(d, foto, salida):
    marca = rf.hex_a_rgb(d.get("color_marca", "#F40009"))
    oscuro = oscurecer(marca)
    lienzo = Image.new("RGBA", (W, H), (255, 255, 255, 255))
    dr = ImageDraw.Draw(lienzo)

    # --- foto principal (y=150 a 760), recortada para llenar
    foto_y0, foto_y1 = 150, 760
    with Image.open(foto) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        im = ImageOps.fit(im, (W, foto_y1 - foto_y0), Image.LANCZOS, centering=(0.5, 0.45))
    lienzo.paste(im, (0, foto_y0))

    # --- cabecera blanca con borde inclinado y logo
    dr.polygon([(0, 0), (W, 0), (W, 120), (0, 175)], fill=(255, 255, 255, 255))
    logo = d.get("logo")
    if logo and os.path.exists(logo):
        lg = Image.open(logo).convert("RGBA")
        lg.thumbnail((560, 118), Image.LANCZOS)
        lienzo.alpha_composite(lg, (48, 26 + (118 - lg.height) // 2))
    elif d.get("inmobiliaria"):
        dr.text((48, 50), d["inmobiliaria"], font=f("xbold", 52), fill=NEGRO)

    # --- sello en la esquina superior derecha (ej. APTO CRÉDITO)
    sello = (d.get("sello") or "").strip().upper()
    if sello:
        dr.polygon([(620, 0), (W, 0), (W, 175), (560, 175)], fill=marca + (255,))
        dr.polygon([(560, 175), (W, 175), (W, 190), (556, 190)], fill=oscuro + (255,))
        palabras = sello.split()
        lineas = [" ".join(palabras[:len(palabras) // 2 or 1]), " ".join(palabras[len(palabras) // 2 or 1:])]
        lineas = [x for x in lineas if x]
        fu = f("black", 46 if len(lineas) > 1 else 54)
        for i, ln in enumerate(lineas):
            fu_l = ajustar(dr, ln, "black", fu.size, 300)
            dr.text((680, 34 + i * 54 + (27 if len(lineas) == 1 else 0)), ln, font=fu_l, fill="white")
        ic = icono("check", (255, 255, 255), 96)
        lienzo.alpha_composite(ic, (W - 130, 40))

    # --- cinta destacada sobre la foto (ej. OPORTUNIDAD)
    cinta = (d.get("texto_destacado") or "").strip().upper()
    if cinta:
        capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dc = ImageDraw.Draw(capa)
        palabras = cinta.split()
        lineas = [cinta]
        fu = ajustar(dc, cinta, "black_it", 66, 600, 30)
        if fu.size < 54 and len(palabras) > 1:  # texto largo: dos renglones, como un cartel
            corte = max(1, len(palabras) // 2)
            lineas = [" ".join(palabras[:corte]), " ".join(palabras[corte:])]
            fu = f("black_it", 62)
            while max(dc.textlength(x, font=fu) for x in lineas) > 600 and fu.size > 30:
                fu = f("black_it", fu.size - 2)
        alto_l = int(fu.size * 1.08)
        ancho = max(dc.textlength(x, font=fu) for x in lineas) + 100
        y_a, y_b = 205, 205 + 40 + alto_l * len(lineas) + 34
        dc.polygon([(0, y_a + 18), (ancho + 50, y_a), (ancho, y_b - 18), (0, y_b)],
                   fill=marca + (245,))
        for i, ln in enumerate(lineas):
            color = (255, 225, 60) if i == len(lineas) - 1 else (255, 255, 255)
            dc.text((52 + i * 14, y_a + 26 + i * alto_l), ln, font=fu, fill=color)
        dc.line((66, y_b - 26, ancho - 40, y_b - 34), fill=(255, 225, 60, 255), width=5)
        sombra = capa.filter(ImageFilter.GaussianBlur(8))
        lienzo.alpha_composite(Image.eval(sombra, lambda v: v // 3).convert("RGBA"), (6, 8))
        lienzo.alpha_composite(capa)

    # --- franja "CASA EN VENTA" + ubicación, y precio a la derecha
    fy = 700
    dr.polygon([(0, fy), (700, fy), (640, fy + 150), (0, fy + 150)], fill=marca + (255,))
    dr.polygon([(700, fy), (W, fy), (W, fy + 150), (640, fy + 150)], fill=(255, 255, 255, 255))
    op = str(d.get("operacion", "Venta")).strip()
    tipo = str(d.get("tipo", "propiedad")).strip() or "propiedad"
    titulo = f"{tipo} en {op}".upper()
    fu_t = ajustar(dr, titulo, "black", 74, 600, 40)
    dr.text((40, fy + 14), titulo, font=fu_t, fill="white")
    ubic = str(d.get("ubicacion") or "").upper()
    if ubic:
        fu_u = ajustar(dr, ubic, "bold", 36, 540, 22)
        px, py = 44, fy + 104
        dr.ellipse((px, py - 4, px + 26, py + 22), fill="white")
        dr.polygon([(px + 2, py + 14), (px + 24, py + 14), (px + 13, py + 36)], fill="white")
        dr.ellipse((px + 8, py + 4, px + 18, py + 14), fill=marca + (255,))
        dr.text((px + 40, py - 4), ubic, font=fu_u, fill="white")

    precio = rf.formatear_precio(d)
    antes, descuento = rf.rebaja(d)
    zona_x0, zona_x1 = 735, W - 40
    if precio:
        moneda, monto = precio.split(" ", 1)
        fu_m = f("black", 40)
        fu_p = f("black", 88)
        while dr.textlength(monto, font=fu_p) + dr.textlength(moneda + " ", font=fu_m) > zona_x1 - zona_x0 \
                and fu_p.size > 40:
            fu_p = f("black", fu_p.size - 4)
            fu_m = f("black", max(24, fu_m.size - 2))
        ancho_total = dr.textlength(moneda + " ", font=fu_m) + dr.textlength(monto, font=fu_p)
        x = zona_x1 - ancho_total
        base = fy + (50 if antes else 34)
        dr.text((x, base + fu_p.size - fu_m.size - 6), moneda, font=fu_m, fill=marca + (255,))
        dr.text((x + dr.textlength(moneda + " ", font=fu_m), base), monto, font=fu_p,
                fill=marca + (255,))
        if antes:
            ta = f"Antes {antes}" + (f"  -{descuento}%" if descuento else "")
            fa = ajustar(dr, ta, "bold", 30, zona_x1 - zona_x0, 18)
            xa = zona_x1 - dr.textlength(ta, font=fa)
            dr.text((xa, fy + 10), ta, font=fa, fill=GRIS)
            x_num = xa + dr.textlength("Antes ", font=fa)
            caja = dr.textbbox((x_num, fy + 10), antes, font=fa)
            medio = (caja[1] + caja[3]) // 2 + 1
            dr.line((x_num - 3, medio, caja[2] + 3, medio), fill=marca + (255,), width=4)
    else:
        fu_c = ajustar(dr, "CONSULTÁ EL PRECIO", "black", 48, zona_x1 - zona_x0)
        dr.text((zona_x0 + 10, fy + 50), "CONSULTÁ EL PRECIO", font=fu_c, fill=marca + (255,))

    # --- características
    cy = fy + 175
    etiqueta = "CARACTERÍSTICAS"
    fe = f("black", 36)
    te = dr.textlength(etiqueta, font=fe)
    dr.polygon([(0, cy), (te + 90, cy), (te + 60, cy + 56), (0, cy + 56)], fill=marca + (255,))
    dr.text((40, cy + 7), etiqueta, font=fe, fill="white")

    items = items_ficha(d)
    columnas = 3 if len(items) > 4 else 2 if len(items) > 1 else 1
    filas = math.ceil(len(items) / columnas) if items else 0
    area_y0, area_y1 = cy + 80, H - 120
    alto_fila = min(110, (area_y1 - area_y0) // max(filas, 1))
    ancho_col = (W - 80) // columnas
    for idx, (ic, titulo_i, valor) in enumerate(items):
        col, fila = idx % columnas, idx // columnas
        x = 40 + col * ancho_col
        y = area_y0 + fila * alto_fila
        tam_ic = 70 if columnas == 3 else 78
        lienzo.alpha_composite(icono(ic, marca, tam_ic), (x, y + (alto_fila - tam_ic) // 2 - 6))
        tx = x + tam_ic + 20
        ancho_txt = ancho_col - tam_ic - 34
        if valor:
            fu1 = ajustar(dr, titulo_i, "semi", 30, ancho_txt)
            fu2 = ajustar(dr, valor, "black", 42, ancho_txt)
            dr.text((tx, y + alto_fila // 2 - 44), titulo_i, font=fu1, fill=NEGRO)
            dr.text((tx, y + alto_fila // 2 - 10), valor, font=fu2, fill=NEGRO)
        else:
            lineas = rf.partir_lineas(dr, titulo_i, f("bold", 32), ancho_txt, 2)
            yy = y + alto_fila // 2 - 6 - len(lineas) * 19
            for ln in lineas:
                dr.text((tx, yy), ln, font=f("bold", 32), fill=NEGRO)
                yy += 38
        if col < columnas - 1 and len(items) > 1:
            lx = 40 + (col + 1) * ancho_col - 14
            dr.line((lx, y + 16, lx, y + alto_fila - 16), fill=(225, 225, 228), width=2)

    # --- pie: onda roja con WhatsApp y asesor
    pie = Image.new("RGBA", (W, 140), (0, 0, 0, 0))
    dp = ImageDraw.Draw(pie)
    puntos = [(x, 40 + 22 * math.sin(x / W * math.pi * 1.2 + 0.4)) for x in range(0, W + 1, 12)]
    dp.polygon([(0, 140)] + puntos + [(W, 140)], fill=marca + (255,))
    puntos2 = [(x, 30 + 18 * math.sin(x / W * math.pi * 1.2 + 0.4)) for x in range(0, W + 1, 12)]
    dp.line(puntos2, fill=oscuro + (255,), width=6)
    lienzo.alpha_composite(pie, (0, H - 140))
    contacto = " · ".join(x for x in (
        f"WhatsApp {d['whatsapp']}" if d.get("whatsapp") else "", d.get("asesor") or "") if x)
    if contacto:
        fc = ajustar(dr, contacto, "bold", 36, W - 120)
        dr.text(((W - dr.textlength(contacto, font=fc)) / 2, H - 74), contacto, font=fc,
                fill="white")

    lienzo.convert("RGB").save(salida, optimize=True)
    return salida


def main():
    ap = argparse.ArgumentParser(description="Video/FlyersLabs — flyer de propiedad 1080x1300")
    ap.add_argument("--datos", required=True)
    ap.add_argument("--foto", required=True)
    ap.add_argument("--salida", default="flyer.png")
    a = ap.parse_args()
    with open(a.datos, encoding="utf-8") as fh:
        d = json.load(fh)
    flyer(d, a.foto, a.salida)
    print(f"Listo: {a.salida} ({W}x{H})")


if __name__ == "__main__":
    main()
