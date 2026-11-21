"""
Convierte en lote todos los documentos de una carpeta a Markdown (.md) usando MarkItDown.
Versión 2: añade un índice de clasificación y una detección de OCR más fina.

Uso:
    python convertir_carpeta.py CARPETA_ENTRADA CARPETA_SALIDA [opciones]

Ejemplos:
    python convertir_carpeta.py "D:\\Documentos\\PDFs" "D:\\Documentos\\Markdown"
    python convertir_carpeta.py entrada salida --solo pdf docx --forzar
    python convertir_carpeta.py entrada salida --vigilar 30
    python convertir_carpeta.py entrada salida --indice          # + _indice.json y _indice.md

- Recorre subcarpetas y replica la misma estructura en la carpeta de salida.
- Salta archivos ya convertidos que no han cambiado (a menos que se use --forzar).
- Los errores se registran en CARPETA_SALIDA/_errores.log sin detener el proceso.
- Aviso de OCR en dos niveles:
    VACÍO  -> 0 caracteres: PDF escaneado, necesita OCR (Adobe Acrobat).
    OCR?   -> muy poco texto por página (p. ej. solo cabeceras o números de página):
              probablemente escaneado con una capa de texto mínima; revisar.
- Con --indice escribe en la salida:
    _indice.json  (para uso automático)  y  _indice.md (legible)
  con, por archivo: páginas, caracteres, caracteres/página, estado, metadatos
  (título, autor, programa, fecha de creación/modificación) y las primeras líneas
  de texto, para identificar rápidamente de qué trata y a qué clase corresponde.
  El índice es acumulativo: conserva lo anterior, incorpora los .md movidos a mano
  a la carpeta de salida (misma ruta relativa) y elimina lo que ya no existe.
"""

import argparse
import json
import re
import sys
import time
import zipfile
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

# Extensiones que MarkItDown sabe convertir (con las dependencias instaladas)
EXTENSIONES_SOPORTADAS = {
    ".pdf", ".docx", ".pptx", ".xlsx", ".xls", ".msg",
    ".html", ".htm", ".csv", ".json", ".xml", ".txt",
    ".epub", ".ipynb", ".zip", ".rss", ".atom",
}

# Umbral de caracteres por página por debajo del cual un PDF se marca "OCR?"
UMBRAL_CHARS_PAGINA = 150
# Líneas de vista previa que se guardan en el índice
LINEAS_VISTA_PREVIA = 12

_conversor = None


# ---------------------------------------------------------------- metadatos
def _fecha_pdf(valor) -> str | None:
    """Convierte 'D:20261019191732Z' en '2026-10-19 19:17'."""
    if not valor:
        return None
    if isinstance(valor, bytes):
        valor = valor.decode("latin-1", "ignore")
    m = re.match(r"D?:?(\d{4})(\d{2})?(\d{2})?(\d{2})?(\d{2})?", str(valor))
    if not m:
        return str(valor)
    a, mes, d, h, mi = (x or "00" for x in m.groups())
    return f"{a}-{mes}-{d} {h}:{mi}"


def _texto_pdf(valor) -> str | None:
    if valor is None:
        return None
    if isinstance(valor, bytes):
        # UTF-16 solo si lleva BOM (FE FF / FF FE); si no, PDFDocEncoding ≈ latin-1
        if valor[:2] in (b"\xfe\xff", b"\xff\xfe"):
            return valor.decode("utf-16", "ignore").strip("\x00 ") or None
        for codec in ("utf-8", "latin-1"):
            try:
                return valor.decode(codec).strip("\x00 ") or None
            except UnicodeDecodeError:
                continue
    return str(valor).strip() or None


