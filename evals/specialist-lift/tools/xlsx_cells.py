"""Read explicitly selected text and numeric cells from evaluation workbooks."""

from decimal import Decimal
import posixpath
import re
import xml.etree.ElementTree as ET

SHEET_NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
REL_ID = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"


class WorkbookCells:
    def __init__(self, archive):
        self.archive = archive
        sheets = self.xml("xl/workbook.xml").iter(SHEET_NS + "sheet")
        self.sheets = {sheet.attrib["name"]: sheet.attrib[REL_ID] for sheet in sheets}
        self.targets = {rel.attrib["Id"]: rel.attrib["Target"]
                        for rel in self.xml("xl/_rels/workbook.xml.rels")}
        self.strings = []
        if "xl/sharedStrings.xml" in archive.namelist():
            self.strings = [self.rich_text(item) for item in self.xml("xl/sharedStrings.xml")]

    @staticmethod
    def rich_text(element):
        return "".join(t.text or "" for t in element.iter(SHEET_NS + "t"))

    def xml(self, path):
        return ET.fromstring(self.archive.read(path))

    def cells(self, name, addresses=None):
        target = self.targets[self.sheets[name]]
        path = posixpath.normpath(posixpath.join("xl", target)).lstrip("/")
        cells = {}
        for cell in self.xml(path).iter(SHEET_NS + "c"):
            address = cell.attrib["r"]
            if addresses is None:
                if not re.fullmatch(r"A\d+", address) or cell.get("t") not in ("s", "inlineStr"):
                    continue
            elif address not in addresses:
                continue
            if address in cells:
                raise ValueError(f"{name}!{address}: duplicate cell")
            if cell.find(SHEET_NS + "f") is not None:
                raise ValueError(f"{name}!{address}: formula cell")
            value = cell.findtext(SHEET_NS + "v")
            kind = cell.get("t", "n")
            if kind == "s":
                cells[address] = " ".join(self.strings[int(value)].split())
            elif kind == "inlineStr":
                cells[address] = " ".join(self.rich_text(cell).split())
            elif kind == "n" and value is not None:
                cells[address] = Decimal(value)
        if addresses is not None:
            missing = set(addresses) - cells.keys()
            if missing:
                raise ValueError(f"{name}: missing required cells {', '.join(sorted(missing))}")
        return cells
