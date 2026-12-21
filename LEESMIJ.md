# Skiweer Lienz

Dashboard voor de skivakantie in Lienz (Oostenrijk), 29 december 2026 – 7 januari 2027.
Laat per dag zien in welk skigebied (binnen ca. 45 minuten rijden) de sneeuw het best is.

## Openen

Dubbelklik `index.html`. De pagina opent in je browser en haalt bij elke keer openen
(of met de knop **Vernieuwen**) de nieuwste gegevens op. Je hebt internet nodig.

## Wat erop staat

- **Dagkeuze**: tot 16 dagen vooruit; vakantiedagen zijn omlijnd.
- **Waar naartoe?**: beste gebied met tips en een ranglijst met de redenen per gebied.
- **Sneeuwval per dag**: verse sneeuw per gebied, gevallen en verwacht.
- **Per skigebied**: verse sneeuw, sneeuwhoogte, temperatuur, wind, bewolking, ligging, lawinegevaar.
- **Lawinegevaar en toerskiën**: laatste Euregio-lawinebulletin.

## Skigebieden

| Gebied | Plaats | Rijden | Hoogte | Ligging |
|---|---|---|---|---|
| Zettersfeld | Lienz | 10 min | 1800–2278 m | zuid |
| Hochstein | Lienz | 8 min | 1030–2057 m | noord |
| Großglockner Resort | Matrei / Kals | 30 min | 1000–2621 m | gemengd |
| Hochpustertal | Sillian | 35 min | 1100–2407 m | gemengd |
| Golzentipp | Obertilliach | 45 min | 1430–2250 m | zuid |
| Emberger Alm | Berg im Drautal | 45 min | 1750–2130 m | zuid |
| Brunnalm *(optioneel)* | St. Jakob i. Defereggen | 55 min | 1400–2525 m | noord |
| 3 Zinnen Dolomieten *(optioneel)* | Sexten (IT) | 55 min | 1130–2200 m | gemengd |

Hoogtes, rijtijden en ligging zijn richtwaarden.

## Hoe de score werkt (0–100)

Start op 50, daarna plus- en minpunten:

- **+** verse sneeuw (afgelopen 72 uur en afgelopen nacht), zon, dikke sneeuwbasis
- **+** noordhelling als het warm is (blijft koel)
- **−** harde wind (liften kunnen dicht), slecht zicht, sneeuw of regen overdag
- **−** dooi op zuidhellingen (korst, papsneeuw), boven 0° in het dal
- **−** rijtijd

## Databronnen

- Weer: [Open-Meteo](https://open-meteo.com), omgerekend naar hoogte van dal en top.
  Sneeuwhoogte is een modelschatting (zonder kunstsneeuw).
- Lawinegevaar: [avalanche.report](https://avalanche.report) (Euregio Tirol – Zuid-Tirol).
  Emberger Alm (Karinthië) gebruikt het Osttiroolse buurgebied.

## Waarom geen online pagina?

Een pagina op claude.ai mag geen live data van andere websites ophalen.
Daarom staat het dashboard als lokaal bestand op de laptop.
