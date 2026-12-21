# Studium — Manual de instalación, configuración y uso

Versión del plugin: **1.7.0** · Fecha del manual: 21/12/2026

---

## Notas para el asistente de Giraldov Web (no publicar esta sección)

- **Fuente**: este archivo vive en el repositorio de Studium (`docs/Manual.md`) y describe la versión 1.7.0. Si la web se actualiza más tarde, compara con `CHANGELOG.md` del mismo repositorio.
- **Estado de distribución**: Studium es software libre (GNU AGPL 3.0 o posterior) y gratuito. El repositorio `Giraldov/Studium` de GitHub es público: se puede enlazar como página de descarga (<https://github.com/Giraldov/Studium>) y la última versión está en sus *releases*. Las aportaciones para el mantenimiento son voluntarias (PayPal, enlace en el README).
- **Precio**: el manual no habla de precio. Studium funciona con la cuenta de Claude del usuario y consume su plan; no inventes cifras ni planes concretos.
- **Datos personales**: los ejemplos de este manual son ficticios (`HIS101`, «Historia de la Iglesia 1»…). No añadas nombres, rutas ni datos personales del autor.
- **Eco**: la página de Eco ya enlaza a `giraldov.org/studium`. La sección «Studium y Eco» de este manual sirve para esa relación; el formato técnico del archivo que comparten está en `docs/Eco.md` (para desarrolladores, no hace falta publicarlo).
- **Tono**: el de Giraldov: claro, sin urgencia ni culpa, sin barras de género. Los bloques de código son para copiar tal cual.
- **Idiomas**: el manual está en español. Studium funciona en italiano, español e inglés; si la web tiene esas versiones, se puede traducir sin cambiar comandos ni nombres de carpetas.
- **Qué puede omitirse en la web**: la sección «Para usuarios avanzados» y los detalles de Notion por API pueden quedar como página aparte o desplegable.

---

## 1. Qué es Studium

Studium es un plugin para **Claude Code** que convierte las clases en apuntes ordenados y en material de estudio, dentro de una bóveda (vault) de **Obsidian**. Tiene dos asistentes que se llaman por su nombre:

- **Ariel** procesa las clases. Toma de la carpeta de entrada las grabaciones, sus transcripciones y los materiales de los profesores; asigna cada cosa a la clase correcta según el calendario de la universidad; redacta los apuntes, los contrasta con las diapositivas, los libros y las fuentes oficiales, marca lo que queda por verificar y, si se quiere, los publica en Notion como borrador para compartirlos.
- **Sofía** prepara el estudio a partir de esos apuntes: explicaciones en tres niveles, flashcards, esquemas, preguntas de examen, planes de estudio según el calendario, verificación de las dudas y trabajo con lenguas antiguas (latín, griego, hebreo), incluidos mazos para Anki y AnkiDroid.
- **configura Studium** comprueba que todo funciona en el ordenador y ayuda a dejarlo listo.

Principios de trabajo:
- **Obsidian es la fuente**; Notion es solo la publicación, en un sentido.
- Nada se instala ni se descarga sin permiso.
- Los apuntes nunca inventan citas ni referencias: lo dudoso se marca como dudoso.
- El calendario solo se lee; en Notion, Studium no toca el estado de estudio de cada página, que es del usuario.

## 2. Qué necesitas

| Qué | Para qué | Obligatorio |
|---|---|---|
| **Claude Code** (terminal o pestaña Code de la app de escritorio de Claude) con una cuenta de Claude | Es donde funcionan Ariel y Sofía, con acceso a los archivos del ordenador | Sí |
| **Obsidian** con una bóveda para tus estudios | Donde viven los apuntes y el material | Sí |
| **Google Calendar** con el calendario de tus clases, conectado a Claude (Configuración → Conectores → Google Calendar en claude.ai) | Saber qué clase es cada grabación y su número | Sí |
| **Transcripciones** de las clases grabadas (de la herramienta que prefieras) | Ariel redacta a partir de la transcripción; una clase sin transcripción espera | Sí, para las clases grabadas |
| **Notion** con una base de datos de apuntes y el conector de Notion | Publicar los apuntes para compartirlos | No (se puede desactivar) |
| **Windows 10/11** o **macOS** | Sistema operativo | Windows probado; macOS preparado pero aún sin probar en un Mac real; Linux con instalación manual |

Herramientas del ordenador (las instala «configura Studium» si le dices que sí): Python 3 con MarkItDown (de Microsoft, para convertir PDF, Word y PowerPoint), ffmpeg (audio), poppler (PDF) y tesseract (reconocimiento de texto en documentos escaneados). Opcionales: qpdf, pandoc y LibreOffice.

> En el chat web de claude.ai Studium no puede trabajar: necesita una sesión de Claude Code en el ordenador donde está la bóveda. Allí solo avisa y se detiene. Tampoco funciona en un thread en la nube de un Proyecto de Claude Code (ver la sección 9).

## 3. Instalación

Studium se instala desde su repositorio público de GitHub ([Giraldov/Studium](https://github.com/Giraldov/Studium)); no necesitas cuenta de GitHub.

En una terminal:

```bash
claude plugin marketplace add Giraldov/Studium
```

```bash
claude plugin install studium@giraldov
```

O dentro de una sesión de Claude Code: `/plugin marketplace add Giraldov/Studium` y después `/plugin install studium@giraldov`.

Para comprobarlo: `claude plugin list` debe mostrar `studium@giraldov` con estado «enabled».

**Actualizar** a una versión nueva:

```bash
claude plugin marketplace update giraldov
```

```bash
claude plugin update studium@giraldov
```

**Desinstalar**: `claude plugin uninstall studium@giraldov`. Tus apuntes y tu bóveda no se tocan.

> Ten una sola copia de Studium. Si alguna vez subiste el archivo `studium.zip` en claude.ai (Personalizar → Plugins), en este ordenador manda la copia instalada desde GitHub, pero lo más limpio es quitar la otra.

Después de instalar o actualizar, **abre una sesión nueva** de Claude Code dentro de la carpeta de tu bóveda.

## 4. Preparar la bóveda

Studium espera esta estructura en la bóveda de Obsidian:

```
Mi bóveda/
├── 0 - Inbox/                     entrada única: grabaciones, transcripciones, materiales
├── 1 - Raw Notes/Materias/
│   └── HIS101 - Historia de la Iglesia 1/
│       ├── HIS101 - 01.md         un apunte por clase (los crea Ariel)
│       ├── 🎲 Nodo - HI1.md       ficha de la materia (perfil del curso)
│       └── Recursos/              materiales, audios y transcripciones de la materia
├── 2 - Indexes/
├── 3 - Estructura/
│   ├── Parametri.md               tus valores (lo crea «configura Studium»)
│   └── Templates/                 plantillas de nota
└── 4 - Studio/                    material de estudio de Sofía
```

Las carpetas que falten las puedes crear tú; las plantillas y archivos base que falten, «configura Studium» te ofrece copiarlos del plugin. Las materias nuevas las crea Ariel la primera vez que procesa una clase de esa materia.

**El calendario de clases** en Google Calendar:
- Un evento por clase, a su hora.
- En la **primera línea de la descripción**, el código de la materia (por ejemplo `HIS101`); el título, el nombre de la materia.
- Clase cancelada: color **Uva**. Clase que no se graba: color **Tomate**. Sin color: clase normal.

**Notion** (opcional): una base de datos de apuntes con las propiedades `Nombre` (título), `Materia` (selección, con una opción `CÓDIGO - Nombre` por materia), `Tipo de Archivo` (selección con «Session»), `Estado`, `Padre` (relación con el cuaderno de la materia), `Fecha de clase` (fecha), `Nº sesión` (número), `Revisión` (selección: Borrador, Revisado, Verificado) y `Origen Obsidian` (texto). Y una página «Da eliminare» para las pruebas. Si no usas Notion, Studium funciona igual sin publicar.

## 5. Configuración: «configura Studium»

En una sesión de Claude Code abierta en tu bóveda, escribe:

> configura Studium

(o `/studium:configura`). Te guía paso a paso y te pregunta antes de cambiar nada:

1. **Sistema y bóveda**: detecta el sistema operativo y lee la lista de bóvedas de Obsidian para que elijas en cuál trabajar.
2. **Idiomas y Notion** (ver la sección 7 y «Trabajar sin Notion», más abajo): el idioma de los apuntes y el material, el de la conversación y el de las clases; y si quieres publicar los apuntes en Notion o trabajar sin Notion.
3. **Herramientas**: enseña lo que falta y cómo se instalaría (en Windows con `winget` y `pip`; en macOS con Homebrew). **Solo instala si dices que sí.** En Windows, después de instalar hay que abrir una sesión nueva y repetir «configura Studium».
4. **Comprobación**: una tabla ✔ / ✘ / ○ (○ = opcional o desactivado) con el remedio de cada fallo: bóveda, parámetros, idiomas, herramientas, reconocimiento de texto, conversión de prueba, Google Calendar (con las clases de esta semana), Notion y el registro para Eco.
5. **Prueba en Notion** (si lo usas y con tu permiso): crea una página de prueba, sube un PDF y un audio cortos, la relee, la compara y la borra.

Si falta `Parametri.md`, la configuración lo crea y te pide los valores: nombre, idiomas, calendario, fecha de inicio del semestre, base de datos de Notion (solo si lo usas), materias de lengua, carpeta de trabajo fuera de la bóveda, etc. Todo queda en `3 - Estructura/Parametri.md`, el único archivo con tus datos; el plugin no guarda ninguno.

Otras peticiones útiles:
- «verifica Studium»: la comprobación, sin volver a preguntar sistema, bóveda ni idiomas.
- «actualiza las dependencias de Studium»: busca versiones nuevas de las herramientas y actualiza con tu permiso.
- «cambia el idioma de Studium».
- «configura Studium notion»: activa o desactiva la publicación en Notion.
- «configura Studium token»: activa la subida a Notion de los audios y de los archivos de más de 20 MiB (opcional; ver «Notion por API», más abajo).

### Trabajar sin Notion

Notion es opcional. Si en la configuración eliges «No, trabajar sin Notion», Ariel redacta, verifica y ordena los apuntes en Obsidian igual que siempre, pero no los publica ni sincroniza, y la configuración no te pide nada de Notion (ni base de datos, ni conector, ni token). Puedes activarlo más tarde con «configura Studium notion»: en la siguiente ejecución, Ariel publicará también los apuntes que escribió mientras Notion estaba desactivado. La pregunta de Notion aparece en la primera configuración; después se cambia con ese comando. Si no usas Notion, puedes ignorar el aviso del conector de Notion del plugin en `/mcp`.

### Notion por API (una vez, opcional)

Los audios originales y los archivos de más de 20 MiB se suben a Notion con una integración propia. Es opcional: sin ella, los apuntes se publican igual, los audios quedan pendientes hasta que la actives y la configuración lo marca con ○, no con ✘.

Para activar la subida, di «configura Studium token» (o elige «Sí, guíame» cuando la configuración te lo pregunte). Claude te da un comando para ejecutar en una terminal aparte (en Windows, PowerShell, que encuentras en el menú Inicio, no Git Bash; en macOS, la app Terminal; en Linux, tu terminal). El script:

1. Te explica cómo crear la integración: una integración interna en https://www.notion.so/profile/integrations, compartida en Notion con la base de datos de apuntes y con la página «Da eliminare».
2. Te pide el token sin mostrarlo y lo prueba con Notion antes de guardarlo.
3. Lo guarda en el llavero del sistema: Administrador de credenciales en Windows, Llavero en macOS y `secret-tool` en Linux (si falta, te dice qué paquete instalar).

Cuando termines, Claude comprueba que funciona. Para cambiar o borrar más adelante el token guardado, di «configura Studium token» y pídeselo a Claude. El token nunca se escribe en un archivo ni se pega en la conversación.

## 6. Uso diario

### Procesar clases con Ariel

1. Deja en **`0 - Inbox`** lo de la clase:
   - la grabación, con el nombre `CÓDIGO - AAAA-MM-DD - P` (por ejemplo `HIS101 - 2026-11-23 - 1.mp3`; también `.flac`, `.wav`, `.m4a`, `.ogg`, `.aac`). `P` es 1 para el primer archivo de esa materia ese día. Si el nombre no lleva código y fecha, Ariel la ubica por la hora del archivo y el calendario, y pregunta si duda;
   - la transcripción (`.txt`, `.md`, `.docx`, `.srt` o `.vtt`), mejor con el mismo nombre que el audio;
   - los materiales del profesor (PDF, diapositivas, Word, fotos de la pizarra o del cuaderno).
2. En Claude Code, escribe **«Ariel»** (o `/studium:ariel`). Puedes añadir indicaciones: «Ariel HIS101 - 06», «Ariel, el PDF nuevo es de la clase del martes».
3. Ariel trabaja con siete ayudantes (recepción, materiales, redacción, verificación, montaje, Notion, sincronización) y al final te da un resumen. Una tabla con cada clase (audio, transcripción, material usado, número de dudas y, si usas Notion, el enlace a la página) y lo que necesita de ti: archivos que no pudo leer, clases sin transcripción, dudas importantes.

Resultado: el apunte `HIS101 - 06.md` en la carpeta de la materia, con las secciones `# Dispensas` (materiales), `# Notas` (los apuntes) y el recuadro **«Por verificar»** con lo dudoso, más `# Resumen` (para ti) y `# Fuentes`. Los audios y materiales quedan ordenados en `Recursos/`. Una clase grabada sin transcripción espera en el Inbox hasta que llegue su transcripción.

Las correcciones las haces tú en Obsidian; si usas Notion, en la siguiente ejecución Ariel vuelve a publicar las notas que cambiaron.

### Estudiar con Sofía

Escribe **«Sofía»** seguido de lo que necesitas. Ejemplos:

| Pides | Recibes |
|---|---|
| «Sofía, explícame la reforma gregoriana» | Explicación en tres niveles (síntesis, examen, profundización) con fuentes y preguntas de control |
| «Sofía, flashcards de HIS101 - 05 y 06» | Flashcards para el plugin Spaced Repetition de Obsidian |
| «Sofía, hazme un quiz de HIS101» / «preguntas de examen oral» | Preguntas al estilo del profesor, con soluciones aparte |
| «Sofía, verifica las dudas de HIS101 - 06» | Revisión de cada punto «Por verificar» con tus materiales y fuentes verificables |
| «Sofía, plan de estudio hasta el examen del 15/12» | Plan por días según tus clases del calendario |
| «Sofía, analiza Gn 1,1 palabra por palabra» · «mazo de Anki del vocabulario» | Análisis de textos en latín, griego o hebreo; mazos `.apkg` para Anki |
| «Sofía, dossier» · «Sofía, registra la sesión …» | Dossiers para el Proyecto y registro de sesiones (ver sección 9) |
| «Sofía, rutina» | Después de Ariel: pone al día las fichas de las materias, flashcards de las clases nuevas, dudas y plan de la semana |

Sofía escribe solo en `4 - Studio/`, con un índice por materia (`🎓 Studio - SIGLA`) y uno general (`🎓 Studio`). Nunca modifica tus apuntes ni publica en Notion. Todo lo que genera lleva una línea que recuerda que es material por revisar, y las soluciones propuestas se marcan como «propuesta por verificar».

**Mazos de Anki**: el archivo `.apkg` está en la carpeta `Flashcard/` de la materia, junto a una nota que explica qué contiene. En AnkiDroid: abre el archivo desde el móvil o usa Menú → Importar; en Anki de escritorio, Archivo → Importar. Si vuelves a importar un mazo actualizado, las tarjetas se actualizan sin duplicarse.

## 7. Idiomas

Studium trabaja en **italiano, español o inglés**, con tres ajustes independientes:

| Ajuste | Qué controla |
|---|---|
| Idioma de los apuntes y del material | El texto de los apuntes de Ariel y del material de Sofía, títulos de los recuadros, mazos de Anki |
| Idioma de la conversación | Cómo te habla Studium: preguntas, resúmenes, informes |
| Idioma de las clases | El idioma en que se dan las clases y los materiales de los profesores (transcripción, reconocimiento de texto, citas literales) |

Ejemplo: clases en italiano, apuntes en español y conversación en español. Las citas literales del profesor quedan en italiano entre «» con su traducción.

Se eligen en «configura Studium» y se cambian con «cambia el idioma de Studium». Al cambiar de idioma, los apuntes ya escritos no se traducen. Los nombres de las carpetas y de las secciones fijas de la nota (`# Dispensas`, `# Notas`, `# Resumen`, `# Fuentes`) no cambian, para que la bóveda siga funcionando.

## 8. Studium y Eco

**Eco** es la app de grabación de clases de Giraldov. Al configurarse, Studium deja un pequeño archivo que permite a Eco saber que Studium está instalado, en qué versión, dónde está tu bóveda y en qué carpeta dejar las grabaciones (el Inbox, con el nombre que Ariel espera). En Windows está en `%LOCALAPPDATA%\Giraldov\Studium\studium.json`. No contiene contraseñas, tokens ni datos de Notion. Se pone al día solo cuando ejecutas «configura Studium» y cuando Ariel o Sofía detectan un cambio.

Eco y Studium funcionan cada uno por su cuenta; juntos, la clase pasa de la grabación al apunte sin mover archivos a mano.

## 9. Proyectos de Claude Code y Cowork

Los **Proyectos de Claude Code** (claude.ai/code y pestaña Code de la app de escritorio) están en beta pública, según el plan (Pro, Max, Ultra, Team y Enterprise) y con despliegue gradual. Un Proyecto es una conversación coordinadora que lanza threads en paralelo.

**Studium solo funciona en un thread que se ejecute en tu ordenador.** Los threads en la nube no ven tu ordenador: ni la bóveda, ni los plugins locales, ni el conector de Notion de `.mcp.json`, ni las credenciales del sistema. Studium no está disponible en un thread en la nube aunque lo actives en claude.ai/customize/plugins, porque necesita la bóveda local: en ese caso lo dice y se detiene.

Para lanzar un thread en tu ordenador:

1. En el ordenador con la bóveda, abre una terminal en la carpeta de la bóveda y ejecuta `claude remote-control` (Claude Code 2.1.302 o posterior). Déjalo abierto. En la app de escritorio: Ajustes → Code → permitir que claude.ai inicie sesiones aquí.
2. En el Proyecto, pide que ejecute el thread en tu ordenador. Dentro, di «Ariel», «Sofía» o «configura Studium» como siempre.

**Qué poner en las instrucciones del Proyecto**: solo comportamiento («para procesar clases usa Ariel», «para estudiar usa Sofía»), nunca valores. Idiomas, calendario, Notion y rutas viven en `3 - Estructura/Parametri.md`, que es lo que lee Studium; el plugin no lee las instrucciones del Proyecto. La memoria del Proyecto no se carga en los threads locales: no cuentes con ella.

**`CLAUDE.md` de la bóveda (opcional)**: «configura Studium» te ofrece crear un `CLAUDE.md` en la bóveda, en el idioma de conversación que elegiste, con reglas estables y sin valores personales. Nunca sobrescribe uno existente. Solo se carga si la sesión se abre dentro de la bóveda.

**Cowork**: sus proyectos reúnen carpetas locales, instrucciones y memoria propias, y los plugins son de la cuenta, no de cada proyecto. Pon como carpeta del proyecto tu bóveda. No está comprobado que Cowork use esa carpeta como carpeta de la sesión; si no la usa, Studium busca la bóveda guardada en `~/.studium/vault`.

**Instalar Studium solo para una carpeta**: los plugins no se activan por Proyecto, pero sí por carpeta:

```bash
claude plugin install studium@giraldov --scope local
```

Eso lo deja en `.claude/settings.local.json` (no se sube a git). Con `--scope project` se escribe `.claude/settings.json` (se sube a git, pero solo activa el plugin: cada clon debe instalarlo). Si ya lo tienes instalado para todo tu usuario y no quieres que se aplique en todas partes: `claude plugin disable studium@giraldov --scope user` (o `claude plugin uninstall studium@giraldov --scope user`).

**Varias bóvedas**:
- Studium busca la bóveda en este orden: variable `STUDIUM_VAULT`, la carpeta de la sesión y sus superiores, y `~/.studium/vault`. Si `STUDIUM_VAULT` apunta a una bóveda distinta de la de la carpeta, avisa y usa `STUDIUM_VAULT`: quítala o abre la sesión en la bóveda correcta.
- Si abres sesiones desde fuera de la bóveda, «configura Studium» puede fijar la bóveda para esa carpeta en `.claude/settings.local.json` (`env.STUDIUM_VAULT`; vale para las sesiones nuevas).
- La ejecución de Ariel y sus pendientes de Notion van separados por bóveda. Si hay una ejecución abierta de otra bóveda, Ariel te lo dice y se detiene sin borrarla: retómala desde esa bóveda o usa otra carpeta de trabajo (`LAVORO`) en `Parametri.md`. Las configuraciones nuevas proponen una carpeta de trabajo propia por bóveda.

**Studium como Proyecto: el tutor de estudio**

Puedes crear un Proyecto llamado **Studium** cuya conversación coordinadora sea tu tutor personal. El tutor no ve la bóveda: obtiene el conocimiento de los threads locales (Sofía y Ariel) y de los **dossiers** con fecha que subes al Contexto del Proyecto, y se adapta a cada materia y a cada profesor.

1. Crea el Proyecto `Studium` y pega el contenido de `modelli/Istruzioni progetto.md` en Configuración del Proyecto > General (menos de 12.000 caracteres; el límite es 16.000). No se copia a la bóveda. Activa la memoria del Proyecto.
2. Lanza el thread local con `claude remote-control` en la carpeta de la bóveda. Para que un thread sin supervisión no espere una aprobación, preaprueba las herramientas en tu sesión local con tus propios ajustes: Studium nunca escribe en `.claude/`.
3. **Perfil del docente**: Ariel lo completa en cada clase (énfasis y repeticiones, terminología propia, cómo evalúa, indicios de examen, preguntas en el aula), con cita literal y referencia (`SIGLA - NN`); lo inferido sin cita se marca «non confermato». Solo observaciones académicas: nada sobre carácter, vida privada o salud, y los compañeros aparecen como «uno studente». Para rellenarlo con clases ya procesadas, di «Ariel profilo SIGLA» (también vale `perfil`; o `/studium:ariel profilo SIGLA`; no reprocesa clases ni usa el Inbox ni Notion; si las transcripciones no se conservaron, trabaja con los apuntes y lo dice).
4. **Registrar sesiones**: «Sofia, registra la sesión …» (también vale «registra la sessione») actualiza `4 - Studio/_Sofia/Profilo di studio.md` (plantilla `modelli/Profilo di studio.md`): puntos débiles, historial de sesiones y preferencias del tutor. Cada acierto en un punto débil activo queda anotado con su fecha. Los resultados son autoevaluados en el chat; un punto débil pasa a «superato» (así aparece en el perfil) tras tres aciertos en días distintos; un fallo reinicia la cuenta. El tutor te propone repasarlo al día siguiente de un fallo, a los 3 días del primer acierto y a los 7 del segundo. Los que ya estaban en «superato» lo conservan, salvo que vuelvas a fallarlos. Sofía solo anota lo académico (tema, resultado, siguiente paso y preferencias de estudio): si mencionas motivos personales (salud, ánimo, familia, otras personas), guarda la parte de estudio y omite el resto, porque estos campos pasan a los dossiers y van a la nube. Si en sesiones anteriores quedó algo personal en el perfil de estudio, puedes borrarlo a mano; al generar los dossiers, Sofía lo omite y te avisa.
5. **Dossiers**: «Sofia, dossier» (o «Sofia, dossier SIGLA») crea `4 - Studio/_Sofia/Dossier/Dossier - SIGLA.md` por materia y `Dossier - Studio.md` global, con `Aggiornato: AAAA-MM-GG` tras el título, en texto plano y autocontenidos. Son derivados: la fuente sigue siendo la ficha de la materia, el nodo y el perfil de estudio. Si la carpeta `Dossier/` ya existe, «Sofia, rutina» los actualiza como último paso.
   - **Qué aportan al tutor**: los puntos débiles llevan la fecha del último resultado y de los aciertos, y cada dossier añade las últimas sesiones con su siguiente paso. Con eso, si no llegas con una petición concreta, el tutor abre la conversación proponiendo qué repaso vence, el examen más cercano y qué toca después, y cierra con el siguiente paso y su fecha. Si prefieres que no te recuerde repasos, díselo («sin recordatorios»). El tutor no puede avisarte: solo responde cuando le escribes. Apunta en tu calendario la fecha del siguiente paso y escríbele ese día. Si no sabe qué día es, te lo pregunta.
   - **Actualizar**: cuando el registro de cambios (`CHANGELOG.md`, en el repositorio) lo indique al actualizar, vuelve a pegar `modelli/Istruzioni progetto.md` en Configuración del Proyecto > General (sustituye el texto anterior) y regenera los dossiers con «Sofia, dossier»; con un dossier anterior, el tutor te pregunta lo que no sabe.
   - **Subirlos**: sube la carpeta `Dossier/` al Contexto del Proyecto con Reemplazar, salvo que Sofía te diga que no la subas; Sofía te recuerda que va a la nube de claude.ai.
   - **Materias privadas** (`MATERIE_PRIVATE`): se excluyen y ni se mencionan: Sofía omite cualquier línea que las nombre, en cualquier sección de cualquier dossier, y te dice cuántas líneas ha omitido. Lo que copia del perfil de estudio, de las fichas de las materias y de la planificación (por ejemplo, notas de examen, prioridades, plan o dudas abiertas) también lo filtra: deja fuera lo no académico (salud, ánimo, familia, otras personas) y te lo dice. Al terminar relee toda la carpeta `Dossier/`; si en un dossier antiguo encuentra una materia privada o contenido no académico, te dice en qué archivo (sin repetirlo y, si el nombre lleva la sigla o el nombre de una materia privada, sin nombrarlo) y te propone regenerarlo; mientras tanto, no subas la carpeta.
   - **Si una materia pasa a ser privada**: si añades una materia a `MATERIE_PRIVATE`, regenera los dossiers: Sofía te propone borrar el dossier antiguo de esa materia o sacarlo de la carpeta `Dossier/`. Hecho eso, vuelve a subir la carpeta con Reemplazar y comprueba que ese dossier ya no está en el Contexto del Proyecto (si sigue, quítalo a mano). Si prefieres dejarlo donde está, no subas la carpeta mientras siga ahí. Sofía solo nombra el archivo en esa pregunta; en el aviso y en los resúmenes dice «el dossier de una materia ahora privada», sin la sigla, porque un resumen puede acabar en claude.ai. Si un thread trae un aviso de privacidad, el tutor te lo transmite siempre, sin añadir la sigla ni el nombre de la materia.
6. Un solo thread que escriba en la bóveda a la vez.

Tres cosas que conviene probar: que el coordinador lea el Contexto, que `/studium:sofia` y `/studium:ariel` se activen en un thread, y que los permisos no bloqueen un thread sin supervisión.

## 10. Privacidad y reglas

- Studium **no instala ni descarga nada sin tu permiso**.
- **No borra** archivos sin una copia verificada y no sobrescribe tus notas. El material de estudio se archiva, nunca se borra.
- El **calendario** solo se lee. En **Notion** no cambia el estado de estudio de tus páginas.
- El **token de Notion** se guarda en el llavero del sistema y nunca pasa por la conversación.
- El **material de los profesores** no se envía a servicios externos: en la web solo se buscan referencias (documentos oficiales, textos bíblicos, diccionarios) para verificar citas.
- Tus datos personales están en un solo archivo de tu bóveda (`3 - Estructura/Parametri.md`); el plugin no contiene ninguno.
- **Licencia**: Studium es software libre con licencia GNU AGPL 3.0 o posterior: puedes usarlo, modificarlo y compartirlo, siempre que lo que distribuyas (o ofrezcas por red) siga con la misma licencia y con su código fuente. Se entrega sin garantía. Los apuntes generados con inteligencia artificial pueden contener errores: revísalos y respeta las normas de tu centro y de cada docente sobre el uso de IA.

## 11. Problemas frecuentes

| Síntoma | Qué hacer |
|---|---|
| «STUDIUM: questa sessione gira nel cloud…» | Es un thread en la nube: ejecuta el thread en tu ordenador (sección 9) |
| «vault non trovato» / Studium no encuentra la bóveda | Abre la sesión de Claude Code dentro de la carpeta de la bóveda, o ejecuta «configura Studium» y elígela |
| Google Calendar ✘ | Activa el conector Google Calendar en claude.ai (Configuración → Conectores) con la misma cuenta de Claude Code y repite «configura Studium». Comprueba también el ID del calendario en `Parametri.md` |
| Una clase grabada no se procesa | Le falta la transcripción en el Inbox: el audio espera ahí hasta que llegue |
| Un PDF escaneado no se lee | Ariel te dice cómo pasarle el reconocimiento de texto (por ejemplo con Adobe Acrobat) y lo retoma después |
| Los audios no aparecen en Notion | Falta el token de Notion por API (opcional, sección 5) o Notion lo rechaza: los audios quedan pendientes y se suben en la primera ejecución después de guardarlo. Para activarlo o cambiarlo: «configura Studium token» |
| Después de instalar herramientas en Windows siguen saliendo como «faltan» | Cierra y abre una sesión nueva de Claude Code y repite «configura Studium» |
| Studium aparece dos veces o se comporta como una versión antigua | Quita la copia subida a claude.ai y deja solo `studium@giraldov` |

## 12. Para usuarios avanzados

- **Google Calendar sin el conector de claude.ai**: el servidor oficial de Google (en fase de prueba) necesita un cliente OAuth propio creado en Google Cloud; los pasos están en el README del repositorio.
- **Desactivar pasos**: «configura Studium notion» escribe en `Parametri.md` `PASSI_DISATTIVATI` = `A6, A7` (sin Notion) o lo vacía (con Notion).
- **Materias privadas**: `MATERIE_PRIVATE` lista las materias que nunca se publican ni aparecen en los dossiers.
- **Biblioteca personal**: si tienes un catálogo de Calibre, indícalo en `BIBLIOTECA` y Ariel y Sofía consultarán tus libros como fuente.

## 13. Limitaciones conocidas

- Probado a fondo en Windows; la parte de macOS está escrita pero aún no se ha probado en un Mac real.
- Los nombres de carpetas y de algunos archivos de la estructura son fijos (en italiano y en español), sea cual sea el idioma elegido.
- Las fuentes externas que se usan para verificar están pensadas sobre todo para estudios de teología (documentos del magisterio, Padres de la Iglesia, textos bíblicos, gramáticas de lenguas antiguas).
- Studium no transcribe las grabaciones: necesita la transcripción hecha con otra herramienta.
