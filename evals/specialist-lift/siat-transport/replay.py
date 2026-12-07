#!/usr/bin/env python3
"""Compare the Uzbek SIAT road freight tables in HTML and XLSX."""

from __future__ import annotations

import argparse
from datetime import date
from decimal import Decimal
from hashlib import sha256
from html.parser import HTMLParser
from io import BytesIO
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit
from xml.etree.ElementTree import ParseError
from zipfile import BadZipFile, ZipFile

STUDY = Path(__file__).resolve().parent
sys.path.insert(0, str(STUDY.parents[2]))
sys.path.insert(0, str(STUDY.parent / "tools"))
from scripts.check_compact_packet import COMPARISON_FIELDS, decide_document
from xlsx_cells import WorkbookCells

PUBLISHER = "National Statistics Committee of the Republic of Uzbekistan"
DATASETS = {
    "3249": ("1.06.01.0041", "Объем перевезенных грузов автомобильным транспортом (квартальная)",
             "road freight mass", "млн.т", "million tonnes", "1793766315888162156"),
    "3269": ("1.06.01.0057", "Объем грузооборота автомобильного транспорта (квартальная)",
             "road freight turnover", "млн.т-км", "million tonne-km", "1793858601124736766"),
}
COUNTRY = "Республика Узбекистан"
REGION = "Республика Каракалпакстан"
QUARTER = "2026-Q1"
LATER = "2026-Q2"
INDICATOR = "Идентификационный номер индикатора (код)"
TITLE = "Имя индикатора"
UNIT = "Единица измерения"
FREQUENCY = "Периодичность"
FIRST = "Дата первой публикации"
MODIFIED = "Дата последнего изменения"
DATA_SHEET = "Ma'lumot"
META_SHEET = "Metama'lumot"


def require(condition, context):
    if not condition:
        raise ValueError(context)


def exactly_one(values, context):
    matches = list(values)
    require(len(matches) == 1, f"{context}: expected one value, found {len(matches)}")
    return matches[0]


def observation(dataset, original_unit, scope, period, token, locator):
    _, _, measure, expected_unit, unit, _ = DATASETS[dataset]
    require("".join(original_unit.split()) == expected_unit, f"{dataset}: unexpected unit {original_unit}")
    if isinstance(token, str):
        require(re.fullmatch(r"\d+(?:[.,]\d+)?", token), f"{dataset}: invalid number {token}")
        value = Decimal(token.replace(",", "."))
    else:
        value = token
    require(isinstance(value, Decimal) and value.is_finite() and value >= 0, f"{dataset}: invalid quantity")
    return {"measure": measure, "unit": unit, "original_unit": original_unit, "scope": scope,
            "period": f"SIAT {period}", "period_label": period, "value": str(value),
            "original_number": str(token), "locator": locator}


