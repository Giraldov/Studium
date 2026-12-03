# Avisos de terceros

Studium es software libre con licencia GNU AGPL 3.0 o posterior (ver `LICENSE`). Este archivo indica qué partes de terceros **lleva dentro** el plugin
y qué programas y servicios **usa sin incluirlos**, cada uno con su propia licencia o condiciones.

## Incluido en el plugin

### Datos de OCR de Tesseract — Apache License 2.0

`scripts/tessdata/*.traineddata` (`ita`, `spa`, `eng`, `lat`, `grc`, `heb`, `ell` y `osd`) son los modelos de
reconocimiento de texto del proyecto **Tesseract OCR**, tomados sin modificaciones de sus repositorios oficiales
(<https://github.com/tesseract-ocr/tessdata_fast> y, para `osd`, <https://github.com/tesseract-ocr/tessdata>).
Se distribuyen bajo la **Apache License, Version 2.0**; texto completo en `licenses/Apache-2.0.txt` y en
<https://www.apache.org/licenses/LICENSE-2.0>. Studium solo los pasa a tesseract como datos (`TESSDATA_PREFIX`).

Ningún otro archivo del plugin es de terceros: las instrucciones, los scripts, las plantillas, el material de prueba y
el logotipo son obra propia. El formato de los mazos `.apkg` se escribe con código propio y la biblioteca estándar de
Python; Studium no incluye código de Anki.

## Usado, pero no incluido

Estos programas los instala el usuario aparte (o «configura Studium» con su permiso, desde `winget`, Homebrew o `pip`).
Studium los ejecuta como programas o bibliotecas independientes y no los redistribuye; cada uno se rige por su licencia:

| Componente | Para qué | Licencia (del proyecto) |
|---|---|---|
| Python | Ejecutar los scripts | PSF License |
| MarkItDown (Microsoft) | Convertir PDF, Word, PowerPoint, Excel en Markdown | MIT |
| pdfplumber · pypdf · pypdfium2 | Texto, páginas e imágenes de PDF | MIT · BSD-3-Clause · Apache-2.0 / BSD-3-Clause |
| python-docx · python-pptx | Documentos de Word y PowerPoint | MIT |
| FFmpeg / ffprobe | Audio (duración, copia MP3 para Notion) | LGPL o GPL, según la compilación instalada |
| Poppler (pdftotext, pdftoppm, pdfinfo) | PDF a texto e imagen | GPL |
| Tesseract OCR | Reconocimiento de texto | Apache-2.0 |
| qpdf · pandoc · LibreOffice (opcionales) | PDF protegidos, conversiones | Apache-2.0 · GPL · MPL-2.0 |
| Git Bash (Git for Windows) | Shell de los scripts en Windows | GPL-2.0 |

Las licencias indicadas son las que publica cada proyecto; la que vale es la del paquete que instales.

## Servicios de terceros

Claude (Anthropic), Notion, Google Calendar y Obsidian son servicios y programas que el usuario utiliza con sus propias
cuentas y según sus condiciones. Studium no está afiliado a ninguno de ellos ni cuenta con su respaldo. Los nombres y
marcas citados pertenecen a sus titulares.
