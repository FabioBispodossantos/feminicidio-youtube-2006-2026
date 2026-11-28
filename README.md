# Feminicídio e violência contra a mulher no YouTube (2006–2026)

Levantamento de **2.763 reportagens em vídeo**, de **669 canais**, sobre feminicídio, tentativa de feminicídio e agressões contra mulheres praticadas por companheiros, maridos, namorados e ex-parceiros, com foco no Brasil. Os vídeos foram coletados no YouTube a partir de 128 termos de busca.

O material foi pensado como fonte documental complementar para pesquisa acadêmica sobre a Lei Maria da Penha, medidas protetivas e monitoração eletrônica de agressores.

## O que tem aqui

| Pasta | Conteúdo |
|---|---|
| `planilha/` | **Planilha Excel pronta**: base completa com link de cada vídeo e abas de resumo por ano, tipo de ocorrência, UF, vínculo com o agressor, caso de repercussão e canal (com gráfico) |
| `dados/reportagens_feminicidio_youtube.csv` | A mesma base em CSV (UTF-8) |
| `dados/comentarios_por_video.csv` | Totais de comentários, respostas e curtidas por vídeo (347.336 itens extraídos com o [extrator de comentários](https://github.com/FabioBispodossantos/extrator-comentarios-youtube)); sem dados pessoais |
| `dados/coleta_bruta.json` | Coleta original, sem filtros (3.008 vídeos) |
| `coletor/coletor_youtube.js` | Coletor que roda no console do navegador, **sem API e sem chave de acesso** |
| `coletor/termos_de_busca.json` | Os 128 termos pesquisados |
| `scripts/montar_base.py` | Filtra, classifica e gera o CSV e a planilha |

## Campos da base

`Nº`, `ID`, `Título`, `Canal`, `Canal jornalístico`, `Publicado (YouTube)`, `Ano de publicação (estimado)`, `Tipo de ocorrência`, `Vínculo com o agressor`, `UF citada`, `Caso de repercussão`, `Menciona medida protetiva`, `Menciona monitoração eletrônica`, `Duração`, `Visualizações`, `URL`, `Termo de busca`.

## Estratégia de busca

- **Por ano (2006–2026)**: "mulher assassinada pelo marido", "violência doméstica… companheiro" (até 2014, antes da Lei 13.104/2015) e "feminicídio… ex-companheiro" (a partir de 2015).
- **Casos de repercussão nacional**: Eloá Pimentel, Eliza Samudio, Mércia Nakashima, Tatiane Spitzner, Elaine Caparroz, Mayara Amaral, Sandra Gomide, Ângela Diniz, Bianca Lourenço, Mariana Thomaz, Tainara Souza Santos, Vanessa Ricarte, entre outros.
- **Emissoras e programas**: Fantástico, Jornal Nacional, Profissão Repórter, Domingo Espetacular, Cidade Alerta, Balanço Geral, SBT News, Brasil Urgente, Jornal da Band, CNN Brasil, TV Brasil, Metrópoles, BBC News Brasil, g1 e outros.
- **As 27 unidades da Federação.**
- **Medidas protetivas e monitoração eletrônica**: tornozeleira, descumprimento de medida protetiva, botão do pânico, Programa Viva Flor (DF), além de recortes do Distrito Federal (Ceilândia, Samambaia).

## Como reproduzir

```bash
# 1. No navegador, em youtube.com, abra o console (F12) e cole coletor/coletor_youtube.js
#    await coletar(<conteúdo de termos_de_busca.json>)
#    baixarColeta()            -> salva coleta_bruta.json
# 2. Gere a base e a planilha
pip install -r requirements.txt
python scripts/montar_base.py dados/coleta_bruta.json
```

## Análise dos comentários (`analise/`)

Scripts usados no artigo *Quando a culpa muda de lugar: machismo, culpabilização da vítima e cultura da violência em 347 mil comentários do YouTube sobre violência contra a mulher* (Santos, 2026).

| Arquivo | O que faz |
|---|---|
| `lexico.py` | Dicionário de expressões regulares por mecanismo discursivo, com filtro de negação |
| `classificar.py` | Classifica cada vídeo em um de seis grupos (pelo título) e aplica o dicionário aos comentários |
| `resultados.py` | Calcula todos os números do artigo (IC de Wilson, qui-quadrado, engajamento, perfis, série anual) e grava `resultados.json` |
| `verificacao.py` | Recalcula os números de forma independente, só com a biblioteca padrão |
| `estratificacao.py` | Taxas por mil itens segundo período, posição na conversa, tempo desde o 1º comentário, popularidade, enquadramento do título, caso, canal e vínculo; grava `estratificacao.json` |
| `precisao_dicionario_machista.csv`, `precisao_dicionario_punitiva.csv` | Leitura de amostras de itens marcados pelo dicionário (precisão de 65,8% e 77,0%) |
| `LIVRO_DE_CODIGOS.md` | Categorias da codificação da amostra e descrição da checagem dupla |
| `amostra_codigos.csv` | Códigos dos 480 itens da amostra e da recodificação cega, ligados apenas aos IDs do comentário e do vídeo |
| `resultados.json` | Números agregados usados no artigo |

O corpus completo (347.336 comentários, coletados com o [Extrator de Comentários do YouTube](https://github.com/FabioBispodossantos/extrator-comentarios-youtube)) **não é publicado** porque contém nomes de perfis e textos de pessoas físicas (LGPD). Para reproduzir, gere o CSV com o extrator a partir de `dados/reportagens_feminicidio_youtube.csv` e rode, com `BASE_COMENTARIOS` apontando para a pasta que contém `saida/comentarios_feminicidio_youtube.csv`:

```bash
cd analise
BASE_COMENTARIOS=/caminho/da/coleta python3 classificar.py
python3 resultados.py      # requer a amostra (sorteio estratificado, 80 por grupo, semente 2026)
BASE_COMENTARIOS=/caminho/da/coleta python3 verificacao.py
```

A coleta (26 a 28 nov. 2026), a codificação da amostra e a análise dos dados foram feitas com apoio do Claude (Anthropic), com checagem dupla: recodificação cega de 25% da amostra (κ = 0,95), recálculo independente de todos os números (sem divergências) e leitura de amostras dos itens marcados pelo dicionário para medir sua precisão.

**Fontes dos vídeos:** a lista completa das 2.763 reportagens, com título, canal, visualizações e endereço (URL) de cada vídeo, está em [`dados/reportagens_feminicidio_youtube.csv`](dados/reportagens_feminicidio_youtube.csv) e na planilha em `planilha/`.

## Limitações

- **Ano estimado.** O YouTube mostra datas relativas ("há 3 anos"), por isso o ano pode variar em ±1. É o ano de publicação do vídeo, não o ano do crime.
- **Classificação automática.** Tipo, vínculo, UF e caso foram inferidos pelo título e servem como triagem. É preciso validar na leitura antes de usar em análise.
- **Viés da busca.** A busca do YouTube favorece vídeos recentes e populares. Reportagens de 2006 a 2012 aparecem pouco, porque muitas nunca foram publicadas na plataforma ou já foram removidas.
- **Canais.** "Canal jornalístico = Verificar" marca canais que não foram reconhecidos pelo nome como veículos de imprensa, por exemplo assembleias legislativas, podcasts e canais de recortes.
- Data da coleta: 27/11/2026.

## Tecnologias

JavaScript (automação no navegador) · Python · pandas · openpyxl

---
Projeto de Fábio Bispo dos Santos.