class SeriesHTML(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.fields = {"h1": [], "meta-line": [], "caption": [], "dt": [], "dd": []}
        self.rows = []
        self.links = []
        self.capture = None
        self.feed(source)
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "tr":
            self.rows.append([])
        if tag == "a" and "href" in attrs:
            self.links.append(urlsplit(attrs["href"]))
        field = "meta-line" if tag == "p" and attrs.get("class") == "meta-line" else tag
        if field in self.fields or tag in ("th", "td"):
            require(self.capture is None, f"nested SIAT field {field}")
            self.capture = (tag, field, [])

    def handle_endtag(self, tag):
        if self.capture is None or tag != self.capture[0]:
            return
        _, field, parts = self.capture
        elements = self.rows[-1] if field in ("th", "td") else self.fields[field]
        elements.append(" ".join("".join(parts).split()))
        self.capture = None

    def handle_data(self, data):
        if self.capture is not None:
            self.capture[2].append(data)

    def read(self, dataset):
        indicator, title, *_ = DATASETS[dataset]
        require(self.fields["h1"] == [title] and self.fields["caption"] == [title],
                f"{dataset}: unexpected HTML title")
        badge = exactly_one(self.fields["meta-line"], "dataset header")
        header = re.fullmatch(r"Код: ([\d.]+) · Обновлено: (\d{4}-\d{2}-\d{2})", badge)
        require(header is not None and header[1] == indicator, f"{dataset}: unexpected header code")
        properties = self.fields["dt"]
        require(len(properties) == len(self.fields["dd"]) == len(set(properties)),
                f"{dataset}: ambiguous HTML metadata")
        metadata = dict(zip(properties, self.fields["dd"]))
        require(metadata[INDICATOR] == indicator and metadata[TITLE] == title
                and metadata[FREQUENCY] == "квартальный", f"{dataset}: unexpected HTML metadata")
        require(any(link.hostname == "api.siat.stat.uz" and link.path == f"/sdmx/{dataset}/table/download/"
                    and link.query == "download_format=xlsx" for link in self.links),
                f"{dataset}: workbook download reference missing")
        headers = exactly_one((row for row in self.rows if row and row[0] == "Разрез"), "series table header")
        column = exactly_one((i for i, label in enumerate(headers) if label == QUARTER), QUARTER)
        national = exactly_one((row for row in self.rows if row and row[0] == COUNTRY), COUNTRY)
        require(len(national) == len(headers), f"{dataset}: malformed national row")
        row = observation(dataset, metadata[UNIT], national[0], headers[column], national[column],
                          {"caption": title, "row": COUNTRY, "column": QUARTER,
                           "unit_label": UNIT, "indicator_label": INDICATOR})
        return ({"first_published": date.fromisoformat(metadata[FIRST]).isoformat(),
                 "series_header_updated": date.fromisoformat(header[2]).isoformat(),
                 "metadata_last_modified": date.fromisoformat(metadata[MODIFIED]).isoformat()},
                {"national": row})


def read_workbook(archive, dataset):
    indicator, title, *_ = DATASETS[dataset]
    workbook = WorkbookCells(archive)
    labels = {"B2": FIRST, "B3": MODIFIED, "B4": INDICATOR, "B6": MODIFIED,
              "B7": INDICATOR, "B8": TITLE, "B9": FREQUENCY, "B10": UNIT}
    values = tuple(f"F{address[1:]}" for address in labels)
    metadata = workbook.cells(META_SHEET, (*labels, *values))
    require(all(metadata[address] == label for address, label in labels.items()),
            f"{dataset}: unexpected workbook metadata headers")
    require(metadata["F4"] == metadata["F7"] == indicator and metadata["F8"] == title
            and metadata["F9"] == "квартальный", f"{dataset}: unexpected workbook indicator")
    selected = {"national": ("N", 2, QUARTER, COUNTRY, "1700")}
    if dataset == "3249":
        selected.update({"regional": ("N", 3, QUARTER, REGION, "1735"),
                         "later": ("O", 2, LATER, COUNTRY, "1700")})
    rows = {}
    addresses = {"A1", "C1"}
    for column, row_number, *_ in selected.values():
        addresses.update((f"{column}1", f"A{row_number}", f"C{row_number}", f"{column}{row_number}"))
    cells = workbook.cells(DATA_SHEET, addresses)
    require(cells["A1"] == "Code" and cells["C1"] == "Klassifikator_ru", f"{dataset}: unexpected workbook headers")
    for name, (column, row_number, period, scope, code) in selected.items():
        header, area, value = f"{column}1", f"C{row_number}", f"{column}{row_number}"
        require(cells[header] == period and cells[area] == scope and cells[f"A{row_number}"] == code,
                f"{dataset}!{value}: unexpected period or geography")
        rows[name] = observation(dataset, metadata["F10"], cells[area], cells[header], cells[value],
                                 {"sheet": DATA_SHEET, "period": header, "scope": area, "value": value,
                                  "metadata_sheet": META_SHEET, "indicator": "F4/F7", "title": "F8", "unit": "F10"})
    return ({"first_published_F2": date.fromisoformat(metadata["F2"]).isoformat(),
             "last_modified_F3": date.fromisoformat(metadata["F3"]).isoformat(),
             "last_modified_F6": date.fromisoformat(metadata["F6"]).isoformat()}, rows)


def extract(directory):
    records = {}
    for dataset, (indicator, title, *_, version) in DATASETS.items():
        resolver = f"https://api.siat.stat.uz/sdmx/{dataset}/table/download/?download_format=xlsx"
        for kind in ("html", "xlsx"):
            raw = (directory / f"{dataset}.{kind}").read_bytes()
            if kind == "html":
                dates, rows = SeriesHTML(raw.decode("utf-8")).read(dataset)
                url = f"https://siat.stat.uz/data/{dataset}/?lang=ru"
            else:
                with ZipFile(BytesIO(raw)) as archive:
                    dates, rows = read_workbook(archive, dataset)
                url = f"https://api.siat.stat.uz/media/uploads/sdmx/sdmx_data_{dataset}.xlsx?v={version}"
            records[f"{dataset}-{kind}"] = {
                "source_type": "primary", "format": kind, "language": "ru", "publisher": PUBLISHER,
                "indicator": indicator, "title": title, "url": url, "xlsx_download_endpoint": resolver,
                "sha256": sha256(raw).hexdigest(), "dates": dates, "observations": rows,
            }
    return records


CASES = (
    ("road-freight-mass", "3249", "3249", "national", ()),
    ("road-freight-turnover", "3269", "3269", "national", ()),
    ("different-measure", "3249", "3269", "national", ("measure", "unit")),
    ("different-geography", "3249", "3249", "regional", ("scope",)),
    ("different-period", "3249", "3249", "later", ("period",)),
)


def evaluate(records):
    report = {}
    for case, html, xlsx, row, expected_differences in CASES:
        refs = (f"{html}-html", f"{xlsx}-xlsx")
        records_pair = (records[refs[0]]["observations"]["national"], records[refs[1]]["observations"][row])
        sources, annotations = [], []
        for ref, record in zip(refs, records_pair):
            source_id = f"src-{ref}"
            sources.append({"source_id": source_id, "text": f"{record['original_number']} {record['original_unit']}"})
            annotations.append({"source_id": source_id, **{field: record[field] for field in COMPARISON_FIELDS}})
        result = decide_document({"evidence_mode": "live-source-backed", "sources": sources,
                                  "document_check": {"kind": "comparison", "rows": annotations}})
        supported = result["status"] == "SUPPORTED"
        require(result["status"] == ("NEEDS_RECORD" if expected_differences else "SUPPORTED")
                and tuple(result["different_fields"]) == expected_differences, f"{case}: unexpected packet decision")
        agrees = None
        if supported:
            agrees = Decimal(records_pair[0]["value"]) == Decimal(records_pair[1]["value"])
            require(agrees, f"{case}: the numeric values differ")
        report[case] = {field: result[field] for field in ("status", "reason", "different_fields")}
        report[case].update({"html": refs[0], "xlsx": refs[1], "xlsx_observation": row, "numeric_agreement": agrees})
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-dir", type=Path, help="re-extract from two HTML pages and their XLSX files")
    args = parser.parse_args()
    try:
        records = (extract(args.raw_dir) if args.raw_dir
                   else json.loads((STUDY / "source-records.json").read_text(encoding="utf-8")))
        report = {"cases": evaluate(records)}
        if args.raw_dir:
            report["sources"] = records
        print(json.dumps(report, ensure_ascii=False, indent=2))
    except (OSError, ValueError, KeyError, IndexError, ArithmeticError, ParseError, BadZipFile) as exc:
        parser.exit(1, f"SIAT transport replay: {exc}\n")


if __name__ == "__main__":
    main()
