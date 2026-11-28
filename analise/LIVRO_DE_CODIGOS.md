# Livro de códigos — amostra codificada (etapa 2)

Cada item da amostra (480 comentários ou respostas, 80 por grupo de vídeo, sorteio estratificado com semente 2026) recebeu **um único código**, segundo o Quadro 1 do artigo, ampliado com a categoria K.

| Código | Categoria | Conta como viés machista? | Descrição resumida |
|---|---|---|---|
| C | Culpabilização da vítima | sim | Atribui à mulher a responsabilidade pela violência sofrida (conduta, escolhas, “alguma coisa ela fez”). |
| O | Ofensa moral ou sexual | sim | Desqualifica a vítima ou as mulheres com termos morais ou sexuais. |
| V | Vitimização masculina e ataque à lei | sim | Apresenta homens como vítimas do sistema; trata a Lei Maria da Penha ou o feminicídio como mentira, exagero ou instrumento de “falsas acusações”. |
| A | Aprovação da violência contra a mulher | sim | Justifica ou aprova a agressão ou a morte da mulher. |
| P | Controle e posse | sim | Defende o controle do homem sobre a mulher (ciúme como direito, posse). |
| X | Contestação | não | Rebate explicitamente discursos machistas ou de culpabilização. |
| K | Cultura da violência punitiva | não | Defende penas vedadas pela Constituição (pena de morte, prisão perpétua — art. 5º, XLVII) ou punições extralegais contra o agressor (castração, linchamento, execução). |
| N | Neutro / outros | não | Lamentos, comentários sobre o vídeo ou a investigação, condenação ao agressor sem punitivismo, conversas paralelas. |

Viés machista = C, O, V, A ou P.

## Checagem dupla

1. **Recodificação cega**: 120 itens (25%) sorteados, reapresentados em nova ordem e recodificados sem acesso aos códigos anteriores. Concordância 98,3%, κ de Cohen = 0,95; concordância de 100% na distinção com/sem viés machista. Coluna `recodificacao_cega` em `amostra_codigos.csv`.
2. **Recálculo independente**: `verificacao.py` recalcula os números de `resultados.json` só com a biblioteca padrão do Python (sem pandas) e não encontrou divergências.

3. **Precisão do dicionário**: leitura de amostras aleatórias dos itens marcados pelo dicionário. Viés machista: 79 de 120 confirmados (65,8%; IC95% 57,0–73,7). Cultura punitiva: 77 de 100 (77,0%; IC95% 67,8–84,2). Arquivos `precisao_dicionario_*.csv` (S = confirmado, N = falso positivo). Nessa leitura, um texto em defesa de Maria da Penha publicado 67 vezes pelo mesmo perfil, marcado por citar os argumentos que refutava, foi reclassificado como contestação (`classificar.py`, seção "revisão manual").

A codificação foi feita com o apoio do modelo de linguagem Claude (Anthropic), sob o livro de códigos acima. Recomenda-se validação por avaliadores humanos independentes antes de usos que dependam de cada código individual.
