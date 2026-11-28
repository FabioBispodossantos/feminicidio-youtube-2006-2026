"""Checagem independente (versão B: só biblioteca padrão, sem pandas)."""
import csv, json, os, pickle, sys
from collections import Counter, defaultdict
csv.field_size_limit(10**9)
R = json.load(open("resultados.json"))
ok = []
rows = list(csv.DictReader(open(os.path.join(os.environ.get("BASE_COMENTARIOS", "."), "saida", "comentarios_feminicidio_youtube.csv"), encoding="utf-8-sig"), delimiter=";"))
def chk(nome, a, b):
    ok.append((nome, a == b, a, b))
chk("itens", len(rows), R["itens"])
chk("comentarios", sum(r["Tipo"] == "comentário" for r in rows), R["comentarios"])
chk("respostas", sum(r["Tipo"] == "resposta" for r in rows), R["respostas"])
chk("videos", len({r["ID do vídeo"] for r in rows}), R["videos_com_coment"])
chk("autores", len({r["Autor"] for r in rows}), R["autores"])
chk("canais", len({r["Canal"] for r in rows}), R["canais"])
# amostra manual recontada a partir dos arquivos de códigos
cod = {int(x[:-1]): x[-1] for x in open("cod1.txt").read().split()}
cnt = Counter(cod.values())
chk("amostra_C", cnt["C"], R["amostra_cod"]["C"]); chk("amostra_V", cnt["V"], R["amostra_cod"]["V"])
chk("amostra_machista", sum(cnt[k] for k in "COVAP"), R["amostra_mach_simples"]["k"])
# grupos por amostra: relê o mapa n -> grupo do pickle de forma independente
am = pickle.load(open("amostra_codificada.pkl", "rb"))
g = defaultdict(lambda: [0, 0])
for n, gr in zip(am["n"], am["Grupo"]):
    g[gr][0] += 1; g[gr][1] += cod[n] in "COVAP"
for gr, (n, k) in g.items():
    chk("grupo " + gr, k, R["amostra_por_grupo"][gr]["machista"])
# engajamento dos itens do dicionário (recalculado a partir das marcas)
sys.path.insert(0, "."); from lexico import classificar, norm, VIES_MACHISTA
soma = n = 0
for r in rows:
    c = classificar(r["Comentário"])
    t = norm(r["Comentário"])
    if "revisionismo" in t and "legislac" in t and "laudo" in t:  # revisão manual (ver classificar.py)
        continue
    if any(c[k] for k in VIES_MACHISTA):
        n += 1; soma += int(float(r["Curtidas"] or 0))
chk("lex_vies_machista", n, R["lex_total"]["vies_machista"])
chk("media_curtidas_machista", round(soma / n, 2), R["engajamento"]["vies_machista"]["media_curtidas"])
pm = [x[-1] for x in open("prec_mach_cod.txt").read().split()]
chk("precisao_machista", pm.count("S"), R["precisao_dic_machista"]["confirmados"])
pp = [x[-1] for x in open("prec_pun_cod.txt").read().split()]
chk("precisao_punitiva", pp.count("S"), R["precisao_dic_punitiva"]["confirmados"])
for nome, igual, a, b in ok:
    print("OK " if igual else "DIF", nome, a, b)
print("divergências:", sum(not x[1] for x in ok))
