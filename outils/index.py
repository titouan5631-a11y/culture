"""Vérifie les données et reconstruit data/index.json. À lancer après chaque ajout."""
import json, pathlib, sys
R = pathlib.Path(__file__).resolve().parent.parent / 'data'
T = {'histoire','geo','societe','pouvoir','psycho','argent','eco','energie','geocachee','guerre','droit','medias','religions','sciences','arts'}
err, idx, n = [], {}, 0
ns = set()
def niv(q, w):
    if q.get('d') not in (1, 2, 3, 4): err.append(f'{w} : niveau d absent ou hors de 1 à 4 : {q.get("q")}')
def qcm(q, w):
    niv(q, w)
    if len(set(q.get('o', []))) != 8 or q.get('a') not in range(8) or not q.get('q') or len(q.get('e', '')) < 80: err.append(f'{w} : question invalide : {q.get("q")}')
for c in ('bank', 'chains', 'descentes', 'sais', 'editions', 'ia'):
    idx[c] = sorted(f.stem for f in (R / c).glob('*.json'))
    for s in idx[c]:
        w = f'{c}/{s}'
        try: d = json.loads((R / c / f'{s}.json').read_text(encoding='utf-8'))
        except Exception as x: err.append(f'{w} : illisible, {x}'); continue
        if c == 'bank':
            for q in d['qs']:
                qcm(q, w); n += 1
                if q.get('t') not in T: err.append(f'{w} : thème inconnu {q.get("t")}')
        elif c == 'chains':
            for q in d['items']:
                n += 1; niv(q, w)
                if len(set(q.get('s', []))) != 5 or q.get('t') not in T or not q.get('e'): err.append(f'{w} : chaîne invalide : {q.get("q")}')
        elif c == 'descentes':
            for x in d['items']:
                if len(x['qs']) != 5 or x.get('t') not in T: err.append(f'{w} : descente invalide : {x.get("title")}')
                for q in x['qs']: qcm(q, w); n += 1
        elif c == 'ia':
            for x in d['items']:
                m = [k for k in ('n','date','ch','title','one','how','ex','try','prompt','trap','src') if not x.get(k)]
                if m or x['n'] in ns: err.append(f'{w} : fiche IA {x.get("n")} incomplète ou en double : {m}')
                ns.add(x.get('n'))
        elif c == 'editions':
            if d.get('date') != s: err.append(f'{w} : la date ne correspond pas au nom du fichier')
            if set(d) - {'date','headline','culture','geo','news'}: err.append(f'{w} : champ non prévu')
if err: print('\n'.join(err)); sys.exit(1)
(R / 'index.json').write_text(json.dumps(idx, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
if ns != set(range(1, len(ns) + 1)): print('Numéros de fiches IA non continus'); sys.exit(1)
print(f'OK : {n} questions, {len(ns)} fiches IA')
