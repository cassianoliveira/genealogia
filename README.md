# De Branca Dias a Cassiano e Nathália

Árvore genealógica interativa: gráfico em leque, linha do tempo, mapa com viagem guiada, narrativa em capítulos, carta genealógica em A2 e lista de fontes.

O site é estático: `index.html`, as imagens da carta, os retratos `foto-*.jpg` e a pasta `fotos/`. Não há etapa de build. A pasta `p/` tem uma página de entrada por pessoa falecida, só para o link mostrar nome e datas no WhatsApp; ela leva à ficha em `index.html#pessoa/id`. Pessoa viva não tem página ali.

## Publicar no GitHub Pages

1. Envie estes arquivos para a raiz da branch `main` do repositório.
2. Em **Settings → Pages**, escolha **Deploy from a branch**, branch `main`, pasta `/ (root)`.
3. O endereço fica `https://<seu-usuário>.github.io/<nome-do-repositório>/`.

## O que não combina

`CONTRA`, logo depois de `MOTIV`, guarda o que pesa contra a ligação de cada pessoa com os pais. Aparece na ficha, embaixo do motivo. Só entra o que foi visto em papel, livro ou na própria árvore.

## Conferir antes de publicar

`python3 ferramentas/confere.py` lê os dados de `index.html` e reprova pai ou fonte inexistente, data impossível, "provado" sem documento, "provado" ou "certo" apoiado só em fonte lida em trecho, foto que falta ou que não é imagem, dado de pessoa viva, e número de pessoas na descrição do site (`description` e `og:description`) diferente do total. Alerta de data já examinado fica explicado em `ferramentas/avisos.json`. Com `--elos`, lista as ligações sem prova, das mais pesadas para as mais leves.

**O que cai se algo estiver errado.** `python3 ferramentas/confere.py --impacto mpm` (código de uma pessoa) ou `--impacto s46` (código de uma fonte) lista as ligações que perdem o apoio, as que ainda têm outra fonte, os antepassados que se soltam e os casamentos, documentos e textos a reler. Não muda nenhum dado. Uma segunda fonte que só copia a primeira conta como apoio, então confira se ela basta.

**Trava contra perda.** `python3 ferramentas/confere.py --base HEAD` compara com a última versão publicada e reprova se sumir pessoa, fonte, pai, mãe, data de nascimento ou de morte, foto ou documento, ou se uma ligação deixar de ser "provado" ou "certo". Quando a retirada é de propósito, o motivo vai em `ferramentas/retirados.json`, com o código que o programa mostra. Depois de publicado, a linha sai de lá e o caso fica em `descartados.md`. Roda sozinha antes de cada publicação.

**Marcas nas transcrições.** `[?palavra]` é leitura provável; `[palavra|outra]`, duas leituras possíveis; `[ilegível]`, ninguém leu; `[em branco]`, vazio no original; `[…]`, trecho pulado. A página mostra as dúvidas com pontilhado e uma legenda.

**Buscas no site.** A aba Perguntas tem três listas: perguntas, pistas abertas (`PA` em `index.html`) e buscas sem resultado (`BS`). Só `lido` diz que o registro não está no livro; `maquina` é busca do computador e `parte`, leitura incompleta. O diário completo continua em `buscas.md`.

Toda ligação com nota escolhida à mão tem uma frase que explica o porquê, com a fonte (`MOTIV`). O programa reprova ligação sem motivo, motivo curto demais e "provado" cujo motivo não cita documento.

Antes de dar uma ligação nova como "provado":

1. Outro leitor relê o registro sem saber o que o primeiro concluiu, e só depois se compara.
2. Procurar um homônimo no mesmo lugar, nascido até cinco anos antes ou depois, e anotar o resultado em `buscas.md`. Se houver um que também sirva, a nota fica em "provável" até um papel separar os dois.

Quem já foi testado e não é da família, com o motivo: `descartados.md`.

Para conversar com a família: `conversa-familia.md`, que separa o que a pessoa viu, ouviu contar e supõe.

