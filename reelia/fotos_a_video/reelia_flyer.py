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
    elif nombre == "edificio":
        caja(0.22, 0.1, 0.78, 0.92, 0.02)
        for fy in (0.24, 0.42, 0.6):
            for fx in (0.34, 0.56):
                d.rectangle((fx * t, fy * t, (fx + 0.1) * t, (fy + 0.1) * t), fill=c)
        caja(0.42, 0.74, 0.58, 0.92, 0.01)
    elif nombre == "maletin":
        caja(0.08, 0.3, 0.92, 0.86, 0.08)
        linea((0.36, 0.3), (0.36, 0.16), (0.64, 0.16), (0.64, 0.3))
        linea((0.08, 0.52), (0.92, 0.52))
        d.rectangle((0.44 * t, 0.46 * t, 0.56 * t, 0.58 * t), fill=c)
    elif nombre == "terreno":
        d.line([(0.06 * t, 0.84 * t), (0.26 * t, 0.2 * t), (0.74 * t, 0.2 * t), (0.94 * t, 0.84 * t),
                (0.06 * t, 0.84 * t)], fill=c, width=g, joint="curve")
        for x in (0.42, 0.58):
            linea((x, 0.32), (x, 0.4))
            linea((x, 0.56), (x, 0.64))
    elif nombre == "sofa":
        caja(0.18, 0.28, 0.82, 0.56, 0.06)
        caja(0.06, 0.46, 0.94, 0.74, 0.08)
        linea((0.16, 0.74), (0.16, 0.86))
        linea((0.84, 0.74), (0.84, 0.86))
    elif nombre == "pin":
        d.ellipse((0.2 * t, 0.06 * t, 0.8 * t, 0.66 * t), fill=c)
        d.polygon([(0.24 * t, 0.46 * t), (0.76 * t, 0.46 * t), (0.5 * t, 0.96 * t)], fill=c)
        d.ellipse((0.38 * t, 0.24 * t, 0.62 * t, 0.48 * t), fill=(0, 0, 0, 0))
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
def flyer_clasico(d, foto, salida):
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
        tam = 54
        while tam > 24:  # el tamaño más grande que entre en dos renglones al lado del tilde
            fu = f("black", tam)
            lineas = rf.partir_lineas(dr, sello, fu, 250, 2)
            if not lineas[-1].endswith("…") and all(dr.textlength(x, font=fu) <= 250 for x in lineas):
                break
            tam -= 2
        paso = int(fu.size * 1.05)
        y_s = 88 - paso * len(lineas) // 2
        for i, ln in enumerate(lineas):
            dr.text((674, y_s + i * paso), ln, font=fu, fill="white")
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


# ------------------------------------------------- diseño "panorama" (por defecto)
def icono_para(texto):
    t = texto.lower()
    for claves, nombre in ((("dormitor", "suite", "habitac"), "cama"), (("baño", "bano", "toilette"), "bano"),
                           (("cochera", "garage", "vehícul", "auto"), "auto"),
                           (("living", "comedor", "cocina", "estar"), "sofa"),
                           (("oficina", "empresa", "corporat", "local", "comerc"), "edificio"),
                           (("vivienda", "familia", "casa", "hogar"), "casa"),
                           (("estudio", "profesional", "consultorio", "negocio", "minera", "inversi"), "maletin"),
                           (("ambiente",), "ambientes"), (("terreno", "lote", "m²", "m2"), "terreno")):
        if any(c in t for c in claves):
            return nombre
    return "check"


def separar(texto):
    return [" ".join(x.split()) for x in str(texto or "").replace("|", "·").replace(";", "·").split("·")
            if x.strip()]


def texto_con_numero(dr, xy, texto, fuente_, color, color_num, ancho, max_lineas=3):
    """Escribe el texto en varias líneas; el número del principio (ej. "4 dormitorios") va en color."""
    lineas = rf.partir_lineas(dr, texto, fuente_, ancho, max_lineas)
    x, y = xy
    paso = int(fuente_.size * 1.12)
    for i, ln in enumerate(lineas):
        primero, _, resto = ln.partition(" ")
        if i == 0 and primero.replace(".", "").replace(",", "").isdigit():
            dr.text((x, y), primero, font=fuente_, fill=color_num)
            dr.text((x + dr.textlength(primero + " ", font=fuente_), y), resto, font=fuente_, fill=color)
        else:
            dr.text((x, y), ln, font=fuente_, fill=color)
        y += paso
    return y


