"""Dicionário de categorias para a análise de conteúdo dos comentários.

Cada categoria é um conjunto de expressões regulares aplicadas ao texto
normalizado (minúsculas, sem acentos). Um comentário pode receber mais de uma
categoria. As categorias derivam do Quadro 1 do artigo (Souza et al., 2026;
Aldrete et al., 2024) e foram ampliadas para a cultura da violência.
"""
import re
import unicodedata


def norm(s: str) -> str:
    s = unicodedata.normalize("NFD", str(s or "").lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", s)


# ---------------------------------------------------------------- viés machista
CATEGORIAS = {
    # 1. desloca a responsabilidade para a vítima
    "culpabilizacao": [
        r"\b(ela|a mulher|essa mulher|a vitima|a mae|a esposa) (procurou|provocou|mereceu|merece|cavou|buscou)\b",
        r"\bprocurou (isso|o que achou|a morte|sarna)\b", r"\bpediu (pra|para) (morrer|apanhar|isso)\b",
        r"\bse colocou nessa\b", r"\bbem feito (pra|para) ela\b", r"\b(procurou|pediu),? (achou|encontrou)\b",
        r"\b(a culpa|culpa) (e|foi|tambem e|tambem foi) (dela|da mulher|da mae|da esposa|da vitima)\b",
        r"\bculpada (tambem|tb)\b", r"\b(ela|a mae|a mulher) (tambem )?(tem|teve) (culpa|parcela de culpa)\b",
        r"\bnada justifica,? mas\b", r"\bnao justifica,? mas\b", r"\bnao defendo,? mas\b",
        r"\bmulher(es)? (de hoje|hoje em dia|moderna)s?\b", r"\bescolheu (mal|errado)\b", r"\bdedo podre\b",
        r"\bgosta de apanhar\b", r"\bgostam de apanhar\b", r"\bvolta(ou|m)? pro agressor\b.{0,40}\b(merece|culpa)\b",
    ],
    # 2. explica o crime pelo ciúme/traição/paixão e nega o caráter de gênero
    "motivo_passional": [
        r"\bcrime passional\b", r"\bpor amor\b", r"\bmatou por ciume", r"\bpor ciumes?\b.{0,40}\b(nao|nem) (e|foi) (feminicidio|por ser mulher)",
        r"\bfeminicidio nao existe\b", r"\bnao (e|foi) feminicidio\b", r"\b(foi )?traid[oa]\b", r"\bchifre\b", r"\bchifrud", r"\bcorno\b",
        r"\btraicao\b", r"\badulteri", r"\btraiu\b", r"\bpulou a cerca\b", r"\bsurtou\b", r"\bperdeu a cabeca\b", r"\bmomento de raiva\b",
        r"\bdefesa da honra\b", r"\blavou a honra\b",
    ],
    # 3. ofensa moral ou sexual dirigida à vítima ou às mulheres
    "ofensa_moral_sexual": [
        r"\bvagabunda", r"\bpiranha\b", r"\bputa\b(?! (que|merda|falta|sacanagem|vida|tristeza|covardia|monstro|absurdo|maldade|crueldade))", r"\bvadia", r"\bsafada", r"\bvaca\b",
        r"\bbiscate", r"\bmulher de (programa|vida facil)\b", r"\brapariga", r"\bquenga", r"\bmeretriz", r"\bpiriguete", r"\bdesqualificada",
    ],
    # 4. vitimização masculina e ataque à lei
    "vitimizacao_masculina": [
        r"\be os homens\b", r"\bhomens? tambem (sofre|apanha|morre|e vitima)", r"\bmulher(es)? tambem (mata|matam|agride|agridem|bate|batem)\b",
        r"\bfalsa(s)? (denuncia|acusac)", r"\bdenuncia(s)? falsa", r"\bmaria da penha (e|so) (injusta|privilegio|para mulher)",
        r"\blei (so|que so) (protege|beneficia) (a )?mulher", r"\b(lei|maria da penha|mulheres?) (e|sao|tem) privilegi", r"\bfeminazi", r"\bfeminismo (e|destruiu|acabou)",
        r"\bfeministas?\b.{0,30}\b(hipocrit|lixo|odeiam|destro|culpa)", r"\bpensao\b.{0,30}\b(golpe|interesse)", r"\binteresseira",
        r"\bmisandria\b", r"\bhomem nao tem (direito|vez|voz)\b",
    ],
    # 5. aprova, sugere ou relativiza violência contra a mulher
    "aprovacao_violencia": [
        r"\btinha que ter matado (ela|a mulher|a esposa|a mae)\b",
        r"\bdeveria ter matado (ela|a mulher|a esposa|a mae)\b", r"\bdevia ter (matado|metido|dado) (ela|nela|na mulher)\b",
        r"\bpouco (pra|para) ela\b", r"\b(ela|a mulher|a esposa|a vitima|essa ai) (mereceu|merecia|merece) (morrer|apanhar|uma surra|levar|o que)\b", r"\b(ela|a mulher) (merecia|merece) (mais|pior)\b",
        r"\bapanhou porque\b", r"\bapanha porque\b",
    ],
    # 6. controle, posse e hierarquia de gênero
    "controle_posse": [
        r"\bmulher minha\b", r"\bminha mulher (nao|tem que)\b", r"\bmulher (tem que|deve|precisa) (obedecer|respeitar o marido|ser submissa|se dar ao respeito|ficar em casa)",
        r"\blugar de mulher (e|eh) (na|em)\b", r"\bmulher (tem que|deve) ser submissa\b",
    ],
    # 7. vocabulário da manosfera
    "manosfera": [
        r"\bred ?pill", r"\bblue ?pill", r"\bmgtow\b", r"\bmacho (alfa|beta)\b", r"\b(alfa|beta|sigma)s?\b.{0,20}\b(macho|homem|male)\b",
        r"\bsimp\b", r"\bhipergamia", r"\bcapacho\b", r"\bpaga ?pau", r"\bpapo reto\b.{0,20}\bmulher", r"\bincel",
    ],
}

# ------------------------------------------------------- cultura da violência
VIOLENCIA_PUNITIVA = [
    r"\bpena de morte\b", r"\bprisao perpetua\b", r"\bbandido bom (e|eh) bandido morto\b", r"\bcpf cancelado\b", r"\bcancela(r)? o cpf\b",
    r"\blinch", r"\bjustica com as proprias maos\b", r"\b(tem|tinha|deveria|devia) que (morrer|apodrecer|sofrer|ser morto|levar bala)\b",
    r"\bcastra(r|cao|do)\b", r"\bsabe o que (fazem|acontece) com (ele|esse tipo) na cadeia\b", r"\bna cadeia (vao|vai) (pegar|cuidar)\b",
    r"\bvirar mulherzinha\b", r"\bpaulada\b", r"\bpau nele\b", r"\bfogo nele\b", r"\bmorte (pra|para) (ele|esse)\b", r"\bmerece morrer\b",
    r"\bque morra\b", r"\bqueima(r)? vivo\b", r"\bpassa(r)? o rodo\b",
]

# ------------------------------------------------- contestação e proteção
CONTESTACAO = [
    r"\bmachis", r"\bmisogin", r"\bfeminicidio existe\b", r"\bnada justifica\b(?!,? mas)", r"\bnao existe justificativa\b",
    r"\bculpa (e|foi) (dele|do agressor|do assassino|do homem)\b", r"\ba culpa nunca (e|foi) da vitima\b", r"\bnao (e|foi) culpa dela\b",
    r"\bdenuncie\b", r"\bligue? 180\b", r"\bdisque 180\b", r"\bsai(a)? enquanto (e|da) tempo\b",
    r"\bnao e amor\b", r"\bciume nao e amor\b", r"\bsentimento de posse\b", r"\bpossessiv", r"\brelacionamento abusivo\b", r"\babusador\b",
    r"\bcultura do estupro\b", r"\bculpabiliza",
]

VIES_MACHISTA = ["culpabilizacao", "ofensa_moral_sexual", "vitimizacao_masculina",
                 "aprovacao_violencia", "controle_posse"]

COMP = {k: re.compile("|".join(v)) for k, v in CATEGORIAS.items()}
COMP["violencia_punitiva"] = re.compile("|".join(VIOLENCIA_PUNITIVA))
COMP["contestacao"] = re.compile("|".join(CONTESTACAO))


NEGAVEIS = {"culpabilizacao", "aprovacao_violencia", "controle_posse"}


def casa(k: str, t: str) -> bool:
    """Procura a categoria k no texto normalizado t, descartando ocorrências negadas
    ("não merecia", "nunca foi culpa dela") nas categorias sujeitas a negação."""
    for m in COMP[k].finditer(t):
        if k in NEGAVEIS and re.search(r"\b(nao|nunca|jamais|ninguem)\b", t[max(0, m.start() - 25):m.start()]):
            continue
        return True
    return False


def classificar(texto: str) -> dict:
    t = norm(texto)
    return {k: casa(k, t) for k in COMP}
