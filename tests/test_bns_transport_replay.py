"""Regression coverage for the September BNS HTML decimal notation."""

from pathlib import Path
import runpy
import unittest

REPLAY = Path(__file__).resolve().parents[1] / "evals" / "specialist-lift" / "bns-transport" / "replay.py"
PublicationHTML = runpy.run_path(str(REPLAY))["PublicationHTML"]
WORKBOOK_URL = "https://stat.gov.kz/api/iblock/element/352904/file/ru/"


class BnsTransportReplayTests(unittest.TestCase):
    def test_accepts_decimal_point_and_comma_in_the_same_release(self):
        html = f"""
        <div class="banner-breadcrumbs-info__title">
          Транспорт в Республике Казахстан (январь-сентябрь 2026г.)
        </div>
        <div class="banner-breadcrumbs-item__text">Дата опубликования: 12.10.2026</div>
        <div class="info-number-item__desc">
          За январь-сентябрь 2026 года транспортом Республики Казахстан перевезено 712.1 млн. тонн грузов.
        </div>
        <div class="info-number-item__desc">Грузооборот за этот период составил 385,9 млрд. т-км.</div>
        <a href="{WORKBOOK_URL}">Workbook</a>
        """
        _, _, observations, _ = PublicationHTML(html).read(WORKBOOK_URL)

        self.assertEqual(observations["freight"]["displayed_value"], "712.1")
        self.assertEqual(observations["freight"]["original_number"], "712.1")
        self.assertEqual(observations["turnover"]["displayed_value"], "385.9")
        self.assertEqual(observations["turnover"]["original_number"], "385,9")
        with self.assertRaisesRegex(ValueError, "HTML freight card"):
            PublicationHTML(html.replace("712.1", "7.12,1")).read(WORKBOOK_URL)