def metadatos_pdf(ruta: Path) -> dict:
    """Páginas y metadatos de un PDF con pdfminer (ya instalado con MarkItDown)."""
    try:
        from pdfminer.pdfdocument import PDFDocument
        from pdfminer.pdfpage import PDFPage
        from pdfminer.pdfparser import PDFParser
        from pdfminer.pdftypes import resolve1

        with ruta.open("rb") as f:
            doc = PDFDocument(PDFParser(f))
            info = resolve1(doc.info[0]) if doc.info else {}
            info = {k: resolve1(v) for k, v in info.items()}
            paginas = sum(1 for _ in PDFPage.create_pages(doc))
        return {
            "paginas": paginas,
            "titulo": _texto_pdf(info.get("Title")),
            "autor": _texto_pdf(info.get("Author")),
            "programa": _texto_pdf(info.get("Creator")) or _texto_pdf(info.get("Producer")),
            "creado": _fecha_pdf(info.get("CreationDate")),
            "modificado": _fecha_pdf(info.get("ModDate")),
        }
    except Exception as e:  # metadatos opcionales: nunca bloquean la conversión
        return {"aviso_metadatos": f"{type(e).__name__}: {e}"}


def metadatos_office(ruta: Path) -> dict:
    """docx/pptx/xlsx: lee docProps/core.xml y app.xml (solo biblioteca estándar)."""
    datos = {}
    try:
        with zipfile.ZipFile(ruta) as z:
            nombres = set(z.namelist())
            if "docProps/core.xml" in nombres:
                core = z.read("docProps/core.xml").decode("utf-8", "ignore")
                for clave, etiqueta in (("titulo", "dc:title"), ("autor", "dc:creator"),
                                        ("creado", "dcterms:created"),
                                        ("modificado", "dcterms:modified")):
                    m = re.search(rf"<{etiqueta}[^>]*>(.*?)</{etiqueta}>", core, re.S)
                    if m and m.group(1).strip():
                        datos[clave] = m.group(1).strip().replace("T", " ").rstrip("Z")[:16]
            if "docProps/app.xml" in nombres:
                app = z.read("docProps/app.xml").decode("utf-8", "ignore")
                for clave, etiqueta in (("paginas", "Pages"), ("paginas", "Slides"),
                                        ("programa", "Application")):
                    m = re.search(rf"<{etiqueta}>(.*?)</{etiqueta}>", app)
                    if m and clave not in datos:
                        datos[clave] = int(m.group(1)) if m.group(1).isdigit() else m.group(1)
    except Exception as e:
        datos["aviso_metadatos"] = f"{type(e).__name__}: {e}"
    return datos


def metadatos(ruta: Path) -> dict:
    ext = ruta.suffix.lower()
    if ext == ".pdf":
        return metadatos_pdf(ruta)
    if ext in {".docx", ".pptx", ".xlsx"}:
        return metadatos_office(ruta)
    return {}


def vista_previa(texto: str) -> list[str]:
    """Primeras líneas con contenido real (sin separadores de tablas)."""
    lineas = []
    for linea in texto.splitlines():
        limpia = re.sub(r"[|\-\s]+", " ", linea).strip()
        if len(limpia) >= 3:
            lineas.append(limpia[:160])
        if len(lineas) >= LINEAS_VISTA_PREVIA:
            break
    return lineas


