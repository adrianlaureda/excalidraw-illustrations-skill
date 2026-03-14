#!/usr/bin/env python3
"""
Generador híbrido de ilustraciones Excalidraw.
Fase 1: Gemini genera imagen solo visual (sin texto)
Fase 2: Pillow superpone texto con fuente hand-written
"""

import json
import urllib.request
import base64
import os
import sys
import argparse
from pathlib import Path

SKILL_DIR = Path(__file__).parent.parent
FONT_PATH = SKILL_DIR / "fonts" / "Caveat-Variable.ttf"
REF_DIR = SKILL_DIR / "references"

# Modelos disponibles
MODELS = {
    "flash": "gemini-2.5-flash-image",
    "pro": "gemini-3-pro-image-preview",
}


def load_references():
    """Carga imágenes de referencia como base64."""
    refs = []
    for i in [1, 2]:
        ref_path = REF_DIR / f"reference{i}.png"
        if ref_path.exists():
            with open(ref_path, "rb") as f:
                refs.append(base64.b64encode(f.read()).decode())
    return refs


def generate_visual(concept: str, model: str = "flash", aspect: str = "16:9") -> bytes:
    """Fase 1: Genera ilustración sin texto usando Gemini."""
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY no configurada")

    model_name = MODELS.get(model, MODELS["flash"])
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"

    refs = load_references()
    if not refs:
        raise RuntimeError("No se encontraron imágenes de referencia")

    prompt = f"""Genera una ilustración estilo Excalidraw/hand-drawn con estas características:
- Líneas sueltas tipo sketch, trazos imperfectos naturales como dibujados a mano
- Fondo BLANCO completamente limpio
- Paleta limitada: negro para trazos principales, 1-2 colores de acento suaves (azul claro, naranja suave, verde menta)
- Minimalista pero con MUCHOS ICONOS y dibujos pequeños que ilustren cada concepto visualmente
- NO INCLUIR NINGÚN TEXTO, PALABRA NI LETRA en la imagen. Solo dibujos, iconos, flechas y líneas
- Dejar espacios en blanco donde normalmente irían títulos y etiquetas (el texto se añade después)
- Formato horizontal {aspect}
- Incluir abundantes ilustraciones pequeñas: objetos, símbolos, flechas direccionales, marcos, líneas divisorias decorativas

Concepto a ilustrar (SOLO con dibujos, SIN texto):
{concept}

IMPORTANTE: La imagen debe ser PURAMENTE VISUAL. Cero texto. Cero letras. Cero números. Solo dibujos estilo sketch.
Imita fielmente el estilo visual de las imágenes de referencia proporcionadas."""

    parts = [
        {"text": "Imágenes de referencia de estilo visual a imitar:"},
        {"inlineData": {"mimeType": "image/png", "data": refs[0]}},
        {"inlineData": {"mimeType": "image/png", "data": refs[1]}},
        {"text": prompt},
    ]

    payload = {
        "contents": [{"role": "user", "parts": parts}],
        "generationConfig": {"responseModalities": ["TEXT", "IMAGE"]},
    }

    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
    )

    with urllib.request.urlopen(req, timeout=180) as resp:
        data = json.loads(resp.read())

    for part in data["candidates"][0]["content"]["parts"]:
        if "inlineData" in part:
            return base64.b64decode(part["inlineData"]["data"])
        elif "text" in part:
            print(f"  Gemini dice: {part['text'][:200]}", file=sys.stderr)

    raise RuntimeError("Gemini no devolvió imagen")


def overlay_text(image_bytes: bytes, labels: list[dict], output_path: str):
    """
    Fase 2: Superpone texto sobre la imagen con fuente hand-written.

    labels: lista de dicts con:
        - text: texto a mostrar
        - x: posición X (0.0-1.0, proporción del ancho)
        - y: posición Y (0.0-1.0, proporción del alto)
        - size: tamaño de fuente (default 40)
        - color: color del texto (default "#1a1a1a")
        - anchor: alineación PIL ("mm"=centro, "lm"=izquierda, "rm"=derecha) (default "mm")
        - bold: si usar peso bold (default False)
        - max_width: ancho máximo en proporción (0.0-1.0) antes de hacer wrap (default None)
    """
    from PIL import Image, ImageDraw, ImageFont
    import io
    import textwrap

    img = Image.open(io.BytesIO(image_bytes))
    draw = ImageDraw.Draw(img)
    w, h = img.size

    for label in labels:
        text = label["text"]
        x = int(label.get("x", 0.5) * w)
        y = int(label.get("y", 0.5) * h)
        size = label.get("size", 40)
        color = label.get("color", "#1a1a1a")
        anchor = label.get("anchor", "mm")
        bold = label.get("bold", False)

        # Peso de fuente: 700 para bold, 400 para normal
        font_weight = 700 if bold else 400
        try:
            font = ImageFont.truetype(str(FONT_PATH), size)
            # Intentar aplicar variación de peso si la fuente lo soporta
            try:
                font.set_variation_by_axes([font_weight])
            except Exception:
                pass
        except Exception:
            font = ImageFont.load_default()

        # Word wrap si se especifica max_width
        max_width = label.get("max_width")
        if max_width:
            max_px = int(max_width * w)
            # Estimar caracteres por línea
            char_width = size * 0.55
            chars_per_line = max(1, int(max_px / char_width))
            lines = textwrap.wrap(text, width=chars_per_line)
            line_height = size * 1.3

            # Ajustar Y para centrar el bloque
            total_height = len(lines) * line_height
            start_y = y - total_height / 2

            for i, line in enumerate(lines):
                ly = int(start_y + i * line_height)
                draw.text((x, ly), line, fill=color, font=font, anchor=anchor)
        else:
            draw.text((x, y), text, fill=color, font=font, anchor=anchor)

    img.save(output_path, "PNG")
    file_size = os.path.getsize(output_path)
    print(f"Imagen guardada: {output_path} ({file_size // 1024}KB)")


def main():
    parser = argparse.ArgumentParser(description="Generador híbrido Excalidraw")
    parser.add_argument("--concept", required=True, help="Concepto a ilustrar")
    parser.add_argument("--labels", required=True, help="JSON con array de labels")
    parser.add_argument("--output", required=True, help="Ruta de salida PNG")
    parser.add_argument("--model", default="flash", choices=["flash", "pro"])
    parser.add_argument("--visual-only", action="store_true", help="Solo genera visual, sin overlay")
    args = parser.parse_args()

    print(f"Generando ilustración con {args.model}...")
    image_bytes = generate_visual(args.concept, model=args.model)

    if args.visual_only:
        with open(args.output, "wb") as f:
            f.write(image_bytes)
        print(f"Imagen (solo visual) guardada: {args.output} ({len(image_bytes) // 1024}KB)")
    else:
        labels = json.loads(args.labels)
        overlay_text(image_bytes, labels, args.output)


if __name__ == "__main__":
    main()
