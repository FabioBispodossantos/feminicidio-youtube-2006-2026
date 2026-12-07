"""Calcula todos os números usados no artigo (versão A: pandas)."""
import json
import math
from collections import Counter

import pandas as pd

df = pd.read_pickle("classificado.pkl")
am = pd.read_pickle("amostra.pkl")
if "Grupo" not in am.columns:
    am = am.merge(df[["ID do comentário", "Grupo"]].drop_duplicates("ID do comentário"), on="ID do comentário", how="left")
cod = {int(x[:-1]): x[-1] for x in open("cod1.txt").read().split()}
am["cod"] = am["n"].map(cod)
MACH = set("COVAP")
am["mach"] = am["cod"].isin(MACH)
R = {}


def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return round(100 * (c - h), 1), round(100 * (c + h), 1)


# ---- corpus
R["itens"] = len(df)
R["comentarios"] = int((df["Tipo"] == "comentário").sum())
R["respostas"] = int((df["Tipo"] == "resposta").sum())
R["videos_com_coment"] = int(df["ID do vídeo"].nunique())
R["autores"] = int(df["Autor"].nunique())
R["canais"] = int(df["Canal"].nunique())
R["grupos_itens"] = df["Grupo"].value_counts().to_dict()
R["grupos_videos"] = df.drop_duplicates("ID do vídeo")["Grupo"].value_counts().to_dict()
R["periodo"] = [str(df["Data"].min().date()), str(df["Data"].max().date())]
R["por_ano"] = df["Ano"].value_counts().sort_index().astype(int).to_dict()

# ---- amostra codificada manualmente
R["amostra_cod"] = dict(Counter(am["cod"]))
tab = {}
for g, sub in am.groupby("Grupo"):
    k = int(sub["mach"].sum())
    tab[g] = {"n": len(sub), "machista": k, "pct": round(100 * k / len(sub), 1), "ic": wilson(k, len(sub)),
              "contestacao": int((sub["cod"] == "X").sum()), "punitivismo": int((sub["cod"] == "K").sum())}
R["amostra_por_grupo"] = tab
# estimativa ponderada pelo tamanho de cada grupo no corpus
pesos = df["Grupo"].value_counts(normalize=True)
# Estimativa estratificada sem arredondamento intermediário; IC sob AAS em cada estrato.
N = len(df)
if set(pesos.index) != set(tab):
    raise ValueError("Estratos da amostra e do corpus não coincidem")
p_hat = sum(pesos[g] * tab[g]["machista"] / tab[g]["n"] for g in tab)
var = sum(pesos[g]**2 * (1 - tab[g]["n"] / int((df["Grupo"] == g).sum())) *
          (tab[g]["machista"]/tab[g]["n"]) * (1-tab[g]["machista"]/tab[g]["n"]) /
          (tab[g]["n"]-1) for g in tab)
R["amostra_mach_ponderada"] = round(100*p_hat, 2)
R["amostra_mach_ponderada_ic95"] = [round(100*max(0,p_hat-1.96*math.sqrt(var)),2),
                                     round(100*min(1,p_hat+1.96*math.sqrt(var)),2)]
k = int(am["mach"].sum())
R["amostra_mach_simples"] = {"k": k, "n": len(am), "pct": round(100 * k / len(am), 1), "ic": wilson(k, len(am))}
R["amostra_X"] = int((am["cod"] == "X").sum())
R["amostra_K"] = int((am["cod"] == "K").sum())

# ---- validação do dicionário contra a codificação manual
lexmap = df.drop_duplicates("ID do comentário").set_index("ID do comentário")["vies_machista"]
mapped = am["ID do comentário"].map(lexmap)
if mapped.isna().any():
    raise ValueError("IDs da amostra ausentes no corpus")
am["lex"] = mapped.astype(bool)
tp = int((am["lex"] & am["mach"]).sum()); fp = int((am["lex"] & ~am["mach"]).sum()); fn = int((~am["lex"] & am["mach"]).sum())
R["lexico_vs_manual"] = {"vp": tp, "fp": fp, "fn": fn,
                         "precisao": round(100 * tp / (tp + fp), 1) if tp + fp else None,
                         "sensibilidade": round(100 * tp / (tp + fn), 1) if tp + fn else None}

# ---- precisão do dicionário: amostras aleatórias de itens marcados, lidas e codificadas
def precisao(arq_cod):
    c = [x[-1] for x in open(arq_cod).read().split()]
    k, n = c.count("S"), len(c)
    return {"n": n, "confirmados": k, "pct": round(100 * k / n, 1), "ic": wilson(k, n)}


R["precisao_dic_machista"] = precisao("prec_mach_cod.txt")
R["precisao_dic_punitiva"] = precisao("prec_pun_cod.txt")
R["revisados_manual"] = int(df["revisado_manual"].sum()) if "revisado_manual" in df else 0

# ---- dicionário no corpus completo
cats = ["culpabilizacao", "ofensa_moral_sexual", "vitimizacao_masculina", "aprovacao_violencia", "controle_posse",
        "vies_machista", "motivo_passional", "manosfera", "violencia_punitiva", "contestacao"]
R["lex_total"] = {c: int(df[c].sum()) for c in cats}
R["lex_por_grupo_pct"] = (df.groupby("Grupo")[["vies_machista", "violencia_punitiva", "contestacao", "motivo_passional"]].mean() * 100).round(2).to_dict()

# engajamento
eng = {}
for nome, mask in {"vies_machista": df["vies_machista"], "contestacao": df["contestacao"],
                   "violencia_punitiva": df["violencia_punitiva"], "demais": ~(df["vies_machista"] | df["contestacao"] | df["violencia_punitiva"])}.items():
    eng[nome] = {"n": int(mask.sum()), "media_curtidas": round(float(df.loc[mask, "Curtidas"].mean()), 2),
                 "mediana": float(df.loc[mask, "Curtidas"].median())}
R["engajamento"] = eng
R["mach_em_respostas_pct"] = round(100 * float((df.loc[df["vies_machista"], "Tipo"] == "resposta").mean()), 1)
R["respostas_no_corpus_pct"] = round(100 * float((df["Tipo"] == "resposta").mean()), 1)

# concentração por autor
ma = df.loc[df["vies_machista"], "Autor"].value_counts()
R["autores_machistas"] = int(len(ma))
R["autores_1_item"] = int((ma == 1).sum())
top = max(1, round(0.05 * len(ma)))
R["top5pct_autores_share"] = round(100 * float(ma.head(top).sum() / ma.sum()), 1)
R["top5pct_n"] = top

# série temporal (anos com pelo menos 3.000 itens)
anual = df.groupby("Ano").agg(n=("vies_machista", "size"), mach=("vies_machista", "mean"), pun=("violencia_punitiva", "mean"), con=("contestacao", "mean"))
anual = anual[anual["n"] >= 3000]
R["serie_anual"] = {int(a): {"n": int(r.n), "mach": round(100 * r.mach, 2), "pun": round(100 * r.pun, 2), "con": round(100 * r.con, 2)} for a, r in anual.iterrows()}

json.dump(R, open("resultados.json", "w"), ensure_ascii=False, indent=1, default=str)
am.to_pickle("amostra_codificada.pkl")
print(json.dumps(R, ensure_ascii=False, indent=1, default=str))
