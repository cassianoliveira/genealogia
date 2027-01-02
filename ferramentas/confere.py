#!/usr/bin/env python3
"""Confere os dados da árvore antes de publicar.

Uso: python3 ferramentas/confere.py [arquivo.html] [--elos] [--base REF] [--impacto CÓDIGO]

Reprova (saída 1): pai ou fonte inexistente, sexo trocado, laço, data impossível
sem explicação em avisos.json, "provado" sem documento, "provado" ou "certo"
apoiado só em fonte lida em trecho, "conflito" sem duas fontes, dado de pessoa viva, foto que falta ou que
não é imagem, travessão no texto, marca de leitura mal escrita,
número de pessoas na descrição do site diferente do total. Com --base HEAD, compara
com a versão publicada e reprova se sumir pessoa, fonte, pai, mãe, data, foto ou documento,
ou se uma ligação deixar de ser "provado" ou "certo", sem motivo escrito em retirados.json. Com --elos, mostra duas filas de ligações sem prova:
a de Branca Dias (quantos caminhos passam pelo elo) e a da árvore inteira
(quantos antepassados se perdem se o elo cair). Com --impacto mpm ou --impacto s46,
mostra o que cai se aquela pessoa ou fonte estiver errada. Não muda nada.
Precisa do Node, só para ler os dados que estão dentro da página.
"""
import datetime, json, os, re, subprocess, sys, tempfile
from collections import Counter
AQUI = os.path.dirname(os.path.abspath(__file__))
args = [a for a in sys.argv[1:] if not a.startswith('--')]
BASE = None
if '--base' in sys.argv:
    i = sys.argv.index('--base') + 1
    if i >= len(sys.argv): sys.exit('--base pede uma versão, por exemplo HEAD')
    BASE = sys.argv[i]; args.remove(BASE)
IMP = None
if '--impacto' in sys.argv:
    i = sys.argv.index('--impacto') + 1
    if i >= len(sys.argv): sys.exit('--impacto pede o código de uma pessoa ou de uma fonte, por exemplo mpm ou s46')
    IMP = sys.argv[i]; args.remove(IMP)
ARQ = args[0] if args else os.path.join(AQUI, '..', 'index.html')
RAIZES = {'ca': 'Cassiano', 'nt': 'Nathália'}
TRONCO = 'bd'
ANO = datetime.date.today().year
NOTAS = ('provado', 'certo', 'provável', 'família', 'conflito', 'pista')

def bloco(s, cab):
    i = s.index(cab) + len(cab) - 1
    op = s[i]; cl = {'{': '}', '[': ']'}[op]; d = 0; q = None; j = i
    while True:
        c = s[j]
        if q:
            if c == '\\': j += 1
            elif c == q: q = None
        elif c in '"\'`': q = c
        elif c == op: d += 1
        elif c == cl:
            d -= 1
            if d == 0: break
        j += 1
    js = 'process.stdout.write(JSON.stringify(eval("("+require("fs").readFileSync(0,"utf8")+")")))'
    return json.loads(subprocess.run(['node', '-e', js], input=s[i:j + 1], capture_output=True, text=True, check=True).stdout)

def carrega(arq):
    s = open(arq, encoding='utf8').read()
    return s, bloco(s, 'const P={'), bloco(s, 'const M=['), {x[0]: x for x in bloco(s, 'const SRC=[')}, bloco(s, 'const Q=[')

def tipo(S, k): return S[k][4] if len(S[k]) > 4 and S[k][4] else 'historiografia'

def so_trecho(S, k):
    """Fonte que ninguém abriu inteira na página citada: a descrição diz "lido só no trecho" ou parecido."""
    return bool(re.search(r'\blid[oa]s? (só )?n[oa]s? (trechos? (da busca|que a busca)|resumo do buscador)|lid[oa]s? só em trecho|não foi lid[oa]', S[k][2], re.I))

