"""Stap 1 van de avondrun: haal alle gegevens op en zet ze in werk/gegevens.json.

Gebruik: python avond/verzamel.py
Geen extra pakketten nodig. Valt een bron uit, dan gaat de rest door en staat het bij 'fouten'.
"""
import datetime as dt
import gzip
import html
import json
import math
import re
import statistics as st
import sys
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WERK = Path(__file__).resolve().parent / 'werk'
LAATSTE_DAG = dt.date(2027, 1, 7)  # einde vakantie: daarna stopt de avondrun

MODELLEN = {
    'icon_seamless': 'ICON (Duitsland)',
    'ecmwf_ifs025': 'ECMWF (Europa)',
    'gfs_seamless': 'GFS (VS)',
    'meteofrance_seamless': 'Météo-France',
    'geosphere_seamless': 'GeoSphere (Oostenrijk)',
    'meteoswiss_icon_seamless': 'MeteoSwiss',
}
UUR = ['temperature_2m', 'snowfall', 'rain', 'cloud_cover', 'wind_gusts_10m', 'wind_speed_10m', 'wind_direction_10m']
# Officiële meetstations per gebied of route (namen uit stations.geojson)
STATIONS = {
    'zettersfeld': ['Zettersfeld'],
    'glockner': ['Goldried Kessel', 'Kals am Großglockner-Figol', 'Bunköpfl'],
    'sillian': ['Thurntaler', 'Leckfeldalm', 'Thurntaler Windstation'],
    'obertilliach': ['Obertilliach', 'Porzehütte', 'Connyalm Windstation'],
    'golzentipp': ['Obertilliach', 'Connyalm Windstation'],
    'stjakob': ['Mosesgipfel Schneestation', 'Oberhausalm'],
    'dolomitenhuette': ['Karlsbader Hütte'],
    'compedal': ['Assling Compedal', 'Assling Compedal Windstation'],
}
NAMETEN = ['Zettersfeld', 'Goldried Kessel', 'Thurntaler', 'Obertilliach', 'Assling Compedal']
WEBCAMS = {  # middagfoto's, want om 17:30 is het donker
    'zettersfeld': 'https://www.foto-webcam.eu/webcam/faschingalm',
    'obertilliach': 'https://www.megacam.at/webcam/obertilliach-Golzentipp',
    'sillian': 'https://www.megacam.at/webcam/bergstation-Gadein',
    'glockner': 'https://www.megacam.at/webcam/matrei-Bergstation',
    'kartitsch': 'https://www.megacam.at/webcam/kartitsch',
    'ankogel': 'https://www.foto-webcam.eu/webcam/ankogel-sued',
}
LV = {'low': 1, 'moderate': 2, 'considerable': 3, 'high': 4, 'very_high': 5}
fouten = []


def haal(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=40) as r:
        b = r.read()
    return gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b


def poging(naam, f, *a):
    for keer in (1, 2):
        try:
            return f(*a)
        except Exception as e:  # noqa: BLE001 - elke bron mag los uitvallen
            fout = f'{naam}: {type(e).__name__} {e}'
    fouten.append(fout)
    return None


def tekst(url):
    t = haal(url).decode('utf8', 'ignore')
    t = re.sub(r'(?s)<(script|style|svg).*?</\1>', ' ', t)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t)))


def plekken():
    """Lees gebieden en routes uit de webpagina's, zodat er maar één lijst bestaat."""
    uit = []
    for bestand, soort in (('index.html', 'piste'), ('toeren.html', 'toer')):
        for r in (ROOT / bestand).read_text(encoding='utf8').splitlines():
            if not re.match(r"\s*\{id:'", r) or 'lat:' not in r:
                continue
            s = lambda k: (re.search(rf"\b{k}:'([^']*)'", r) or [None, None])[1]
            n = lambda k: float(re.search(rf'\b{k}:([\d.]+)', r)[1])
            if soort == 'toer' and 'next:true' in r:
                continue
            uit.append(dict(id=s('id'), naam=s('name'), soort=soort, typ=s('typ'), av=s('av'), ver=n('drive') > 45,
                            ligging=s('aspTxt'), rijden=int(n('drive')), lat=n('lat'), lon=n('lon'), dal=n('bot'), top=n('top')))
    if len(uit) < 8:
        raise RuntimeError('te weinig gebieden gevonden in index.html/toeren.html')
    return uit