# ---------------------------------------------------------------- conversión
def _convertir(origen: str, destino: str) -> dict:
    """Convierte un archivo y devuelve un registro para el índice."""
    global _conversor
    if _conversor is None:
        from markitdown import MarkItDown

        _conversor = MarkItDown()
    ruta = Path(origen)
    registro = {"archivo": origen, "salida": destino, "extension": ruta.suffix.lower(),
                "bytes": ruta.stat().st_size,
                "mtime": datetime.fromtimestamp(ruta.stat().st_mtime).strftime("%Y-%m-%d %H:%M")}
    registro.update(metadatos(ruta))
    try:
        texto = _conversor.convert(origen).markdown or ""
        destino_path = Path(destino)
        destino_path.parent.mkdir(parents=True, exist_ok=True)
        destino_path.write_text(texto, encoding="utf-8")
    except Exception as e:
        registro.update(estado="ERROR", error=f"{type(e).__name__}: {e}", caracteres=0)
        return registro

    caracteres = len(texto.strip())
    registro["caracteres"] = caracteres
    paginas = registro.get("paginas")
    if isinstance(paginas, int) and paginas > 0:
        registro["caracteres_por_pagina"] = round(caracteres / paginas)

    if caracteres == 0:
        registro["estado"] = "VACÍO"
    elif (registro["extension"] == ".pdf"
          and registro.get("caracteres_por_pagina", UMBRAL_CHARS_PAGINA) < UMBRAL_CHARS_PAGINA):
        registro["estado"] = "OCR?"
    else:
        registro["estado"] = "OK"
    registro["vista_previa"] = vista_previa(texto)
    return registro


def buscar_archivos(entrada: Path, salida: Path, extensiones: set[str], forzar: bool):
    """Devuelve la lista de (origen, destino) que hay que convertir."""
    pendientes = []
    for archivo in sorted(entrada.rglob("*")):
        if not archivo.is_file():
            continue
        # Ignora archivos temporales de Office (~$doc.docx) y ocultos
        if archivo.name.startswith(("~$", ".")):
            continue
        if archivo.suffix.lower() not in extensiones:
            continue
        # No reprocesar lo que ya está dentro de la carpeta de salida
        if salida == archivo or salida in archivo.parents:
            continue
        # Ignora el entorno virtual y la carpeta del propio script
        if any(p.name in {".venv", "Markitdown"} for p in archivo.parents):
            continue

        relativo = archivo.relative_to(entrada)
        # No entra en carpetas ocultas (.md_cache, .obsidian…) ni en `_to_delete/`; las transcripciones de clase
        # ya guardadas (`… - trascrizione…`) no son material: no se convierten (2026-11-21)
        if any(p.startswith(".") or p == "_to_delete" for p in relativo.parts[:-1]):
            continue
        if "trascrizione" in archivo.name.lower():
            continue
        # Se conserva la extensión original en el nombre para evitar choques
        # (ej. informe.pdf e informe.docx -> informe.pdf.md e informe.docx.md)
        destino = salida / relativo.parent / (archivo.name + ".md")

        if not forzar and destino.exists() and destino.stat().st_mtime >= archivo.stat().st_mtime:
            continue
        pendientes.append((archivo, destino))
    return pendientes


def _registro_desde_md(origen: Path, destino: Path) -> dict:
    """Entrada de índice para un archivo ya convertido (sin reconvertirlo)."""
    texto = destino.read_text(encoding="utf-8", errors="ignore")
    r = {"archivo": str(origen), "salida": str(destino), "extension": origen.suffix.lower(),
         "bytes": origen.stat().st_size,
         "mtime": datetime.fromtimestamp(origen.stat().st_mtime).strftime("%Y-%m-%d %H:%M")}
    r.update(metadatos(origen))
    r["caracteres"] = len(texto.strip())
    if isinstance(r.get("paginas"), int) and r["paginas"] > 0:
        r["caracteres_por_pagina"] = round(r["caracteres"] / r["paginas"])
    if r["caracteres"] == 0:
        r["estado"] = "VACÍO"
    elif r["extension"] == ".pdf" and r.get("caracteres_por_pagina", UMBRAL_CHARS_PAGINA) < UMBRAL_CHARS_PAGINA:
        r["estado"] = "OCR?"
    else:
        r["estado"] = "OK"
    r["vista_previa"] = vista_previa(texto)
    return r


