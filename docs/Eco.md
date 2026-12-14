# Studium para Eco: archivo de detección `studium.json`

Studium (el plugin de Claude Code con Ariel y Sofía) deja un JSON en una ruta fija para que Eco sepa si está instalado y dónde dejar los audios. Nunca contiene secretos (ni token ni IDs de Notion).

## Ruta

| Sistema | Archivo |
|---|---|
| Windows | `%LOCALAPPDATA%\Giraldov\Studium\studium.json` |
| macOS | `~/Library/Application Support/Giraldov/Studium/studium.json` |
| Linux | `${XDG_DATA_HOME:-~/.local/share}/giraldov/studium/studium.json` |

La variable de entorno `STUDIUM_REGISTRO` (ruta completa del archivo) sustituye a la ruta fija; solo para pruebas.

## Cuándo se escribe

- «Configura Studium»: siempre.
- Ariel (paso 0) y Sofía (paso 1) de cada sesión: solo si falta o si cambió algún campo distinto de `aggiornato` (`registra_installazione.py --se-serve`).
- Si el usuario lo pide: `registra_installazione.py --rimuovi` lo borra.

Escritura atómica (archivo temporal + reemplazo), UTF-8, indentado 2. Las rutas llevan `/` también en Windows (`C:/…`).

## Campos

| Campo | Significado |
|---|---|
| `formato` | siempre `studium-installazione` |
| `versione_formato` | versión del contrato (hoy `1`) |
| `aggiornato` | última escritura, hora local con desfase (ISO 8601) |
| `studium.versione` | versión del plugin |
| `studium.radice_plugin` | carpeta del plugin instalado |
| `studium.comandi` | `ariel`, `sofia`, `configura`: los comandos de Claude Code |
| `sistema` | `windows`, `macos` o `linux` |
| `vault.percorso` / `nome` / `parametri` | bóveda de Obsidian, su nombre y su `Parametri.md`: la última usada |
| `vaults` | todas las bóvedas con las que se ha usado Studium en este ordenador (lista de objetos, ver abajo) |
| `inbox.percorso` | carpeta donde Eco debe dejar los audios (`0 - Inbox`) |
| `inbox.nome_audio`, `esempio` | patrón del nombre del audio y un ejemplo |
| `inbox.estensioni_audio` | extensiones de audio aceptadas |
| `inbox.json_eco` | `facoltativo`: el `.json` de Eco junto al audio no es obligatorio |
| `lingue` | idioma de los apuntes (`materiale`), de la conversación (`utente`) y de las clases (`lezioni`; si `Parametri.md` no tiene la fila de idioma de las clases, es igual a `materiale`); `disponibili` lista los códigos soportados (`it`, `es`, `en`) |
| `fuso` | zona horaria de las clases (p. ej. `Europe/Rome`) |
| `materie` | materias del vault (solo carpetas con forma `CÓDIGO - Nombre` en `1 - Raw Notes/Materias`): `codice`, `nome`, `cartella`, `lingua` (materia de idiomas), `privata` (no se publica) |
| `calendario` | `configurato` (hay `CALENDARIO_ID` en `Parametri.md`; no garantiza que el conector funcione: ver `ultima_verifica`), `nome` e `id` del calendario de Google de las clases; `nome` e `id` pueden ser cadena vacía |
| `notion` | `attivo`: el usuario publica en Notion (Notion es opcional; `false` = trabaja sin Notion). `configurato`: está activo y hay `NOTION_DS` en `Parametri.md` (no garantiza que conector y credencial funcionen: ver `ultima_verifica`; sin IDs) |
| `ultima_verifica` | resultado de la última «configura Studium»; cadena vacía si nunca se hizo |

### `vaults`