def modellen(punten):
    q = urllib.parse.urlencode({
        'latitude': ','.join(str(p[0]) for p in punten), 'longitude': ','.join(str(p[1]) for p in punten),
        'elevation': ','.join(str(p[2]) for p in punten), 'hourly': ','.join(UUR),
        'past_days': 3, 'forecast_days': 6, 'timezone': 'Europe/Vienna', 'models': ','.join(MODELLEN)}, safe=',/')
    d = json.loads(haal('https://api.open-meteo.com/v1/forecast?' + q))
    return d if isinstance(d, list) else [d]


def reeks(h, var, m, van, tot):
    a = h.get(f'{var}_{m}') or []
    return [a[i] for i, t in enumerate(h['time']) if van <= t < tot and i < len(a) and a[i] is not None]


def u(d, uur):
    return f'{d.isoformat()}T{uur:02d}:00'


def spreiding(per):
    w = {m: v for m, v in per.items() if v is not None}
    if not w:
        return None
    x = sorted(w.values())
    return {'mediaan': round(st.median(x), 1), 'laagst': round(x[0], 1), 'hoogst': round(x[-1], 1),
            'per_model': {m: round(v, 1) for m, v in w.items()}}


def agg(h, var, van, tot, f):
    n = int((dt.datetime.fromisoformat(tot) - dt.datetime.fromisoformat(van)).total_seconds() / 3600)
    per = {}
    for m in MODELLEN:
        r = reeks(h, var, m, van, tot)
        per[m] = f(r) if len(r) >= 0.9 * n else None  # model reikt niet zo ver: niet meetellen
    return spreiding(per)


RICHTING = ['noord', 'noordoost', 'oost', 'zuidoost', 'zuid', 'zuidwest', 'west', 'noordwest']


def windrichting(h, van, tot):
    """Hoofdrichting per model, en samen; 'wisselend' als de uren of modellen het niet eens zijn."""
    def hoofd(paren):
        x = sum(v * math.sin(math.radians(r)) for r, v in paren)
        y = sum(v * math.cos(math.radians(r)) for r, v in paren)
        som = sum(v for _, v in paren)
        return math.degrees(math.atan2(x, y)) % 360, math.hypot(x, y) / som

    def naam(graden, vast):
        return RICHTING[round(graden / 45) % 8] if vast >= 0.6 else 'wisselend'

    per = {}
    for m in MODELLEN:
        paren = list(zip(reeks(h, 'wind_direction_10m', m, van, tot), reeks(h, 'wind_speed_10m', m, van, tot)))
        if sum(v for _, v in paren):
            per[m] = hoofd(paren)
    if not per:
        return None
    return {'waar_vandaan': naam(*hoofd([(g, 1) for g, _ in per.values()])), 'per_model': {m: naam(*x) for m, x in per.items()}}


def gevoel(h, van, tot):
    """Laagste gevoelstemperatuur (windchill) per model."""
    per = {}
    for m in MODELLEN:
        w = [t if t > 10 or v < 4.8 else 13.12 + 0.6215 * t - 11.37 * v ** 0.16 + 0.3965 * t * v ** 0.16
             for t, v in zip(reeks(h, 'temperature_2m', m, van, tot), reeks(h, 'wind_speed_10m', m, van, tot))]
        per[m] = min(w) if w else None
    return spreiding(per)


