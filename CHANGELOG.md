# Registro de cambios

Formato: una sección por versión, de la más reciente a la más antigua.

## 1.4.0 — 2026-12-14

Preparada para los Proyectos de Claude Code (beta) y para varias bóvedas en el mismo ordenador.

- **Detección del cloud**: `env.sh` exporta `STUDIUM_NUVOLA` (1 si la sesión es un thread en la nube: `CLAUDE_CODE_REMOTE_SESSION_ID` definida y `CLAUDE_CODE_BRIDGE_SESSION_ID` vacía). Si además no hay bóveda, muestra un mensaje que explica cómo ejecutar el thread en el ordenador (`claude remote-control` en la carpeta de la bóveda). Ariel, Sofía y «configura Studium» lo dicen al usuario y se detienen en lugar de reconstruir el flujo de memoria; `verifica_ambiente.sh` añade la fila «Ambiente» (✔ computer / ✘ cloud).
- **`STUDIUM_VAULT` distinta de la carpeta de la sesión**: `env.sh` sigue el mismo orden de búsqueda (`STUDIUM_VAULT`, carpeta de la sesión y superiores, `~/.studium/vault`) y avisa si `STUDIUM_VAULT` apunta a una bóveda diferente de la de la carpeta. «configura Studium» ofrece, solo si la sesión no está dentro de la bóveda, fijarla para esa carpeta en `.claude/settings.local.json` (`env.STUDIUM_VAULT`, sin tocar el resto del archivo) y avisa si `~/.studium/vault` es otra.
- **Ejecución de Ariel por bóveda**: `LAVORO/ariel/.esecuzione` guarda en la línea 2 la bóveda de la ejecución. Si hay una ejecución abierta de otra bóveda, Ariel lo dice y se detiene sin borrarla (`STUDIUM_ESECUZIONE_ALTRUI`). Los marcadores de la 1.3.x siguen valiendo.
- **`in_sospeso.json` por bóveda**: cada pendiente lleva `vault`; A6 y `stato_note.py` solo tratan los de la bóveda actual (o sin campo `vault`) y dejan intactos los demás.
- **Registro para Eco**: `registra_installazione.py` añade `vaults` (lista de bóvedas usadas: `percorso`, `nome`, `parametri`, `ultimo_uso`, con alta o actualización por ruta). `vault` sigue siendo la última usada y los lectores antiguos funcionan igual. Documentado en `docs/Eco.md`.
- **`LAVORO` por bóveda** en las configuraciones nuevas: «configura Studium» propone `<home>/_studium/<carpeta de la bóveda>`; las bóvedas existentes conservan su valor.
- **`CLAUDE.md` de la bóveda (opcional)**: nueva plantilla `modelli/CLAUDE.vault.md` con reglas estables y sin valores personales; «configura Studium» ofrece crearla en el idioma de conversación configurado (`LINGUA_UTENTE`), sin sobrescribir una existente. Fila informativa «CLAUDE.md del vault» en la comprobación.
- **Conectores**: si el nombre `MCP_*` guardado falla pero `ToolSearch` encuentra la misma herramienta con otro prefijo, Ariel la usa y deja una nota en `problemi` («repite configura Studium»). Si hay más de un servidor de Notion que lee `NOTION_DS`, se usa el primero y se avisa de desactivar el que sobra.
- **Documentación**: nueva sección «Proyectos de Claude Code y Cowork» en el README y en el Manual (Studium solo funciona en un thread en el ordenador; qué poner y qué no en las instrucciones del proyecto; instalación por carpeta; varias bóvedas).
- **Manifiesto**: `plugin.json` añade `repository`, `homepage` e `icon`; versión 1.4.0 en `plugin.json`, `marketplace.json` y README.

## 1.3.3 — 2026-12-03

- **Studium pasa a ser software libre**: licencia GNU Affero General Public License 3.0 o posterior (`AGPL-3.0-or-later`). `LICENSE` contiene el texto oficial de la AGPL; `plugin.json` declara la licencia SPDX; README, Manual y `THIRD_PARTY_NOTICES.md` actualizados. Sustituye la licencia de uso personal de la 1.3.2.
- README reorganizado: índice, requisitos, primeros pasos, sección para desarrolladores, documentación y cómo contribuir; logo centrado con versión para tema claro y oscuro (`assets/studium-readme-*.svg`).
- Aportaciones voluntarias para el mantenimiento con PayPal: sección «Apoya el proyecto» en el README y `.github/FUNDING.yml`.
- Los ejemplos de la documentación, las instrucciones y los scripts usan materias ficticias (`HIS101`, `FIL102`…).

