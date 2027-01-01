# Skiweer Lienz

Dashboard voor de skivakantie in Lienz (Oostenrijk), 29 december 2026 – 7 januari 2027.
Laat per dag zien in welk skigebied de sneeuw het best is. Alleen de acht gebieden op de SkiHit-skipas
(Osttirol, Mölltaler Gletscher, Ankogel) staan erop.

## Online (om te delen)

**https://martins-ai-bieb.github.io/skiweer-lienz/**

Deze link werkt op laptop en telefoon, ook voor vrienden. De site staat op GitHub Pages
(repository `Martins-AI-bieb/skiweer-lienz`, openbaar). Wijzigingen gaan online met
`git push`; GitHub heeft ongeveer een minuut nodig om de site bij te werken.

## Openen

Dubbelklik `index.html`. De pagina opent in je browser en haalt bij elke keer openen
(of met de knop **Vernieuwen**) de nieuwste gegevens op. Je hebt internet nodig.

## Wat erop staat

- **Dagkeuze**: tot 16 dagen vooruit; vakantiedagen zijn omlijnd.
- **Weerbericht**: twee alinea's in gewone taal voor de gekozen dag. Waar sneeuw viel en waar niet, sneeuw overdag en de nacht erna (met sneeuwgrens), de koudste plek, waar het in het dal boven nul komt, nulgradengrens, zon, wind en lawinegevaar.
- **Waar naartoe?**: beste gebied met tips en een ranglijst met de redenen per gebied.
- **Sneeuw: overdag of 's nachts?**: per gebied en per dag een regel voor overdag (8–17 uur) en een voor de nacht erna (17–8 uur). In de ranglijst en op elke kaart staat het ook: nacht ervoor, overdag en nacht erna.
- **Per skigebied**: aantal liften en pistekilometers (blauw/rood/zwart, vaste totalen in `AREAS`), verse sneeuw, sneeuwhoogte, temperatuur, wind, bewolking, ligging, lawinegevaar.
- **Lawinegevaar en toerskiën**: laatste Euregio-lawinebulletin, van Tirol en Karinthië, met knop naar het officiële bulletin.
- **Windbericht**: eigen alinea in het weerbericht op beide pagina's: kracht, richting, piekuur, verloop, gevoelstemperatuur en gevolgen voor liften. Op Toerski ook de overgang in de luwte en waar de wind verse sneeuw kan ophopen. Op een open graat kan het harder waaien dan het model aangeeft.
- **Veranderd sinds gisteren (sneeuw)**: komt er meer of minder sneeuw dan in de vorige voorspelling? Ongeveer 24 uur vooruit uit Open-Meteo; voor de dagen erna uit `sneeuw.json`, dat `avond/sneeuw.py` bij elk gepubliceerd advies bijwerkt. Zonder recente avondrun ontbreekt dat tweede deel en zegt de site dat.
- **Windroos**: per skigebied (9–16 u) en per toerroute (8–13 u). Een blad wijst naar de kant waar de wind vandaan komt; langer blad = meer uren. Blauw is rustig, oranje stoten boven 40 km/u, rood boven 60 km/u.
- **Lawineplaatjes**: per gebied het gevaar per hoogte, en per probleem een roos met de gevaarlijke hellingen, de hoogte, hoeveel plekken, hoe makkelijk het losgaat, hoe groot, en wat je ermee doet. Op Toerski staat erbij welke routes het raakt.
- **Webcams**: links per skigebied en per toerroute (Compedal heeft geen eigen webcam).

## Skigebieden

| Gebied | Plaats | Rijden | Hoogte | Ligging |
|---|---|---|---|---|
| Lienz | Zettersfeld | 10 min | 1800–2278 m | zuid |
| Kals-Matrei | Großglockner Resort | 30 min | 1000–2621 m | gemengd |
| Sillian Hochpustertal | Thurntaler | 35 min | 1100–2407 m | gemengd |
| Obertilliach | Golzentipp | 45 min | 1430–2250 m | zuid |
| St. Jakob | Brunnalm | 55 min | 1400–2525 m | noord |
| Kartitsch | Dorfberg | 40 min | 1356–1820 m | zuid |
| Mölltaler Gletscher | Flattach (Karinthië) | 55 min | 2108–3122 m | gemengd |
| Ankogel Mallnitz | Karinthië | 70 min | 1266–2636 m | zuidwest |

Hoogtes, rijtijden en ligging zijn richtwaarden. Bij de Mölltaler Gletscher is de rijtijd tot het parkeerterrein;
daarna ga je nog met de ondergrondse trein omhoog.