def nota(P, S, c, l):
    """Mesma regra da página (função passo)."""
    p = P[c]; g = (p.get('lp') or {}).get(l)
    if g: return g
    e = p.get('ev')
    if not e:
        o = {'primaria': 3, 'indice': 2, 'historiografia': 2, 'colaborativa': 1}; m = 0
        for k in p.get('r', []):
            if k == 'fam' or k not in S: continue
            v = o.get(tipo(S, k), 0)
            if v > m: m, e = v, tipo(S, k)
    if e in ('primaria', 'indice', 'historiografia', 'revisar'): return 'provável'
    if e == 'colaborativa': return 'família'
    return 'certo' if p.get('viv') or (p.get('by') or 0) > 1900 else 'família'

def confere(s, P, M, S, Q):
    """Devolve (erros, alertas de data)."""
    er, al = [], []
    y = lambda k, c: P[k].get(c) if k in P else None
    if '\u2014' in s: er.append('travessão no arquivo')
    for k, p in P.items():
        b, dy = p.get('by'), p.get('dy')
        if b and dy and dy < b: er.append(f'{p["n"]} morre antes de nascer')
        if b and dy and dy - b > 100: al.append((f'idade:{k}', f'{p["n"]} viveu {dy - b} anos'))
        for r in p.get('r', []):
            if r not in S: er.append(f'{p["n"]}: fonte {r} não existe')
        if p.get('viv') and (set(p) - {'n', 'sh', 's', 'f', 'm', 'id', 'lp', 'viv', 'vb', 'ev'} or p.get('ev') not in (None, 'primaria')):
            er.append(f'{p["n"]}: pessoa viva com dado a mais')
        for l, sx, nome, lo, hi in (('m', 'f', 'mae', 14, 48), ('f', 'm', 'pai', 14, 75)):
            x = p.get(l)
            if not x: continue
            if x not in P: er.append(f'{p["n"]}: {nome} {x} não existe'); continue
            if P[x].get('s') != sx: er.append(f'{P[x]["n"]}: sexo não combina com {nome} de {p["n"]}')
            g = nota(P, S, k, l)
            if g not in NOTAS: er.append(f'{p["n"]}: nota {g} desconhecida')
            if g == 'provado' and not p.get('viv') and not any(r in S and tipo(S, r) == 'primaria' for r in p.get('r', [])):
                er.append(f'{p["n"]}: {nome} "provado" sem documento na ficha')
            rs = [r for r in p.get('r', []) if r in S and r != 'fam']
            if g == 'conflito' and len(rs) < 2: er.append(f'{p["n"]}: {nome} "conflito" sem as duas fontes que se contradizem')
            if g in ('provado', 'certo') and rs and all(so_trecho(S, r) for r in rs):
                er.append(f'{p["n"]}: {nome} "{g}" apoiado só em fonte lida em trecho')
            bx, dx = y(x, 'by'), y(x, 'dy')
            if b and bx and not lo <= b - bx <= hi: al.append((f'{nome}:{k}:{x}', f'{P[x]["n"]} teria {b - bx} anos no nascimento de {p["n"]}'))
            if b and dx and b > dx + (l == 'f'): er.append(f'{p["n"]} nasce depois da morte de {P[x]["n"]}')
    for m in M:
        for z in m[:2]:
            if z not in P: er.append(f'casamento com {z}, que não existe'); continue
            if m[2] and y(z, 'by') and not 13 <= m[2] - y(z, 'by') <= 75: al.append((f'casa:{z}:{m[2]}', f'{P[z]["n"]} casa com {m[2] - y(z, "by")} anos'))
            if m[2] and y(z, 'dy') and y(z, 'dy') < m[2]: er.append(f'{P[z]["n"]} casa depois de morrer')
        for r in (m[5] if len(m) > 5 and m[5] else []):
            if r not in S: er.append(f'casamento {m[0]} e {m[1]}: fonte {r} não existe')
    for q in Q:
        for z in q['p']:
            if z not in P: er.append(f'pergunta "{q["t"]}": {z} não existe')
    if 'const OC=[' in s:
        for f, m, rs, zs in bloco(s, 'const OC=['):
            for z in (f, m):
                if z and z not in P: er.append(f'lista de filhos: {z} não existe')
            for r in rs:
                if r not in S: er.append(f'lista de filhos de {f}: fonte {r} não existe')
            for n, _ in zs:
                for z in P:
                    if P[z]['n'].lower() == n.lower() and (f and P[z].get('f') == f or m and P[z].get('m') == m): er.append(f'{n} já tem ficha ({z}) e está repetido na lista')
            for n, a in zs:
                an = [int(x) for x in re.findall(r'\d{4}', a)]; mae, pai = y(m, 'dy') if m else None, y(f, 'dy') if f else None
                nasc = an[0] if an and not a.startswith('–') else None
                if nasc and '–' not in a and nasc >= ANO - 110: er.append(f'{n}: data de quem pode estar vivo')
                if nasc and mae and nasc > mae: er.append(f'{n} nasce depois da morte da mãe')
                if nasc and pai and nasc > pai + 1: er.append(f'{n} nasce depois da morte do pai')
                for z in (f, m):
                    bz = y(z, 'by') if z else None
                    if nasc and bz and not 12 <= nasc - bz <= (75 if z == f else 50): al.append((f'lista:{z}:{n}', f'{P[z]["n"]} teria {nasc - bz} anos no nascimento de {n}'))
    if 'const MOTIV={' in s:
        T = bloco(s, 'const MOTIV={')
        for k in T:
            if k not in P: er.append(f'motivo de {k}, que não existe')
        for k, p in P.items():
            for l in 'fm':
                g = (p.get('lp') or {}).get(l)
                if not p.get(l) or not g: continue
                t = T.get(k); t = t.get(l) if isinstance(t, dict) else t
                if not t: er.append(f'{p["n"]}: ligação "{g}" sem motivo escrito'); continue
                if len(t[0]) < 25: er.append(f'{p["n"]}: motivo curto demais')
                for r in t[1]:
                    if r not in S: er.append(f'{p["n"]}: motivo cita fonte {r}, que não existe')
                if g == 'provado' and not any(r in S and tipo(S, r) == 'primaria' for r in t[1]): er.append(f'{p["n"]}: motivo de "provado" sem documento')
    ids = re.findall(r'^"?(\w+)"?:\{ ?"?n"?:', s, re.M)
    for k in sorted({k for k in ids if ids.count(k) > 1}): er.append(f'código de ficha repetido: {k}')
    if 'const OI=[' in s:
        for k, rs, zs in bloco(s, 'const OI=['):
            if k not in P: er.append(f'lista de irmãos: {k} não existe'); continue
            if P[k].get('f') or P[k].get('m'): er.append(f'lista de irmãos de {k}: os pais têm ficha, use OC')
            for r in rs:
                if r not in S: er.append(f'lista de irmãos de {k}: fonte {r} não existe')
            for n, a in zs:
                if re.match(r'\d{4}$', a) and int(a) >= ANO - 110: er.append(f'{n}: data de quem pode estar vivo')
    cor = {}
    def laco(k):
        if cor.get(k) == 1: return True
        if cor.get(k) == 2: return False
        cor[k] = 1
        r = any(laco(P[k][l]) for l in 'fm' if P[k].get(l) in P)
        cor[k] = 2
        return r
    if any(laco(k) for k in P): er.append('alguém é antepassado de si mesmo')
    return er, al

