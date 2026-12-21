# Registro de cambios

Formato: una sección por versión, de la más reciente a la más antigua.

## 1.7.0 — 2026-12-21

Token de Notion opcional y asistido. Compatible con la 1.6.3: sin cambios de formato en la bóveda ni en `Parametri.md`; no hace falta volver a pegar las instrucciones del Proyecto.

- **Configuración**: sin token de Notion por API, «configura Studium» lo marca como opcional (○) y ya no como un fallo (✘), así que puede decir «Listo». Con Notion activo, la primera configuración (y «configura Studium notion» al activarlo) pregunta una vez si quieres subir también los audios y los archivos de más de 20 MiB; con «Sí, guíame», o con «configura Studium token», te da el comando para tu terminal y después comprueba que funciona. Claude nunca ve el token.
- **Script nuevo `token_notion.py`**: explica cómo crear la integración, pide el token sin mostrarlo, lo prueba con Notion antes de guardarlo y lo guarda en el llavero del sistema (Windows, macOS y Linux). Si ya hay uno que funciona, no pide nada; para cambiarlo o borrarlo, pídeselo a Claude con «configura Studium token»: te da el mismo comando con `--sostituisci` o `--rimuovi` al final.
- **macOS**: el token se guarda en el Llavero sin pasarlo como argumento de un comando.
- **Documentación**: README y Manual §5 (Notion por API, opcional, con el script; Linux incluido) y la tabla de problemas del Manual (§11); versión 1.7.0 en `plugin.json`, `marketplace.json`, README, Manual y `docs/Eco.md`.

## 1.6.3 — 2026-12-17

Privacidad de los dossiers, tercera pasada, y retoques de texto. Compatible con la 1.6.2: sin cambios de formato en la bóveda. Cambia `modelli/Istruzioni progetto.md`: vuelve a pegarlo en Configuración del Proyecto > General (sustituye el texto anterior). Para activar el resto, regenera los dossiers con «Sofia, dossier» y vuelve a subir la carpeta `Dossier/` con Reemplazar.

- **Sofía F7 · Dossier**: Sofía solo nombra el archivo del dossier de una materia que pasó a privada en la pregunta de borrarlo o sacarlo de `Dossier/`; en el aviso, en el resumen final y en los resúmenes para un thread o para el tutor dice «el dossier de una materia ahora privada», sin la sigla. Esa pregunta solo se hace por los dossiers que siguen en `Dossier/` (uno que sacaste a `_Sofia/` no vuelve a aparecer) y, si el nombre ya existe en `_Sofia/`, añade « (2)». Una prioridad sin materia cuyo tema aparece en una materia privada y en otra que no lo es se conserva. El filtro académico vale para cualquier campo que Sofía copie, no solo los que se citan, y la relectura final busca también contenido no académico en los dossiers antiguos y te dice en qué archivo, sin repetirlo (si el nombre del archivo lleva la sigla o el nombre de una materia privada, lo describe sin nombrarlo).
- **Sofía F8 · Registra sesión**: «sin recordatorios» figura entre los ejemplos de preferencia del tutor que Sofía anota (ya se admitía como preferencia de estudio).
- **Instrucciones del Proyecto**: el tutor transmite siempre los avisos de privacidad que traiga el informe de un thread, sin añadir la sigla ni el nombre de la materia.
- **Documentación**: Manual §9 punto 5 en sub-puntos, con el filtro académico de fichas y planificación y el dossier de una materia que pasa a privada; README (`credenziali.py` en la tabla de scripts y la subida de la carpeta `Dossier/`); fe de erratas en la 1.6.2 (el aviso de la copia en la nube sale siempre; «Sofia, rutina» repite el de no subir la carpeta) y en la 1.6.1 («en días distintos»); versión 1.6.3 en `plugin.json`, `marketplace.json`, README, Manual y `docs/Eco.md`.
- **Paquete**: `studium.zip` (`scripts/pacchetto.py`) ya no incluye la carpeta `.codex/`.

## 1.6.2 — 2026-12-17

Privacidad de los dossiers, segunda pasada. Compatible con la 1.6.1: sin cambios de formato en la bóveda ni en las instrucciones del Proyecto (no hace falta volver a pegarlas). Para activarlo, regenera los dossiers con «Sofia, dossier» y vuelve a subir la carpeta `Dossier/` con Reemplazar.

