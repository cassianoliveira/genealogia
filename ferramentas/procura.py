#!/usr/bin/env python3
"""Procura nomes em textos baixados com todas as formas da lista grafias.json.

Uso:
  python3 ferramentas/procura.py livro.txt [mais.txt ...] --nome Louzada
  python3 ferramentas/procura.py livro.txt --todos
  python3 ferramentas/procura.py livro.txt --nome Dourado --perto Oliveira

Ignora acento, maiúscula e espaço repetido, e junta palavra partida no fim da
linha. Marca com * a forma que ainda está em "testar". --perto mostra só os
trechos em que o outro nome aparece a até 120 letras. Achado é pista: abra a
página antes de usar.
"""
import argparse, json, os, re, unicodedata
AQUI = os.path.dirname(os.path.abspath(__file__))

def limpa(t):
    t = re.sub(r'(\w)-\s*\n\s*(\w)', r'\1\2', t)
    t = ''.join(c for c in unicodedata.normalize('NFD', t) if not unicodedata.combining(c))
    return re.sub(r'\s+', ' ', t).lower()

def formas(g, nome):
    return [(f, True) for f in g[nome]['vistas']] + [(f, False) for f in g[nome].get('testar', [])]

def acha(texto, forma):
    return [m.start() for m in re.finditer(r'(?<!\w)' + re.escape(limpa(forma)) + r'(?!\w)', texto)]

if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('textos', nargs='+'); a.add_argument('--nome', action='append', default=[])
    a.add_argument('--todos', action='store_true'); a.add_argument('--perto'); a.add_argument('--max', type=int, default=6)
    a = a.parse_args()
    G = {k: v for k, v in json.load(open(os.path.join(AQUI, 'grafias.json'), encoding='utf8')).items() if k[0] != '_'}
    nomes = list(G) if a.todos else a.nome
    if not nomes: raise SystemExit('Diga --nome ou --todos. Nomes: ' + ', '.join(G))
    for n in nomes:
        if n not in G: raise SystemExit(f'{n} não está em grafias.json')
    for arq in a.textos:
        t = limpa(open(arq, encoding='utf8', errors='ignore').read()); print('\n==', os.path.basename(arq))
        for n in nomes:
            for f, vista in formas(G, n):
                p = acha(t, f)
                if a.perto: p = [i for i in p if limpa(a.perto) in t[max(0, i - 120):i + 120]]
                if not p: continue
                print(f'{n}: {f}{"" if vista else " *"}: {len(p)}')
                if not a.todos:
                    for i in p[:a.max]: print('    ...' + t[max(0, i - 90):i + 130] + '...')