def roteiro(s, P, S):
    """Roteiros do mapa: pessoa, fonte, lugar e ligação citados precisam existir."""
    if 'const VIA=[' not in s: return []
    PL = bloco(s, 'const PL={'); er = []
    for v in bloco(s, 'const VIA=['):
        for i, c in enumerate(v['c']):
            o = f'roteiro {v["n"]}, parada {i + 1}'
            t = c['x'] + c.get('h', '')
            er += [f'{o}: pessoa {k} não existe' for k in re.findall(r'\{(\w+)\}', t) if k not in P]
            er += [f'{o}: fonte {k} não existe' for k in re.findall(r'\[(\w+)\]', t) if k not in S]
            er += [f'{o}: lugar {k} não existe' for k in (c['p'], c.get('de', c['p'])) if k not in PL]
            er += [f'{o}: ligação de {f} não existe' for f, l in c.get('el', []) if P.get(f, {}).get(l) not in P]
            if c.get('de') and not c.get('mar') and c['de'] not in [z['p'] for z in v['c'][:i]]: er.append(f'{o}: sai por terra de um lugar em que a viagem não passou')
            if c.get('de') and c.get('dv') not in ('doc', 'livro', 'ded'): er.append(f'{o}: deslocamento sem tipo de prova')
            vivos = [P[k]['n'] for k in c.get('a', []) if P.get(k, {}).get('viv')]
            if vivos: er.append(f'{o}: pessoa viva no mapa')
    return er