- **Sofía F7 · Dossier**: el filtro académico vale para todo lo que copia del perfil de estudio, de las fichas de las materias y de la planificación (también notas de exámenes, prioridades, plan y dudas abiertas). Una prioridad sin materia se omite del dossier global si su tema solo aparece en materias privadas. La relectura final busca materias privadas en toda la carpeta `Dossier/`: quita esas líneas de los archivos que acaba de generar y, si las encuentra en los demás, te dice en qué archivo. El dossier de una materia que pasó a privada se puede borrar o sacar de `Dossier/`; si lo dejas, Sofía te avisa de que no subas la carpeta mientras siga ahí, y «Sofia, rutina» repite ese aviso en lugar de pedirte que vuelvas a subirla. Sea cual sea tu elección (borrarlo, sacarlo o dejarlo), Sofía te recuerda que una copia subida antes sigue en el Contexto del Proyecto hasta que la quites.
- **Documentación**: Manual §9 (espaciado de los repasos, estado «superato» y dossier antiguo de una materia que pasa a privada); README §«Studium como Proyecto» (registro solo académico y tercer acierto); fe de erratas en la entrada «Instrucciones del Proyecto» de la 1.6.1; versión 1.6.2 en `plugin.json`, `marketplace.json`, README, Manual y `docs/Eco.md`.

## 1.6.1 — 2026-12-16

Privacidad de los dossiers y del registro de sesiones, y repaso a 7 días. Compatible con la 1.6.0: sin cambios de formato en la bóveda; los puntos débiles ya superados se conservan. Para activarlo, vuelve a pegar `modelli/Istruzioni progetto.md` en Configuración del Proyecto > General (sustituye el texto anterior), regenera los dossiers con «Sofia, dossier» y vuelve a subir la carpeta `Dossier/` con Reemplazar.

- **Sofía F7 · Dossier**: el filtro de `$MATERIE_PRIVATE` vale para cualquier línea de cualquier sección de todos los dossiers (antes, en los dossiers por materia, solo para sesiones y puntos débiles); Sofía relee los archivos antes de terminar y dice cuántas líneas ha omitido. Las «Preferenze del tutor» y las prioridades sin materia ya no se omiten del dossier global. Al copiar sesiones, puntos débiles y preferencias omite el contenido no académico que hubiera en el perfil de estudio y avisa.
- **Sofía F8 · Registra sesión**: tema, siguiente paso y preferencias se anotan solo en términos académicos; si la sesión menciona motivos personales (salud, ánimo, familia, otras personas), Sofía guarda la parte de estudio, omite el resto y lo dice. Un punto débil pasa a «superato» con el tercer acierto en días distintos (antes, con el segundo).
- **Instrucciones del Proyecto**: tras dos aciertos en días distintos, el tutor propone el repaso a los 7 días; el punto débil pasa a «superato» cuando Sofía registra el tercer acierto en días distintos.
- **Documentación**: Manual §9 y §12 («Materias privadas»); versión 1.6.1 en `plugin.json`, `marketplace.json`, README, Manual y `docs/Eco.md`.

## 1.6.0 — 2026-12-16

Tutor proactivo en el Proyecto Studium. Compatible con la 1.5.1: sin dossier, o con uno anterior, el tutor pregunta lo que no sabe; sin cambios de formato en la bóveda. Para activarlo, vuelve a pegar `modelli/Istruzioni progetto.md` en Configuración del Proyecto > General (sustituye el texto anterior), regenera los dossiers con «Sofia, dossier» y vuelve a subirlos al Contexto del Proyecto.

- **Instrucciones del Proyecto** (`modelli/Istruzioni progetto.md`): si no llegas con una petición concreta, el tutor abre con un radar breve (repasos que vencen, examen más cercano, siguiente paso de la última sesión) y dice de qué fecha es el dossier; si llegas con una petición concreta, al terminar añade como mucho una línea con lo más próximo; cierra con un siguiente paso pequeño y su fecha, que te propone apuntar en tu calendario, porque no puede avisarte. El espaciado sigue el plan de Sofía (1, 3 y 7 días); para cada punto débil activo, el siguiente repaso se cuenta desde la fecha de su último resultado: al día siguiente tras un fallo y a los 3 días tras un acierto. Retoma sin reproches, sin rachas ni puntos, y respeta «sin recordatorios».
- **Sofía F7 · Dossier**: «Punti deboli» con las fechas del último resultado y de los aciertos, y nueva sección «Ultime sessioni» (las últimas 3 por materia y 5 en el global, con «cosa tocca dopo»). En todos los dossiers se omite también una sesión o un punto débil que nombre una materia privada.
- **Sofía F8 · Registra sesión**: anota también los aciertos de un punto débil activo (fecha en «Successi (date)»), que el tutor usa para calcular el siguiente repaso.
- **Documentación**: README y Manual §9; versión 1.6.0 en `plugin.json`, `marketplace.json`, README, Manual y `docs/Eco.md`.