def dagcijfers(boven, onder, d):
    g, m = d - dt.timedelta(1), d + dt.timedelta(1)
    return {
        'sneeuw_72u_tot_8u_cm': agg(boven, 'snowfall', u(d - dt.timedelta(3), 8), u(d, 8), sum),
        'sneeuw_nacht_ervoor_cm': agg(boven, 'snowfall', u(g, 17), u(d, 8), sum),
        'sneeuw_overdag_cm': agg(boven, 'snowfall', u(d, 8), u(d, 17), sum),
        'sneeuw_nacht_erna_cm': agg(boven, 'snowfall', u(d, 17), u(m, 8), sum),
        'regen_dal_overdag_mm': agg(onder, 'rain', u(d, 8), u(d, 17), sum),
        'temp_boven': agg(boven, 'temperature_2m', u(d, 10), u(d, 16), st.mean),
        'temp_boven_8u': agg(boven, 'temperature_2m', u(d, 8), u(d, 9), st.mean),
        'temp_dal_max': agg(onder, 'temperature_2m', u(d, 10), u(d, 16), max),
        'windstoot_boven_kmu': agg(boven, 'wind_gusts_10m', u(d, 8), u(d, 17), max),
        'windstoot_ochtend_kmu': agg(boven, 'wind_gusts_10m', u(d, 8), u(d, 12), max),
        'windstoot_middag_kmu': agg(boven, 'wind_gusts_10m', u(d, 12), u(d, 17), max),
        'wind_gemiddeld_boven_kmu': agg(boven, 'wind_speed_10m', u(d, 8), u(d, 17), st.mean),
        'windrichting_boven': windrichting(boven, u(d, 8), u(d, 17)),
        'gevoel_boven_laagst': gevoel(boven, u(d, 8), u(d, 17)),
        'uren_met_sneeuwtransport': agg(boven, 'wind_gusts_10m', u(g, 8), u(d, 13), lambda r: sum(v >= 45 for v in r)),
        'bewolking_boven_pct': agg(boven, 'cloud_cover', u(d, 9), u(d, 16), st.mean),
    }


def meetstations():
    d = json.loads(haal('https://static.avalanche.report/weather_stations/stations.geojson'))
    grens = dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=6)
    uit = {}
    for f in d['features']:
        p = f['properties']
        if not p.get('date') or dt.datetime.fromisoformat(p['date']) < grens:
            continue  # oude meting niet gebruiken
        lo, la, h = f['geometry']['coordinates'][:3]
        uit[p['name']] = {'lat': la, 'lon': lo, 'hoogte_m': round(h), 'gemeten_om': p['date'],
                          'sneeuwhoogte_cm': p.get('HS'), 'verschil_24u_cm': p.get('HSD24'), 'temp': p.get('LT'),
                          'temp_max_24u': p.get('LT_MAX'), 'temp_min_24u': p.get('LT_MIN'), 'windstoot_kmu': p.get('WG_BOE'), 'wind_kmu': p.get('WG'), 'windrichting_graden': p.get('WR')}
    return uit


def bulletins():
    """Tirol eerst: het Karinthische bulletin (AT-02) noemt soms ook Osttiroolse grensgebieden."""
    een = lambda r: json.loads(haal(f'https://static.avalanche.report/bulletins/latest/{r}_en_CAAMLv6.json'))['bulletins']
    return een('EUREGIO') + (poging('lawinebulletin Karinthië', een, 'AT-02') or [])


def schoon(x):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', x or '')).strip()


def lawine(bul, plek, dag):
    """Niveau op tophoogte voor deze dag. None als er nog geen bulletin voor die dag is."""
    rid = plek['av']
    for b in bul or []:
        if not any(r['regionID'] == rid or r['regionID'].startswith(rid + '-') or rid.startswith(r['regionID'] + '-') for r in b['regions']):
            continue
        van, tot = (dt.datetime.fromisoformat(b['validTime'][k]) for k in ('startTime', 'endTime'))
        middag = dt.datetime.combine(dag, dt.time(11), dt.timezone.utc)
        geldig = van <= middag < tot
        tend = (b.get('tendency') or [{}])[0]
        return {
            'geldt_voor_deze_dag': geldig,
            'niveau_max': max(LV.get(r['mainValue'], 0) for r in b['dangerRatings']),
            'niveaus': [{'niveau': LV.get(r['mainValue'], 0), 'hoogte': r.get('elevation')} for r in b['dangerRatings']],
            'problemen': [{'soort': p['problemType'], 'hellingen': p.get('aspects'), 'hoogte': p.get('elevation')} for p in b.get('avalancheProblems', [])],
            'kop': schoon(b.get('avalancheActivity', {}).get('highlights')),
            'uitleg': schoon(b.get('avalancheActivity', {}).get('comment')),
            'sneeuwdek': schoon(b.get('snowpackStructure', {}).get('comment')),
            'verwachting_erna': {'trend': tend.get('tendencyType'), 'tekst': schoon(tend.get('highlights'))},
        }
    return None