def fotos(s, P):
    """Cada imagem citada precisa existir e ser imagem de verdade (site bloqueado devolve página de erro com nome .jpg)."""
    raiz = os.path.join(AQUI, '..'); er = []
    nomes = {p['ph'][0] for p in P.values() if p.get('ph')} | set(re.findall(r'(?:src|href)="([\w/-]+\.(?:jpg|png))"', s))
    if 'const FT={' in s: nomes |= {f'fotos/{k}.jpg' for k in bloco(s, 'const FT={')}
    if 'const DC=[' in s: nomes |= {f'fotos/{d["img"][0]}.jpg' for d in bloco(s, 'const DC=[') if d.get('img')}
    nomes |= {n for n in ('previa.jpg',) if n in s}
    for n in sorted(nomes):
        c = os.path.join(raiz, n)
        if not os.path.exists(c): er.append(f'foto {n} não existe'); continue
        with open(c, 'rb') as f: b = f.read()
        inteira = (b[:3] == b'\xff\xd8\xff' and b'\xff\xd9' in b[-64:]) if n.endswith('.jpg') else b[:8] == b'\x89PNG\r\n\x1a\n'
        if not inteira: er.append(f'foto {n} não é imagem ou veio cortada')
    for k, p in P.items():
        if p.get('viv') and p.get('ph'): er.append(f'{p["n"]}: foto de pessoa viva')
    return er

def marcas(s):
    """Colchetes das transcrições: [?palavra], [a|b], [ilegível], [em branco] e […]. Qualquer outro é erro de digitação."""
    er = []
    if 'const DC=[' not in s: return er
    for d in bloco(s, 'const DC=['):
        q = d.get('q') or ''
        if q.count('[') != q.count(']'): er.append(f'transcrição "{d["t"]}": colchete sem par')
        for m in re.findall(r'\[([^\]]*)\]', q):
            if not re.fullmatch(r'\?[^?|]+|[^?|]+(\|[^?|]+)+|ilegível|em branco|…', m) or not (m[0] == '?' or '|' in m or m in ('ilegível', 'em branco', '…')):
                er.append(f'transcrição "{d["t"]}": marca [{m}] desconhecida')
    return er

def buscas(s, P):
    """Listas de pistas abertas e de buscas sem resultado."""
    er = []
    for cab, campos in (('const PA=[', 'pqon'), ('const BS=[', 'pqongd')):
        if cab not in s: continue
        for b in bloco(s, cab):
            falta = [c for c in campos if not b.get(c)]
            if falta: er.append(f'busca "{b.get("q")}": falta {", ".join(falta)}')
            for k in b.get('p', []):
                if k not in P: er.append(f'busca "{b.get("q")}": {k} não existe')
                elif P[k].get('viv'): er.append(f'busca "{b.get("q")}": {P[k]["n"]} é pessoa viva')
            if 'g' in campos and b.get('g') not in ('lido', 'perdido', 'parte', 'maquina'): er.append(f'busca "{b.get("q")}": alcance {b.get("g")} desconhecido')
    return er

