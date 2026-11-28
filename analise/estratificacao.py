"""Estratificação do corpus completo (formas explícitas captadas pelo dicionário).

Gera estratificacao.json com taxas por 1.000 itens segundo período, região, caso de
repercussão, canal, vínculo com o agressor, popularidade do vídeo, tempo desde o
primeiro comentário, posição na conversa e engajamento.
"""
import json
import math
import re
from collections import Counter

import pandas as pd

from lexico import norm

df = pd.read_pickle("classificado.pkl")
v = pd.read_csv("../dados/reportagens_feminicidio_youtube.csv")
v = v.rename(columns={"ID": "ID do vídeo"})
df = df.merge(
    v[["ID do vídeo", "Vínculo com o agressor", "Visualizações", "Menciona medida protetiva",
       "Menciona monitoração eletrônica", "Canal jornalístico"]].drop_duplicates("ID do vídeo"),
    on="ID do vídeo", how="left")

IND = {"machista": "vies_machista", "culpa": "culpabilizacao", "vitim": "vitimizacao_masculina",
       "ofensa": "ofensa_moral_sexual", "punitiva": "violencia_punitiva", "contest": "contestacao",
       "passional": "motivo_passional", "manosfera": "manosfera"}


def taxas(sub):
    n = len(sub)
    out = {"n": int(n), "videos": int(sub["ID do vídeo"].nunique())}
    for k, c in IND.items():
        out[k] = round(1000 * sub[c].sum() / n, 2) if n else None
    return out


R = {}
R["geral"] = taxas(df)

# período (data do comentário)
per = pd.cut(df["Ano"], [2007, 2014, 2019, 2022, 2026],
             labels=["2008–2014", "2015–2019", "2020–2022", "2023–2026"])
R["periodo"] = {str(p): taxas(df[per == p]) for p in per.cat.categories}

# região (UF citada no título)
REG = {"N": "AC AM AP PA RO RR TO", "NE": "AL BA CE MA PB PE PI RN SE",
       "CO": "DF GO MS MT", "SE": "ES MG RJ SP", "S": "PR RS SC"}
uf2reg = {uf: r for r, s in REG.items() for uf in s.split()}
reg = df["UF citada"].map(uf2reg)
R["regiao"] = {r: taxas(df[reg == r]) for r in REG}
R["regiao"]["sem UF no título"] = taxas(df[reg.isna()])

# casos de repercussão
R["casos"] = {c: taxas(g) for c, g in df.groupby("Caso de repercussão") if len(g) >= 1000}

# grupo
R["grupo"] = {g: taxas(s) for g, s in df.groupby("Grupo")}

# canais com mais itens
top = df["Canal"].value_counts().head(10).index
R["canais"] = {c: taxas(df[df["Canal"] == c]) for c in top}

# vínculo
R["vinculo"] = {k: taxas(g) for k, g in df.groupby("Vínculo com o agressor") if len(g) >= 2000}

# popularidade do vídeo (quartis de visualizações entre vídeos com comentários)
vv = df.drop_duplicates("ID do vídeo")[["ID do vídeo", "Visualizações"]].dropna()
q = pd.qcut(vv["Visualizações"], 4, labels=["Q1 (menos vistos)", "Q2", "Q3", "Q4 (mais vistos)"])
qmap = dict(zip(vv["ID do vídeo"], q))
qq = df["ID do vídeo"].map(qmap)
R["popularidade_cortes"] = [float(x) for x in vv["Visualizações"].quantile([.25, .5, .75])]
R["popularidade"] = {str(k): taxas(df[qq == k]) for k in q.cat.categories}

# tempo desde o primeiro comentário do vídeo (proxy da publicação)
first = df.groupby("ID do vídeo")["Data"].transform("min")
dias = (df["Data"] - first).dt.days
cut = pd.cut(dias, [-1, 1, 7, 30, 365, 10**5],
             labels=["até 1 dia", "2 a 7 dias", "8 a 30 dias", "1 mês a 1 ano", "mais de 1 ano"])
R["tempo"] = {str(k): taxas(df[cut == k]) for k in cut.cat.categories}
R["tempo_share"] = {str(k): round(100 * (cut == k).mean(), 1) for k in cut.cat.categories}

# posição na conversa
R["tipo"] = {t: taxas(g) for t, g in df.groupby("Tipo")}
top_ids = df[df["Tipo"] == "comentário"].set_index("ID do comentário")
mach_top = top_ids["vies_machista"]
pun_top = top_ids["violencia_punitiva"]
rep = df[df["Tipo"] == "resposta"].copy()
rep["pai_mach"] = rep["Responde a"].map(mach_top)
rep["pai_pun"] = rep["Responde a"].map(pun_top)
R["respostas_a_machista"] = taxas(rep[rep["pai_mach"] == True])  # noqa: E712
R["respostas_a_punitivo"] = taxas(rep[rep["pai_pun"] == True])  # noqa: E712
R["respostas_a_outros"] = taxas(rep[(rep["pai_mach"] == False) & (rep["pai_pun"] == False)])  # noqa: E712
tc = df[df["Tipo"] == "comentário"]
R["respostas_medias"] = {
    "machista": round(tc[tc["vies_machista"]]["Respostas"].mean(), 2),
    "punitivo": round(tc[tc["violencia_punitiva"]]["Respostas"].mean(), 2),
    "contestacao": round(tc[tc["contestacao"]]["Respostas"].mean(), 2),
    "demais": round(tc[~(tc["vies_machista"] | tc["violencia_punitiva"] | tc["contestacao"])]["Respostas"].mean(), 2),
}
R["sem_resposta_pct"] = {
    "machista": round(100 * (tc[tc["vies_machista"]]["Respostas"] == 0).mean(), 1),
    "demais": round(100 * (tc[~tc["vies_machista"]]["Respostas"] == 0).mean(), 1),
}

