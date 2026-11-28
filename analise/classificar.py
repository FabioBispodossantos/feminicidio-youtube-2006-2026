"""Classifica vídeos (grupo do caso) e comentários (categorias do léxico)."""
import re
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from lexico import COMP, VIES_MACHISTA, NEGAVEIS, casa, norm  # noqa: E402

import os
# pasta com saida/comentarios_feminicidio_youtube.csv (gerado pelo Extrator; não publicado por conter dados pessoais)
BASE = Path(os.environ.get("BASE_COMENTARIOS", "."))
df = pd.read_csv(BASE / "saida" / "comentarios_feminicidio_youtube.csv", sep=";", low_memory=False)
df["Comentário"] = df["Comentário"].fillna("").astype(str)

# ---------------------------------------------------------------- grupos de vídeo
# Ordem de precedência: o primeiro critério que casar define o grupo.
GRUPOS = [
    ("Medida protetiva / monitoração eletrônica", r"medida protetiva|protetiva|tornozeleira|monitora|botao do panico|viva flor|descumpr"),
    ("Tentativa de feminicídio", r"tentativa de feminic|tenta matar|tentou matar|sobrevive|sobreviveu|ate(ou|ar|ia) fogo|esfaque|facadas|amputad|baleada"),
    ("Feminicídio por parceiro ou ex-parceiro", r"feminic|(assassinou|matou|matar|mata) (a |sua )?(propria )?(ex|mulher|esposa|companheira|namorada)|morta (pelo|por) (ex|marido|companheiro|namorado)|morta a tiros|morta com|encontrada morta|mata (a )?(ex|mulher|esposa|companheira|namorada)|matou (a )?(ex|mulher|esposa|companheira|namorada)|morta (pelo|por) (ex|marido|companheiro|namorado)|assassinad[ao] (pelo|por) (ex|marido|companheiro|namorado)|assassina (a )?(ex|mulher|esposa)"),
    ("Violência física e doméstica", r"agred|agress|espanc|violencia domestica|apanh|bate em|lesao|socos|maria da penha"),
]
CASOS = r"eloa|eliza|samudio|goleiro bruno|mercia|nakashima|spitzner|caparroz|mayara amaral|hickmann|gomide|pimenta neves|piovani|bianca lourenco|mariana thomaz|tainara|angela diniz|doca street|vanessa ricarte|matsunaga"


def grupo(titulo, caso):
    t = norm(titulo).translate(str.maketrans("4013", "aoie"))
    if isinstance(caso, str) and caso or re.search(CASOS, t):
        return "Caso de repercussão nacional"
    for nome, rx in GRUPOS:
        if re.search(rx, t):
            return nome
    return "Outros temas relacionados"


vid = df[["ID do vídeo", "Título", "Caso de repercussão"]].drop_duplicates("ID do vídeo")
vid["Grupo"] = [grupo(t, c) for t, c in zip(vid["Título"], vid["Caso de repercussão"])]
df = df.merge(vid[["ID do vídeo", "Grupo"]], on="ID do vídeo")

# ---------------------------------------------------------------- comentários
txt = df["Comentário"].map(norm)
for k, rx in COMP.items():
    pre = txt.str.contains(rx)
    if k in NEGAVEIS:
        pre.loc[pre] = [casa(k, t) for t in txt[pre]]
    df[k] = pre
df["vies_machista"] = df[VIES_MACHISTA].any(axis=1)

# ---------------------------------------------------------------- revisão manual
# Na checagem dupla, os textos longos marcados pelo dicionário foram lidos. Um texto de
# cerca de 2.300 caracteres, publicado 67 vezes pelo mesmo perfil no mesmo vídeo, refuta a
# campanha de desinformação contra Maria da Penha e só foi marcado por citar os argumentos
# que contesta. Esses itens são reclassificados como contestação.
REVISADOS_CONTESTACAO = [r"revisionismo", r"legislac", r"laudo"]
rev = txt.str.contains(REVISADOS_CONTESTACAO[0]) & txt.str.contains(REVISADOS_CONTESTACAO[1]) & txt.str.contains(REVISADOS_CONTESTACAO[2])
df.loc[rev, VIES_MACHISTA + ["vies_machista", "manosfera", "motivo_passional"]] = False
df.loc[rev, "contestacao"] = True
df["revisado_manual"] = rev
df["Data"] = pd.to_datetime(df["Data do comentário"], errors="coerce")
df["Ano"] = df["Data"].dt.year
df.to_pickle("classificado.pkl")
print(df["Grupo"].value_counts())
print(df[VIES_MACHISTA + ["vies_machista", "violencia_punitiva", "contestacao"]].mean().round(4))
