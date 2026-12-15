"""Generate an OPDS 1.2 acquisition feed from the public authorization register."""

import argparse
import csv
from datetime import date
from pathlib import Path
import re
import shutil
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1] / "catalog"
ATOM = "http://www.w3.org/2005/Atom"
DC = "http://purl.org/dc/terms/"
MEDIA_TYPE = "application/atom+xml;profile=opds-catalog;kind=acquisition"
ACQUISITION = "http://opds-spec.org/acquisition/open-access"
IMAGE = "http://opds-spec.org/image"
FORMATS = {"epub": "application/epub+zip", "pdf": "application/pdf"}
IMAGES = {"jpg": "image/jpeg", "jpeg": "image/jpeg", "png": "image/png", "webp": "image/webp"}
COLUMNS = (
    "id", "titulo", "autor", "perfil", "licenca", "licenca_url",
    "autorizado_em", "atualizado_em", "estado", "capa", "obra_url", "formato",
)

ET.register_namespace("", ATOM)
ET.register_namespace("dcterms", DC)


def add(parent, name, value=None, **attrs):
    child = ET.SubElement(parent, f"{{{ATOM}}}{name}", attrs)
    child.text = value
    return child


def https(value):
    url = urlsplit(value)
    if url.scheme != "https" or not url.hostname or url.username or url.password:
        raise ValueError(f"URL HTTPS inválida: {value}")
    return value


def timestamp(value):
    return date.fromisoformat(value).isoformat() + "T00:00:00Z"


def collect():
    rows = []
    seen = set()
    with (ROOT / "obras.csv").open(encoding="utf-8-sig", newline="") as sheet:
        reader = csv.DictReader(sheet)
        if tuple(reader.fieldnames or ()) != COLUMNS:
            raise ValueError("Cabeçalho diferente do modelo obras.csv")
        for raw in reader:
            try:
                if None in raw or any(value is None for value in raw.values()):
                    raise ValueError("número de colunas incorreto")
                row = {name: value.strip() for name, value in raw.items()}
                work_id = row["id"]
                if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", work_id) or work_id in seen:
                    raise ValueError("ID inválido ou duplicado")
                seen.add(work_id)
                if row["estado"] not in {"autorizada", "removida"}:
                    raise ValueError("estado deve ser autorizada ou removida")
                row["atualizado_em"] = timestamp(row["atualizado_em"])
                if row["estado"] == "autorizada":
                    if not all(row.values()):
                        raise ValueError("preencha todos os campos da obra autorizada")
                    for field in ("perfil", "licenca_url", "obra_url"):
                        https(row[field])
                    row["autorizado_em"] = timestamp(row["autorizado_em"])
                    if row["autorizado_em"] > row["atualizado_em"]:
                        raise ValueError("atualização anterior à autorização")
                    if row["formato"] not in FORMATS:
                        raise ValueError("formato deve ser epub ou pdf")
                    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*\.(jpg|jpeg|png|webp)", row["capa"]):
                        raise ValueError("nome de arquivo de capa inválido")
                    cover = ROOT / "covers" / row["capa"]
                    if cover.is_symlink() or not cover.is_file():
                        raise ValueError("capa deve ser um arquivo em catalog/covers")
                rows.append(row)
            except ValueError as error:
                raise ValueError(f"obras.csv, linha {reader.line_num}: {error}") from error
    return sorted(rows, key=lambda row: row["id"])


def generate(output):
    rows = collect()
    feed = ET.Element(f"{{{ATOM}}}feed")
    add(feed, "id", "urn:leitor-opds:catalogo")
    add(feed, "title", "Obras autorizadas")
    add(feed, "updated", max((row["atualizado_em"] for row in rows), default="1970-01-01T00:00:00Z"))
    add(add(feed, "author"), "name", "Leitor OPDS")
    add(feed, "link", href="index.xml", rel="self", type=MEDIA_TYPE)
    covers = set()
    for row in rows:
        if row["estado"] == "removida":
            continue
        entry = add(feed, "entry")
        add(entry, "id", f'urn:leitor-opds:obra:{row["id"]}')
        add(entry, "title", row["titulo"])
        add(entry, "updated", row["atualizado_em"])
        author = add(entry, "author")
        add(author, "name", row["autor"])
        add(author, "uri", row["perfil"])
        add(entry, "rights", row["licenca"])
        add(entry, "link", href=row["licenca_url"], rel="license")
        ET.SubElement(entry, f"{{{DC}}}dateAccepted").text = row["autorizado_em"][:10]
        add(entry, "link", href=row["obra_url"], rel=ACQUISITION, type=FORMATS[row["formato"]])
        cover = row["capa"]
        add(entry, "link", href=f"covers/{cover}", rel=IMAGE, type=IMAGES[cover.rsplit(".", 1)[1]])
        covers.add(cover)
    output.mkdir(parents=True, exist_ok=True)
    if output != ROOT.resolve():
        destination = output / "covers"
        if destination.exists():
            shutil.rmtree(destination)
        destination.mkdir()
        for cover in sorted(covers):
            shutil.copyfile(ROOT / "covers" / cover, destination / cover)
    ET.indent(feed)
    ET.ElementTree(feed).write(output / "index.xml", encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT)
    try:
        generate(parser.parse_args().output.resolve())
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
