#!/usr/bin/env python3
"""Replay BNS Kazakhstan transport releases through the compact packet decision."""

from __future__ import annotations

import argparse
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from hashlib import sha256
from html.parser import HTMLParser
from io import BytesIO
import json
from pathlib import Path
import posixpath
import re
import sys
from urllib.parse import urljoin
import xml.etree.ElementTree as ET
from zipfile import BadZipFile, ZipFile

STUDY = Path(__file__).resolve().parent
sys.path.insert(0, str(STUDY.parents[2]))
from scripts.check_compact_packet import COMPARISON_FIELDS, decide_document

PUBLISHER = "Bureau of National Statistics of Kazakhstan"
SITE = "https://stat.gov.kz"
PUBLICATIONS = "/ru/industries/businessstatistics/stat-transport/publications/"
APPENDIX = "/api/iblock/element/{}/file/ru/"
EDITIONS = {
    "feb": ("281424", "281427"),
    "jun": ("347696", "347699"),
    "sep": ("352901", "352904"),
    "oct": ("355050", "355053"),
}
CROSS_PERIOD_CASES = (("different-period", "feb", "oct"), ("jun-sep-different-period", "jun", "sep"))
COUNTRY = "Республика Казахстан"
BOOK_TITLE = "Основные показатели работы транспорта в Республике Казахстан"
MONTHS = "январь февраль март апрель май июнь июль август сентябрь октябрь ноябрь декабрь".split()
PERIOD = r"(январь)[-–—]([а-яё]+) (20\d{2})\s*(?:года|г\.?)"
NUMBER = r"(\d+(?:[.,]\d+)?)"
SIZE = {"тыс.": 1_000, "млн.": 1_000_000, "млрд.": 1_000_000_000}
MEASURES = {
    "freight": ("tonne", "тонн", "4.", "Перевозки грузов всеми видами транспорта"),
    "turnover": ("tonne-km", "т-км", "5.", "Грузооборот всех видов транспорта"),
}
SHEET_NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
REL_ID = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"


def unique(items, context):
    values = list(items)
    if len(values) != 1:
        raise ValueError(f"{context}: expected one match, found {len(values)}")
    return values[0]


def require(condition, context):
    if not condition:
        raise ValueError(context)


def clean(text):
    return " ".join(text.split())


def period_from(text):
    match = unique(re.finditer(PERIOD, text.casefold()), f"reporting period in {text}")
    start, end, year = match.groups()
    return f"{year}-{MONTHS.index(start) + 1:02d}/{year}-{MONTHS.index(end) + 1:02d}"


def published_on(text):
    match = unique(re.finditer(r"Дата опубликования:\s*(\d{2}\.\d{2}\.\d{4})", text), text)
    return datetime.strptime(match[1], "%d.%m.%Y").date().isoformat()


def observation(measure, period, value, scale, original_label, locator):
    return {
        "measure": measure, "unit": MEASURES[measure][0], "scope": COUNTRY, "period": period,
        "displayed_value": str(value), "scale": SIZE[scale], "original_label": original_label,
        "locator": locator,
    }