def escribir_indice(salida: Path, entrada: Path, registros: list[dict], extensiones: set[str]) -> None:
    """Índice ACUMULATIVO: conserva las entradas anteriores, añade/actualiza las nuevas,
    incorpora .md ya presentes (p. ej. movidos desde el Inbox) y quita los originales que
    ya no existen. Las claves son rutas relativas a la carpeta de entrada."""
    indice_json = salida / "_indice.json"
    previos = {}
    if indice_json.exists():
        try:
            for r in json.loads(indice_json.read_text(encoding="utf-8")).get("archivos", []):
                if r.get("rel"):
                    previos[r["rel"]] = r
        except Exception:
            previos = {}
    for r in registros:
        r["rel"] = Path(r["archivo"]).relative_to(entrada).as_posix()
        previos[r["rel"]] = r
    # Originales presentes con .md al día pero sin entrada en el índice
    for origen in entrada.rglob("*"):
        if (not origen.is_file() or origen.name.startswith(("~$", "."))
                or origen.suffix.lower() not in extensiones
                or salida in origen.parents
                or any(p.name in {".venv", "Markitdown"} for p in origen.parents)):
            continue
        rel = origen.relative_to(entrada).as_posix()
        destino = salida / (rel + ".md")
        if rel not in previos and destino.exists():
            r = _registro_desde_md(origen, destino)
            r["rel"] = rel
            previos[rel] = r
    # Quitar entradas cuyo original ya no existe
    actuales = {rel: r for rel, r in previos.items() if (entrada / rel).exists()}
    registros = [actuales[k] for k in sorted(actuales)]
    salida.mkdir(parents=True, exist_ok=True)
    indice_json.write_text(
        json.dumps({"entrada": str(entrada), "generado": datetime.now().isoformat(timespec="seconds"),
                    "archivos": registros}, ensure_ascii=False, indent=2),
        encoding="utf-8")
    lineas = [f"# Índice de conversión — {datetime.now():%Y-%m-%d %H:%M}", ""]
    for r in registros:
        datos = ", ".join(f"{k}: {r[k]}" for k in
                          ("paginas", "caracteres", "caracteres_por_pagina", "titulo",
                           "autor", "programa", "creado", "modificado") if r.get(k))
        lineas += [f"## {r['rel']} — {r['estado']}", datos or "(sin metadatos)", ""]
        if r.get("error"):
            lineas += [f"Error: {r['error']}", ""]
        for v in r.get("vista_previa", []):
            lineas.append(f"> {v}")
        lineas.append("")
    (salida / "_indice.md").write_text("\n".join(lineas), encoding="utf-8")


def procesar(entrada: Path, salida: Path, extensiones: set[str], forzar: bool, hilos: int,
             indice: bool) -> int:
    pendientes = buscar_archivos(entrada, salida, extensiones, forzar)
    if not pendientes:
        print("No hay archivos nuevos o modificados para convertir.")
        if indice:
            escribir_indice(salida, entrada, [], extensiones)
            print(f"Índice actualizado en: {salida / '_indice.md'}")
        return 0

    total = len(pendientes)
    print(f"Convirtiendo {total} archivo(s) con {hilos} proceso(s)...\n")
    salida.mkdir(parents=True, exist_ok=True)
    registros = []
    inicio = time.time()

    with ProcessPoolExecutor(max_workers=hilos) as ejecutor:
        futuros = [ejecutor.submit(_convertir, str(o), str(d)) for o, d in pendientes]
        for i, futuro in enumerate(as_completed(futuros), 1):
            r = futuro.result()
            registros.append(r)
            nombre = Path(r["archivo"]).relative_to(entrada)
            if r["estado"] == "ERROR":
                print(f"[{i}/{total}] ERROR  {nombre} -> {r['error']}")
            elif r["estado"] == "VACÍO":
                print(f"[{i}/{total}] VACÍO  {nombre} (¿PDF escaneado? no tiene texto extraíble)")
            elif r["estado"] == "OCR?":
                print(f"[{i}/{total}] OCR?   {nombre} ({r['caracteres']:,} caracteres, "
                      f"{r.get('caracteres_por_pagina')} por página: ¿escaneado con poco texto?)")
            else:
                print(f"[{i}/{total}] OK     {nombre} ({r['caracteres']:,} caracteres)")

    errores = [r for r in registros if r["estado"] == "ERROR"]
    vacios = [r for r in registros if r["estado"] == "VACÍO"]
    dudosos = [r for r in registros if r["estado"] == "OCR?"]

    if errores:
        with (salida / "_errores.log").open("a", encoding="utf-8") as f:
            f.write(f"\n=== {datetime.now():%Y-%m-%d %H:%M:%S} ===\n")
            for r in errores:
                f.write(f"{r['archivo']}\n    {r['error']}\n")
    if indice:
        escribir_indice(salida, entrada, registros, extensiones)

    print(
        f"\nListo en {time.time() - inicio:.1f}s: "
        f"{total - len(errores)} convertidos, {len(errores)} con error, "
        f"{len(vacios)} vacíos, {len(dudosos)} con posible necesidad de OCR."
    )
    if vacios or dudosos:
        print(
            "Los archivos VACÍO u OCR? suelen ser PDFs escaneados (imágenes): pásalos por el OCR de "
            "Adobe Acrobat (Herramientas > Escanear y OCR > Reconocer texto) y vuelve a ejecutar."
        )
    if errores:
        print(f"Detalle de errores en: {salida / '_errores.log'}")
    if indice:
        print(f"Índice en: {salida / '_indice.md'}")
    return len(errores)


