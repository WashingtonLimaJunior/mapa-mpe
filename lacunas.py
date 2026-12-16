"""Mostra o que as páginas prometem e o catálogo ainda não nomeia.

Cobertura não cresce no chute: cresce vendo a frase que ficou de fora. Aqui toda
frase do corpus que soa como promessa — "sem tarifa", "até 5 dias", "direto no
app" — e que nenhum padrão pegou, sai agrupada por palavra-chave, com quantas
instituições a repetem. O que vários bancos repetem é mecanismo de mercado e
merece entrar no catálogo; o que só um diz fica como característica dele.

Uso:  python lacunas.py            as 40 maiores lacunas
      python lacunas.py --termo juros   as frases soltas de um termo
"""
import json, os, re, sys, collections

from extrator_mecanismos import PADROES, NEGA, frases, MAN

# marca de promessa: o banco está oferecendo algo, não descrevendo a si mesmo
PROMESSA = re.compile(
    r"\bsem\s+(?:tarifa|custo|juros|taxa|burocracia|an[áa]lise|garantia|fiador|comprova|multa|limite|mensalidade|anuidade)|"
    r"\bat[ée]\s+\d|\bgr[áa]tis\b|gratuit|isen[çt]|\bzero\b|ilimitad|inclu[íi]d|incluso|"
    r"\bvoc[êe]\s+(?:pode|escolhe|recebe|contrata|usa)|\bsua\s+empresa\s+(?:pode|recebe|tem)|"
    r"\bna\s+hora\b|mesmo\s+dia|autom[áa]tic|direto\s+(?:no|na|pelo)|"
    r"\bdesconto\b|\bcashback\b|\bb[ôo]nus\b|\bvantagem|\bbenef[íi]cio", re.I)

# vocabulário descartável: institucional, jurídico, navegação
FORA = re.compile(
    r"ouvidoria|\bSAC\b|deficiente auditiv|acessibilidade|banco central|resolu[çc][ãa]o n|"
    r"CNPJ|raz[ãa]o social|CEP\b|todos os direitos|copyright|redes sociais|"
    r"baixe o app|siga a gente|central de atendimento|fale conosco", re.I)

PAD = {k: re.compile(v, re.I) for k, v in PADROES.items()}

# por qual palavra agrupar a frase órfã
TEMAS = ["tarifa", "juros", "limite", "parcela", "garantia", "antecip", "recebí", "pix",
         "boleto", "cart", "anuidade", "seguro", "conta", "crédito", "investim", "câmbio",
         "maquininha", "app", "cobrança", "folha", "ponto", "desconto", "prazo", "carência",
         "aprovação", "análise", "cashback", "saque", "transferência", "consórcio"]


def tema(f):
    b = f.lower()
    for t in TEMAS:
        if t in b:
            return t
    return "outros"


def main():
    man = json.load(open(MAN, encoding="utf-8"))["paginas"]
    orfas = collections.defaultdict(list)
    for v in man.values():
        try:
            texto = open(v["arquivo"], encoding="utf-8").read()
        except FileNotFoundError:
            continue
        for f in frases(texto):
            if NEGA.search(f) or FORA.search(f) or not PROMESSA.search(f):
                continue
            if any(p.search(f) for p in PAD.values()):
                continue            # o catálogo já nomeia
            orfas[tema(f)].append((v["instituicao"], f))

    if "--termo" in sys.argv:
        t = sys.argv[sys.argv.index("--termo") + 1]
        vistos = set()
        for inst, f in orfas.get(t, []):
            if f[:70] in vistos:
                continue
            vistos.add(f[:70])
            print(f"  {inst[:24]:24} {f[:150]}")
        return

    print(f"{sum(len(v) for v in orfas.values())} frases de promessa que nenhum padrão pega\n")
    print(f"{'tema':14} {'frases':>7} {'bancos':>7}  exemplo")
    for t, xs in sorted(orfas.items(), key=lambda x: -len({f[:70] for _, f in x[1]})):
        unicas = {f[:70] for _, f in xs}
        bancos = len({i for i, _ in xs})
        print(f"{t:14} {len(unicas):7} {bancos:7}  {xs[0][1][:88]}")


if __name__ == "__main__":
    main()