def perdas(a, b):
    """O que existia na versão publicada (a) e não existe mais na nova (b). Devolve {código: frase}."""
    (sa, Pa, _, Sa, _), (sb, Pb, _, Sb, _) = a, b
    r = {}
    for k in Sa:
        if k not in Sb: r[f'fonte:{k}'] = f'sumiu a fonte {k}, {Sa[k][1]}'
    for k, p in Pa.items():
        if k not in Pb: r[f'pessoa:{k}'] = f'sumiu {p["n"]}'; continue
        n = Pb[k]
        for l, nome in (('f', 'pai'), ('m', 'mãe')):
            if not p.get(l): continue
            ga = nota(Pa, Sa, k, l)
            if n.get(l) != p[l]:
                r[f'{nome}:{k}'] = f'{p["n"]}: a ligação com {nome} {Pa[p[l]]["n"] if p[l] in Pa else p[l]} ({ga}) ' + ('foi trocada' if n.get(l) else 'sumiu')
            elif ga in ('provado', 'certo') and nota(Pb, Sb, k, l) not in ('provado', 'certo'):
                r[f'nota:{k}:{l}'] = f'{p["n"]}: {nome} era "{ga}" e agora é "{nota(Pb, Sb, k, l)}"'
        if n.get('viv'): continue
        for c, nome in (('b', 'nascimento'), ('d', 'morte'), ('ph', 'foto')):
            if p.get(c) and not n.get(c): r[f'{nome}:{k}'] = f'{p["n"]}: sumiu {nome}'
    if 'const DC=[' in sa:
        ch = lambda s: {(d['r'], d['p'][0]): d['t'] for d in bloco(s, 'const DC=[')} if 'const DC=[' in s else {}
        da, db = ch(sa), ch(sb)
        for x in da:
            if x not in db: r[f'documento:{x[0]}:{x[1]}'] = f'sumiu o documento "{da[x]}"'
    return r

def acima(P, k, v=None):
    v = set() if v is None else v
    if k in v or k not in P: return v
    v.add(k)
    for l in 'fm':
        if P[k].get(l): acima(P, P[k][l], v)
    return v

def caminhos(P, k, t, c=()):
    if k == t: yield c; return
    for l in 'fm':
        x = P.get(k, {}).get(l)
        if x: yield from caminhos(P, x, t, c + ((k, l),))

def origens(P, S, k, G):
    """Origens distintas da ficha. É um teto: a fonte pode falar da pessoa e não dos pais."""
    dono = {r: g for g, rs in G.items() if not g.startswith('_') for r in rs}
    ok, solta = set(), []
    for r in P[k].get('r', []):
        if r == 'fam' or r not in S: continue
        if r in dono: ok.add(dono[r])
        elif tipo(S, r) in ('primaria', 'indice'): ok.add(S[r][1])
        else: solta.append(S[r][1])
    return sorted(ok), solta

def perdidos(P, r, k, l):
    """Antepassados de r que somem se o elo k -> l cair (e que não chegam por outro ramo)."""
    v = set(); fila = [r]
    while fila:
        z = fila.pop()
        if z in v or z not in P: continue
        v.add(z)
        fila += [P[z][q] for q in 'fm' if P[z].get(q) and (z, q) != (k, l)]
    return len(acima(P, r)) - len(v)

def fila_arvore(P, S, r):
    """Ligações sem prova de uma pessoa, das que derrubam mais antepassados."""
    L = [(perdidos(P, r, k, l), P[k]['n'], P[P[k][l]]['n'], nota(P, S, k, l))
         for k in acima(P, r) for l in 'fm'
         if P[k].get(l) in P and not P[k].get('viv') and nota(P, S, k, l) not in ('provado', 'certo')]
    return sorted(L, key=lambda t: (-t[0], t[1]))

def descricao(s, P):
    """O total de pessoas, escrito à mão nos dois textos que aparecem ao compartilhar o site."""
    er = []
    for nome, attr in (('description', 'name'), ('og:description', 'property')):
        m = re.search(rf'<meta {attr}="{nome}" content="([^"]*)"', s)
        if not m: er.append(f'{nome}: não achei o texto da descrição'); continue
        n = re.search(r'(\d+) pessoas', m[1])
        if not n: er.append(f'{nome}: falta o número de pessoas')
        elif int(n[1]) != len(P): er.append(f'{nome}: diz {n[1]} pessoas, mas a árvore tem {len(P)}')
    return er

def firmes(P, S, r):
    """Quantos antepassados estão ligados só por elos provados ou certos."""
    v = set(); fila = [r]
    while fila:
        z = fila.pop()
        if z in v: continue
        v.add(z)
        fila += [P[z][q] for q in 'fm' if P[z].get(q) in P and nota(P, S, z, q) in ('provado', 'certo')]
    return len(v) - 1