## 1.3.2 — 2026-11-24

- Licencia de uso personal definitiva: revisada, sin la marca de borrador pendiente de revisión legal (`LICENSE`, README).

## 1.3.1 — 2026-11-24

- **Notion opcional**: «configura Studium» pregunta (junto a los idiomas) si se publican los apuntes en Notion o se trabaja sin Notion, y admite el argumento `notion` para cambiarlo. Sin Notion se guarda `PASSI_DISATTIVATI` = `A6, A7`: Ariel no publica ni sincroniza y la configuración no pide ni comprueba nada de Notion (filas «○ disattivato», que no impiden el «Listo»).
- `env.sh` exporta `NOTION_ATTIVO`; `verifica_ambiente.sh` solo exige `NOTION_DS`, `NOTION_DA_ELIMINARE` y el token cuando Notion está activo.
- Ariel ya no se detiene por falta de datos de Notion si Notion está desactivado.
- Registro para Eco: `notion.attivo`.
- Con Notion desactivado, Ariel salta también la sincronización (A7). Al reactivarlo, «configura Studium» avisa de que se publicarán los apuntes escritos mientras estaba desactivado.
- `ULTIMA_VERIFICA` admite «prova Notion: Notion disattivato».

## 1.3.0 — 2026-11-24

Primera versión estable de la serie 1.3: reúne la 1.3.0-beta.1 y la 1.3.0-beta.2 (idioma de trabajo configurable, registro para Eco, calendario con el conector de claude.ai y los pendientes resueltos) y añade:

- Icono del plugin (`.claude-plugin/icon.png`, 1024 px) con el símbolo de Studium del sitio de Giraldov (provisional en la web); fuente vectorial en `assets/studium.svg`.
- Manual para usuarios en `docs/Manual.md`.
- Licencia propietaria de uso personal (`LICENSE`, borrador pendiente de revisión legal), `THIRD_PARTY_NOTICES.md` con los datos de OCR de Tesseract (Apache 2.0, texto en `licenses/`) y los programas que Studium usa sin incluirlos; `license` en `plugin.json`.

## 1.3.0-beta.2 — 2026-11-24 (beta)

- Quitado el conector de Google Calendar de `.mcp.json`: el servidor MCP de Google (`calendarmcp.googleapis.com`) no admite el registro automático de clientes y fallaba con «Incompatible auth server». El calendario se lee con el conector Google Calendar de claude.ai, como hasta ahora.
- «configura Studium» indica activar ese conector cuando el calendario no responde.
- README: sección «Google Calendar sin claude.ai (avanzado)» con los pasos para un cliente OAuth propio.

## 1.3.0-beta.1 — 2026-11-24 (beta)

### Idioma de trabajo configurable
- Tres parámetros en `Parametri.md`: `LINGUA_MATERIALE` (apuntes y material de estudio), `LINGUA_UTENTE` (conversación) y `LINGUA_LEZIONI` (clases y material de los profesores; por defecto igual que el de los apuntes). Idiomas: italiano (`it`), español (`es`) y English (`en`). Los valores antiguos `italiano`/`español` siguen valiendo.
- Nuevo `modelli/lingue.json`: fuente única de las etiquetas por idioma (títulos de recuadro, textos de Notion, Biblia de referencia, código de OCR).
- Nuevo `scripts/lingua.py`: normaliza idiomas y alias, da etiquetas y copia plantillas traduciendo solo encabezados y títulos de recuadro (`modello`).
- `env.sh` normaliza los tres idiomas y exporta `LINGUA_*_NOME` y `OCR_LEZIONI`. `Parametri.modello.md` trae las filas nuevas e `imposta_parametro.py` añade las que falten en un `Parametri.md` antiguo.
- `nota_a_notion.py` reconoce «solo in Obsidian» en cualquier idioma y usa las etiquetas del idioma del material. Con `it` la salida es idéntica a la 1.2.
- `anki_export.py`: campo opcional `lingua_materiale`; modelos, campos y tarjetas propios para `es` y `en`. Con `it` el mazo es idéntico (mismo modelo, campos y GUID).
- «configura Studium» pregunta los idiomas en una segunda ventana, admite «cambia el idioma de Studium» y comprueba que el OCR del idioma de las clases esté disponible.
- A2 (OCR según el idioma de las clases), A3 (subtítulos, citas y términos según el idioma), A4/S3 (Biblia de referencia por idioma), A5 (recuadro de dudas) y Sofía (cursiva y «propuesta por verificar») usan el idioma configurado.
- Estructura fija que no se traduce: carpetas, nombres de archivo, encabezados estructurales de la nota, frontmatter y propiedades de Notion.

