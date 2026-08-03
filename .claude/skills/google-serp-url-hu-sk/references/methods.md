# Metódy simulácie trhu v Google (porovnanie)

Trh (predajcovia + mena) riadi parameter `gl`, **nie** tvoja IP. Nižšie je
prehľad, ktorá metóda pokrýva ktorý typ výsledkov.

| Metóda | Shopping (`udm=28`) | Organic | Local Pack / Maps | Ads |
|---|---|---|---|---|
| `gl` + `hl` (URL params) | Áno | Áno | Čiastočne (len krajina) | Nespoľahlivé |
| `gl` + `hl` + `uule` | Áno | Áno | Áno (presná poloha) | Nespoľahlivé |
| VPN (výstupná IP v cieľovej krajine) | Áno | Áno | Áno | Áno |
| Región v Google účte (`google.com/preferences`) | Áno | Áno | Čiastočne | Čiastočne |
| Google Ads „Ad Preview" | Nie | Nie | Nie | Áno |
| DevTools → Sensors (override GPS) | — | — | Áno (len geolokácia prehliadača) | Nie |

## Poznámky

- **Ads sú bez VPN nespoľahlivé.** Samotné `gl/hl/uule` nezaručia zobrazenie
  reklám cieľového trhu — použi VPN alebo Google Ads „Ad Preview & Diagnosis".
- **`uule` je potrebné len pre Local Pack / Maps.** Pre Shopping a organic stačí
  `gl` + `hl`.
- **`uule` má dve podoby:**
  - *canonical name* (role 2, prefix `w+…`) — napr. `Budapest,Budapest,Hungary`.
  - *GPS súradnice* (role 1, prefix `a+…`) — lat/lng v `e7` (stupne × 10⁷) +
    radius v metroch + timestamp.
- **`udm=28` = Shopping.** Legacy `tbm=shop` sa presmeruje na `udm=28`.
- **`pws=0`** vypína personalizáciu; testuj v **incognito** (prihlásený účet
  prebije URL parametre) a **zablokuj polohu** pre `google.com`, inak reálna GPS
  prebije `uule`.
- **DevTools → Sensors** override len geolokáciu prehliadača (browser Geolocation
  API), nie serverový `gl` — hodí sa ako doplnok k `uule`, nie ako náhrada.