def webcam(id_, basis, nu):
    d = nu.date() if nu.hour >= 13 else nu.date() - dt.timedelta(1)
    b = haal(f'{basis}/{d:%Y/%m/%d}/1200_la.jpg')
    if b[:2] != b'\xff\xd8':
        raise RuntimeError('geen foto')
    (WERK / 'cams' / f'{id_}.jpg').write_bytes(b)
    return id_, {'foto': f'avond/werk/cams/{id_}.jpg', 'genomen': f'{d} 12:00'}


def getal(p, t):
    m = re.search(p, t)
    return m[1] if m else None


def skigebieden():
    uit = {}

    def schultz(id_, blok):
        uit[id_] = {'stand_van': getal(r'(\d\d\.\d\d\.\d{4} \d\d:\d\d) Uhr', blok), 'pistes_open': getal(r'(\d+/\d+) Pisten', blok),
                    'liften_open': getal(r'(\d+/\d+) Bahnen', blok), 'sneeuw_berg_cm': getal(r'Schneehöhe Berg (\d+)', blok),
                    'sneeuw_dal_cm': getal(r'Schneehöhe Tal (\d+)', blok)}

    def drie():
        t = tekst('https://www.gg-resort.at/aktuelles/schneebericht')
        koppen = [('glockner', r'Großglockner Resort Kals Matrei \d\d\.'), ('sillian', r'Hochpustertal-Sillian \d\d\.'), ('stjakob', r'St\. Jakob i\.\s?D\. \d\d\.')]
        plek = sorted((m.start(), i) for i, p in koppen if (m := re.search(p, t)))
        for n, (pos, i) in enumerate(plek):
            schultz(i, t[pos:plek[n + 1][0] if n + 1 < len(plek) else pos + 900])
        if len(plek) < 2:
            raise RuntimeError('opmaak sneeuwbericht veranderd')

    def lienz():
        t = tekst('https://www.lienzer-bergbahnen.at/liftstatus-betriebszeiten/')
        m = re.search(r'Zettersfeld (\d+) von (\d+) geöffnet', t)
        dicht = re.findall(r'Z\d ([^|]{4,45}?) geschlossen \d\d:', t)
        uit['zettersfeld'] = {'stand_van': 'live', 'liften_open': f'{m[1]}/{m[2]}', 'gesloten_liften': dicht[:4]}

    def tilliach():
        t = tekst('https://bergbahnen-obertilliach.com/')
        blok = t[t.index('Lifte: '):][:600].split('Pisten:')[0]
        l = re.findall(r'([A-ZÄÖÜ][\wäöüß-]+) ?: (geöffnet|geschlossen)', blok)
        uit['obertilliach'] = {'stand_van': 'live', 'liften_open': f"{sum(s == 'geöffnet' for _, s in l)}/{len(l)}",
                               'gesloten_liften': [n for n, s in l if s != 'geöffnet']}

    def moelltal():
        t = haal('https://laravel.moelltaler-gletscher.at/api/molltaler/lanovky?lang=de').decode('utf8', 'ignore')
        rijen = [(re.search(r'class="stav[^"]*"><img[^>]*alt="([^"]*)"', r), re.search(r'class="name">\s*([^<]+?)\s*<', r)) for r in t.split('<tr id=')[1:]]
        l = [(a[1], html.unescape(b[1])) for a, b in rijen if a and b]
        if not l:
            raise RuntimeError('opmaak liftstatus veranderd')
        uit['moelltal'] = {'stand_van': getal(r'aktualisiert:\s*([\d.]+ [\d:]+)', t), 'liften_open': f"{sum(s == 'In Betrieb' for s, _ in l)}/{len(l)}",
                           'gesloten_liften': [n for s, n in l if s != 'In Betrieb']}

    def ankogel():
        t = tekst('https://www.ankogel-mallnitz.at/de/wetter-webcams')
        m = re.search(r'Schneehöhe (\d+) cm (?:\d+) cm (\d+) cm', t)
        uit['ankogel'] = {'stand_van': getal(r'aktualisiert: (\d\d\.\d\d\.\d{4} - \d\d:\d\d)', t), 'liften_open': re.search(r'(\d+/\d+) Anlagen', t)[1],
                          'pistes_open': getal(r'(\d+/\d+) Pisten', t), 'sneeuw_berg_cm': m and m[1], 'sneeuw_dal_cm': m and m[2]}

    def kartitsch():
        t = tekst('https://www.osttirol.com/en/active-outdoor/skiing/family-ski-area-kartitsch')
        m = re.search(r'valley: (\d+) cm mountain: (\d+) cm lifts \((\d+) / (\d+)\)', t)
        uit['kartitsch'] = {'stand_van': 'live', 'liften_open': f'{m[3]}/{m[4]}', 'sneeuw_berg_cm': m[2], 'sneeuw_dal_cm': m[1]}

    with ThreadPoolExecutor() as ex:
        list(ex.map(lambda x: poging(*x), [('liftstatus Mölltaler Gletscher', moelltal), ('liftstatus Ankogel', ankogel), ('liftstatus Kartitsch', kartitsch),
                                           ('sneeuwbericht Matrei/Sillian/St. Jakob', drie), ('liftstatus Zettersfeld', lienz), ('liftstatus Obertilliach', tilliach)]))
    return uit


