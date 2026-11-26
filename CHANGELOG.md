# Changelog

## 2026-11-26 — v0.1.3

### Gerepareerd
- **EAN van het product in plaats van een doos.** De webshop zet de JSON-LD sinds enige tijd in één `@graph` met varianten, en de crawler vond daar geen `gtin13` meer. Daardoor had de marketplace-feed voor geen enkel product een EAN, en las PM de EAN uit de specificatietabel. Ontbrak daar de regel onder Algemene kenmerken, dan kreeg PM de EAN van doos 1 (o.a. 12.95.10.40, 30.47.16.20 en 50.02.11.00).
- De EAN komt nu uit de JSON-LD van de variant met hetzelfde artikelnummer. Hij staat als `EAN:` direct onder het artikelnummer in de kennisbank, wordt onder Algemene kenmerken aangevuld als de pagina hem daar weglaat, en vult weer het `ean`-veld van de marketplace-feed.

De overige JSON-LD-velden (categorie, serie, kleur) blijven bewust uit de data-attributen komen, zoals nu: die weer uit de JSON-LD halen verandert de indeling van de kennisbank en PM's categorieën.

## 2026-11-11 — v0.1.2

### Sneller
- De crawl haalt nu 3 pagina's per seconde op in plaats van 1,8. De webshop handelde verzoeken met hetzelfde sessiecookie na elkaar af; elk van de drie gelijktijdige verzoeken heeft nu een eigen sessie.
- Het downloaden loopt door terwijl de vorige batch pagina's wordt verwerkt. Dat lag eerder ruim twee minuten per land stil.
- De snelheidslimiet volgt nu de instelling `REQUESTS_PER_SECOND` in `crawler/config.py`; die werd genegeerd.
- Feedbestanden worden tegelijk geüpload en gecontroleerd in plaats van één voor één.

De verwachte duur van een volledige run (NL + DE) gaat van ongeveer 54 naar ongeveer 35 minuten. De limiet staat bewust niet hoger: exittoys.nl en .de delen één server die rond 4,7 pagina's per seconde verzadigt.

## 2026-10-31 — v0.1.1

### Beveiliging
- Beveiligingsupdates voor `undici`.
- Nieuwere beschikbare beveiligingspatches meegenomen, waaronder Next.js 16.4.3.