Lista de objetos, uno por bóveda, que se da de alta o se actualiza por `percorso` (comparado sin distinguir `/` de `\`, ni mayúsculas en Windows) cada vez que se escribe el registro; las entradas anteriores se conservan.

| Campo | Significado |
|---|---|
| `percorso` | carpeta de la bóveda (con `/`) |
| `nome` | nombre de la bóveda |
| `parametri` | su `Parametri.md` |
| `ultimo_uso` | última vez que Studium se usó en esa bóveda, con el mismo formato que `aggiornato` |

`vault` sigue siendo la última usada, igual que en las versiones anteriores, así que los lectores que solo conocen `vault` siguen funcionando. Eco puede usar `vaults` para elegir entre varias bóvedas.

## Cómo detectar Studium

1. El archivo existe y es JSON válido.
2. `formato` es `studium-installazione` y `versione_formato` es `1`.
3. `studium.radice_plugin` existe. Si no existe, Studium se desinstaló o se actualizó y aún no se ha abierto: tratarlo como «instalado, registro antiguo» (usar `inbox.percorso` con cautela).
4. `inbox.percorso` existe. Si no, la bóveda se movió: avisar al usuario de que ejecute «configura Studium».

## Nombre de los audios que Ariel espera

`CÓDIGO - AAAA-MM-GG - P.ext`, donde `CÓDIGO` es el de la materia (ver `materie[].codice`), `AAAA-MM-GG` la fecha de la clase y `P` el número de parte. Ejemplo: `HIS101 - 2026-11-23 - 1.flac`. Extensiones: ver `inbox.estensioni_audio`. El `.json` de Eco con el mismo nombre base es facultativo.

## Si no está

Eco funciona igual. Puede ofrecer un enlace o un aviso «instala Studium» y, con el plugin ya instalado pero sin registro, el texto «configura Studium» (se escribe al terminar esa configuración).

## Compatibilidad

Los campos nuevos se añaden sin cambiar `versione_formato`: Eco debe ignorar los que no conoce. Un cambio incompatible (campo renombrado o eliminado, otro significado) sube `versione_formato`; Eco debe tratar una versión mayor que la que conoce como «Studium instalado, formato desconocido».

## Ejemplo

```json
{
  "formato": "studium-installazione",
  "versione_formato": 1,
  "aggiornato": "2026-11-24T10:15:00+01:00",
  "studium": {
    "versione": "1.5.0",
    "radice_plugin": "C:/Users/ana/.claude/plugins/cache/giraldov/studium/1.5.0",
    "comandi": {"ariel": "/studium:ariel", "sofia": "/studium:sofia", "configura": "/studium:configura"}
  },
  "sistema": "windows",
  "vault": {"percorso": "C:/Users/ana/Documents/Obsidian/Vault", "nome": "Vault",
            "parametri": "C:/Users/ana/Documents/Obsidian/Vault/3 - Estructura/Parametri.md"},
  "vaults": [
    {"percorso": "C:/Users/ana/Documents/Obsidian/Vault", "nome": "Vault",
     "parametri": "C:/Users/ana/Documents/Obsidian/Vault/3 - Estructura/Parametri.md",
     "ultimo_uso": "2026-11-24T10:15:00+01:00"}
  ],
  "inbox": {
    "percorso": "C:/Users/ana/Documents/Obsidian/Vault/0 - Inbox",
    "nome_audio": "CÓDIGO - AAAA-MM-GG - P",
    "esempio": "HIS101 - 2026-11-23 - 1.flac",
    "estensioni_audio": ["mp3", "flac", "wav", "m4a", "ogg", "aac"],
    "json_eco": "facoltativo"
  },
  "lingue": {"materiale": "it", "utente": "es", "lezioni": "it", "disponibili": ["it", "es", "en"]},
  "fuso": "Europe/Rome",
  "materie": [{"codice": "HIS101", "nome": "Storia della Chiesa 1", "cartella": "HIS101 - Storia della Chiesa 1", "lingua": false, "privata": false}],
  "calendario": {"configurato": true, "nome": "Clases", "id": "…@group.calendar.google.com"},
  "notion": {"attivo": true, "configurato": true},
  "ultima_verifica": "2026-11-22 · tutto ✔ · prova Notion: sì ✔"
}
```

(En el archivo real, `calendario.id` es el ID del calendario de Google; no es un secreto, pero tampoco hace falta para dejar audios.)