def nameten(nu, hist, stations):
    """Vergelijk de voorspelling van gisteravond met wat de stations nu meten."""
    for h in hist:
        ouder = (nu - dt.datetime.fromisoformat(h['gemaakt'])).total_seconds() / 3600
        if h.get('fout') or not 21 <= ouder <= 27:
            continue
        h['fout'] = {}
        for naam, v in h['stations'].items():
            s = stations.get(naam)
            if not s:
                continue
            f = {}
            for sleutel, meting in (('sneeuw_24u', s['verschil_24u_cm']), ('temp_max', s['temp_max_24u'])):
                if meting is not None and v.get(sleutel):
                    # sneeuw zakt in, dus onder nul vergelijken heeft geen zin
                    doel = max(meting, 0) if sleutel == 'sneeuw_24u' else meting
                    f[sleutel] = {'gemeten': round(doel, 1), 'voorspeld': v[sleutel]}
            h['fout'][naam] = f
    som = {m: {'sneeuw_24u': [], 'temp_max': []} for m in MODELLEN}
    for h in hist:
        for f in (h.get('fout') or {}).values():
            for sleutel, x in f.items():
                for m, v in x['voorspeld']['per_model'].items():
                    som[m][sleutel].append(abs(v - x['gemeten']))
    return {MODELLEN[m]: {k: {'gemiddelde_fout': round(st.mean(v), 1), 'metingen': len(v)} for k, v in s.items() if v} for m, s in som.items()}


