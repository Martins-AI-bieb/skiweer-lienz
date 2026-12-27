"""Bewaart de sneeuwvoorspelling per dag in sneeuw.json, zodat de site morgen kan zeggen of er meer of minder komt.

Zelfde bron en hoogte als de pagina's. publiceer.py roept dit aan; de laatste voorspellingen blijven bewaard.
"""
import datetime as dt
import json
import re

from verzamel import ROOT, haal

BESTAND = ROOT / 'sneeuw.json'
BEWAAR = 6


def bewaar():
    P = {}  # alle gebieden en routes, ook 'volgende stap'; sleutel gelijk aan vsKey() in verschil.js
    for f in ('index.html', 'toeren.html'):
        for r in (ROOT / f).read_text(encoding='utf8').splitlines():
            if re.match(r"\s*\{id:'", r) and 'lat:' in r:
                p = {n: re.search(rf'\b{n}:([\d.]+)', r)[1] for n in ('lat', 'lon', 'top')}
                P[f"{p['lat']},{p['lon']},{p['top']}"] = p
    k = lambda n: ','.join(p[n] for p in P.values())
    data = json.loads(haal(f"https://api.open-meteo.com/v1/forecast?latitude={k('lat')}&longitude={k('lon')}&elevation={k('top')}"
                '&hourly=snowfall&forecast_days=12&timezone=Europe%2FVienna'))
    if len(data) != len(P):
        raise RuntimeError('aantal plekken klopt niet')
    dagen = {}
    for naam, d in zip(P, data):
        per = {}
        for t, v in zip(d['hourly']['time'], d['hourly']['snowfall']):
            per.setdefault(t[:10], []).append(v)
        dagen[naam] = {t: round(sum(v), 1) for t, v in per.items() if len(v) == 24 and None not in v}
    try:
        oud = json.loads(BESTAND.read_text(encoding='utf8'))['voorspellingen']
    except (OSError, ValueError, KeyError):
        oud = []
    nieuw = {'gemaakt': dt.datetime.now().astimezone().isoformat(timespec='seconds'), 'dagen': dagen}
    BESTAND.write_text(json.dumps({'voorspellingen': (oud + [nieuw])[-BEWAAR:]}) + '\n', encoding='utf8', newline='\n')
