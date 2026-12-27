"""Stap 3 van de avondrun: controleer werk/concept.json, maak advies.json en zet het online.

Gebruik: python avond/publiceer.py --test   (alleen controleren, advies.json lokaal schrijven)
         python avond/publiceer.py          (controleren, committen en pushen)
Keurt het script het concept af, dan komt er niets online en blijft het vorige advies staan.
"""
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WERK = Path(__file__).resolve().parent / 'werk'
ZEKER = ['laag', 'redelijk', 'hoog']
# veld: (min, max) tekens
LENGTE = {'kort': (30, 280), 'zekerheid.uitleg': (30, 400), 'eerste.waarom': (40, 500), 'planB.waarom': (30, 400),
          'toer.advies': (40, 600), 'lawine': (40, 700), 'wind': (40, 500), 'gisteren': (0, 400)}
MAG_NIET = [(r'https?://|www\.', 'een link'), (r'[<>{}]', 'code-tekens'), (r'\S+@\S+\.\w+', 'een e-mailadres'),
            (r'(?i)\b(volkomen|helemaal|absoluut|100 ?%) veilig|geen (enkel )?(lawine)?risico|geen lawinegevaar', 'een veiligheidsgarantie'),
            (r'(?i)hochstein', 'Hochstein (is in de winter gesloten)')]


def max_zekerheid(p):
    """Hoe ver liggen de weermodellen uit elkaar voor de skidag zelf?"""
    d = p['dag']
    b = lambda k: (d[k]['hoogst'] - d[k]['laagst']) if d.get(k) else 99
    sneeuw = max(b('sneeuw_nacht_ervoor_cm'), b('sneeuw_overdag_cm'))
    if sneeuw > 20 or b('windstoot_boven_kmu') > 60:
        return 'laag'
    if sneeuw > 8 or b('windstoot_boven_kmu') > 35 or b('bewolking_boven_pct') > 60:
        return 'redelijk'
    return 'hoog'


def controleer(c, g, nu):
    f = []
    piste = {p['id']: p for p in g['plekken'] if p['soort'] == 'piste'}
    toer = {p['id']: p for p in g['plekken'] if p['soort'] == 'toer'}
    if (nu - dt.datetime.fromisoformat(g['gemaakt'])).total_seconds() > 3 * 3600:
        f.append('gegevens.json is ouder dan 3 uur: draai verzamel.py opnieuw')
    if c.get('voor') != g['advies_voor']:
        f.append(f"'voor' moet {g['advies_voor']} zijn")
    velden = {'kort': c.get('kort'), 'lawine': c.get('lawine'), 'wind': c.get('wind'), 'gisteren': c.get('gisteren', '')}
    for k, sub in (('zekerheid', 'uitleg'), ('eerste', 'waarom'), ('planB', 'waarom'), ('toer', 'advies')):
        velden[f'{k}.{sub}'] = (c.get(k) or {}).get(sub)
    checks = c.get('ochtend')
    if not isinstance(checks, list) or not 2 <= len(checks) <= 5:
        f.append("'ochtend' moet een lijst van 2 tot 5 punten zijn")
        checks = []
    for i, x in enumerate(checks):
        velden[f'ochtend[{i}]'] = x
    for naam, t in velden.items():
        lo, hi = LENGTE.get(naam, (10, 200))
        if not isinstance(t, str) or not lo <= len(t) <= hi:
            f.append(f"'{naam}' moet {lo} tot {hi} tekens zijn (nu {len(t) if isinstance(t, str) else 'geen tekst'})")
            continue
        f += [f"'{naam}' bevat {wat}" for p, wat in MAG_NIET if re.search(p, t)]
    if f:
        return f, None

    e, b, t = c['eerste'].get('id'), c['planB'].get('id'), c['toer'].get('id')
    if e not in piste:
        f.append(f"'eerste.id' moet een van {sorted(piste)} zijn")
    if b not in piste or b == e:
        f.append("'planB.id' moet een ander skigebied zijn dan de eerste keus")
    if t is not None and t not in toer:
        f.append(f"'toer.id' moet null zijn of een van {sorted(toer)}")
    if c['zekerheid'].get('niveau') not in ZEKER:
        f.append(f"'zekerheid.niveau' moet een van {ZEKER} zijn")
    if f:
        return f, None
    for x in (e, b):
        m = (piste[x]['skigebied_meldt'] or {}).get('liften_open')
        if m and m.startswith('0/'):
            f.append(f'{x}: alle liften zijn dicht volgens het skigebied')
    top = max_zekerheid(piste[e])
    if ZEKER.index(c['zekerheid']['niveau']) > ZEKER.index(top):
        f.append(f"zekerheid mag hooguit '{top}' zijn: de weermodellen liggen te ver uit elkaar")

    stoot = lambda p: (p['dag'].get('windstoot_boven_kmu') or {}).get('mediaan') or 0
    if stoot(piste[e]) > 60 and not re.search(r'(?i)lift', c['wind']):
        f.append(f"'wind' moet waarschuwen dat liften dicht kunnen: stoten rond {round(stoot(piste[e]))} km/u bij de eerste keus")
    if t and stoot(toer[t]) > 60:
        f.append(f"toer '{t}' mag niet: stoten boven 60 km/u op de top")

    # Lawine: het niveau komt altijd uit het bulletin, nooit uit de AI-tekst
    alle = [p['lawine'] for p in g['plekken'] if p['lawine']]
    niveau = max((l['niveau_max'] for l in alle), default=None)
    geldig = bool(alle) and all(l['geldt_voor_deze_dag'] for l in alle)
    if niveau and not re.search(rf'\b{niveau}\b', c['lawine']):
        f.append(f"'lawine' moet het hoogste niveau ({niveau}) noemen")
    if not geldig and not re.search(r'(?i)bulletin', c['lawine']):
        f.append("'lawine' moet zeggen dat het bulletin voor deze dag er nog niet is")
    if t:
        l = toer[t]['lawine']
        n = l['niveau_max'] if l else None
        if toer[t]['typ'] != 'pad' and (n is None or n >= 3 or not l['geldt_voor_deze_dag']):
            f.append(f"toer '{t}' mag niet: bij niveau 3+, of zonder geldig bulletin, alleen een route over pad (dolomitenhuette, compedal) of null")
        if n and n >= 4:
            f.append("bij lawineniveau 4 of 5 moet 'toer.id' null zijn")
    if f:
        return f, None

    kort = lambda v: v and {k: v[k] for k in ('mediaan', 'laagst', 'hoogst')}
    tabel = []
    for p in piste.values():
        if p['ver'] and p['id'] not in (e, b):
            continue
        r, s = p['skigebied_meldt'] or {}, next((x for x in p['gemeten'].values() if x['sneeuwhoogte_cm'] is not None), None)
        tabel.append({'id': p['id'], 'naam': p['naam'], 'liften': r.get('liften_open'),
                      'gemeten_cm': round(s['sneeuwhoogte_cm']) if s else None, 'meethoogte': s['hoogte_m'] if s else None,
                      'nacht': kort(p['dag']['sneeuw_nacht_ervoor_cm']), 'dag': kort(p['dag']['sneeuw_overdag_cm']), 'erna': kort(p['dag']['sneeuw_nacht_erna_cm']),
                      'wind': kort(p['dag']['windstoot_boven_kmu'])})
    uit = {'voor': c['voor'], 'gemaakt': nu.replace(microsecond=0).astimezone().isoformat(), 'kort': c['kort'],
           'zekerheid': {'niveau': c['zekerheid']['niveau'], 'uitleg': c['zekerheid']['uitleg']},
           'eerste': {'id': e, 'naam': piste[e]['naam'], 'waarom': c['eerste']['waarom']},
           'planB': {'id': b, 'naam': piste[b]['naam'], 'waarom': c['planB']['waarom']},
           'toer': {'id': t, 'naam': toer[t]['naam'] if t else None, 'advies': c['toer']['advies']},
           'lawine': {'niveau': niveau, 'geldig': geldig, 'tekst': c['lawine']}, 'wind': c['wind'],
           'ochtend': checks, 'gisteren': c.get('gisteren', ''), 'tabel': tabel}
    return [], uit


