<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/studium-readme-oscuro.svg">
    <img src="assets/studium-readme-claro.svg" alt="Logotipo de Studium" width="140">
  </picture>
</p>

<h1 align="center">Studium</h1>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/licencia-AGPL--3.0--or--later-blue.svg" alt="Licencia: AGPL-3.0-or-later"></a>
  <img src="https://img.shields.io/badge/versi%C3%B3n-1.7.0-informational.svg" alt="Versión 1.7.0">
  <a href="https://www.paypal.com/ncp/payment/JYHNP7PJTPDW6"><img src="https://img.shields.io/badge/PayPal-Mantenimiento-FFD140?logo=paypal&logoColor=003087" alt="Apoya el mantenimiento con PayPal"></a>
</p>

**Plugin de aprendizaje para Claude** que convierte las clases (grabaciones, transcripciones y materiales) en apuntes revisados en un vault de Obsidian y, a partir de ellos, prepara el estudio. Software libre con licencia AGPL.

- **Ariel** procesa las clases: toma de `0 - Inbox` los audios, sus transcripciones y los materiales, los asigna a la clase correcta según el calendario de la universidad, redacta y verifica los apuntes y, si usas Notion (opcional), los publica allí como borrador. Siete subagentes (A1–A7).
- **Sofía** prepara el estudio a partir de esos apuntes: explicaciones, flashcards, esquemas, quiz, planes de estudio, verificación de dudas y lenguas antiguas (también mazos de Anki). Cinco subagentes (S1–S5). Solo escribe en `4 - Studio/`.
- **configura** comprueba que todo funciona en el ordenador (vault, herramientas, Google Calendar y, si lo usas, Notion) y, con permiso, hace una prueba de ida y vuelta en Notion.

Obsidian es la fuente única; Notion es la publicación (un solo sentido) y es **opcional**: en «configura Studium» se elige publicar en Notion o trabajar sin él («configura Studium notion» para cambiarlo; sin Notion, `PASSI_DISATTIVATI` = `A6, A7`).

## Contenido

