# Excalidraw Illustrations Skill

Skill para Claude Code que genera ilustraciones conceptuales estilo Excalidraw (hand-drawn, fondo blanco) usando la API de Gemini con imágenes de referencia para consistencia visual.

Ideal para material educativo, diapositivas y diagramas conceptuales.

## Creditos

Este skill esta inspirado en el trabajo de **[Ray Amjad](https://github.com/theramjad)**, cuyas ilustraciones estilo Excalidraw generadas con IA demostraron el potencial de combinar prompts narrativos detallados con imagenes de referencia para obtener resultados de alta calidad. Su enfoque de composicion visual (texto integrado en bocadillos y marcos, escenas narrativas ricas en iconos) fue la base para disenar la plantilla de prompts de este skill.

## Ejemplos

| Prompt | Resultado |
|--------|-----------|
| Realismo vs Naturalismo | Dos paneles con iconos, bocadillos y autores |
| Modernismo, Gen. 98, Vanguardias | Tres paneles cronológicos con línea temporal |

## Requisitos

- [Claude Code](https://claude.ai/claude-code) instalado
- Variable de entorno `GEMINI_API_KEY` configurada
- Python 3 con Pillow (`pip install Pillow`) — solo para el fallback de overlay

## Instalacion

Copia la carpeta del skill a tu directorio de skills de Claude Code:

```bash
cp -r excalidraw-illustrations ~/.claude/skills/excalidraw-illustrations
```

O crea un symlink:

```bash
ln -s /ruta/al/repo/excalidraw-illustrations ~/.claude/skills/excalidraw-illustrations
```

## Uso

El skill se activa automaticamente cuando pides cosas como:
- "Hazme un excalidraw de las diferencias entre romanticismo y realismo"
- "Ilustracion conceptual para diapositiva sobre la celula"
- "Diagrama hand-drawn del ciclo del agua"

## Modelo

Usa **gemini-3-pro-image-preview** por defecto. Este modelo tiene precision de texto muy superior a flash, lo cual es imprescindible para material educativo donde las palabras deben estar correctamente escritas.

## Aspect ratio

El skill pregunta el formato antes de generar:
- `16:9` — diapositivas y presentaciones (por defecto)
- `1:1` — redes sociales o inserciones en documentos
- `4:3` — formato clasico

## Como funciona

1. Claude construye un prompt detallado y narrativo describiendo la composicion visual
2. Se envian imagenes de referencia Excalidraw junto al prompt para mantener consistencia de estilo
3. Gemini genera la ilustracion completa (dibujos + texto integrado en marcos y bocadillos)
4. Claude verifica el resultado y muestra la imagen

### Claves para buenos resultados

- **Texto integrado**: siempre en bocadillos, marcos o etiquetas con fondo
- **Deletrear palabras clave**: incluir deletreo letra por letra en el prompt
- **Pocas palabras, grandes**: maximo 2-3 palabras por etiqueta
- **Composicion narrativa**: escenas ricas con iconos, no diagramas planos
- **Prompt muy detallado**: describir cada elemento visual, su posicion y como se presenta el texto

## Estructura

```
excalidraw-illustrations/
├── SKILL.md           # Instrucciones del skill + plantilla de prompt
├── fonts/
│   └── Caveat-Variable.ttf   # Fuente hand-written (fallback overlay)
├── references/
│   ├── reference1.png         # Referencia de estilo Excalidraw
│   └── reference2.png         # Referencia de estilo Excalidraw
└── scripts/
    └── generate.py            # Script auxiliar para overlay de texto con Pillow
```

## Licencia

MIT
