# De Branca Dias a Cassiano e Nathália

Árvore genealógica interativa: gráfico em leque, linha do tempo, mapa de lugares, narrativa em capítulos, carta genealógica em A2 e lista de fontes.

O site é estático: `index.html` e as duas imagens da carta. Não há etapa de build.

## Publicar no GitHub Pages

1. Envie estes arquivos para a raiz da branch `main` do repositório.
2. Em **Settings → Pages**, escolha **Deploy from a branch**, branch `main`, pasta `/ (root)`.
3. O endereço fica `https://<seu-usuário>.github.io/<nome-do-repositório>/`.

## Conferir antes de publicar

`python3 ferramentas/confere.py` lê os dados de `index.html` e reprova pai ou fonte inexistente, data impossível, "provado" sem documento e dado de pessoa viva. Alerta de data já examinado fica explicado em `ferramentas/avisos.json`. Com `--elos`, lista as ligações sem prova, das mais pesadas para as mais leves.

Diários: `buscas.md` (o que já foi procurado), `auditoria.md` (nota de cada ligação) e `lancamentos.md` (mudanças no FamilySearch).

A checagem e a contagem de origens se inspiram em ideias de [genealogy-toolkit](https://github.com/Tracery-Genealogy/genealogy-toolkit), [autoresearch-genealogy](https://github.com/mattprusak/autoresearch-genealogy) e [genealogy-research](https://github.com/sliday/genealogy-research). Nenhum código foi copiado.