def sombra_texto(lienzo, xy, texto, fuente_, color=(255, 255, 255), radio=6):
    capa = Image.new("RGBA", lienzo.size, (0, 0, 0, 0))
    ImageDraw.Draw(capa).text((xy[0] + 2, xy[1] + 3), texto, font=fuente_, fill=(0, 0, 0, 200))
    lienzo.alpha_composite(capa.filter(ImageFilter.GaussianBlur(radio)))
    ImageDraw.Draw(lienzo).text(xy, texto, font=fuente_, fill=color)


def flyer_panorama(d, foto, salida):
    marca = rf.hex_a_rgb(d.get("color_marca", "#F40009"))
    oscuro = oscurecer(marca, 0.62)
    lienzo = Image.new("RGBA", (W, H), (255, 255, 255, 255))

    # --- foto de fondo a todo el ancho, con degradé arriba (para el texto) y abajo (hacia blanco)
    foto_h = 650
    with Image.open(foto) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        im = ImageOps.fit(im, (W, foto_h), Image.LANCZOS, centering=(0.5, 0.55))
    lienzo.paste(im, (0, 0))
    deg = Image.new("L", (1, foto_h))
    for y in range(foto_h):
        deg.putpixel((0, y), int(max(0, 1 - y / 260) * 150))
    lienzo.alpha_composite(Image.composite(Image.new("RGBA", (W, foto_h), (0, 0, 0, 255)),
                                           Image.new("RGBA", (W, foto_h), (0, 0, 0, 0)),
                                           deg.resize((W, foto_h))), (0, 0))
    abajo = Image.new("L", (1, 120))
    for y in range(120):
        abajo.putpixel((0, y), int(y / 119 * 255))
    lienzo.alpha_composite(Image.composite(Image.new("RGBA", (W, 120), (255, 255, 255, 255)),
                                           Image.new("RGBA", (W, 120), (0, 0, 0, 0)),
                                           abajo.resize((W, 120))), (0, foto_h - 120))
    dr = ImageDraw.Draw(lienzo)

    # --- arriba a la izquierda: "CASA EN / VENTA" en un bloque rojo inclinado
    tipo = (str(d.get("tipo") or "propiedad").strip() or "propiedad").upper()
    op = str(d.get("operacion") or "Venta").strip().upper()
    l1, l2 = f"{tipo} EN", op
    fu = f("black", 64)
    while max(dr.textlength(l1, font=fu), dr.textlength(l2, font=fu)) > 330 and fu.size > 34:
        fu = f("black", fu.size - 2)
    ancho_bloque = int(max(dr.textlength(l1, font=fu), dr.textlength(l2, font=fu))) + 150
    dr.polygon([(0, 0), (ancho_bloque + 60, 0), (ancho_bloque, 158), (0, 158)], fill=marca + (255,))
    dr.polygon([(0, 158), (ancho_bloque, 158), (ancho_bloque - 4, 168), (0, 168)], fill=oscuro + (255,))
    lienzo.alpha_composite(icono("casa", (255, 255, 255), 92), (14, 34))
    dr.text((122, 14), l1, font=fu, fill="white")
    dr.text((122, 14 + int(fu.size * 1.02)), l2, font=fu, fill="white")

    # --- arriba a la derecha: ubicación en tres niveles (barrio / calle en cinta roja / ciudad)
    partes = [x.strip() for x in str(d.get("ubicacion") or "").split(",") if x.strip()]
    x_der = W - 36
    zona = W - ancho_bloque - 120
    y = 22
    if partes:
        fu_b = ajustar(dr, partes[0], "xbold", 60, zona - 80, 30)
        tw = dr.textlength(partes[0], font=fu_b)
        sombra_texto(lienzo, (x_der - tw, y), partes[0], fu_b)
        lienzo.alpha_composite(icono("pin", (255, 255, 255), 62), (int(x_der - tw - 76), y + 8))
        y += int(fu_b.size * 1.2)
    if len(partes) > 1:
        fu_c = ajustar(dr, partes[1], "bold", 36, zona - 60, 22)
        tw = dr.textlength(partes[1], font=fu_c)
        alto_c = int(fu_c.size * 1.45)
        dr.polygon([(x_der - tw - 54, y), (x_der + 10, y), (x_der - 4, y + alto_c),
                    (x_der - tw - 68, y + alto_c)], fill=marca + (255,))
        dr.text((x_der - tw - 18, y + (alto_c - fu_c.size) // 2 - 4), partes[1], font=fu_c,
                fill="white")
        y += alto_c + 12
    if len(partes) > 2:
        resto = ", ".join(partes[2:])
        fu_r = ajustar(dr, resto, "semi", 32, zona, 20)
        sombra_texto(lienzo, (x_der - dr.textlength(resto, font=fu_r), y), resto, fu_r)

    # --- cinta destacada sobre la foto (opcional)
    cinta = (d.get("texto_destacado") or "").strip().upper()
    if cinta:
        fu_ci = ajustar(dr, cinta, "black_it", 42, 520, 24)
        tw = dr.textlength(cinta, font=fu_ci)
        yc = foto_h - 190
        dr.polygon([(0, yc), (tw + 90, yc), (tw + 60, yc + 66), (0, yc + 66)], fill=(255, 205, 40, 255))
        dr.text((34, yc + 10), cinta, font=fu_ci, fill=NEGRO)

    # --- precio en píldora roja + sello (ej. Apta crédito hipotecario)
    py = foto_h - 58
    precio = rf.formatear_precio(d) or "Consultá el precio"
    antes, descuento = rf.rebaja(d)
    sello = (d.get("sello") or "").strip()
    ancho_pildora = 540 if sello else W - 120
    fu_p = ajustar(dr, precio, "black", 84, ancho_pildora - 100, 40)
    tw_p = dr.textlength(precio, font=fu_p)
    x0 = 60
    alto_p = 104
    sombra = Image.new("RGBA", lienzo.size, (0, 0, 0, 0))
    ImageDraw.Draw(sombra).rounded_rectangle((x0 + 6, py + 10, x0 + tw_p + 110, py + alto_p + 10),
                                             radius=34, fill=(0, 0, 0, 90))
    lienzo.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(10)))
    dr.rounded_rectangle((x0, py, x0 + tw_p + 104, py + alto_p), radius=34, fill=marca + (255,))
    dr.text((x0 + 52, py + (alto_p - fu_p.size) // 2 - 10), precio, font=fu_p, fill="white")
    if antes:
        ta = f"Antes {antes}" + (f"  -{descuento}%" if descuento else "")
        fa = f("bold", 28)
        dr.text((x0 + 18, py + alto_p + 8), ta, font=fa, fill=GRIS)
        xn = x0 + 18 + dr.textlength("Antes ", font=fa)
        caja = dr.textbbox((xn, py + alto_p + 8), antes, font=fa)
        dr.line((xn - 3, (caja[1] + caja[3]) // 2 + 1, caja[2] + 3, (caja[1] + caja[3]) // 2 + 1),
                fill=marca + (255,), width=4)
    if sello:
        xs = x0 + tw_p + 140
        dr.line((xs, py + 22, xs, py + alto_p - 22), fill=marca + (255,), width=5)
        lienzo.alpha_composite(icono("check", marca, 64), (int(xs + 24), py + 20))
        ancho_s = W - (xs + 104) - 24
        tam = 46
        while tam > 26:  # el tamaño más grande que entre en dos renglones, sin cortar
            fs = f("xbold", tam)
            lineas = rf.partir_lineas(dr, sello, fs, ancho_s, 2)
            if not lineas[-1].endswith("…") and all(dr.textlength(x, font=fs) <= ancho_s
                                                     for x in lineas):
                break
            tam -= 2
        paso = int(fs.size * 1.08)
        yy = py + (alto_p - paso * len(lineas)) // 2 - 4
        for ln in lineas:
            dr.text((xs + 104, yy), ln, font=fs, fill=NEGRO)
            yy += paso

    # --- superficies (terreno | construidos) en una banda gris
    y = py + alto_p + (48 if antes else 18)
    sup = []
    if d.get("m2_totales"):
        sup.append(("Terreno:", f"{d['m2_totales']:,}".replace(",", ".") + " m²"))
    if d.get("m2_cubiertos"):
        sup.append(("Construidos:", f"{d['m2_cubiertos']:,}".replace(",", ".") + " m²"))
    if sup:
        alto_s = 84
        dr.rounded_rectangle((16, y, W - 16, y + alto_s), radius=22, fill=(238, 238, 240, 255))
        lienzo.alpha_composite(icono("terreno", NEGRO, 62), (64, y + 15))
        dr.text((146, y + 22), "Superficies", font=f("bold", 40), fill=NEGRO)
        dr.line((400, y + 14, 400, y + alto_s - 14), fill=(210, 210, 214), width=2)
        ancho_c = (W - 16 - 420) // len(sup)
        for i, (et, val) in enumerate(sup):
            xs = 440 + i * ancho_c
            dr.text((xs, y + 10), et, font=f("semi", 30), fill=NEGRO)
            dr.text((xs, y + 42), val, font=f("black", 40), fill=oscuro + (255,))
            if i < len(sup) - 1:
                dr.line((xs + ancho_c - 30, y + 14, xs + ancho_c - 30, y + alto_s - 14),
                        fill=(200, 200, 204), width=2)
        y += alto_s + 20
    else:
        y += 10

    # --- características (izquierda) e "Ideal para" (derecha)
    items = []
    if d.get("dormitorios"):
        n = d["dormitorios"]
        items.append(f"{n} dormitorio{'s' if n != 1 else ''}")
    if d.get("banos"):
        n = d["banos"]
        items.append(f"{n} baño{'s' if n != 1 else ''}")
    if d.get("ambientes"):
        items.append(f"{d['ambientes']} ambientes")
    if d.get("cochera"):
        items.append("Cochera")
    items += separar(d.get("texto_extra"))
    ideal = separar(d.get("ideal_para"))[:6]

    pie_y = H - 96

    def pestana(x, y_, texto):
        fe = f("black", 38)
        tw_ = dr.textlength(texto, font=fe)
        dr.polygon([(x, y_), (x + tw_ + 76, y_), (x + tw_ + 50, y_ + 56), (x, y_ + 56)],
                   fill=marca + (255,))
        dr.text((x + 30, y_ + 4), texto, font=fe, fill="white")

    ancho_izq = 640 if ideal else W - 40
    y_items = y + 74
    alto_disp = pie_y - y_items - 8
    if items:
        pestana(0, y, "Características")
        cols = 2 if len(items) > 3 else 1
        ancho_col = (ancho_izq - 20) // cols
        ancho_txt = ancho_col - 84
        max_filas = max(1, alto_disp // 64)
        items = items[:cols * max_filas]
        por_col = math.ceil(len(items) / cols)
        alto_item = min(100, alto_disp // por_col)
        lineas_max = 3 if alto_item >= 96 else 2
        tam = 32  # una sola letra para todos, la más grande que entre
        while tam > 22:
            fu_i = f("semi", tam)
            paso = int(tam * 1.12)
            if paso * lineas_max <= alto_item - 8 and all(
                    not rf.partir_lineas(dr, it, fu_i, ancho_txt, lineas_max)[-1].endswith("…")
                    for it in items):
                break
            tam -= 1
        fu_i = f("semi", tam)
        for idx, it in enumerate(items):
            col, fila = idx // por_col, idx % por_col
            x = 20 + col * ancho_col
            yy = y_items + fila * alto_item
            lienzo.alpha_composite(icono(icono_para(it), NEGRO, 50), (x, yy + 2))
            texto_con_numero(dr, (x + 68, yy + 4), it, fu_i, NEGRO, oscuro + (255,),
                             ancho_txt, lineas_max)
        if cols == 2:
            lx = 20 + ancho_col - 12
            dr.line((lx, y_items + 6, lx, y_items + por_col * alto_item - 12),
                    fill=(215, 215, 218), width=2)
    if ideal:
        x0i = ancho_izq + 14
        dr.rounded_rectangle((x0i, y + 18, W + 20, pie_y - 14), radius=28,
                             fill=(240, 240, 242, 255))
        pestana(x0i, y, "Ideal para")
        ancho_d = W - x0i - 100
        tam = 32
        while tam > 20 and any(dr.textlength(it, font=f("bold", tam)) > ancho_d for it in ideal):
            tam -= 1
        fu_d = f("bold", tam)
        alto_ideal = max(46, min(66, (pie_y - 30 - y_items) // len(ideal)))
        yy = y_items + 6
        for it in ideal:
            lienzo.alpha_composite(icono(icono_para(it), NEGRO, 44), (x0i + 26, yy))
            dr.text((x0i + 86, yy + (44 - tam) // 2 - 3), it, font=fu_d, fill=NEGRO)
            yy += alto_ideal

    # --- pie: logo (y WhatsApp si hay)
    dr.line((24, pie_y, W - 24, pie_y), fill=(225, 225, 228), width=2)
    logo = d.get("logo")
    contacto = " · ".join(x for x in (f"WhatsApp {d['whatsapp']}" if d.get("whatsapp") else "",
                                       d.get("asesor") or "") if x)
    if logo and os.path.exists(logo):
        lg = Image.open(logo).convert("RGBA")
        lg.thumbnail((420, 76), Image.LANCZOS)
        lx = (W - lg.width) // 2 if not contacto else 40
        lienzo.alpha_composite(lg, (lx, pie_y + (100 - lg.height) // 2))
    if contacto:
        fc = ajustar(dr, contacto, "bold", 32, W - 520)
        dr.text((W - 40 - dr.textlength(contacto, font=fc), pie_y + 32), contacto, font=fc,
                fill=oscuro + (255,))

    lienzo.convert("RGB").save(salida, optimize=True)
    return salida


DISENOS = {"panorama": flyer_panorama, "clasico": flyer_clasico}


def flyer(d, foto, salida):
    """Dibuja el flyer con el diseño elegido en la ficha (por defecto, "panorama")."""
    return DISENOS.get(d.get("diseno_flyer") or "panorama", flyer_panorama)(d, foto, salida)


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
