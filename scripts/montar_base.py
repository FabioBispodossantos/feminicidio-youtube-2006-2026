"""Monta a base de reportagens a partir da coleta bruta do YouTube.

Uso:
    python scripts/montar_base.py dados/coleta_bruta.json

Gera:
    dados/reportagens_feminicidio_youtube.csv
    planilha/levantamento_feminicidio_youtube_2006_2026.xlsx
"""
import json
import re
import sys
import unicodedata
from collections import Counter
from datetime import date
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo

RAIZ = Path(__file__).resolve().parent.parent
HOJE = date(2026, 11, 27)  # data da coleta


def sem_acento(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", s or "") if unicodedata.category(c) != "Mn").lower()


# ---------------------------------------------------------------- relevância
RELEVANTE = re.compile(
    r"feminic|mulher|esposa|companheir|marido|namorad|violencia|agred|agress|maria da penha|protetiva|"
    r"tornozeleira|ex-|matou|mata |morta|assassin|eloa|eliza|samudio|mercia|nakashima|spitzner|caparroz|"
    r"mayara|hickmann|gomide|pimenta neves|piovani|bianca lourenco|mariana thomaz|tainara|angela diniz|"
    r"doca street|vanessa ricarte|viva flor|panico|espanc|esfaque|crime passional|ciume"
)
# conteúdo claramente fora do recorte (ficção, trailers, música, etc.)
EXCLUIR = re.compile(r"trailer|netflix|novela|cena de|clipe|official video|lyric|musica|podcast cortes|filme completo|#shorts")

# ------------------------------------------------------------ classificações
TIPOS = [
    ("Tentativa de feminicídio", r"tentativa de feminic|sobrevive|sobreviveu|tenta matar|tentou matar"),
    ("Feminicídio", r"feminic|assassinad|morta |morta$|matou|mata a|mata ex|mata mulher|mata esposa|mata companheira|mata namorada|assassina|assassinato|homicidio|corpo d[ae] mulher"),
    ("Agressão / violência doméstica", r"agred|agress|espanc|violencia domestica|violencia contra (a )?mulher|bate em|socos|chute|esfaque|lesao"),
    ("Medida protetiva / monitoração", r"protetiva|tornozeleira|monitora|botao do panico|viva flor|descumpr"),
    ("Legislação / políticas públicas", r"lei maria da penha|lei do feminic|lei |politica|estatistic|dados|levantamento|anuario|pesquisa|ranking"),
]
VINCULOS = [
    ("Ex-marido / ex-companheiro", r"ex-?marido|ex-?companheir|ex-?esposo|ex-?mulher"),
    ("Ex-namorado", r"ex-?namorad"),
    ("Marido / esposo", r"marido|esposo|esposa"),
    ("Companheiro", r"companheir"),
    ("Namorado", r"namorad"),
]
UFS = {
    "AC": r"\bacre\b|rio branco", "AL": r"alagoas|maceio", "AP": r"amapa|macapa", "AM": r"amazonas|manaus",
    "BA": r"bahia|salvador|feira de santana", "CE": r"ceara|fortaleza", "DF": r"distrito federal|brasilia|\bdf\b|ceilandia|samambaia|taguatinga|planaltina|sobradinho|recanto das emas",
    "ES": r"espirito santo|vila velha|cariacica", "GO": r"goias|goiania|aparecida de goiania|anapolis",
    "MA": r"maranhao|sao luis|imperatriz", "MT": r"mato grosso(?! do sul)|cuiaba|varzea grande|rondonopolis",
    "MS": r"mato grosso do sul|campo grande|dourados", "MG": r"minas gerais|belo horizonte|\bbh\b|uberlandia|contagem|juiz de fora|montes claros",
    "PA": r"\bno para\b|\bdo para\b|\(pa\)|belem|ananindeua|santarem|maraba", "PB": r"paraiba|joao pessoa|campina grande", "PR": r"parana|curitiba|londrina|maringa|guarapuava|ponta grossa|cascavel",
    "PE": r"pernambuco|recife|olinda|caruaru|petrolina", "PI": r"piaui|teresina", "RJ": r"rio de janeiro|\brj\b|niteroi|baixada fluminense|duque de caxias|sao goncalo|nova iguacu",
    "RN": r"rio grande do norte|mossoro", "RS": r"rio grande do sul|porto alegre|\brs\b|caxias do sul|canoas|pelotas",
    "RO": r"rondonia|porto velho|ji-parana", "RR": r"roraima|boa vista", "SC": r"santa catarina|florianopolis|joinville|blumenau|chapeco",
    "SP": r"sao paulo|\bsp\b|campinas|guarulhos|sorocaba|ribeirao preto|osasco|itupeva|jundiai|sao jose dos campos|abc paulista|sao bernardo|santo andre",
    "SE": r"sergipe|aracaju", "TO": r"tocantins|palmas|araguaina",
}
CASOS = {
    "Eloá Pimentel": r"eloa", "Eliza Samudio": r"eliza samudio|caso bruno|goleiro bruno", "Mércia Nakashima": r"mercia|nakashima",
    "Tatiane Spitzner": r"spitzner", "Elaine Caparroz": r"caparroz", "Mayara Amaral": r"mayara amaral", "Ana Hickmann": r"hickmann",
    "Sandra Gomide": r"sandra gomide|pimenta neves", "Luana Piovani": r"piovani", "Bianca Lourenço": r"bianca lourenco",
    "Mariana Thomaz": r"mariana thomaz", "Tainara Souza Santos": r"tainara", "Ângela Diniz": r"angela diniz|doca street",
    "Vanessa Ricarte": r"vanessa ricarte", "Maria da Penha": r"maria da penha fernandes|historia de maria da penha|maria da penha conta",
}
# canais de veículos jornalísticos (correspondência parcial, sem acento)
JORNALISTICOS = re.compile(
    r"globo|g1|jornal|record|sbt|band|cnn|tv brasil|cultura|metropoles|correio|uol|bbc|cidade alerta|balanco geral|"
    r"domingo espetacular|fantastico|profissao reporter|bom dia|fala brasil|brasil urgente|primeiro impacto|"
    r"conexao reporter|camera record|rede|tv |noticia|news|jovem pan|estadao|folha|veja|r7|ric|nsc|epta|rpc|tvi|"
    r"tribuna|alerta|reporter|plantao|band jornalismo|bora brasil|cbn|radio|portal|diario|hoje|agora|reportagem|"
    r"policia|tv justica|camara|senado|agencia|canal|televisao|emissora|imprensa|sbt news|recordtv|tv aparecida|tvt"
)


def classificar(padroes, texto, padrao_vazio="Não identificado"):
    for rotulo, rx in padroes:
        if re.search(rx, texto):
            return rotulo
    return padrao_vazio


def ano_estimado(rel: str):
    m = re.search(r"(\d+)\s*(ano|m[eê]s|semana|dia|hora|minuto)", rel or "", re.I)
    if not m:
        return None
    n, u = int(m.group(1)), sem_acento(m.group(2))
    if u.startswith("ano"):
        return HOJE.year - n
    if u.startswith("mes"):
        mes = HOJE.month - n
        ano = HOJE.year
        while mes <= 0:
            mes += 12
            ano -= 1
        return ano
    return HOJE.year


def visualizacoes(txt: str):
    s = (txt or "").replace("\xa0", " ").lower()
    m = re.search(r"([\d.,]+)\s*(mil|mi|bi)?", s)
    if not m:
        return None
    num = float(m.group(1).replace(".", "").replace(",", "."))
    mult = {"mil": 1e3, "mi": 1e6, "bi": 1e9}.get(m.group(2) or "", 1)
    return int(round(num * mult))


def main(caminho_bruto: str):
    bruto = json.loads(Path(caminho_bruto).read_text(encoding="utf-8"))
    consultas = bruto["qs"]
    linhas = []
    for vid, titulo, canal, views, publicado, duracao, qi, desc in bruto["rows"]:
        t = sem_acento(titulo)
        texto = t + " " + sem_acento(desc)
        if not RELEVANTE.search(t) or EXCLUIR.search(t):
            continue
        ano = ano_estimado(publicado)
        linhas.append({
            "ID": vid,
            "Título": titulo,
            "Canal": canal,
            "Canal jornalístico": "Sim" if JORNALISTICOS.search(sem_acento(canal)) else "Verificar",
            "Publicado (YouTube)": publicado,
            "Ano de publicação (estimado)": ano,
            "Tipo de ocorrência": classificar(TIPOS, texto, "Outros / contexto"),
            "Vínculo com o agressor": classificar(VINCULOS, texto),
            "UF citada": next((uf for uf, rx in UFS.items() if re.search(rx, texto)), ""),
            "Caso de repercussão": next((c for c, rx in CASOS.items() if re.search(rx, texto)), ""),
            "Menciona medida protetiva": "Sim" if re.search(r"protetiva", texto) else "Não informado",
            "Menciona monitoração eletrônica": "Sim" if re.search(r"tornozeleira|monitora", texto) else "Não informado",
            "Duração": duracao.strip(),
            "Visualizações": visualizacoes(views),
            "URL": f"https://www.youtube.com/watch?v={vid}",
            "Termo de busca": consultas[qi],
        })

    df = pd.DataFrame(linhas).sort_values(["Ano de publicação (estimado)", "Canal"], ascending=[False, True])
    df.insert(0, "Nº", range(1, len(df) + 1))
    (RAIZ / "dados").mkdir(exist_ok=True)
    df.to_csv(RAIZ / "dados" / "reportagens_feminicidio_youtube.csv", index=False, encoding="utf-8-sig")
    escrever_planilha(df, consultas, len(bruto["rows"]))
    print(f"{len(bruto['rows'])} vídeos coletados; {len(df)} na base final")


# ------------------------------------------------------------------ planilha
FONTE = "Arial"
CAB = PatternFill("solid", fgColor="5B2A86")
CAB_FONTE = Font(name=FONTE, bold=True, color="FFFFFF")


def cabecalho(ws, linha, valores):
    for i, v in enumerate(valores, 1):
        c = ws.cell(row=linha, column=i, value=v)
        c.fill, c.font = CAB, CAB_FONTE
        c.alignment = Alignment(vertical="center", wrap_text=True)


def escrever_planilha(df, consultas, total_bruto):
    wb = Workbook()

    # --- Leia-me
    ws = wb.active
    ws.title = "Leia-me"
    textos = [
        ("Levantamento de reportagens do YouTube sobre feminicídio e violência contra a mulher (2006–2026)", True),
        (f"Coleta realizada em {HOJE.strftime('%d/%m/%Y')} por meio de buscas automatizadas no YouTube (128 termos).", False),
        (f"Vídeos coletados: {total_bruto}. Após filtro de relevância e exclusão de conteúdo não jornalístico evidente: {len(df)}.", False),
        ("", False),
        ("Como usar", True),
        ("• Aba 'Base': um vídeo por linha, com link direto. Use os filtros do cabeçalho para recortar por ano, UF, tipo ou caso.", False),
        ("• Abas 'Por ano', 'Por tipo', 'Por UF' e 'Por canal': totais calculados por fórmula a partir da aba 'Base'.", False),
        ("• Aba 'Termos de busca': os 128 termos usados na coleta, para reprodutibilidade.", False),
        ("", False),
        ("Limitações (leia antes de citar os números)", True),
        ("• 'Ano de publicação' é estimado a partir do texto relativo do YouTube ('há 3 anos'); pode variar ±1 ano. É o ano de publicação do vídeo, não do fato.", False),
        ("• Tipo de ocorrência, vínculo, UF e caso foram classificados automaticamente pelo título: são indicativos e devem ser validados na leitura.", False),
        ("• 'Canal jornalístico = Verificar' indica canal que não foi reconhecido como veículo de imprensa pelo nome.", False),
        ("• Os resultados do YouTube privilegiam vídeos recentes e populares; vídeos de 2006–2012 estão sub-representados porque poucos foram publicados ou mantidos na plataforma.", False),
        ("• As visualizações referem-se à data da coleta.", False),
    ]
    for i, (t, negrito) in enumerate(textos, 1):
        c = ws.cell(row=i, column=1, value=t)
        c.font = Font(name=FONTE, bold=negrito, size=13 if i == 1 else 11)
        c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.column_dimensions["A"].width = 130

    # --- Base
    wb_base = wb.create_sheet("Base")
    cols = list(df.columns)
    cabecalho(wb_base, 1, cols)
    for r, linha in enumerate(df.itertuples(index=False), 2):
        for c, v in enumerate(linha, 1):
            cel = wb_base.cell(row=r, column=c, value=None if (isinstance(v, float) and pd.isna(v)) else v)
            cel.font = Font(name=FONTE, size=10)
    col_url = cols.index("URL") + 1
    for r in range(2, len(df) + 2):
        cel = wb_base.cell(row=r, column=col_url)
        cel.hyperlink = cel.value
        cel.font = Font(name=FONTE, size=10, color="0563C1", underline="single")
    larguras = {"Nº": 6, "ID": 13, "Título": 70, "Canal": 26, "Canal jornalístico": 11, "Publicado (YouTube)": 14,
                "Ano de publicação (estimado)": 12, "Tipo de ocorrência": 26, "Vínculo com o agressor": 22, "UF citada": 7,
                "Caso de repercussão": 18, "Menciona medida protetiva": 13, "Menciona monitoração eletrônica": 13,
                "Duração": 9, "Visualizações": 13, "URL": 44, "Termo de busca": 40}
    for i, ccol in enumerate(cols, 1):
        wb_base.column_dimensions[get_column_letter(i)].width = larguras.get(ccol, 14)
    wb_base.row_dimensions[1].height = 42
    wb_base.freeze_panes = "D2"
    col_vis = get_column_letter(cols.index("Visualizações") + 1)
    for r in range(2, len(df) + 2):
        wb_base[f"{col_vis}{r}"].number_format = "#,##0"
    ultima = len(df) + 1
    tab = Table(displayName="Reportagens", ref=f"A1:{get_column_letter(len(cols))}{ultima}")
    tab.tableStyleInfo = TableStyleInfo(name="TableStyleLight9", showRowStripes=True)
    wb_base.add_table(tab)

    def letra(nome):
        return get_column_letter(cols.index(nome) + 1)

    def faixa(nome):
        L = letra(nome)
        return f"Base!${L}$2:${L}${ultima}"

    # --- resumos com fórmulas
    def resumo(titulo_aba, rotulo, campo, categorias, nota=None):
        ws = wb.create_sheet(titulo_aba)
        cabecalho(ws, 1, [rotulo, "Vídeos", "% do total"])
        for i, cat in enumerate(categorias, 2):
            ws.cell(row=i, column=1, value=cat).font = Font(name=FONTE)
            ws.cell(row=i, column=2, value=f"=COUNTIF({faixa(campo)},A{i})").font = Font(name=FONTE)
            p = ws.cell(row=i, column=3, value=f"=IF($B${len(categorias)+2}=0,0,B{i}/$B${len(categorias)+2})")
            p.number_format, p.font = "0.0%", Font(name=FONTE)
        tot = len(categorias) + 2
        ws.cell(row=tot, column=1, value="Total").font = Font(name=FONTE, bold=True)
        ws.cell(row=tot, column=2, value=f"=SUM(B2:B{tot-1})").font = Font(name=FONTE, bold=True)
        if nota:
            ws.cell(row=tot + 2, column=1, value=nota).font = Font(name=FONTE, italic=True, size=9)
        ws.column_dimensions["A"].width = 38
        ws.column_dimensions["B"].width = 12
        ws.column_dimensions["C"].width = 12
        return ws

    anos = list(range(2026, 2005, -1))
    ws_ano = resumo("Por ano", "Ano de publicação (estimado)", "Ano de publicação (estimado)", anos,
                    "Ano estimado a partir de 'há N anos/meses' do YouTube (±1 ano). Vídeos anteriores a 2006 ficam fora da contagem.")
    resumo("Por tipo", "Tipo de ocorrência", "Tipo de ocorrência", [t for t, _ in TIPOS] + ["Outros / contexto"],
           "Classificação automática pelo título e descrição — validar na leitura.")
    resumo("Por UF", "UF citada", "UF citada", sorted(UFS), "UF reconhecida pelo nome do estado ou de cidades no título; vídeos sem UF identificada não entram.")
    resumo("Por vínculo", "Vínculo com o agressor", "Vínculo com o agressor", [v for v, _ in VINCULOS] + ["Não identificado"])
    resumo("Por caso", "Caso de repercussão", "Caso de repercussão", list(CASOS))
    top = [c for c, _ in Counter(df["Canal"]).most_common(40)]
    resumo("Por canal", "Canal (40 com mais vídeos)", "Canal", top)

    # gráfico de barras por ano
    from openpyxl.chart import BarChart, Reference
    ch = BarChart()
    ch.title = "Vídeos por ano de publicação"
    ch.y_axis.title = "Vídeos"
    ch.add_data(Reference(ws_ano, min_col=2, min_row=1, max_row=len(anos) + 1), titles_from_data=True)
    ch.set_categories(Reference(ws_ano, min_col=1, min_row=2, max_row=len(anos) + 1))
    ch.legend = None
    ch.roundedCorners = False
    ch.title.overlay = False
    ch.x_axis.delete = False
    ch.y_axis.delete = False
    ch.width, ch.height = 22, 10
    ws_ano.add_chart(ch, "E2")

    # --- termos
    wt = wb.create_sheet("Termos de busca")
    cabecalho(wt, 1, ["Nº", "Termo pesquisado no YouTube", "Vídeos na base"])
    for i, q in enumerate(consultas, 2):
        wt.cell(row=i, column=1, value=i - 1).font = Font(name=FONTE)
        wt.cell(row=i, column=2, value=q).font = Font(name=FONTE)
        wt.cell(row=i, column=3, value=f"=COUNTIF({faixa('Termo de busca')},B{i})").font = Font(name=FONTE)
    wt.column_dimensions["B"].width = 60
    wt.column_dimensions["C"].width = 14

    out = RAIZ / "planilha"
    out.mkdir(exist_ok=True)
    wb.save(out / "levantamento_feminicidio_youtube_2006_2026.xlsx")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else str(RAIZ / "dados" / "coleta_bruta.json"))