Procurar um nome em textos baixados, com todas as formas já vistas: `python3 ferramentas/procura.py livro.txt --nome Louzada`. As formas ficam em `ferramentas/grafias.json`; livro, folha, termo e imagem de cada papel, em `registros.md`.

## O mundo em volta

- Procurar história local, mapa antigo, carta e relato de viajante do mesmo lugar e dos mesmos anos.
- Seca, guerra, enchente ou epidemia só entra na vida de alguém com duas provas: uma fonte diz que chegou àquele lugar, e um registro nosso põe a pessoa lá naquele tempo. Sem a segunda, o evento fica só como fato do lugar, sem nomes.
- Nunca inventar o que alguém sentiu ou fez.

Diários: `buscas.md` (o que já foi procurado), `auditoria.md` (nota de cada ligação) e `lancamentos.md` (mudanças no FamilySearch).

A checagem e a contagem de origens se inspiram em ideias de [genealogy-toolkit](https://github.com/Tracery-Genealogy/genealogy-toolkit), [autoresearch-genealogy](https://github.com/mattprusak/autoresearch-genealogy) e [genealogy-research](https://github.com/sliday/genealogy-research). O limite para fonte lida em trecho veio de [genealogy-agent-skills](https://github.com/ItIsCuthNotCup/genealogy-agent-skills). A frase do porquê e a conferência às cegas vieram de [family-tree-research](https://github.com/chriswaalberg/family-tree-research). Nenhum código foi copiado.

## O mapa

- **Viagem guiada:** três roteiros. Cada parada tem data, lugar, texto com fonte, a nota da ligação entre pais e filhos (a mesma da árvore) e o tipo de prova do deslocamento: documento, livro ou dedução.
- **Todos os lugares:** selos que se juntam e se abrem com a aproximação, régua do tempo e filtro por pessoa.
- O traçado das rotas é ilustrativo. Pessoas vivas não têm lugar no mapa.
- Litoral: [Natural Earth](https://www.naturalearthdata.com/), domínio público. Navio: Lorc, [game-icons.net](https://game-icons.net/), CC BY 3.0. A ideia da viagem por capítulos veio de uma instrução do projeto Before Us.

## As fotos

- Retratos: só de quem já morreu.
- Lugares e épocas (`fotos/`): cada legenda traz autor, data, licença e link. Quando a imagem é de outra época ou de outra pessoa, a legenda diz.
- `fotos/doc-*.jpg`: trechos das *Denunciações de Pernambuco* (1593 a 1595), da cópia marcada como domínio público no Internet Archive. As imagens de registros do FamilySearch não são publicadas, porque os termos dele proíbem: a ficha traz a transcrição, um desenho da página e o link.
- IBGE, *Enciclopédia dos Municípios Brasileiros*, vol. 16 (1959): domínio público. Recortadas, com a trama da impressão suavizada.
- Wikimedia Commons: imagens reduzidas. As licenças CC BY e CC BY-SA valem para cada foto, não para o resto do site.

## Página de início

A aba Início é montada por `drawIni()`. Os números saem dos dados e só contam pessoas falecidas, fora o total de pessoas.

- `DST`: destaques, `[pessoa, frase]`. A frase tem de estar também na ficha ou na narrativa.
- `NOV`: novidades, a mais nova em cima. Trocar a cada pesquisa publicada.
- `ESP`: pedidos a arquivos sem resposta. Tirar quando a resposta chegar.
- "Quem viveu mais" é uma lista só, com os 16 mais velhos. A marca "provado" vem de `IDP` e exige fonte para o nascimento **e** para a morte. Ter fonte primária na ficha não basta. `NVM` guarda os avisos curtos. `FORA` tira da lista quem tem datas impossíveis (Manuel de Vasconcelos, 1745 a 1860) até a data ser ao menos provável.

O mapa "Onde nasceram" (função `bolhas`) sai sozinho do campo `bp` das pessoas falecidas e dos lugares em `PL`. Bolhas vizinhas se juntam de longe e se separam ao aproximar. Contorno tracejado: só se sabe o estado ou a ilha.