class PublicationHTML(HTMLParser):
    BANNER = "banner-breadcrumbs-info__title"
    DATE = "banner-breadcrumbs-item__text"
    CARD = "info-number-item__desc"

    def __init__(self, html):
        super().__init__()
        self.depth = 0
        self.active = None
        self.fields = {field: [] for field in (self.BANNER, self.DATE, self.CARD)}
        self.links = []
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "div":
            self.depth += 1
            for name in attrs.get("class", "").split():
                if name in self.fields:
                    require(self.active is None, f"nested BNS field {name}")
                    self.active = (self.depth, name, [])
        if tag == "a" and attrs.get("href"):
            self.links.append(urljoin(SITE, attrs["href"]))

    def handle_endtag(self, tag):
        if tag != "div":
            return
        if self.active and self.depth == self.active[0]:
            _, name, parts = self.active
            self.fields[name].append(clean("".join(parts)))
            self.active = None
        self.depth -= 1

    def handle_data(self, data):
        if self.active:
            self.active[2].append(data)

    def read(self, appendix_url):
        require(appendix_url in self.links, "release does not link to the designated workbook")
        title = unique(self.fields[self.BANNER], "publication heading")
        require(title.startswith("Транспорт в Республике Казахстан ("), "unexpected publication scope")
        period = period_from(title)
        date = published_on(unique((d for d in self.fields[self.DATE] if d.startswith("Дата опубликования:")),
                                   "publication date"))
        patterns = {
            "freight": rf"За {PERIOD} транспортом (?:республики|Республики Казахстан) перевезено {NUMBER} (млн\.|млрд\.) тонн грузов(?=\W|$)",
            "turnover": rf"Грузооборот за этот период составил {NUMBER} (млн\.|млрд\.) т-км(?=\W|$)",
        }
        rows = {}
        for measure, pattern in patterns.items():
            index, match = unique(
                ((index, found) for index, card in enumerate(self.fields[self.CARD], 1)
                 if (found := re.match(pattern, card, re.IGNORECASE))), f"HTML {measure} card")
            if measure == "freight":
                require(period_from(match[0]) == period, "freight card period differs from heading")
            value, scale = match.groups()[-2:]
            row = observation(
                measure, period, Decimal(value.replace(",", ".")), scale.casefold(), f"{scale} {MEASURES[measure][1]}",
                {"heading_class": self.BANNER, "card_class": self.CARD, "card_index": index},
            )
            row["original_number"] = value
            rows[measure] = row
        require(rows["turnover"]["locator"]["card_index"] == rows["freight"]["locator"]["card_index"] + 1,
                "turnover card does not immediately follow the period-bearing freight card")
        return title, date, rows, {"title_class": self.BANNER, "publication_date_class": self.DATE}


class Workbook:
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
            require(address not in cells, f"{name}!{address}: duplicate cell")
            require(cell.find(SHEET_NS + "f") is None, f"{name}!{address}: formula cell")
            value = cell.findtext(SHEET_NS + "v")
            kind = cell.get("t", "n")
            if kind == "s":
                cells[address] = clean(self.strings[int(value)])
            elif kind == "inlineStr":
                cells[address] = clean(self.rich_text(cell))
            elif kind == "n" and value is not None:
                cells[address] = Decimal(value)
        if addresses is not None:
            missing = set(addresses) - cells.keys()
            require(not missing, f"{name}: missing required cells {', '.join(sorted(missing))}")
        return cells

    def read(self):
        cover = self.cells("Обложка")
        title_cell = unique((cell for cell, text in cover.items() if text == BOOK_TITLE), "workbook title")
        date_cell = unique((cell for cell, text in cover.items() if text.startswith("Дата опубликования:")),
                           "workbook publication date")
        period_cell = unique((cell for cell, text in cover.items() if re.fullmatch(PERIOD, text.casefold())),
                             "workbook cover period")
        reported_period = period_from(cover[period_cell])
        reporting_year = reported_period[:4]
        rows = {}
        for measure, (_, unit, name, label) in MEASURES.items():
            cells = self.cells(name, ("A1", "I2", "B3", "D4", "A5", "D5"))
            title = cells["A1"]
            require(title.startswith(f"{name} {label} за "), f"{name}!A1: unexpected measure")
            period = period_from(title)
            require(period == reported_period, f"{name}!A1: period differs from cover")
            require(cells["B3"] == f"Фактический объем в {reporting_year}г."
                    and cells["D4"] == "период с начала года", f"{name}: unrecognized current-period column")
            require(cells["A5"] == COUNTRY, f"{name}!A5: national total is missing")
            scale = unique((s for s in SIZE if cells["I2"] == f"{s} {unit}"), f"{name}!I2: workbook unit")
            value = cells["D5"]
            require(isinstance(value, Decimal) and value.is_finite() and value >= 0,
                    f"{name}!D5: expected a finite nonnegative number")
            rows[measure] = observation(
                measure, period, value, scale, cells["I2"],
                {"sheet": name, "measure_and_period": "A1", "unit": "I2", "year": "B3",
                 "year_to_date": "D4", "scope": "A5", "value": "D5"},
            )
        return cover[title_cell], published_on(cover[date_cell]), rows, {
            "sheet": "Обложка", "title": title_cell, "published_on": date_cell, "period": period_cell,
        }