def git(*a, check=True):
    r = subprocess.run(['git', '-C', str(ROOT), *a], capture_output=True, text=True, encoding='utf8')
    if check and r.returncode:
        raise RuntimeError(f"git {a[0]}: {(r.stderr or r.stdout).strip()}")
    return r


def main():
    sys.stdout.reconfigure(encoding='utf8')
    lees = lambda n: json.loads((WERK / n).read_text(encoding='utf8'))
    try:
        c, g = lees('concept.json'), lees('gegevens.json')
        fouten, uit = controleer(c, g, dt.datetime.now())
    except (OSError, ValueError, AttributeError, TypeError) as e:
        fouten, uit = [f'bestand onleesbaar of verkeerd opgebouwd: {e}'], None
    if fouten:
        print('AFGEKEURD, er is niets online gezet:', *fouten, sep='\n- ')
        return 1
    if '--test' in sys.argv:
        (WERK / 'advies-test.json').write_text(json.dumps(uit, ensure_ascii=False, indent=1), encoding='utf8')
        print('GOEDGEKEURD (test): zie avond/werk/advies-test.json')
        return 0
    if git('branch', '--show-current').stdout.strip() != 'main':
        print('GESTOPT: de map staat niet op de tak main, er is niets online gezet.')
        return 1
    if not git('config', 'user.email').stdout.strip().endswith('@users.noreply.github.com'):
        print('GESTOPT: git gebruikt niet het anonieme GitHub-adres, er is niets online gezet.')
        return 1
    (ROOT / 'advies.json').write_text(json.dumps(uit, ensure_ascii=False, indent=1) + '\n', encoding='utf8', newline='\n')
    bestanden = ['advies.json']
    try:
        import sneeuw
        sneeuw.bewaar()
        bestanden.append('sneeuw.json')
    except Exception as e:  # het advies gaat voor; alleen de vergelijking van morgen ontbreekt dan
        print(f'LET OP: sneeuwvoorspelling niet bewaard ({e})')
    git('add', '--', *bestanden)
    git('commit', '-m', f"Avondadvies voor {uit['voor']}",
        '-m', 'Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>', '--', *bestanden)
    if git('push', 'origin', 'main', check=False).returncode:
        git('pull', '--rebase', '--autostash', 'origin', 'main')
        git('push', 'origin', 'main')
    print(f"ONLINE: avondadvies voor {uit['voor']} staat binnen enkele minuten op https://martins-ai-bieb.github.io/skiweer-lienz/")
    return 0


if __name__ == '__main__':
    sys.exit(main())