# engajamento: 1% mais curtidos
lim = df["Curtidas"].quantile(0.99)
R["top1_limite_curtidas"] = float(lim)
R["top1"] = taxas(df[df["Curtidas"] >= lim])
R["zero_curtidas"] = taxas(df[df["Curtidas"] == 0])
R["pct_zero_curtidas"] = round(100 * (df["Curtidas"] == 0).mean(), 1)
R["curtidas_share_top1pct_itens"] = round(100 * df[df["Curtidas"] >= lim]["Curtidas"].sum() / df["Curtidas"].sum(), 1)

# concentração por vídeo: quantos vídeos reúnem metade dos itens
cnt = df["ID do vídeo"].value_counts()
R["videos_metade_itens"] = int((cnt.cumsum() < len(df) / 2).sum() + 1)
R["itens_top10_videos_pct"] = round(100 * cnt.head(10).sum() / len(df), 1)

# palavras mais distintivas (log-odds com prior) nos itens machistas
STOP = set(("a o e de do da que é em um uma para com não no na os as se por mais mas foi ela ele "
            "isso esse essa como tem ser ja já são está ta tá pra pro vai muito q eu me nos nem "
            "só so sua seu dele dela quem quando também tambem tudo aqui ai aí lá la ou tão "
            "porque pq era vc voce você deus ter estar sim bem nao né ne kkk kkkk kkkkk").split())


def tok(t):
    return [w for w in re.findall(r"[a-z]{3,}", norm(t)) if w not in STOP]


cm, co = Counter(), Counter()
for t, m in zip(df["Comentário"], df["vies_machista"]):
    (cm if m else co).update(set(tok(t)))
nm, no = df["vies_machista"].sum(), (~df["vies_machista"]).sum()
lo = {}
for w, a in cm.items():
    if a < 40:
        continue
    b = co.get(w, 0)
    lo[w] = math.log((a + 1) / (nm - a + 1)) - math.log((b + 1) / (no - b + 1))
R["palavras_machista"] = [(w, cm[w], round(s, 2)) for w, s in sorted(lo.items(), key=lambda x: -x[1])[:30]]


# enquadramento do título: destaca ciúme, traição ou a conduta/credibilidade da mulher
RX_ENQ = (r"farsa|mentira|mentiu|outro lado|reviravolta|traic|traiu\b|amou de menos|biquini|se envolvia|"
          r"analisamos o processo|suposta|amante|ciume|inocente|sua versao|garante")
tt = df["Título"].map(norm).str.translate(str.maketrans("4013", "aoie"))
enq = tt.str.contains(RX_ENQ)
R["enquadramento_titulo"] = {"conduta_ciume_credibilidade": taxas(df[enq]), "demais": taxas(df[~enq])}
from scipy.stats import chi2_contingency  # noqa: E402
a = int(df.loc[enq, "vies_machista"].sum()); c = int(df.loc[~enq, "vies_machista"].sum())
chi = chi2_contingency([[a, int(enq.sum()) - a], [c, int((~enq).sum()) - c]], correction=False)
R["enquadramento_chi2"] = {"chi2": round(float(chi[0]), 1), "p": float(chi[1]),
                           "razao": round((a / enq.sum()) / (c / (~enq).sum()), 2)}
R["enquadramento_titulos"] = sorted(df.loc[enq, "Título"].unique().tolist())

# amostra codificada por posição na conversa
am = pd.read_pickle("amostra_codificada.pkl")


def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c_ = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return round(100 * (c_ - h), 1), round(100 * (c_ + h), 1)


R["amostra_por_tipo"] = {}
tab = []
for t, g in am.groupby("Tipo"):
    k = int(g["mach"].sum())
    R["amostra_por_tipo"][t] = {"n": len(g), "machista": k, "pct": round(100 * k / len(g), 1), "ic": wilson(k, len(g)),
                                "X": int((g["cod"] == "X").sum()), "K": int((g["cod"] == "K").sum())}
    tab.append([k, len(g) - k])
chi = chi2_contingency(tab, correction=False)
R["amostra_por_tipo_chi2"] = {"chi2": round(float(chi[0]), 2), "p": round(float(chi[1]), 3)}

# textos repetidos pelo mesmo perfil (5 ou mais cópias)
chave = df["Comentário"].map(lambda t: " ".join(norm(t).split())[:60])
rep_g = df.assign(k=chave).groupby(["Autor", "k"]).agg(n=("k", "size"), mach=("vies_machista", "sum"))
rep_g = rep_g[rep_g["n"] >= 5]
R["repetidos"] = {"grupos": int(len(rep_g)), "itens": int(rep_g["n"].sum()),
                  "grupos_machistas": int((rep_g["mach"] > 0).sum()), "itens_machistas": int(rep_g["mach"].sum()),
                  "maior_copia_machista": int(rep_g["mach"].max())}

json.dump(R, open("estratificacao.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps({k: R[k] for k in ["enquadramento_titulo", "enquadramento_chi2", "amostra_por_tipo", "amostra_por_tipo_chi2", "repetidos"]}, ensure_ascii=False, indent=1))