def source_record(raw, kind, url, extracted):
    title, date, observations, metadata_locator = extracted
    return {
        "title": title, "published_on": date, "publisher": PUBLISHER, "language": "ru",
        "source_type": "primary", "format": kind, "url": url,
        "sha256": sha256(raw).hexdigest(), "metadata_locator": metadata_locator,
        "observations": observations,
    }


def extract_edition(directory, edition):
    publication, workbook = EDITIONS[edition]
    html_url = f"{SITE}{PUBLICATIONS}{publication}/"
    xlsx_url = SITE + APPENDIX.format(workbook)
    html_path, xlsx_path = (directory / f"{edition}.{suffix}" for suffix in ("html", "xlsx"))
    html = html_path.read_bytes()
    xlsx = xlsx_path.read_bytes()
    with ZipFile(BytesIO(xlsx)) as archive:
        workbook_fields = Workbook(archive).read()
    return {
        "html": source_record(html, "html", html_url, PublicationHTML(html.decode()).read(xlsx_url)),
        "xlsx": source_record(xlsx, "xlsx", xlsx_url, workbook_fields),
    }


def decision(left, right):
    sources = []
    annotations = []
    for source_id, row in (left, right):
        sources.append({"source_id": source_id,
                        "text": f"{row['displayed_value']} {row['original_label']}"})
        annotations.append({"source_id": source_id, **{field: row[field] for field in COMPARISON_FIELDS}})
    packet = {"evidence_mode": "live-source-backed", "sources": sources,
              "document_check": {"kind": "comparison", "rows": annotations}}
    result = decide_document(packet)
    return {field: result[field] for field in ("status", "reason", "different_fields")}


def compare_figures(html, workbook):
    display = Decimal(html["displayed_value"])
    converted = Decimal(workbook["displayed_value"]) * workbook["scale"] / html["scale"]
    rounded = converted.quantize(Decimal(1).scaleb(display.as_tuple().exponent), rounding=ROUND_HALF_UP)
    return {"workbook_in_html_scale": str(converted), "rounded_to_html_precision": str(rounded),
            "agrees_at_html_precision": rounded == display}


def evaluate(receipts):
    def lookup(edition, kind, measure):
        return f"src-{edition}-{kind}-{measure}", receipts[edition][kind]["observations"][measure]

    cases = {}
    for edition in receipts:
        for measure in MEASURES:
            html, workbook = lookup(edition, "html", measure), lookup(edition, "xlsx", measure)
            result = decision(html, workbook)
            if result["status"] == "SUPPORTED":
                result.update(compare_figures(html[1], workbook[1]))
            cases[f"{edition}-{measure}"] = result
        cases[f"{edition}-different-measure"] = decision(
            lookup(edition, "html", "freight"), lookup(edition, "xlsx", "turnover"))
    for case, earlier, later in CROSS_PERIOD_CASES:
        if earlier in receipts and later in receipts:
            cases[case] = decision(lookup(earlier, "html", "freight"), lookup(later, "xlsx", "freight"))
    return cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-dir", type=Path, help="re-extract from HTML and XLSX originals")
    parser.add_argument("--edition", choices=EDITIONS, help="run a single edition from the originals")
    args = parser.parse_args()
    if args.edition and not args.raw_dir:
        parser.error("--edition requires --raw-dir")
    try:
        if args.raw_dir:
            editions = (args.edition,) if args.edition else EDITIONS
            receipts = {edition: extract_edition(args.raw_dir, edition) for edition in editions}
        else:
            receipts = json.loads((STUDY / "source-records.json").read_text(encoding="utf-8"))
        report = {"cases": evaluate(receipts)}
        if args.raw_dir:
            report["sources"] = receipts
        print(json.dumps(report, ensure_ascii=False, indent=2))
    except (OSError, ValueError, KeyError, IndexError, ArithmeticError, ET.ParseError, BadZipFile) as exc:
        parser.exit(1, f"BNS transport replay: {exc}\n")


if __name__ == "__main__":
    main()