def elos(P, S, G):
    """Ligações sem prova, das que sustentam mais caminhos e mais antepassados."""
    n = Counter(); tot = {}
    for r in RAIZES:
        cs = list(caminhos(P, r, TRONCO)) if r in P else []
        tot[r] = len(cs)
        for c in cs: n.update(set(c))
    dir_ = set().union(*(acima(P, r) for r in RAIZES if r in P))
    L = []
    for k in dir_:
        for l in 'fm':
            x = P[k].get(l)
            if x and not P[k].get('viv'):
                g = nota(P, S, k, l)
                if g not in ('provado', 'certo'): L.append((n[(k, l)], len(acima(P, x)), k, l, x, g))
    return tot, sorted(L, key=lambda t: (-t[0], -t[1], t[2]))

def sem(P, r, cortes):
    """Antepassados de r que continuam ligados depois de tirar as ligações em cortes (e as pessoas em cortes)."""
    v = set(); fila = [r]
    while fila:
        z = fila.pop()
        if z in v or z not in P or z in cortes: continue
        v.add(z)
        fila += [P[z][q] for q in 'fm' if P[z].get(q) and (z, q) not in cortes]
    return v

def impacto(s, P, M, S, x):
    """O que depende de uma pessoa ou de uma fonte. Olha os códigos, não os nomes escritos nos textos."""
    nome = lambda k: P[k]['n']
    T = bloco(s, 'const MOTIV={') if 'const MOTIV={' in s else {}
    fila = []
    if x in P:
        fila.append(f'Se {nome(x)} não for quem se pensa:')
        cortes = {x}; firme = []
    elif x in S:
        fila.append(f'Se a fonte {x} estiver errada ou falar de outra pessoa: {S[x][1]}')
        cortes, firme = set(), []
        for k, p in P.items():
            if p.get('viv'): continue
            for l in 'fm':
                if p.get(l) not in P: continue
                t = T.get(k); t = t.get(l) if isinstance(t, dict) else t
                cita = set(t[1]) if t else set(p.get('r', []))
                if x not in cita: continue
                g = nota(P, S, k, l); resto = [r for r in cita if r != x and r in S]
                # "provado" precisa de documento; as outras notas, de outra fonte que não seja só árvore colaborativa
                vale = [r for r in resto if tipo(S, r) == 'primaria'] if g == 'provado' else [r for r in resto if tipo(S, r) != 'colaborativa']
                txt = f'{nome(k)} <- {nome(p[l])} | {g}'
                if g == 'certo' and vale and tipo(S, x) == 'primaria' and not any(tipo(S, r) == 'primaria' for r in resto): fila.append(f'  deixa de ser "certo": {txt} | só sobra livro ou índice: {", ".join(sorted(vale))}')
                elif vale: firme.append(f'{txt} | outras fontes, conferir se bastam: {", ".join(sorted(vale))}')
                else: cortes.add((k, l)); fila.append(f'  perde o apoio: {txt}' + (f' | sobra {", ".join(sorted(resto))}' if resto else ''))
    else: sys.exit(f'não conheço {x}: use o código de uma pessoa ou de uma fonte')
    for t in firme: fila.append('  ainda tem apoio: ' + t)
    for r in RAIZES:
        if r not in P: continue
        a = acima(P, r); b = sem(P, r, cortes); fora = sorted(a - b, key=lambda k: P[k].get('by') or 0, reverse=True)
        if not fora: fila.append(f'{RAIZES[r]}: nenhum antepassado perdido'); continue
        fila.append(f'{RAIZES[r]}: perde {len(fora)} de {len(a) - 1} antepassados: ' + ', '.join(map(nome, fora[:12])) + (f' e mais {len(fora) - 12}' if len(fora) > 12 else ''))
        if TRONCO in a: fila.append('  Branca Dias ' + ('continua ligada por outro caminho' if TRONCO in b else 'deixa de estar ligada'))
    casa = [f'{nome(m[0])} e {nome(m[1])}' for m in M if m[0] in P and m[1] in P and (x in m[:2] or x in (m[5] if len(m) > 5 and m[5] else []))]
    if casa: fila.append('Casamentos a rever: ' + '; '.join(casa))
    docs = [d['t'] for d in bloco(s, 'const DC=[') if x == d.get('r') or x in d.get('p', [])] if 'const DC=[' in s else []
    if docs: fila.append('Documentos a rever: ' + '; '.join(docs))
    if x in S:
        fichas = [nome(k) for k, p in P.items() if x in p.get('r', [])]
        if fichas: fila.append(f'Fichas que citam a fonte: {len(fichas)}: ' + ', '.join(fichas[:20]) + (f' e mais {len(fichas) - 20}' if len(fichas) > 20 else ''))
    # textos: a narrativa e a linha do tempo citam {pessoa} e [fonte]
    marca = '{' + x + '}' if x in P else '[' + x + ']'
    n = [i for i, t in enumerate(s.split('\n'), 1) if marca in t and len(t) > 120]
    if n: fila.append(f'Textos a reler: {len(n)} trechos, nas linhas {", ".join(map(str, n[:15]))} do arquivo')
    return fila

