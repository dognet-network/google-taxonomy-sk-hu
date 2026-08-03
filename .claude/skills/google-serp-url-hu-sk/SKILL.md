---
name: google-serp-url-hu-sk
description: Generates Google Shopping/SERP/Local URLs to preview Hungarian or Slovak Google market results from any IP (e.g. a Slovak IP) using gl/hl/udm/uule URL parameters. Use it whenever asked to build, preview or A/B-compare Hungarian or Slovak Google Shopping or search result URLs, simulate a market (HU vs SK), or add gl/hl/udm=28/pws/uule params or a uule location to a Google search URL.
---

# google-serp-url-hu-sk

Generátor Google URL adries, ktoré simulujú výsledky pre konkrétny trh (napr.
maďarský alebo slovenský Google) bez ohľadu na reálnu IP adresu. Trh sa neriadi
tvojou IP, ale parametrom `gl`.

## Kedy to použiť

- Chceš z Bratislavy (slovenská IP) vidieť **maďarské** Google Shopping výsledky
  (maďarskí predajcovia, ceny v HUF) bez VPN.
- Potrebuješ **A/B porovnať** rovnaký dopyt na trhu `gl=hu` vs `gl=sk`.
- Chceš pridať presnú lokalitu (Local Pack / Maps) cez `uule` (napr. centrum Budapešti).

## Kľúčové parametre (názvy sú vždy v angličtine)

- `gl` = geolocation country = **trh**. `gl=hu` → maďarskí predajcovia + HUF,
  `gl=sk` → EUR + slovenskí predajcovia. Toto je najdôležitejší parameter.
- `hl` = interface language (jazyk rozhrania), napr. `hl=hu`.
- `udm=28` = **Google Shopping** záložka. Legacy `tbm=shop` sa automaticky
  presmeruje na `udm=28`.
- `pws=0` = vypne personalizáciu výsledkov.
- `uule` = presná lokalita (potrebné len pre Local Pack / Maps, **nie** pre Shopping).
  Podporené sú dva spôsoby:
  - **canonical name** (napr. `Budapest,Budapest,Hungary`) — spoľahlivá cesta.
  - **GPS súradnice** (`--lat/--lng/--radius`) — napr. centrum Budapešti
    47.497913, 19.040236, radius 1000 m.

## Ako spustiť skript

Skript je bez závislostí (iba štandardná knižnica Python 3):

```bash
# Shopping HU + porovnanie so SK (A/B)
python3 scripts/serp_url.py --query "iphone 15 pro" --gl hu --compare

# Klasické web výsledky pre HU trh
python3 scripts/serp_url.py --query "iphone 15 pro" --type web --gl hu

# Lokálne výsledky s uule cez canonical name (Budapešť)
python3 scripts/serp_url.py --query "kavezo" --location "Budapest,Budapest,Hungary"

# Lokálne výsledky s uule cez GPS súradnice + radius
python3 scripts/serp_url.py --query "kavezo" --lat 47.497913 --lng 19.040236 --radius 1000

# JSON výstup (url, compare_url, params)
python3 scripts/serp_url.py --query "iphone 15 pro" --gl hu --compare --json
```

Príklad Shopping URL, ktorú skript vyrobí:
`https://www.google.com/search?q=iphone%2015%20pro&udm=28&gl=hu&hl=hu&pws=0`

### Prepínače

- `--query` (povinné), `--gl` (default `hu`), `--hl` (default = `gl`),
  `--type shopping|web|images|news|videos|maps` (default `shopping` → `udm=28`),
  `--num`, `--location`, `--lat/--lng/--radius`, `--pws 0|1` (default `0`),
  `--domain` (default `www.google.com`), `--compare`, `--json`.

## Clean-test checklist (z cheat-sheetu)

1. **Incognito okno** — prihlásený účet prebije parametre v URL.
2. **Zablokuj polohu** pre `google.com` v prehliadači, inak prehliadač pošle
   tvoju reálnu GPS polohu a prebije `uule`.
3. Vždy použi **`pws=0`** (vypnutá personalizácia).
4. Porovnaj **ten istý dopyt** s `gl=hu` vs `gl=sk` (prepínač `--compare`).
5. **Reklamy (Ads) sú bez VPN nespoľahlivé** — na overenie reklám použi VPN
   alebo Google Ads „Ad Preview". Organic/Shopping/Local sa dá parametrami.

Alternatíva (trvalé nastavenie): región sa dá nastaviť v Google účte na
`google.com/preferences`, ale pre jednorazové kontroly je praktickejšie
incognito + URL parametre.

Porovnanie metód (ktorá pokrýva Shopping / Organic / Local / Ads) je v
`references/methods.md`.
