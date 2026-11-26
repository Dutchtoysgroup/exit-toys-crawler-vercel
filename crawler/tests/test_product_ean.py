"""Offline tests: de EAN van een product komt uit de JSON-LD, niet uit een doos."""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from formatters.product_formatter import ProductFormatter
from locales import get_locale_config
from parsers.product_parser import ProductParser


def pagina(algemene_ean: bool, graph: bool = True) -> str:
    """Productpagina zoals exittoys.nl hem in november 2026 opbouwt."""
    varianten = [
        {"@type": "Product", "sku": "54.10.10.00", "gtin13": "8721111204614"},
        {"@type": "Product", "sku": "54.10.10.50", "gtin13": "8721111204621"},
    ]
    if graph:
        ld = {
            "@context": "https://schema.org",
            "@graph": [
                {"@type": "WebSite"},
                {"@type": "ProductGroup", "hasVariant": varianten},
                {"@type": "Product", "sku": "54.10.10.50", "gtin13": "8721111204621"},
            ],
        }
    else:
        ld = {"@context": "https://schema.org", "@type": "Product", "sku": "54.10.10.50",
              "gtin13": "8721111204621", "name": "Monkeybar"}
    algemeen = (
        '<div class="feature"><div class="key">EAN code</div><div class="value">8721111204621</div></div>'
        if algemene_ean else ""
    )
    return f"""<html><head>
<script type="application/ld+json">{json.dumps(ld)}</script></head><body>
<div id="div_webshopproductversions" data-id="54.10.10.50" data-name="Monkeybar" data-price="799"
     data-currency="EUR" data-section="GetSet" data-group="Monkeybar"></div>
<div id="div_productchoices"><h1>EXIT GetSet monkeybar MB110 wall mount - zwart</h1></div>
<div class="content features">
  <div class="features"><div class="head"><div class="ctitle">Algemene kenmerken</div></div><div class="items">
    <div class="feature"><div class="key">Artikelnummer</div><div class="value">54.10.10.50</div></div>
    {algemeen}
    <div class="feature"><div class="key">Productgroep</div><div class="value">Monkeybar</div></div>
  </div></div>
  <div class="features"><div class="head"><div class="ctitle">Verpakkingsinformatie</div></div><div class="items">
    <div class="ctitle">Doos 1</div>
    <div class="feature"><div class="key">EAN code</div><div class="value">8721111204607</div></div>
  </div></div>
</div></body></html>"""


def eerste_ean_regel(content: str) -> str:
    """Zoals PM (sync_crawler_products.py) de EAN uit de tekst haalt: de eerste regel."""
    for regel in content.splitlines():
        if regel.upper().startswith("EAN"):
            return regel.split(":", 1)[1].strip()
    return ""


class ProductEanTest(unittest.TestCase):
    def setUp(self):
        self.parser = ProductParser()

    def test_ean_uit_graph_van_deze_variant(self):
        data = self.parser.parse("u", pagina(algemene_ean=True))
        self.assertEqual(data["gtin13"], "8721111204621")

    def test_ean_ook_zonder_graph(self):
        data = self.parser.parse("u", pagina(algemene_ean=True, graph=False))
        self.assertEqual(data["gtin13"], "8721111204621")

    def test_ontbrekende_algemene_ean_wordt_aangevuld_na_artikelnummer(self):
        data = self.parser.parse("u", pagina(algemene_ean=False))
        specs = data["specifications"][0]["specs"]
        self.assertEqual(specs[1], {"key": "EAN code", "value": "8721111204621"})
        self.assertEqual(specs[0]["key"], "Artikelnummer")

    def test_bestaande_algemene_ean_blijft_een_keer_staan(self):
        data = self.parser.parse("u", pagina(algemene_ean=True))
        eans = [s for s in data["specifications"][0]["specs"] if s["key"].startswith("EAN")]
        self.assertEqual(len(eans), 1)

    def test_geen_ean_zonder_sku_match(self):
        html = pagina(algemene_ean=False).replace('"sku": "54.10.10.50", "gtin13"', '"sku": "ander", "gtin13"')
        data = self.parser.parse("u", html)
        self.assertEqual(data["gtin13"], "")
        self.assertFalse(any(s["key"].startswith("EAN") for s in data["specifications"][0]["specs"]))

    def test_categorie_blijft_uit_data_attributen(self):
        data = self.parser.parse("u", pagina(algemene_ean=True))
        self.assertEqual(data["category"], "GetSet")

    def test_kennisbank_noemt_eerst_de_product_ean(self):
        for locale in ("nl", "de"):
            data = self.parser.parse("u", pagina(algemene_ean=False))
            entry = ProductFormatter(get_locale_config(locale).labels).format(data)
            self.assertIn("EAN: 8721111204621", entry["content"])
            self.assertEqual(eerste_ean_regel(entry["content"]), "8721111204621")


if __name__ == "__main__":
    unittest.main()