def main():
    parser = argparse.ArgumentParser(
        description="Convierte todos los documentos de una carpeta a Markdown con MarkItDown."
    )
    parser.add_argument("entrada", type=Path, nargs="?", help="Carpeta con los documentos originales")
    parser.add_argument("salida", type=Path, nargs="?", help="Carpeta donde se guardarán los .md")
    parser.add_argument("--solo", nargs="+", metavar="EXT",
                        help="Convertir solo estas extensiones (ej: --solo pdf docx)")
    parser.add_argument("--forzar", action="store_true",
                        help="Reconvertir todo aunque el .md ya exista y esté al día")
    parser.add_argument("--hilos", type=int, default=4,
                        help="Número de archivos a convertir en paralelo (por defecto 4)")
    parser.add_argument("--vigilar", type=int, metavar="SEGUNDOS",
                        help="Quedarse vigilando la carpeta y convertir lo nuevo cada N segundos")
    parser.add_argument("--indice", action="store_true",
                        help="Escribir _indice.json y _indice.md (metadatos, estado y vista previa)")
    args = parser.parse_args()

    # Sin carpetas en la línea de comandos (ej. doble clic en el .bat): preguntar
    if args.entrada is None:
        args.entrada = Path(input("Carpeta de entrada: ").strip().strip('"'))
    if args.salida is None:
        args.salida = Path(input("Carpeta de salida: ").strip().strip('"'))

    entrada = args.entrada.resolve()
    salida = args.salida.resolve()
    if not entrada.is_dir():
        sys.exit(f"La carpeta de entrada no existe: {entrada}")

    extensiones = (
        {"." + e.lower().lstrip(".") for e in args.solo} if args.solo else EXTENSIONES_SOPORTADAS
    )

    print(f"Entrada: {entrada}\nSalida:  {salida}\n")
    errores = procesar(entrada, salida, extensiones, args.forzar, args.hilos, args.indice)

    if args.vigilar:
        print(f"\nVigilando la carpeta cada {args.vigilar}s (Ctrl+C para salir)...")
        try:
            while True:
                time.sleep(args.vigilar)
                if buscar_archivos(entrada, salida, extensiones, False):
                    print(f"\n--- {datetime.now():%H:%M:%S} cambios detectados ---")
                    procesar(entrada, salida, extensiones, False, args.hilos, args.indice)
        except KeyboardInterrupt:
            print("\nVigilancia detenida.")
    else:
        sys.exit(1 if errores else 0)


if __name__ == "__main__":
    main()
