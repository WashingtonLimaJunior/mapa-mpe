"""Lê o corpus de dados/paginas/ e acha os mecanismos do catálogo, com a frase que prova.

Trabalho local: muda a taxonomia, roda de novo, sem tocar em site nenhum.
Toda ocorrência guarda a frase exata, a URL e a data — nada entra por inferência.

Uso:  python extrator_mecanismos.py            escreve declarado_auto.json
      python extrator_mecanismos.py --ver giro mostra o que achou num produto
"""
import json, os, re, sys

DIR = os.path.join("dados", "paginas")
MAN = os.path.join(DIR, "manifesto.json")

# mecanismo -> padrão. Cada padrão precisa ser específico: falso positivo aqui
# vira afirmação errada sobre um banco.
PADROES = {
    "juros_carencia_limite": r"\b(?:at[ée]\s*)?\d{1,2}\s*dias?\s+sem\s+juros",
    "juros_dias_uteis": r"juros[^.]{0,80}dias?\s+[úu]teis|dias?\s+[úu]teis[^.]{0,60}juros|n[ãa]o\s+cobra\s+juros[^.]{0,60}(?:fim de semana|feriado)",
    "encargo_sobre_uso": r"(?:encargo|juros)[^.]{0,40}(?:somente|apenas)[^.]{0,30}(?:valor\s+(?:usado|utilizado)|que\s+(?:usar|utilizar))",
    "limite_recomposto": r"limite[^.]{0,60}(?:rotativ|se\s+recomp|volta\s+a\s+ficar|renova[^.]{0,20}autom)",
    "validade_limite": r"limite[^.]{0,50}(?:validade|v[áa]lido\s+por)\s*(?:de\s*)?\d+",
    "data_encargo_escolhida": r"escolh[^.]{0,30}(?:a\s+)?data[^.]{0,30}(?:pagamento|encargo|d[ée]bito)",
    "carencia_primeira_parcela": r"car[êe]ncia\s+(?:de\s+)?at[ée]\s*\d+|(?:1[ªa]|primeira)\s+parcela[^.]{0,30}(?:em\s+at[ée]|ap[óo]s)\s*\d+",
    "parcelamento_fatura": r"parcel[^.]{0,30}fatura|at[ée]\s*\d{2}\s*dias\s+para\s+pagar",
    "devolucao_encargos": r"devolu[çc][ãa]o[^.]{0,40}encargos|cashback[^.]{0,40}encargos",
    "antecipacao_imediata": r"(?:antecip|venda|receb[íi]ve|fatura)[^.]{0,60}(?:no\s+mesmo\s+dia|imediatamente|à\s+vista)|(?:no\s+mesmo\s+dia|imediatamente|à\s+vista)[^.]{0,60}(?:antecip|venda|receb[íi]ve)",
    "antecipacao_automatica": r"antecipa[çc][ãa]o\s+autom[áa]tica|antecipa[^.]{0,25}autom[áa]tic",
    "antecipacao_outras_credenciadoras": r"(?:credenciadora|adquirente)s?[^.]{0,60}(?:Cielo|Rede|Getnet|Stone|Safrapay)",
    "opt_in_agenda": r"opt[\s-]?in|agenda\s+de\s+(?:cart[õo]es|receb[íi]veis)",
    "recebimento_d0": r"\bD\s*\+\s*0\b|receba\s+no\s+mesmo\s+dia",
    "contratacao_digital_produto": r"100%\s*(?:digital|online)|pelo\s+(?:app|aplicativo)|contrat[^.]{0,30}(?:pelo\s+app|internet\s+banking|canais?\s+digit)",
    "plataforma_pj": r"(?:plataforma|portal|ambiente)[^.]{0,30}(?:PJ|empresarial)|Digital\s+PJ|Organizador\s+PJ",
    "multiusuario_alcada": r"multiusu[áa]rio|v[áa]rios\s+usu[áa]rios|al[çc]ada|m[úu]ltiplos\s+usu[áa]rios",
    "api_erp": r"\bAPIs?\b|integra[çr][^.]{0,30}ERP|ERP[^.]{0,30}integra",
    "conciliacao": r"concilia[çc][ãa]o",
    "boleto_canais": r"boleto[^.]{0,50}(?:whatsapp|link\s+de\s+pagamento)|emiss[ãa]o\s+de\s+boletos?[^.]{0,40}(?:digita|app)",
    "gestao_cobranca": r"negativa[çc][ãa]o|protesto|r[ée]gua\s+de\s+cobran[çc]a",
    "pix_pj": r"pix[^.]{0,50}(?:gr[áa]tis|gratuit|sem\s+(?:custo|tarifa)|ilimitad)",
    "fopag_digital": r"folha\s+de\s+pagamento|fopag",
    "anuidade_por_uso": r"anuidade[^.]{0,60}(?:desconto|isen|zero|gr[áa]tis|quanto\s+mais)",
    "taxa_por_relacionamento": r"(?:de\s+acordo\s+com|conforme)[^.]{0,30}relacionamento|relacionamento[^.]{0,30}(?:com\s+o\s+banco|define)",
    "taxa_por_garantia": r"taxas?[^.]{0,40}(?:de\s+acordo\s+com|conforme)[^.]{0,20}garantia",
    "isencao_por_cesta": r"conta\s+(?:corrente\s+|PJ\s+|empresarial\s+|digital\s+)?(?:gratuita|sem\s+tarifas?|sem\s+mensalidade)|(?:cesta|pacote|plano)[^.]{0,40}(?:isent|sem\s+tarifa)",
    "sem_garantia_adicional": r"sem\s+(?:a\s+)?(?:necessidade\s+de\s+)?garantias?\s*(?:adicionai?s?)?",
    "protecao_preco": r"prote[çc][ãa]o\s+de\s+pre[çc]o",
    "seguro_incluso": r"seguro[^.]{0,40}(?:incluso|inclu[íi]do|sem\s+custo|gratuito)|seguro\s+prestamista",
    "pontos_programa": r"programa\s+de\s+(?:pontos|recompensas|fidelidade)|acumul[^.]{0,20}pontos",
    "assessoria": r"assessoria\s+especializada|consultoria\s+(?:financeira|especializada)",
    "gerente_dedicado": r"gerente\s+(?:dedicado|exclusivo|de\s+relacionamento|PJ)|conta\s+com\s+um\s+gerente",
    "educacao": r"capacita[çc][ãa]o|orienta[çc][ãa]o\s+(?:financeira|ao\s+empreendedor)|conte[úu]do\s+educacional",
    "fundo_aval": r"\bFGI\b|\bFAMPE\b|\bFGO\b|\bPEAC\b|fundo\s+de\s+aval",
    "fgc_cobertura": r"\bFGC\b|\bFGCoop\b|Fundo\s+Garantidor\s+de\s+Cr[ée]ditos|Fundo\s+Garantidor\s+do\s+Cooperativismo",
    "linha_fomento": r"\bBNDES\b|\bFiname\b|\bPronampe\b|\bFNE\b|\bFCO\b|\bFNO\b|\bPEAC\b",
    "microcredito_orientado": r"microcr[ée]dito[^.]{0,25}(?:produtivo|orientado)",
    "iof_zero": r"IOF[^.]{0,40}(?:zero|isen|sem\s+cobran[çc]a)|al[íi]quota\s+zero",
    "aluguel_zero": r"aluguel\s+(?:zero|gr[áa]tis|gratuito)|sem\s+aluguel",
}