- [Requisitos](#requisitos)
- [Instalación](#instalación)
- [Primeros pasos](#primeros-pasos)
- [Cómo se usa](#cómo-se-usa)
- [Idioma de trabajo](#idioma-de-trabajo)
- [Conectores](#conectores)
- [Proyectos de Claude Code y Cowork](#proyectos-de-claude-code-y-cowork)
- [Herramientas en el ordenador](#herramientas-en-el-ordenador)
- [Privacidad y reglas](#privacidad-y-reglas)
- [Para desarrolladores](#para-desarrolladores)
- [Documentación](#documentación)
- [Contribuir](#contribuir)
- [Apoya el proyecto](#apoya-el-proyecto)
- [Licencia](#licencia)

## Requisitos

- **Claude Code** o **Cowork / app de escritorio** con sesión en el ordenador donde está el vault. En el chat de claude.ai solo cargan las skills (sin subagentes ni archivos locales): allí avisan y se paran.
- Un vault de **Obsidian**.
- **Windows** (con Git Bash) o **macOS**; Linux con instalación manual. Python 3 y algunas herramientas (ffmpeg, poppler, tesseract…) que «configura Studium» puede instalar por ti: ver [Herramientas en el ordenador](#herramientas-en-el-ordenador).
- Opcional: **Google Calendar** (para asignar cada clase) y **Notion** (para publicar los apuntes).

## Instalación

- **Claude Code, desde GitHub** (recomendado):

  ```bash
  claude plugin marketplace add Giraldov/Studium
  claude plugin install studium@giraldov
  ```

  o, dentro de una sesión: `/plugin marketplace add Giraldov/Studium` y después `/plugin install studium@giraldov`. Para actualizar: `claude plugin marketplace update giraldov` y `claude plugin update studium@giraldov`.
- **claude.ai / app de escritorio**: Personalizar → Plugins → Subir plugin → `studium.zip` (se genera con `python scripts/pacchetto.py`).
- **Claude Code, en local**: `claude --plugin-dir <carpeta del plugin>` para probarlo, o añadir la carpeta como marketplace local (`claude plugin marketplace add <carpeta>`) e instalarlo.
- **No tengas a la vez** la copia subida a claude.ai y la del marketplace de Claude Code: las skills se duplicarían (`ariel`, `sofia`, `configura`). Quédate con una de las dos y desinstala la otra.

## Primeros pasos

1. Abre una sesión **dentro del vault**.
2. Di «configura Studium» (o `/studium:configura`): elige la bóveda, los idiomas de trabajo y si publicas en Notion; comprueba las herramientas y, si dices que sí, instala las que falten.
3. Deja una grabación o una transcripción en `0 - Inbox` y di «Ariel».

La guía completa para usuarios está en [docs/Manual.md](docs/Manual.md).

## Cómo se usa

| Dices | Hace |
|---|---|
| «Ariel» · «Ariel HIS101 - 06» · `/studium:ariel` | Procesa lo que hay en `0 - Inbox` |
| «Sofia, explícame …» · «Sofia, flashcards de …» · «Sofia, rutina» · `/studium:sofia` | Material de estudio |
| «Ariel profilo HIS101» · «Sofia, dossier» · «Sofia, registra la sesión …» | Proyecto tutor: perfil del docente, dossiers y registro de sesiones |
| «configura Studium» · `/studium:configura` | Verificación inicial y de mantenimiento |

Ariel y Sofía se llaman por su nombre.

## Idioma de trabajo

«configura Studium» pregunta en una segunda ventana tres idiomas (italiano, español o English) y los guarda en `Parametri.md`:

| Variable | Qué es | Por defecto |
|---|---|---|
| `LINGUA_MATERIALE` | Idioma de los apuntes y del material de estudio que generan Ariel y Sofía | `it` |
| `LINGUA_UTENTE` | Idioma de la conversación: resúmenes, preguntas, informes | `it` |
| `LINGUA_LEZIONI` | Idioma de las clases y del material de los profesores (transcripción, OCR, citas literales) | igual que `LINGUA_MATERIALE` |

Para cambiarlos más tarde: «cambia el idioma de Studium». Los valores antiguos `italiano` y `español` siguen funcionando, y los alias habituales (`spanish`, `inglese`…) también.

**Qué cambia con el idioma:** el texto de los apuntes y del material, los subtítulos que escribe Ariel, los títulos de recuadro que se generan («Da verificare» → «Por verificar» → «To be verified»), la línea en cursiva de Sofía, los textos que inserta `nota_a_notion.py`, los mazos de Anki (modelo, campos y tarjetas), el OCR de las clases (`ita`, `spa`, `eng`) y la Biblia de referencia. Si `LINGUA_LEZIONI` es distinta de `LINGUA_MATERIALE`, las citas literales se dejan en el idioma original entre «» con la traducción al lado.

**Qué queda fijo** (no se traduce, para no romper vaults existentes): los nombres de las carpetas (`0 - Inbox`, `1 - Raw Notes/Materias`, `3 - Estructura`, `4 - Studio` y las subcarpetas de Sofía), los nombres y sufijos de archivo (`CÓDIGO - NN.md`, `- trascrizione.md`), los encabezados estructurales de la nota (`# Dispensas`, `# Notas`, `# Resumen`, `# Fuentes`), las claves y valores del frontmatter (`Estado: borrador`), las propiedades de Notion y las instrucciones internas del plugin (en italiano). Las notas ya escritas no se traducen al cambiar de idioma y las plantillas del vault no se tocan (solo se ofrece crear las que falten, con `lingua.py modello`). Con `it` todo sale idéntico a la versión 1.2.

## Conectores

| Conector | Para qué | Cómo |
|---|---|---|
| **Google Calendar** (MCP) | Referencia de fechas, materias y número de cada clase. Solo lectura | El conector de claude.ai (Configuración → Conectores → Google Calendar). El plugin no trae uno propio: el servidor MCP de Google exige un cliente OAuth creado en Google Cloud (ver abajo). El ID del calendario va en `Parametri.md` |
| **Notion** (MCP, opcional) | Crear y actualizar las páginas de los apuntes; archivos de hasta 20 MiB | El conector de claude.ai o el de `.mcp.json`. El data source va en `Parametri.md` |
| **Notion por API** (opcional) | Audios originales (sin compresión) y archivos de más de 20 MiB, por partes de 10 MiB | Token de una integración de Notion, guardado en el llavero del sistema (Administrador de credenciales de Windows, Llavero de macOS o `secret-tool` en Linux) con «configura Studium token»; solo lo usan los scripts |
| **MarkItDown** (Microsoft) | Convertir PDF, Word, PowerPoint, etc. en Markdown | Paquete de Python local (`markitdown`); con poppler y tesseract como respaldo para PDF escaneados |

Las instrucciones nombran las herramientas MCP por su nombre corto (`list_events`, `notion-create-pages`…); «configura Studium» anota en `Parametri.md` el nombre exacto que funciona en esta instalación. Si ya tienes el conector de Notion de claude.ai, no hace falta autorizar el del plugin.

### Google Calendar sin claude.ai (avanzado)

El servidor MCP oficial de Google (`https://calendarmcp.googleapis.com/mcp/v1`, en *Developer Preview*) no admite el registro automático de clientes, así que no puede venir en el plugin. Quien no tenga el conector de claude.ai puede añadirlo a mano: proyecto en Google Cloud con Google Calendar API y Calendar MCP API activadas, pantalla de consentimiento (con su cuenta como usuario de prueba), cliente OAuth de tipo «Aplicación web» con «Use this client for an AI-powered agent» y URI de redirección `http://localhost:8080/callback`, y después:

```bash
claude mcp add --transport http --client-id TU_CLIENT_ID --client-secret --callback-port 8080 google-calendar https://calendarmcp.googleapis.com/mcp/v1
```

«configura Studium» encuentra la herramienta `list_events` y la anota en `Parametri.md`. Guía de Google: [Configure the Calendar MCP server](https://developers.google.com/workspace/calendar/api/guides/configure-mcp-server).

### Notion por API (una vez, opcional)

Solo hace falta para subir a Notion los audios originales y los archivos de más de 20 MiB. Sin el token, los apuntes se publican igual: los audios quedan pendientes y se suben en la primera ejecución después de guardar el token, y «configura Studium» lo marca como opcional (○), no como un fallo.

Para activarlo, di «configura Studium token». Claude te da un comando para ejecutar en una terminal aparte (en Windows, PowerShell, que encuentras en el menú Inicio; no Git Bash) y `scripts/token_notion.py` hace el resto:

1. Te explica cómo crear la integración: una integración interna en https://www.notion.so/profile/integrations, compartida en Notion con la base de datos de los apuntes y con la página «Da eliminare».
2. Te pide el token sin mostrarlo y lo prueba con Notion antes de guardarlo.
3. Lo guarda en el llavero del sistema con el nombre de `CREDENZIALE_NOTION` (por defecto `Eco:notion-token`): Administrador de credenciales en Windows, Llavero en macOS y `secret-tool` en Linux (paquete `libsecret-tools`).

Si ya tienes un token que funciona, no te pide nada. Para cambiarlo o borrarlo, di «configura Studium token» y pide a Claude que lo cambie o lo borre: te da el mismo comando con `--sostituisci` o `--rimuovi` al final. El token nunca se escribe en un archivo ni pasa por la conversación.

## Proyectos de Claude Code y Cowork

Los **Proyectos de Claude Code** (claude.ai/code y pestaña Code de la app de escritorio; beta pública, según el plan: Pro, Max, Ultra, Team y Enterprise, con despliegue gradual) son una conversación coordinadora que lanza threads en paralelo. [Documentación de Anthropic](https://code.claude.com/docs/en/claude-projects.md).

- **Studium solo funciona en un thread que se ejecute en tu ordenador**, porque necesita el vault. Los threads en la nube no ven tu ordenador: ni el vault, ni los plugins locales, ni `.mcp.json`, ni los hooks, ni el llavero del sistema. Tampoco sirve activar Studium en claude.ai/customize/plugins: en la nube no hay vault, y Studium lo dice y se detiene (detecta la nube con `STUDIUM_NUVOLA`).
- **Cómo lanzar el thread en el ordenador**: en la carpeta del vault, ejecuta `claude remote-control` (Claude Code 2.1.302 o posterior) y déjalo abierto (o, en la app de escritorio: Ajustes → Code → permitir que claude.ai inicie sesiones aquí). Después pide al Proyecto que ejecute el thread en tu ordenador.
- **Instrucciones del Proyecto** (hasta 16.000 caracteres): pon solo comportamiento («para estudiar usa Sofía», «para procesar clases usa Ariel»), nunca valores: idiomas, calendario, Notion y rutas viven en `3 - Estructura/Parametri.md`, que es lo que lee el plugin. El plugin no lee las instrucciones del Proyecto.
- **Memoria del Proyecto** (`MEMORY.md`): los threads locales no la cargan; no cuentes con ella.
- **`CLAUDE.md` del vault (opcional)**: «configura Studium» puede crear `CLAUDE.md` en el vault a partir de `modelli/CLAUDE.vault.md`, con reglas estables y sin valores. Solo se carga si la sesión se abre dentro del vault.
- **Cowork**: sus proyectos usan carpetas locales, instrucciones y memoria propias, y los plugins son de la cuenta, no del proyecto. Pon como carpeta del proyecto el vault; no está verificado que Cowork use esa carpeta como carpeta de la sesión, y si no la usa Studium recurre a `~/.studium/vault`.
- **Instalación por carpeta**: los plugins no se activan por Proyecto. `claude plugin install studium@giraldov --scope local` lo deja solo para esa carpeta (`.claude/settings.local.json`, no se sube a git); `--scope project` escribe `.claude/settings.json` (se sube a git, pero solo activa: cada clon debe instalarlo). Para que una instalación de usuario no se aplique en todas partes: `claude plugin disable studium@giraldov --scope user` (o `uninstall --scope user`). [Documentación](https://code.claude.com/docs/en/plugins/install.md).
- **Varios vaults**: si `STUDIUM_VAULT` apunta a un vault distinto del de la carpeta, Studium avisa y usa `STUDIUM_VAULT`. «configura Studium» puede fijar el vault de una carpeta en `.claude/settings.local.json` (`env.STUDIUM_VAULT`, para las sesiones nuevas). La ejecución de Ariel y los pendientes (`in_sospeso.json`) se separan por vault; una ejecución abierta de otro vault se respeta y no se borra.

### Studium como Proyecto: el tutor de estudio

Puedes crear un Proyecto de Claude Code llamado **Studium** cuya conversación coordinadora sea tu tutor de estudio personal. El tutor no ve la bóveda: aprende de dos fuentes, los threads locales que ejecutan Sofía y Ariel, y los **dossiers** (archivos con fecha) que subes al Contexto del Proyecto. Se adapta a cada materia y a cada profesor.

1. Crea un Proyecto llamado `Studium`. Pega el contenido de `modelli/Istruzioni progetto.md` en Configuración del Proyecto > General (ocupa menos de 12.000 caracteres; el límite es 16.000). No se copia a la bóveda. Activa la memoria del Proyecto.
2. Lanza el thread local con `claude remote-control` en la carpeta de la bóveda (ver arriba). Para que un thread sin supervisión no se quede esperando una aprobación, preaprueba las herramientas en tu sesión local con tus propios ajustes; Studium nunca escribe en `.claude/`.
3. **Perfil del docente**: Ariel lo completa en cada clase con observaciones académicas (énfasis, terminología, cómo evalúa, indicios de examen, preguntas en el aula), siempre con cita y referencia. Para rellenarlo con clases ya procesadas: «Ariel profilo SIGLA» (también vale `perfil`; o `/studium:ariel profilo SIGLA`; sin reprocesar clases, sin Inbox y sin Notion).
4. **Registrar sesiones**: «Sofia, registra la sesión …» (también vale «registra la sessione») guarda en `4 - Studio/_Sofia/Profilo di studio.md` los puntos débiles, el historial de sesiones (resultados autoevaluados en el chat) y tus preferencias del tutor. Sofía solo anota lo académico: si mencionas motivos personales (salud, ánimo, familia, otras personas), guarda la parte de estudio, omite el resto y te lo dice, porque estos datos pasan a los dossiers y van a la nube de claude.ai. Un punto débil pasa a «superato» con el tercer acierto en días distintos (un fallo reinicia la cuenta).
5. **Dossiers**: «Sofia, dossier» (o «Sofia, dossier SIGLA») genera `4 - Studio/_Sofia/Dossier/Dossier - SIGLA.md` por materia y `Dossier - Studio.md` global, con la línea `Aggiornato: AAAA-MM-GG`. Incluyen las fechas de los puntos débiles y las últimas sesiones, para que el tutor, cuando le escribes, te proponga qué toca repasar. Sube la carpeta `Dossier/` al Contexto del Proyecto con Reemplazar, salvo que Sofía te diga que no la subas. Los dossiers se guardan en la nube de claude.ai y las materias privadas (`MATERIE_PRIVATE`) quedan excluidas. Son derivados: la fuente sigue siendo la ficha, el nodo y el perfil de estudio. Si ya existe la carpeta `Dossier/`, «Sofia, rutina» los actualiza al final.
6. Un solo thread que escriba a la vez.

Tres cosas que probar antes de fiarte: que el coordinador lea el Contexto, que `/studium:sofia` se active en un thread y que los permisos no bloqueen un thread sin supervisión.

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

## Privacidad y reglas

- No instala ni descarga nada sin tu permiso: «configura Studium» enseña la lista de lo que falta y solo instala si dices que sí.
- No borra archivos del usuario sin copia verificada; las notas existentes no se sobrescriben.
- En Notion no toca `Estado` (el estado de estudio es del usuario). El calendario es de solo lectura.
- El material de los profesores no se envía a servicios externos: en la web solo se buscan referencias.
- El plugin no contiene ningún dato del usuario: todo lo personal queda en tu vault (ver [Estructura](#estructura-del-plugin-y-del-vault)).

## Para desarrolladores

### Estructura del plugin y del vault

```
studium/
├── .claude-plugin/            plugin.json · marketplace.json
├── .mcp.json                  conector de Notion
├── skills/                    ariel · sofia · configura
├── agents/                    a1…a7 · s1…s5 · configurazione
├── istruzioni/                ariel/ · sofia/ · configurazione/   (copia única de las instrucciones)
├── scripts/                   env.sh y herramientas (Notion, MarkItDown, OCR, Anki)
└── modelli/                   Parametri.modello.md, lingue.json (etiquetas por idioma), plantillas, .base, material de prueba

README.md · CHANGELOG.md · LICENSE · THIRD_PARTY_NOTICES.md
docs/                          Manual.md (usuarios) · Eco.md (formato de studium.json)
```

En el vault queda **solo lo personal**: `3 - Estructura/Parametri.md` (todos los valores: nombre, idiomas de trabajo, calendario, Notion, materias, carpetas), las plantillas (`Templates/`), `Glossario trascrizioni.md`, `Sesiones.base`, `Studio.base`, la caché de la Biblioteca y los datos. El plugin no contiene ningún dato del usuario y encuentra el vault buscando `3 - Estructura/Parametri.md` desde la carpeta de la sesión (o en `~/.studium/vault`, que escribe «configura Studium»).

Estructura que espera en el vault: `0 - Inbox` (entrada única), `1 - Raw Notes/Materias/<CÓDIGO - Nombre>/` (notas `CÓDIGO - NN.md`, `🎲 Nodo - SIGLA.md`, `Recursos/`), `2 - Indexes`, `3 - Estructura`, `4 - Studio`.

### Scripts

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
| `credenziali.py` | Guarda y lee el token de Notion en el llavero del sistema (nunca en disco ni en Git); lo usan `token_notion.py`, `inserisci_notion.py`, `leggi_notion.py`, `elenco_notion.py` y `verifica_ambiente.sh`, y nadie lo imprime |
| `token_notion.py` | Guarda el token de Notion (opcional) en el llavero del sistema: lo pide sin mostrarlo y lo prueba antes de guardarlo; lo ejecuta el usuario en su terminal |
| `imposta_parametro.py` | Escribe un valor en `Parametri.md` (si falta la fila, la añade) |
| `anki_export.py` | Mazo `.apkg` para Anki/AnkiDroid a partir de un vocabulario, en el idioma del material; `--verifica` lo comprueba |
| `lingua.py` | Idioma de trabajo: normaliza códigos y alias (`it`, `es`, `en`), da las etiquetas de `modelli/lingue.json` y copia plantillas traduciendo encabezados y títulos de recuadro |
| `registra_installazione.py` | Escribe, muestra o borra `studium.json`, el registro que detecta Eco, con la lista `vaults` (ruta y formato en [docs/Eco.md](docs/Eco.md)) |
| `calendario_json.py` | Convierte las respuestas crudas de `list_events` en el `calendario.json` que usa Ariel (sin transcribir eventos a mano) |
| `pacchetto.py` | Crea `studium.zip` con los archivos versionados y los nuevos no ignorados, sin `.codex/` (`--out` para elegir destino) |

### Registro para Eco

Studium escribe un archivo `studium.json` que permite a **Eco** (la app de grabación) saber que Studium está instalado, en qué versión, dónde está el vault y dónde dejar los audios. Nunca contiene secretos (ni tokens ni IDs de Notion).

| Sistema | Ruta |
|---|---|
| Windows | `%LOCALAPPDATA%\Giraldov\Studium\studium.json` |
| macOS | `~/Library/Application Support/Giraldov/Studium/studium.json` |
| Linux | `${XDG_DATA_HOME:-~/.local/share}/giraldov/studium/studium.json` |

Se escribe al ejecutar «configura Studium» y, solo si algo cambió, cuando abren sesión Ariel o Sofía. La variable `STUDIUM_REGISTRO` (ruta completa) sustituye la ruta, útil para pruebas. Formato y cómo detectarlo: [docs/Eco.md](docs/Eco.md).

## Documentación

| Documento | Para quién |
|---|---|
| [docs/Manual.md](docs/Manual.md) | Usuarios: instalación, configuración y uso paso a paso |
| [CHANGELOG.md](CHANGELOG.md) | Novedades de cada versión |
| [docs/Eco.md](docs/Eco.md) | Desarrolladores: formato de `studium.json` y cómo lo detecta Eco |
| [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) | Componentes y programas de terceros y sus licencias |

## Contribuir

Los errores, las sugerencias y las mejoras son bienvenidos: abre un *issue* o una *pull request* en GitHub. Al contribuir aceptas que tu aportación se publique con la misma licencia del proyecto (AGPL-3.0-or-later). No incluyas en ejemplos ni pruebas datos reales de personas, materias o centros de estudio.

## Apoya el proyecto

Studium es libre y gratuito. Si te resulta útil y quieres ayudar a mantenerlo, junto con los demás proyectos de Giraldov, puedes hacer una aportación voluntaria con PayPal (tarjeta o cuenta PayPal):

<p align="center">
  <a href="https://www.paypal.com/ncp/payment/JYHNP7PJTPDW6"><img src="https://img.shields.io/badge/Mantenimiento-Aportar_con_PayPal-FFD140?style=for-the-badge&logo=paypal&logoColor=003087" alt="Aportar al mantenimiento con PayPal"></a>
</p>

La aportación no da acceso a funciones extra ni cambia la licencia: Studium es el mismo para todos.

## Licencia

Copyright © 2026 Jose Luis Giraldo Vasquez (Giraldov).

Studium es software libre: puedes usarlo, estudiarlo, modificarlo y redistribuirlo según los términos de la **GNU Affero General Public License**, publicada por la Free Software Foundation, versión 3 o (a tu elección) cualquier versión posterior (`AGPL-3.0-or-later`). Texto completo en [LICENSE](LICENSE). Si distribuyes Studium o una versión modificada, o la ofreces a otros a través de una red, debes poner a su disposición el código fuente correspondiente bajo la misma licencia.

Studium se distribuye con la esperanza de que sea útil, pero **SIN NINGUNA GARANTÍA**, ni siquiera la implícita de comerciabilidad o idoneidad para un fin concreto (secciones 15 y 16 de la licencia). Los apuntes que generan Ariel y Sofía se producen con inteligencia artificial y pueden contener errores: revísalos y respeta las normas de tu centro y de cada docente sobre el uso de IA y de sus materiales.

La licencia no concede derechos sobre el nombre ni el logotipo de Studium o de Giraldov (sección 7 e): una versión modificada que se distribuya debe llevar otro nombre o indicar claramente que no es la versión oficial. Los datos de OCR de Tesseract que incluye el plugin son Apache 2.0, y los programas que usa sin incluirlos tienen su propia licencia: ver [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
