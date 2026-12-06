"""JSON y Excel del mismo reporte histórico; XLSX generado con la biblioteca estándar."""
from datetime import datetime
from io import BytesIO
import json
import re
from xml.etree.ElementTree import Element, SubElement, tostring
from zipfile import ZipFile, ZIP_DEFLATED

from reclamos.store import LIMA

MAIN = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PACKAGE_REL = "http://schemas.openxmlformats.org/package/2006/relationships"


def report_payload(report):
    """Conserva los campos y fechas UTC de la descarga JSON existente."""
    return {"dia": report["dia"], "generado_en": report["generado_en"],
            "periodo_desde": report["periodo_desde"], "periodo_hasta": report["periodo_hasta"],
            "origen": report["origen"], **json.loads(report["resultado_json"])}


def _local(value):
    return datetime.fromisoformat(value).astimezone(LIMA).strftime("%d/%m/%Y %H:%M:%S")


def _xml(element):
    return tostring(element, encoding="utf-8", xml_declaration=True)


def _sheet(rows, *, summary=False):
    """Emite celdas numéricas o texto literal: ningún texto se convierte en fórmula."""
    root = Element("worksheet", xmlns=MAIN)
    views = SubElement(root, "sheetViews")
    view = SubElement(views, "sheetView", workbookViewId="0")
    SubElement(view, "pane", ySplit="1", topLeftCell="A2", activePane="bottomLeft", state="frozen")
    columns = SubElement(root, "cols")
    SubElement(columns, "col", min="1", max="1", width="48" if summary else "32", customWidth="1")
    SubElement(columns, "col", min="2", max="2", width="85" if summary else "30", customWidth="1")
    data = SubElement(root, "sheetData")
    for index, values in enumerate(rows, 1):
        row = SubElement(data, "row", r=str(index))
        for column, value in enumerate(values):
            address = f"{chr(65 + column)}{index}"
            cell = SubElement(row, "c", r=address, s="1" if index == 1 else "0")
            if isinstance(value, (int, float)) and not isinstance(value, bool):
                cell.set("t", "n")
                SubElement(cell, "v").text = str(value)
            else:
                cell.set("t", "inlineStr")
                text = SubElement(SubElement(cell, "is"), "t", {"{http://www.w3.org/XML/1998/namespace}space": "preserve"})
                text.text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", str(value if value is not None else ""))
    if not summary:
        SubElement(root, "autoFilter", ref=f"A1:{chr(64 + len(rows[0]))}{len(rows)}")
    return _xml(root)


def _styles():
    root = Element("styleSheet", xmlns=MAIN)
    fonts = SubElement(root, "fonts", count="2")
    for bold in (False, True):
        font = SubElement(fonts, "font")
        SubElement(font, "sz", val="11")
        SubElement(font, "name", val="Calibri")
        if bold:
            SubElement(font, "b")
            SubElement(font, "color", rgb="FFFFFFFF")
    fills = SubElement(root, "fills", count="3")
    for kind in ("none", "gray125", "solid"):
        pattern = SubElement(SubElement(fills, "fill"), "patternFill", patternType=kind)
        if kind == "solid":
            SubElement(pattern, "fgColor", rgb="FF16324F")
            SubElement(pattern, "bgColor", indexed="64")
    border = SubElement(SubElement(root, "borders", count="1"), "border")
    for side in ("left", "right", "top", "bottom", "diagonal"):
        SubElement(border, side)
    base = SubElement(root, "cellStyleXfs", count="1")
    SubElement(base, "xf", numFmtId="0", fontId="0", fillId="0", borderId="0")
    formats = SubElement(root, "cellXfs", count="2")
    for header in (False, True):
        xf = SubElement(formats, "xf", numFmtId="0", fontId="1" if header else "0",
                        fillId="2" if header else "0", borderId="0", xfId="0", applyAlignment="1")
        SubElement(xf, "alignment", vertical="top", wrapText="1")
    SubElement(SubElement(root, "cellStyles", count="1"), "cellStyle", name="Normal", xfId="0", builtinId="0")
    return _xml(root)


def report_to_excel(report):
    """Construye un XLSX con cuatro hojas usando solo los valores de la captura guardada."""
    data = report_payload(report)
    sheets = [
        ("Resumen", [("Nexo Accesorios — reporte diario", "Captura histórica"),
            ("Día de recepción", datetime.fromisoformat(data["dia"]).strftime("%d/%m/%Y")),
            ("Generado (Lima UTC-05:00)", _local(data["generado_en"])),
            ("Recepción desde, inclusive (Lima)", _local(data["periodo_desde"])),
            ("Recepción hasta, exclusivo (Lima)", _local(data["periodo_hasta"])),
            ("Origen", data["origen"]), ("Reclamos recibidos en el periodo", data["total"]),
            ("Vencidos del periodo al generar", data["vencidos"]),
            ("Vencidos de todos los días al generar", data["vencidos_globales"]),
            ("Nota", "Los estados y conteos corresponden a la captura guardada; no se recalculan al descargar.")]),
        ("Estados", [("Estado al generar", "Cantidad"), *data["estados"].items()]),
        ("Reclamos del periodo", [("Código", "Vencido al generar"),
            *[(code, "Sí" if code in data["codigos_vencidos"] else "No") for code in data["codigos"]]]),
        ("Vencidos globales", [("Código",), *[(code,) for code in data["codigos_vencidos_globales"]]]),
    ]
    workbook = Element("workbook", xmlns=MAIN)
    book_views = SubElement(workbook, "bookViews")
    SubElement(book_views, "workbookView")
    sheet_list = SubElement(workbook, "sheets")
    relations = Element("Relationships", xmlns=PACKAGE_REL)
    content = Element("Types", xmlns="http://schemas.openxmlformats.org/package/2006/content-types")
    SubElement(content, "Default", Extension="rels", ContentType="application/vnd.openxmlformats-package.relationships+xml")
    SubElement(content, "Default", Extension="xml", ContentType="application/xml")
    SubElement(content, "Override", PartName="/xl/workbook.xml", ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml")
    SubElement(content, "Override", PartName="/xl/styles.xml", ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml")
    package_relations = Element("Relationships", xmlns=PACKAGE_REL)
    SubElement(package_relations, "Relationship", Id="rId1", Type=REL + "/officeDocument", Target="xl/workbook.xml")
    output = BytesIO()
    with ZipFile(output, "w", ZIP_DEFLATED) as archive:
        for index, (name, rows) in enumerate(sheets, 1):
            SubElement(sheet_list, "sheet", name=name, sheetId=str(index), attrib={f"{{{REL}}}id": f"rId{index}"})
            SubElement(relations, "Relationship", Id=f"rId{index}", Type=REL + "/worksheet", Target=f"worksheets/sheet{index}.xml")
            SubElement(content, "Override", PartName=f"/xl/worksheets/sheet{index}.xml", ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml")
            archive.writestr(f"xl/worksheets/sheet{index}.xml", _sheet(rows, summary=index == 1))
        SubElement(relations, "Relationship", Id="rId5", Type=REL + "/styles", Target="styles.xml")
        archive.writestr("[Content_Types].xml", _xml(content))
        archive.writestr("_rels/.rels", _xml(package_relations))
        archive.writestr("xl/workbook.xml", _xml(workbook))
        archive.writestr("xl/_rels/workbook.xml.rels", _xml(relations))
        archive.writestr("xl/styles.xml", _styles())
    return output.getvalue()
