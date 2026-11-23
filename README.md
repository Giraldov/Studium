# Studium

Plugin de aprendizaje para Claude con dos skills hermanas que trabajan sobre un vault de Obsidian:

- **Ariel** procesa las clases: toma de `0 - Inbox` los audios, sus transcripciones y los materiales, los asigna a la clase correcta según el calendario de la universidad, redacta y verifica los apuntes y los publica en Notion como borrador. Siete subagentes (A1–A7).
- **Sofía** prepara el estudio a partir de esos apuntes: explicaciones, flashcards, esquemas, quiz, planes de estudio, verificación de dudas y lenguas antiguas (también mazos de Anki). Cinco subagentes (S1–S5). Solo escribe en `4 - Studio/`.
- **configura** comprueba que todo funciona en el ordenador (vault, herramientas, Google Calendar, Notion) y, con permiso, hace una prueba de ida y vuelta en Notion.

Obsidian es la fuente única; Notion es la publicación (un solo sentido).

## Cómo se usa

| Dices | Hace |
|---|---|
| «Ariel» · «Ariel HIS101 - 06» · `/studium:ariel` | Procesa lo que hay en `0 - Inbox` |
| «Sofia, explícame …» · «Sofia, flashcards de …» · «Sofia, rutina» · `/studium:sofia` | Material de estudio |
| «configura Studium» · `/studium:configura` | Verificación inicial y de mantenimiento |

Ariel y Sofía se llaman por su nombre. Funcionan completas en **Claude Code** y en **Cowork / app de escritorio** con sesión en el ordenador donde está el vault. En el chat de claude.ai solo cargan las skills (sin subagentes ni archivos locales): allí avisan y se paran.

## Instalación

- **claude.ai / app de escritorio**: Personalizar → Plugins → Subir plugin → `studium.zip`.
- **Claude Code, en local**: `claude --plugin-dir <carpeta del plugin>` para probarlo, o añadir la carpeta como marketplace local e instalarlo (`claude plugin marketplace add`, `claude plugin install studium`).
- Después, abre una sesión **dentro del vault** y di «configura Studium».

## Qué hay en el plugin y qué queda en el vault

```
studium/
├── .claude-plugin/plugin.json
├── .mcp.json                  conectores: Google Calendar y Notion
├── skills/                    ariel · sofia · configura
├── agents/                    a1…a7 · s1…s5 · configurazione
├── istruzioni/                ariel/ · sofia/ · configurazione/   (copia única de las instrucciones)
├── scripts/                   env.sh y herramientas (Notion, MarkItDown, OCR, Anki)
└── modelli/                   Parametri.modello.md, plantillas, .base, material de prueba
```

En el vault queda **solo lo personal**: `3 - Estructura/Parametri.md` (todos los valores: nombre, idiomas, calendario, Notion, materias, carpetas), las plantillas (`Templates/`), `Glossario trascrizioni.md`, `Sesiones.base`, `Studio.base`, la caché de la Biblioteca y los datos. El plugin no contiene ningún dato del usuario y encuentra el vault buscando `3 - Estructura/Parametri.md` desde la carpeta de la sesión (o en `~/.studium/vault`, que escribe «configura Studium»).

Estructura que espera en el vault: `0 - Inbox` (entrada única), `1 - Raw Notes/Materias/<CÓDIGO - Nombre>/` (notas `CÓDIGO - NN.md`, `🎲 Nodo - SIGLA.md`, `Recursos/`), `2 - Indexes`, `3 - Estructura`, `4 - Studio`.

## Conectores

| Conector | Para qué | Cómo |
|---|---|---|
| **Google Calendar** (MCP) | Referencia de fechas, materias y número de cada clase. Solo lectura | El conector de claude.ai o el que declara `.mcp.json` (autorizar con `/mcp`). El ID del calendario va en `Parametri.md` |
| **Notion** (MCP) | Crear y actualizar las páginas de los apuntes; archivos de hasta 20 MiB | El conector de claude.ai o el de `.mcp.json`. El data source va en `Parametri.md` |
| **Notion por API** | Audios originales (sin compresión) y archivos de más de 20 MiB, por partes de 10 MiB | Token de una integración de Notion guardado en el Administrador de credenciales de Windows; solo lo usan los scripts |
| **MarkItDown** (Microsoft) | Convertir PDF, Word, PowerPoint, etc. en Markdown | Paquete de Python local (`markitdown`); con poppler y tesseract como respaldo para PDF escaneados |

Las instrucciones nombran las herramientas MCP por su nombre corto (`list_events`, `notion-create-pages`…); «configura Studium» anota en `Parametri.md` el nombre exacto que funciona en esta instalación. Si ya tienes los conectores de claude.ai, no hace falta autorizar los del plugin.