if __name__ == '__main__':
    s, P, M, S, Q = carrega(ARQ)
    er, al = confere(s, P, M, S, Q)
    er += roteiro(s, P, S) + fotos(s, P) + marcas(s) + buscas(s, P) + descricao(s, P)
    if BASE:
        g = subprocess.run(['git', '-C', os.path.join(AQUI, '..'), 'show', f'{BASE}:index.html'], capture_output=True, text=True, encoding='utf8')
        if g.returncode: er.append(f'não consegui ler a versão publicada ({BASE}): sem ela, não dá para saber o que sumiu')
        else:
            with tempfile.NamedTemporaryFile('w', suffix='.html', delete=False, encoding='utf8') as t: t.write(g.stdout)
            try: pe = perdas(carrega(t.name), (s, P, M, S, Q))
            finally: os.remove(t.name)
            rt = json.load(open(os.path.join(AQUI, 'retirados.json'), encoding='utf8'))
            for k, q in pe.items():
                if len(rt.get(k, '')) < 15: er.append(f'perda sem motivo [{k}]: {q}')
                else: print(f'retirado com motivo [{k}]: {q}')
            for k in rt:
                if not k.startswith('_') and k not in pe: print('motivo que já pode sair de retirados.json:', k)
    tr = [k for k in S if so_trecho(S, k)]
    av = json.load(open(os.path.join(AQUI, 'avisos.json'), encoding='utf8'))
    for k, t in al:
        if k not in av: er.append(f'data a explicar [{k}]: {t}')
    velhos = [k for k in av if not k.startswith('_') and k not in dict(al)]
    print(f'{len(P)} pessoas, {len(S)} fontes, {len(al)} alertas de data ({sum(k in av for k, _ in al)} explicados)')
    print(f'{len(tr)} fontes lidas só em trecho: {", ".join(tr) or "nenhuma"}')
    for k in velhos: print('aviso que já pode sair de avisos.json:', k)
    for e in er: print('ERRO', e)
    if '--elos' in sys.argv:
        G = json.load(open(os.path.join(AQUI, 'origens.json'), encoding='utf8'))
        tot, L = elos(P, S, G)
        print('\nCaminhos até Branca Dias:', ', '.join(f'{RAIZES[r]} {n}' for r, n in tot.items()))
        for c, a, k, l, x, g in L[:25]:
            o, solta = origens(P, S, k, G)
            print(f'{c} caminhos, {a} antepassados | {P[k]["n"]} <- {P[x]["n"]} | {g} | origens: {"; ".join(o) or "nenhuma verificada"}' + (f' | não verificadas: {len(solta)}' if solta else ''))
        for r in RAIZES:
            if r not in P: continue
            print(f'\nFila da árvore, {RAIZES[r]}: {len(acima(P, r)) - 1} antepassados, {firmes(P, S, r)} ligados só por elos provados ou certos')
            for n, a, b, g in fila_arvore(P, S, r)[:8]: print(f'perde {n} | {a} <- {b} | {g}')
    if IMP: print('\n' + '\n'.join(impacto(s, P, M, S, IMP)))
    print('OK' if not er else f'{len(er)} erro(s)')
    sys.exit(1 if er else 0)