**Hochstein (Lienz) staat er bewust niet bij:** in januari 2025 is besloten om er in de
winter definitief te stoppen ([ORF Tirol](https://tirol.orf.at/stories/3288888/)). Alleen de zomerliften draaien nog.

## Hoe de score werkt (0–100)

Start op 50, daarna plus- en minpunten:

- **+** verse sneeuw (afgelopen 72 uur en afgelopen nacht), zon, dikke sneeuwbasis
- **+** noordhelling als het warm is (blijft koel)
- **−** harde wind (liften kunnen dicht), slecht zicht, sneeuw of regen overdag
- **−** dooi op zuidhellingen (korst, papsneeuw), boven 0° in het dal
- **−** rijtijd, alleen boven 35 minuten (ook bij Toerski)

## Databronnen

- Weer: [Open-Meteo](https://open-meteo.com), omgerekend naar hoogte van dal en top.
  Sneeuwhoogte is een modelschatting (zonder kunstsneeuw).
- Lawinegevaar: [avalanche.report](https://avalanche.report), met het bulletin van Tirol en dat van Karinthië
  (voor de Mölltaler Gletscher en Ankogel).

## Toerski-weer (`toeren.html`)

Tweede pagina, bereikbaar via de knop **Toerski** bovenaan. Voor makkelijke toerroutes:
omhoog lopen, en over piste of bestaand pad weer naar beneden.

Bovenaan staat een **toer-weerbericht** in gewone taal: verse sneeuw en spoor, nachtvorst (harscheisen), dooi rond het middaguur, kou bij de start, zon, wind op de toppen, lawinegevaar en welke routes groen licht hebben.

Per route en per dag: oordeel **Gaan / Let op / Niet doen (of met gids)**, score, tips,
uurtabel (7–16 u) met temperatuur, wind, sneeuw en bewolking op het hoogste punt,
nachtvorst, verse sneeuw en het lawinegevaar op tophoogte en voor de helling van de route.

| Route | Start | Rijden | Hoogte | Stijging | Type | Afdaling |
|---|---|---|---|---|---|---|
| Dolomitenhütte | Kreithof, Tristach | 10 min | 1040–1620 m | ~580 hm | geprepareerd pad | zelfde weg |
| Compedal-skihut | Bichl (Assling) | 20 min | ~1530–1920 m | 390 hm | bosweg/bospad | bosweg of rodelbaan |
| Zettersfeld – Schoberköpfl | Zettersfeld Zentrum | 20 min | 1800–2240 m | 440 hm | deels vrij terrein | piste |
| Golzentipp | Obertilliach | 45 min | 1450–2317 m | 860 hm | deels vrij terrein (boven de boomgrens) | piste |

**Voor beginners:** elke routekaart heeft een inklapbaar dossier *Alles over deze route*:
tijd in rustig tempo (250 hm/u + pauzes), start en parkeren, omhoog stap voor stap,
aandachtspunten, omkeerpunten, hut, afdaling, regels en kaartjes, en wat nog onbekend is.
Onderaan de pagina staan het leerpad (Compedal → Dolomitenhütte → Zettersfeld → Golzentipp), een checklist voor vertrek, een paklijst, techniektips en noodnummers (140 / 112).

Met een vinkje komen er 'volgende stap'-routes bij met afdaling door vrij terrein
(Stronachkogel, Lesach-Riegel, Dorfberg, Tessenberger Alm). Die zijn pas iets
met diepsneeuwtechniek, lawinekennis of een gids.

**Hoe het oordeel werkt:** lawinegevaar telt alleen waar het voor de route uitmaakt
(zwaar bij vrij terrein, licht bij 'deels', niet bij pad/piste behalve niveau 4+).
Verder: wind, regen, sneeuwval tijdens de tour, zicht, kou bij de start, dooi,
nachtvorst na dooi (harscheisen mee), verse sneeuw (spoor trekken) en rijtijd.

**GPX-tracks:** elke routekaart heeft een link naar de gratis GPX van Osttirol Tourismus
(osttirol.com). Openen in een app als Outdooractive, Komoot of Gaia GPS en offline opslaan.
De tracks bevatten geen hoogtegegevens. Golzentipp heeft twee varianten: via Bannwaldweg (meest over de piste) en
via Gripp (korter, steil bosstuk).

Bronnen routes: osttirol.com (beginnerstoeren) en lienzer-bergbahnen.at (pistentourregels).
Hoogtes, tijden en coördinaten zijn richtwaarden.

## Avondadvies met AI

Elke avond rond 17:35, na het nieuwe lawinebulletin, draait op de laptop een geplande taak in de Claude-app.
Die schrijft het blok **Avondadvies** bovenaan beide pagina's: eerste keus, plan B, toeradvies, lawinegevaar,
hoe zeker de voorspelling is, en wat je 's ochtends nog moet checken.

1. `avond/verzamel.py` haalt zes weermodellen, officiële meetstations, open liften, webcamfoto's en het
   lawinebulletin op, en vergelijkt de voorspelling van gisteren met de metingen.
2. Claude leest dat en schrijft een concept volgens `avond/OPDRACHT.md`.
3. `avond/publiceer.py` controleert het concept en zet `advies.json` online. Het houdt adviezen tegen die niet kloppen:
   bijvoorbeeld een toer door open terrein bij lawineniveau 3, een veiligheidsgarantie, of 'hoge zekerheid' terwijl de
   weermodellen het oneens zijn. Het lawineniveau komt altijd rechtstreeks uit het bulletin.

Goed om te weten:

- De laptop moet aan staan, met de Claude-app open. Anders draait de taak zodra de app weer opengaat.
- Een advies verdwijnt vanzelf van de site als de dag voorbij is. De rest van de site werkt altijd, ook zonder AI.
- Na 7 januari 2027 doet de avondrun niets meer; zet de geplande taak dan uit.
- Zelf starten: vraag Claude "draai de avondrun".

## Bestanden

- `index.html`: skiweer (pistes)
- `toeren.html`: toerski-weer
- `stijl.css`: gedeelde opmaak
- `avond.js` en `advies.json`: weergave en inhoud van het avondadvies
- `avond/`: scripts en opdracht voor de avondrun (`avond/werk/` blijft op de laptop)
- `wind.js`: tekent de windroos en schrijft het windbericht
- `lawine.js`: tekent de lawinekaarten
- `verschil.js`: vergelijkt de sneeuwvoorspelling met gisteren

**Bij wijzigingen in `stijl.css`, `wind.js`, `lawine.js`, `verschil.js` of `avond.js`:** verhoog het nummer achter `?v=` in `index.html` en `toeren.html`.
Anders gebruiken browsers nog tien minuten de oude versie en kan de pagina leeg blijven.