### Notion por API (una vez)

1. En Notion: Ajustes → Integraciones → crear una integración interna y compartir con ella el data source de los apuntes y la página «Da eliminare».
2. Guardar el token en el llavero del sistema con el nombre de `CREDENZIALE_NOTION` (por defecto `Eco:notion-token`).

   **Windows** (Administrador de credenciales) y **Linux** (`secret-tool`), en un terminal dentro de `scripts/`:

   ```bash
   python -c "import getpass,credenziali as c; c.scrivi(c.NOME_NOTION, getpass.getpass('Token de Notion: '))"
   ```

   **macOS** (Llavero; pide el token sin mostrarlo):

   ```bash
   security add-generic-password -U -a Studium -s "Eco:notion-token" -w
   ```

El token nunca se escribe en un archivo ni pasa por la conversación. Sin él, los apuntes se publican igual, pero los audios quedan pendientes y se reintentan en la siguiente ejecución.

## Herramientas en el ordenador

Funciona en **Windows** (con Git Bash) y en **macOS**; en Linux, con instalación manual. Hace falta: Python 3 con `markitdown[docx,pptx,xlsx,pdf]`, `pdfplumber`, `pypdf`, `python-docx`, `python-pptx`; ffmpeg; poppler; tesseract (los idiomas de OCR van en `scripts/tessdata`). Opcionales: qpdf, pandoc, LibreOffice.

«configura Studium» detecta el sistema, pregunta en cuál trabajar, lee la lista de bóvedas de Obsidian (`obsidian.json`) para elegir una, enseña lo que falta y, **solo si dices que sí**, lo instala:

| Sistema | Programas | Paquetes de Python | `obsidian.json` |
|---|---|---|---|
| Windows | `winget` | `pip --user` | `%APPDATA%\obsidian\obsidian.json` |
| macOS | Homebrew (`brew`; si no está, lo instalas tú desde brew.sh) | entorno propio en `~/.studium/venv` | `~/Library/Application Support/obsidian/obsidian.json` |
| Linux | enseña los comandos `sudo apt …`; los lanzas tú | entorno propio en `~/.studium/venv` | `~/.config/obsidian/obsidian.json` |

La rama de macOS está escrita y simulada, pero **no se ha probado en un Mac real**. Para ver qué falta sin instalar nada:

```bash
bash scripts/installa_dipendenze.sh
```

Y para comprobar todo (vault, herramientas, OCR, token, conversión):

```bash
bash scripts/verifica_ambiente.sh --solo-verifica
```

## Scripts

| Script | Qué hace |
|---|---|
| `env.sh` | Encuentra el vault y carga los valores de `Parametri.md` |
| `verifica_ambiente.sh` | Comprueba vault, herramientas, OCR, token de Notion y conversión |
| `sistema.py` | Sistema operativo y lista de bóvedas de Obsidian; guarda la bóveda elegida |
| `installa_dipendenze.sh` | Lista lo que falta y, con `--installa`, lo instala (winget / Homebrew / pip); con `--aggiorna` lista lo que tiene versión nueva y, con `--aggiorna --installa`, lo actualiza |
| `dipendenze.sh` | Tabla de comandos de instalación por sistema (la cargan los otros scripts) |
| `convertir_carpeta.py`, `cache_md.py`, `abbina_recursos.py`, `cerca_pdf.py` | MarkItDown: conversión, caché y búsqueda de materiales |
| `nota_a_notion.py` | Nota de Obsidian → Markdown de Notion (recuadros, tablas, archivos) |
| `sube_notion.sh`, `inserisci_notion.py` | Subida de archivos por el conector y por la API |
| `leggi_notion.py`, `confronta_notion.py` | Lectura de una página y comparación con la nota |
| `elenco_notion.py`, `stato_note.py`, `segna_pubblicata.py` | Lista de páginas de Notion; qué notas hay que (re)publicar; marca `Publicado` |
| `imposta_parametro.py` | Escribe un valor en `Parametri.md` |
| `anki_export.py` | Mazo `.apkg` para Anki/AnkiDroid a partir de un vocabulario |

## Reglas que el plugin respeta

- No instala ni descarga nada sin tu permiso: «configura Studium» enseña la lista de lo que falta y solo instala si dices que sí.
- No borra archivos del usuario sin copia verificada; las notas existentes no se sobrescriben.
- En Notion no toca `Estado` (el estado de estudio es del usuario). El calendario es de solo lectura.
- El material de los profesores no se envía a servicios externos: en la web solo se buscan referencias.