def main():
    sys.stdout.reconfigure(encoding='utf8')
    nu = dt.datetime.now().replace(microsecond=0)
    dag = nu.date() if nu.hour < 10 else nu.date() + dt.timedelta(1)  # ingehaalde ochtendrun: advies voor vandaag
    if dag > LAATSTE_DAG:
        print('KLAAR: de vakantie is voorbij, er is geen advies meer nodig.')
        return 3
    (WERK / 'cams').mkdir(parents=True, exist_ok=True)
    for f in (WERK / 'cams').glob('*.jpg'):
        f.unlink()
    (WERK / 'gegevens.json').unlink(missing_ok=True)
    (WERK / 'concept.json').unlink(missing_ok=True)

    P = plekken()
    with ThreadPoolExecutor() as ex:
        fs, fb, fr = ex.submit(poging, 'meetstations', meetstations), ex.submit(poging, 'lawinebulletin', bulletins), ex.submit(skigebieden)
        fc = [ex.submit(poging, f'webcam {i}', webcam, i, b, nu) for i, b in WEBCAMS.items()]
        cams = dict(x for x in (f.result() for f in fc) if x)
        stations, bul, rapport = fs.result() or {}, fb.result(), fr.result()
    meet = [n for n in NAMETEN if n in stations]
    punten = [q for p in P for q in ((p['lat'], p['lon'], p['dal']), (p['lat'], p['lon'], p['top']))]
    punten += [(stations[n]['lat'], stations[n]['lon'], stations[n]['hoogte_m']) for n in meet]
    M = poging('weermodellen', modellen, punten)
    if not M or len(M) != len(punten):
        print('MISLUKT: geen weergegevens.', *fouten, sep='\n- ')
        return 1

    uit = {'gemaakt': nu.isoformat(), 'advies_voor': dag.isoformat(), 'modellen': MODELLEN, 'plekken': []}
    for i, p in enumerate(P):
        onder, boven = M[2 * i]['hourly'], M[2 * i + 1]['hourly']
        plek = {k: p[k] for k in ('id', 'naam', 'soort', 'typ', 'ligging', 'rijden', 'dal', 'top', 'ver')}
        plek['dag'] = dagcijfers(boven, onder, dag)
        plek['dag_erna'] = {k: v and {x: v[x] for x in ('mediaan', 'laagst', 'hoogst', 'waar_vandaan') if x in v} for k, v in dagcijfers(boven, onder, dag + dt.timedelta(1)).items()}
        plek['lawine'] = lawine(bul, p, dag)
        plek['skigebied_meldt'] = rapport.get(p['id'])
        plek['webcam'] = cams.get(p['id'])
        plek['gemeten'] = {n: {k: v for k, v in stations[n].items() if k not in ('lat', 'lon')} for n in STATIONS.get(p['id'], []) if n in stations}
        uit['plekken'].append(plek)

    # voorspelling bewaren om morgen na te meten
    pad = WERK / 'historie.json'
    hist = json.loads(pad.read_text(encoding='utf8')) if pad.exists() else []
    uit['trefzekerheid_modellen'] = nameten(nu, hist, stations)
    uit['gisteren_nagemeten'] = next((h['fout'] for h in reversed(hist) if h.get('fout')
                                      and h['advies_voor'] == nu.date().isoformat()), None)
    van = nu.replace(minute=0, second=0).strftime('%Y-%m-%dT%H:00')
    tot = (nu + dt.timedelta(1)).strftime('%Y-%m-%dT%H:00')
    nieuw = {'gemaakt': nu.isoformat(), 'advies_voor': dag.isoformat(), 'stations': {}}
    for n, d in zip(meet, M[2 * len(P):]):
        nieuw['stations'][n] = {'sneeuw_24u': agg(d['hourly'], 'snowfall', van, tot, sum), 'temp_max': agg(d['hourly'], 'temperature_2m', van, tot, max)}
    hist = [h for h in hist if h['advies_voor'] != dag.isoformat() or h.get('fout')] + [nieuw]
    pad.write_text(json.dumps(hist, ensure_ascii=False), encoding='utf8')

    uit['fouten'] = fouten
    (WERK / 'gegevens.json').write_text(json.dumps(uit, ensure_ascii=False, indent=1), encoding='utf8')

    print(f'Gegevens voor {dag} staan klaar in avond/werk/gegevens.json')
    for p in uit['plekken']:
        d, l = p['dag'], p['lawine']
        f = lambda k: (lambda v: f"{v['mediaan']} ({v['laagst']}..{v['hoogst']})" if v else '-')(d[k])
        print(f"{p['id']:16}{p['soort']:6} 72u {f('sneeuw_72u_tot_8u_cm')} | dag {f('sneeuw_overdag_cm')} | erna {f('sneeuw_nacht_erna_cm')} | top {f('temp_boven')} | wind {f('windstoot_boven_kmu')} | wolk {f('bewolking_boven_pct')}"
              f" | lawine {l and l['niveau_max']}{'' if l and l['geldt_voor_deze_dag'] else ' (bulletin nog niet voor deze dag)'} | {(p['skigebied_meldt'] or {}).get('liften_open')}")
    if fouten:
        print('Let op, uitgevallen bronnen:', *fouten, sep='\n- ')
    return 0


if __name__ == '__main__':
    sys.exit(main())