NEGA = re.compile(r"pessoa\s+f[íi]sica\s+apenas|somente\s+para\s+pessoa\s+f[íi]sica|poupan[çc]a", re.I)


def frases(texto):
    for linha in texto.split("\n"):
        for f in re.split(r"(?<=[.!?])\s+", linha):
            f = f.strip()
            if 18 <= len(f) <= 300:
                yield f


def achar(texto):
    out, vistos = [], set()
    for f in frases(texto):
        if NEGA.search(f):
            continue
        for mid, pad in PADROES.items():
            if mid in vistos:
                continue
            if re.search(pad, f, re.I):
                vistos.add(mid)
                out.append({"id": mid, "trecho": f[:190]})
    return out


def main():
    man = json.load(open(MAN, encoding="utf-8"))
    compartilhada = {}
    for v in man["paginas"].values():
        compartilhada[v["url"]] = compartilhada.get(v["url"], 0) + 1
    achados, por_mec = [], {}
    for k, v in sorted(man["paginas"].items()):
        try:
            texto = open(v["arquivo"], encoding="utf-8").read()
        except FileNotFoundError:
            continue
        a = achar(texto)
        if not a:
            continue
        achados.append({"instituicao": v["instituicao"], "produto": v["produto"],
                        "fonte": v["url"], "lido_em": v["lido_em"],
                        "titulo": v.get("titulo", ""),
                        "escopo": "pagina" if compartilhada[v["url"]] > 1 else "produto",
                        "produtos_da_pagina": compartilhada[v["url"]],
                        "achados": a})
        for x in a:
            por_mec[x["id"]] = por_mec.get(x["id"], 0) + 1
    json.dump({"gerado_em": max(v["lido_em"] for v in man["paginas"].values()),
               "evidencia": "declarado", "paginas": len(man["paginas"]),
               "mecanismos_observados": achados},
              open("declarado_auto.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(man['paginas'])} páginas lidas · {len(achados)} com mecanismo · "
          f"{sum(len(a['achados']) for a in achados)} ocorrências · {len(por_mec)} mecanismos distintos")
    print()
    for mid, n in sorted(por_mec.items(), key=lambda x: -x[1]):
        print(f"  {n:4d}  {mid}")


if __name__ == "__main__":
    if "--ver" in sys.argv:
        alvo = sys.argv[sys.argv.index("--ver") + 1]
        d = json.load(open("declarado_auto.json", encoding="utf-8"))
        for p in d["mecanismos_observados"]:
            if p["produto"] != alvo:
                continue
            print(f"\n{p['instituicao'][:40]} · {p['fonte'][:70]}")
            for a in p["achados"]:
                print(f"   {a['id']:28} {a['trecho'][:96]}")
    else:
        main()