### Registro para Eco
- Nuevo `scripts/registra_installazione.py`: escribe `studium.json` (versión, vault, Inbox, idiomas, materias, calendario) en una ruta fija por sistema, sin secretos. `--se-serve`, `--mostra`, `--percorso`, `--rimuovi`; `STUDIUM_REGISTRO` cambia la ruta.
- Se escribe en «configura Studium» y, solo si cambia algo, al abrir Ariel o Sofía.
- Nuevo `docs/Eco.md`: contrato para que Eco detecte Studium.

### Pendientes resueltos
- Ariel: el cierre ya no falla con la carpeta de trabajo ocupada (`cd "$HOME"`, `TaskStop` y un reintento); los agentes no dejan procesos en segundo plano.
- Nuevo `scripts/calendario_json.py`: genera `calendario.json` desde las respuestas crudas de `list_events`, también las demasiado grandes que el entorno guarda en archivo.
- `sube_notion.sh` sale con error si la subida no termina en `uploaded` y explica el 401 (token copiado mal); A6 reintenta una vez con un `notion-create-file-upload` nuevo.
- `anki_export.py --verifica` comprueba un `.apkg` con `sqlite3` de Python; docstring corregido.
- Sofía: `/studium:ariel` en lugar de `/ariel`; idioma del material en lugar de «italiano completo».

### Empaquetado
- `plugin.json` en 1.3.0-beta.1 y `.claude-plugin/marketplace.json` (marketplace `giraldov`) para instalar desde GitHub: `claude plugin marketplace add Giraldov/Studium`.
- Nuevo `scripts/pacchetto.py`: crea `studium.zip` con los archivos versionados y los nuevos no ignorados.
- README con idiomas, registro para Eco, instalación desde GitHub y tabla de scripts; este `CHANGELOG.md`.

## 1.2.1 — 2026-11-23
- `anki_export.py`: tarjetas de pregunta de examen en los mazos de Anki.

## 1.2.0 — 2026-11-23
- Actualización de las dependencias: `installa_dipendenze.sh --aggiorna` lista lo que tiene versión nueva y, con `--installa`, lo actualiza.
- La skill `configura` y el README lo mencionan.

## 1.1.0 — 2026-11-21
- Sistema operativo (Windows y macOS; Linux manual) y bóvedas de Obsidian: «configura Studium» detecta el sistema y lee `obsidian.json` para elegir la bóveda.
- Instalación de dependencias con permiso del usuario: `installa_dipendenze.sh`, `dipendenze.sh`, `sistema.py` (winget, Homebrew o entorno propio).
- `credenziali.py` multiplataforma (Administrador de credenciales, Llavero, `secret-tool`); `env.sh` y `verifica_ambiente.sh` ampliados.
- `Studio.base` ampliado; instrucciones de configuración y README actualizados.
- Finales de línea LF fijos y binarios declarados (`.gitattributes`).

## 1.0.0 — 2026-11-21
- Primera versión: Ariel (siete subagentes A1–A7) procesa las clases del Inbox y publica en Notion como borrador; Sofía (cinco subagentes S1–S5) prepara el estudio, incluidas las lenguas antiguas y los mazos de Anki; agente de configuración inicial.
- Conectores de Google Calendar y Notion (`.mcp.json`), Notion por API, MarkItDown y OCR con `tessdata`.
- Plantillas, `Parametri.modello.md`, bases de Obsidian y material de prueba.