## 1.5.1 — 2026-12-15

Corrección de «configura Studium».

- **`verifica_ambiente.sh`** imprime ahora, en la sección «Vault», las filas informativas «CLAUDE.md del vault» y «Profilo di studio» (✔ presente / ○ ausente). Las instrucciones del agente de configuración ya las atribuían al script, pero el script no las comprobaba, así que el agente tenía que deducirlas.
- **`skills/configura/SKILL.md`**: eliminado el párrafo «Profilo di studio (informativo)», que estaba duplicado.
- **«Sponsor this project»**: `.github/FUNDING.yml` añade `github: Giraldov` (botón de GitHub Sponsors) junto al enlace de PayPal.
- Versión 1.5.1 en `plugin.json`, `marketplace.json`, README, Manual y `docs/Eco.md`.

## 1.5.0 — 2026-12-14

Studium como Proyecto de Claude Code: tutor de estudio que se adapta a cada materia y a cada profesor. Todo es compatible con versiones anteriores: sin los campos o archivos nuevos, el comportamiento es el de la 1.4.0.

- **Perfil del docente en el Nodo**: «Profilo del corso» añade cinco campos opcionales (**Enfasi e ripetizioni**, **Terminologia propria**, **Come valuta**, **Indizi d'esame**, **Domande in aula**), con citas literales y referencia (`SIGLA - NN`; lo inferido, «non confermato»). Solo observaciones académicas: nada sobre carácter, vida privada o salud, y los compañeros aparecen como «uno studente».
- **Ariel rellena el perfil en cada clase**: A3 escribe `osservazioni_docente.md` con las observaciones nuevas y A5 las fusiona en el Nodo sin borrar ni reescribir lo existente (añade y elimina duplicados). La respuesta de A5 incluye `osservazioni_docente`.
- **«Ariel profilo SIGLA»** (también `/studium:ariel profilo SIGLA`): reconstruye el perfil del docente desde las clases ya procesadas, sin reprocesarlas, sin Inbox y sin Notion. Trabaja en su propia subcarpeta y no toca un lote abierto. Las citas son literales (regla de la cita verbatim) y se descartan o deduplican los elementos no académicos.
- **Perfil de estudio**: nueva plantilla `modelli/Profilo di studio.md` (`4 - Studio/_Sofia/Profilo di studio.md`), con «Punti deboli», «Storico sessioni» y «Preferenze del tutor». Sofía la crea si falta y lo dice.
- **Sofía F8 · Registra sessione**: «Sofia, registra la sesión …» actualiza puntos débiles, historial y preferencias; resultados «autovalutati in chat»; «superato» tras dos aciertos en días distintos, con columna «Successi (date)»; el historial no se borra, se compacta.
- **Sofía F7 · Dossier**: «Sofia, dossier [SIGLA]» genera `4 - Studio/_Sofia/Dossier/Dossier - SIGLA.md` y `Dossier - Studio.md`, con `Aggiornato: AAAA-MM-GG`, autocontenidos y sin enlaces de wiki; excluye las materias de `$MATERIE_PRIVATE` (filtra todo el dossier global, no solo su lista de materias). Paso final opcional de «Routine dopo Ariel» si ya existe la carpeta `Dossier/`.
- **Ficha de la materia**: el «Profilo d'esame» (F3) incluye «Profilo del docente», sintetizado desde el Nodo y «provvisorio» con pocas clases. Explicaciones (S1) y repasos/quiz (S2) usan el perfil solo para formato, nivel de detalle y criterios de evaluación; los indicios de examen son orientativos. Sofía lee los «Punti deboli» activos para priorizar y el planificador (S4) los usa también.
- **Instrucciones del Proyecto**: nueva plantilla `modelli/Istruzioni progetto.md` para pegar en Configuración del Proyecto > General (no se copia a la bóveda). `modelli/CLAUDE.vault.md`: en un Proyecto Studium, el coordinador delega con prompts que empiezan por `/studium:sofia …` o `/studium:ariel …`.
- **Configuración**: fila informativa «Profilo di studio» (✔ presente / ○ ausente: Sofía lo crea al primer uso), sin preguntas nuevas.
- **Documentación**: nueva sección «Studium como Proyecto: el tutor de estudio» en el README y en el Manual; versión 1.5.0 en `plugin.json`, `marketplace.json`, README, Manual y `docs/Eco.md`.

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
