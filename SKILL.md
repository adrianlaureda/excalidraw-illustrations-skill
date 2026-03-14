---
description: Genera ilustraciones conceptuales estilo Excalidraw (hand-drawn, fondo blanco) con Gemini. Usar cuando el usuario pida ilustración de concepto, gráfico para diapositiva, excalidraw de, diagrama hand-drawn, sketch conceptual, ilustración educativa estilo pizarra, o dibujo esquemático para presentación.
---

# Excalidraw Illustrations

Genera ilustraciones estilo Excalidraw hand-drawn de alta calidad usando Gemini Pro con imágenes de referencia. El texto forma parte integral de la ilustración (bocadillos, marcos, etiquetas).

## Requisitos

- Variable de entorno `GEMINI_API_KEY` configurada
- Imágenes de referencia en `~/.dotfiles/ai/skills/excalidraw-illustrations/references/`

## Modelo

**Usar siempre `gemini-3-pro-image-preview`** (por defecto). Flash tiene errores de texto inaceptables para material educativo. Solo usar flash para borradores rápidos de composición donde el texto no importa.

## Aspect ratio

Preguntar al usuario qué formato prefiere antes de generar:
- `16:9` — panorámico, ideal para diapositivas y presentaciones
- `1:1` — cuadrado, ideal para redes sociales o inserciones en documentos
- `4:3` — clásico, equilibrio entre ambos

Si no especifica, usar **16:9** por defecto.

## Generación

```bash
SKILL_DIR="$HOME/.dotfiles/ai/skills/excalidraw-illustrations"
CONCEPTO="[prompt detallado]"
OUTPUT="[ruta/nombre-archivo.png]"
ASPECT="16:9"  # o "1:1" o "4:3"

python3 -c "
import json, urllib.request, base64, os, sys

api_key = os.environ['GEMINI_API_KEY']
model = 'gemini-3-pro-image-preview'
url = f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}'

skill_dir = '$SKILL_DIR'
refs = []
for i in [1, 2]:
    ref_path = os.path.join(skill_dir, 'references', f'reference{i}.png')
    with open(ref_path, 'rb') as f:
        refs.append(base64.b64encode(f.read()).decode())

parts = [
    {'text': 'Imágenes de referencia de estilo visual a imitar:'},
    {'inlineData': {'mimeType': 'image/png', 'data': refs[0]}},
    {'inlineData': {'mimeType': 'image/png', 'data': refs[1]}},
    {'text': '''$CONCEPTO'''}
]

payload = {
    'contents': [{'role': 'user', 'parts': parts}],
    'generationConfig': {
        'responseModalities': ['TEXT', 'IMAGE'],
        'imageConfig': {'aspectRatio': '$ASPECT'}
    }
}

req = urllib.request.Request(url, data=json.dumps(payload).encode(), headers={'Content-Type': 'application/json'})
with urllib.request.urlopen(req, timeout=300) as resp:
    data = json.loads(resp.read())

for part in data['candidates'][0]['content']['parts']:
    if 'inlineData' in part:
        img = base64.b64decode(part['inlineData']['data'])
        with open('$OUTPUT', 'wb') as f:
            f.write(img)
        print(f'Imagen guardada: $OUTPUT ({len(img)//1024}KB)')
    elif 'text' in part:
        print(part['text'])
"
```

## Plantilla de prompt

Seguir SIEMPRE esta estructura para obtener resultados de calidad:

```
Genera una ilustración estilo Excalidraw/hand-drawn de ALTA CALIDAD para material educativo EN ESPAÑOL.

FORMATO: [Horizontal 16:9 / Cuadrado 1:1 / Clásico 4:3].

ESTILO VISUAL:
- Trazos sueltos pero DETALLADOS y expresivos, como un ilustrador profesional
- Fondo blanco limpio
- Paleta: negro para trazos, [color 1] para [sección 1], [color 2] para [sección 2]...
- Todo texto dentro de MARCOS REDONDEADOS, BOCADILLOS o ETIQUETAS CON FONDO
- Flechas grandes estilo hand-drawn conectando secciones
- Sombreado con trazos cruzados para dar profundidad

COMPOSICIÓN:
[Describir layout: paneles, columnas, flujo de lectura, distribución del espacio]

[SECCIÓN/PANEL 1]:
- Título «[TÍTULO]» en marco con fondo [color], letras grandes
- [Elemento visual central descrito con detalle]
- Bocadillo: «[Frase corta]»
- Iconos con etiquetas en marcos: [icono] («[Etiqueta]»), [icono] («[Etiqueta]»)
- Marco inferior: «[Autores/datos]»

[SECCIÓN/PANEL 2]:
[Misma estructura...]

[CONEXIONES]:
- Flechas, líneas temporales, elementos que unen las secciones

REGLAS DE TEXTO — VERIFICAR LETRA POR LETRA:
- [PALABRA1] se escribe [P-A-L-A-B-R-A-1]
- [PALABRA2] se escribe [P-A-L-A-B-R-A-2]
- Cada palabra debe estar PERFECTAMENTE ESCRITA en español correcto
- El texto debe ser GRANDE y LEGIBLE
- Máximo 2-3 palabras por etiqueta
- Todo texto siempre dentro de un marco o bocadillo, nunca flotando

Imita fielmente el estilo visual de las imágenes de referencia proporcionadas.
```

## Principios clave

1. **Texto integrado**: siempre en bocadillos, marcos o etiquetas con fondo. Nunca flotando
2. **Deletrear palabras difíciles**: incluir el deletreo letra por letra en el prompt para las palabras clave
3. **Pocas palabras, grandes**: mejor 2 palabras legibles que 5 apretadas
4. **Composición narrativa**: no diagramas planos — escenas con elementos visuales ricos y detallados
5. **Muchos iconos**: cada concepto debe tener su representación visual (metáforas visuales)
6. **Marcos y paneles**: separar secciones con bordes redondeados, colores diferenciados
7. **Flechas expresivas**: grandes, hand-drawn, con etiquetas que expliquen la relación

## Verificación

Después de generar, SIEMPRE:
1. Leer la imagen con Read para evaluarla
2. Comprobar que todo el texto está correcto
3. Si hay errores de texto, regenerar (cada intento varía)
4. Mostrar la imagen al usuario y abrir con `open` para que la vea en tamaño real

## Iteración

- Si tras 2 intentos con pro el texto sigue mal en una palabra, simplificar esa parte
- Para iterar rápido en composición (sin importar texto), usar flash temporalmente
- El script `scripts/generate.py` con overlay de Pillow está disponible como fallback para correcciones puntuales de texto
