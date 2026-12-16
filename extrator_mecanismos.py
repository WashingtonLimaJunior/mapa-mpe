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
    "pagamento_por_retencao": r"(?:parte|percentual|fatia)[^.]{0,60}(?:vendas|recebimentos|faturamento)[^.]{0,40}(?:paga|abat|paga?mento)|reten[çc][ãa]o\s+autom[áa]tica[^.]{0,60}(?:recebimento|venda)|vendas?[^.]{0,30}paga[^.]{0,20}(?:sua\s+)?parcela",
    "prazo_longo": r"prazo\s+de\s+at[ée]\s*\d+\s*(?:anos|meses)|(?:pague|parcel\w*)\s+em\s+at[ée]\s*\d{2,3}\s*(?:x|meses|parcelas)|at[ée]\s*\d{2,3}\s*meses\s+para\s+pagar",
    "parcela_fixa": r"parcelas?\s+(?:s[ãa]o\s+)?fixas?[^.]{0,40}(?:at[ée]\s+o\s+fim|do\s+contrato|durante)|parcelas?\s+fixas?\s+e\s+(?:iguais|sem\s+reajuste)",
    "portabilidade_credito": r"portabilidade\s+(?:de\s+)?(?:cr[ée]dito|d[íi]vida|empr[ée]stimo|financiamento)|(?:traga|transfira)\s+(?:seu|sua)\s+(?:d[íi]vida|empr[ée]stimo|financiamento)|reduzir\s+o\s+valor\s+das\s+parcelas\s+do\s+seu\s+empr[ée]stimo\s+atual",
    "garantia_real_melhora_taxa": r"(?:im[óo]vel|casa|aplica[çc][ãa]o\s+financeira|CDB|investimento)[^.]{0,50}como\s+garantia|home\s+equity|cr[ée]dito\s+com\s+garantia\s+de\s+(?:im[óo]vel|ve[íi]culo|aplica)",
    "clube_vantagens": r"(?:clube|programa)\s+de\s+(?:vantagens|descontos|benef[íi]cios)|assist[êe]ncia[s]?[^.]{0,40}\d{1,3}%\s+de\s+desconto|rede\s+de\s+parceiros[^.]{0,30}desconto|assist[êe]ncia\s+(?:veicular|residencial)\s+24h",
    "cashback_compras": r"cashback[^.]{0,40}(?:compras|fatura|vendas|shop)|(?:compras|cart[õo]es)[^.]{0,30}com\s+cashback|dinheiro\s+de\s+volta[^.]{0,30}compras",
    "agregacao_open_finance": r"open\s+finance|compartilhamento\s+de\s+dados[^.]{0,40}institui[çc]|se\s+conecta[^.]{0,60}dados\s+de\s+(?:investimento|conta)[^.]{0,30}institui[çc]",
    "pix_venda_sem_taxa": r"(?:taxa\s+zero|sem\s+taxas?|0%|zero\s+de\s+taxa)[^.]{0,30}(?:no\s+|em\s+|com\s+)?pix|pix[^.]{0,30}(?:taxa\s+zero|sem\s+taxas?|0%)|venda\s+com\s+taxa\s+zero",
    "cambio_liquidacao_rapida": r"c[âa]mbio[^.]{0,50}(?:na\s+hora|no\s+mesmo\s+dia|mesmo\s+dia)|(?:convers[ãa]o|fechamento)\s+(?:de\s+c[âa]mbio\s+)?[^.]{0,30}(?:na\s+hora|imediat)|valor\s+l[íi]quido\s+dispon[íi]vel\s+na\s+(?:sua\s+)?conta",
    "iof_no_total": r"IOF[^.]{0,40}(?:j[áa]\s+est[áa]\s+inclu|inclu[íi]do\s+no\s+total|distribu[íi]do\s+entre)|IOF[^.]{0,30}(?:financiado|diluído|nas\s+parcelas)",
    "cota_capital": r"cota[s]?\s+de\s+capital|integraliza[çc][ãa]o[^.]{0,30}cota|participa[^.]{0,40}(?:resultados|sobras)\s+da\s+cooperativa",
    "quitacao_antecipada": r"quita[çc][ãa]o\s+antecipada|amortiza[çc][ãa]o[^.]{0,40}desconto|antecipar[^.]{0,30}parcela[^.]{0,30}desconto",
    "prorrogacao_parcela": r"prorroga[çc]|pular\s+(?:uma\s+)?parcela|pausa[r]?\s+(?:a\s+)?parcela|adiar\s+(?:o\s+)?pagamento",
    "credito_pre_aprovado": r"pr[ée][\s-]?aprovad",
    "juros_carencia_limite": r"\b(?:at[ée]\s*)?\d{1,2}\s*dias?\s+sem\s+juros",
    "juros_dias_uteis": r"juros[^.]{0,80}dias?\s+[úu]teis|dias?\s+[úu]teis[^.]{0,60}juros|n[ãa]o\s+cobra\s+juros[^.]{0,60}(?:fim de semana|feriado)",
    "encargo_sobre_uso": r"(?:encargo|juros)[^.]{0,40}(?:somente|apenas)[^.]{0,30}(?:valor\s+(?:usado|utilizado)|que\s+(?:usar|utilizar))",
    "limite_recomposto": r"limite[^.]{0,60}(?:rotativ|recompost|recomp[õo]e|volta\s+(?:a\s+ficar|autom|ao\s+valor)|renova[^.]{0,20}autom|atualizado\s+autom)|cr[ée]dito\s+rotativo|linha\s+de\s+cr[ée]dito[^.]{0,30}renova[^.]{0,20}autom|renova[çc][ãa]o\s+autom[áa]tica\s+da\s+linha",
    "validade_limite": r"limite[^.]{0,50}(?:validade|v[áa]lido\s+por|vig[êe]ncia)|renova[çc][ãa]o[^.]{0,30}limite",
    "data_encargo_escolhida": r"escolh[^.]{0,30}(?:a\s+)?data[^.]{0,30}(?:pagamento|encargo|d[ée]bito)",
    "carencia_primeira_parcela": r"car[êe]ncia\s+(?:de\s+)?at[ée]\s*\d+|at[ée]\s*\d+\s*dias?\s+de\s+car[êe]ncia|(?:1[ªa]|primeira)\s+parcela[^.]{0,30}(?:em\s+at[ée]|ap[óo]s)\s*\d+",
    "parcelamento_fatura": r"parcel[^.]{0,30}fatura|at[ée]\s*\d{2}\s*dias\s+para\s+pagar",
    "devolucao_encargos": r"devolu[çc][ãa]o[^.]{0,40}encargos|cashback[^.]{0,40}encargos",
    "antecipacao_imediata": r"(?:antecip|venda|receb[íi]ve|fatura)[^.]{0,60}(?:no\s+mesmo\s+dia|imediatamente|à\s+vista)|(?:no\s+mesmo\s+dia|imediatamente|à\s+vista)[^.]{0,60}(?:antecip|venda|receb[íi]ve)",
    "antecipacao_automatica": r"antecipa[çc][ãa]o\s+(?:autom[áa]tica|programada)|antecip[^.]{0,30}autom[áa]tic|receba\s+autom",
    "antecipacao_outras_credenciadoras": r"(?:credenciadora|adquirente)s?[^.]{0,60}(?:Cielo|Rede|Getnet|Stone|Safrapay)",
    "opt_in_agenda": r"opt[\s-]?in|agenda\s+de\s+(?:cart[õo]es|receb[íi]veis)",
    "recebimento_d0": r"\bD\s*\+\s*[01]\b|(?:receb|deposit)[^.]{0,40}(?:no\s+mesmo\s+dia|em\s+1\s+dia|no\s+dia\s+seguinte)|cai\s+na\s+conta[^.]{0,25}(?:na\s+hora|mesmo\s+dia)|receba\s+o\s+dinheiro\s+na\s+hora",
    "contratacao_digital_produto": r"100%\s*(?:digital|online)|(?:contrata[rçc]\w*|contrate|abertura|abra|solicit\w*|assin\w*|antecip\w*)[^.]{0,85}(?:pelo\s+app|no\s+app|aplicativo|internet\s+banking|net\s+empresa|canais?\s+digit|site|online)",
    "plataforma_pj": r"(?:plataforma|portal|ambiente)[^.]{0,30}(?:PJ|empresarial)|Digital\s+PJ|Organizador\s+PJ",
    "multiusuario_alcada": r"multiusu[áa]rio|v[áa]rios\s+usu[áa]rios|al[çc]ada|m[úu]ltiplos\s+usu[áa]rios",
    "api_erp": r"\bAPIs?\b[^.]{0,45}(?:integra|conecta|empresa|neg[óo]cio|pagamento|cobran[çc]a|extrato|e-?commerce)|(?:integra|conecta)\w*[^.]{0,30}\bAPIs?\b|integra[çr][^.]{0,30}ERP|ERP[^.]{0,30}integra|por\s+api\b",
    "conciliacao": r"concilia[çc][ãa]o|extrato\s+conciliado",
    "boleto_canais": r"boleto[^.]{0,50}(?:whatsapp|link\s+de\s+pagamento)|emiss[ãa]o\s+de\s+boletos?[^.]{0,40}(?:digita|app)",
    "gestao_cobranca": r"negativa[çc][ãa]o|protesto|r[ée]gua\s+de\s+cobran[çc]a|cobran[çc]a\s+(?:banc[áa]ria|registrada)",
    "pix_pj": r"pix[^.]{0,50}(?:gr[áa]tis|gratuit|sem\s+(?:custo|tarifa)|ilimitad)|pix\s+ilimitado",
    "fopag_digital": r"folha\s+de\s+pagamento|fopag|pagamento\s+de\s+(?:sal[áa]rio|funcion[áa]rio)",
    "anuidade_por_uso": r"(?:livre|isen[çt]\w*|sem)\s+(?:de\s+)?anuidade|anuidade[^.]{0,60}(?:desconto|isen|zero|gr[áa]tis|quanto\s+mais|de\s+volta)",
    "taxa_por_relacionamento": r"(?:de\s+acordo\s+com|conforme)[^.]{0,30}relacionamento|relacionamento[^.]{0,30}(?:com\s+o\s+banco|define)",
    "taxa_por_garantia": r"taxas?[^.]{0,40}(?:de\s+acordo\s+com|conforme)[^.]{0,20}garantia",
    "isencao_por_cesta": r"conta\s+(?:corrente\s+|PJ\s+|empresarial\s+|digital\s+)?(?:gratuita|sem\s+tarifas?|sem\s+mensalidade)|(?:cesta|pacote|plano)[^.]{0,40}(?:isent|sem\s+tarifa)|isen[çt]\w*\s+(?:de\s+|da\s+)?tarifa",
    "sem_garantia_adicional": r"sem\s+(?:a\s+)?(?:necessidade\s+de\s+)?garantias?\s*(?:adicionai?s?)?|dispensa[^.]{0,25}garantia|n[ãa]o\s+exige\s+garantia",
    "protecao_preco": r"prote[çc][ãa]o\s+de\s+pre[çc]o",
    "seguro_incluso": r"seguro[^.]{0,40}(?:incluso|inclu[íi]do|sem\s+custo|gratuito|de\s+brinde)|seguro\s+prestamista|com\s+seguro",
    "pontos_programa": r"programa\s+de\s+(?:pontos|recompensas|fidelidade)|acumul[^.]{0,20}pontos|recebe\s+pontos|pontos\s+(?:pelas?|nas?)\s+(?:compras|despesas|vendas)|troque\s+(?:os\s+)?seus\s+pontos|\bmilhas\b",
    "assessoria": r"assessoria\s+especializada|consultoria\s+(?:financeira|especializada)|especialista[s]?\s+(?:em|para)\s+(?:c[âa]mbio|com[ée]rcio|investimento)",
    "gerente_dedicado": r"gerente\s+(?:dedicado|exclusivo|de\s+relacionamento|de\s+neg[óo]cios|PJ)|conta\s+com\s+um\s+gerente|seu\s+gerente",
    # "Educação Financeira" solto é link de rodapé em quase todo banco — exige oferta.
    "educacao": r"(?:oferec|disponibiliz|conta\s+com|acesso\s+a|programa\s+de|trilha\s+de)[^.]{0,60}(?:capacita[çc][ãa]o|educa[çc][ãa]o\s+financeira|mentoria|consultoria\s+(?:de\s+)?(?:gest|neg))|capacita[çc][ãa]o[^.]{0,40}(?:empreendedor|empres|gest[ãa]o|neg[óo]cio)|orienta[çc][ãa]o[^.]{0,40}(?:ao\s+empreendedor|t[ée]cnica|financeira)|conte[úu]do[s]?\s+(?:educacionai?s?|de\s+educa)",
    "fundo_aval": r"\bFGI\b|\bFAMPE\b|\bFGO\b|\bPEAC\b|fundo\s+de\s+aval",
    "fgc_cobertura": r"\bFGC\b|\bFGCoop\b|Fundo\s+Garantidor\s+de\s+Cr[ée]ditos|Fundo\s+Garantidor\s+do\s+Cooperativismo",
    "linha_fomento": r"\bBNDES\b|\bFiname\b|\bPronampe\b|\bFNE\b|\bFCO\b|\bFNO\b|\bPEAC\b",
    "microcredito_orientado": r"microcr[ée]dito[^.]{0,25}(?:produtivo|orientado)",
    "iof_zero": r"IOF[^.]{0,40}(?:zero|isen|sem\s+cobran[çc]a)|al[íi]quota\s+zero",
    "aluguel_zero": r"aluguel\s+(?:zero|gr[áa]tis|gratuito)|sem\s+(?:custo\s+de\s+)?aluguel|maquininha[^.]{0,40}(?:gr[áa]tis|gratuita|sem\s+mensalidade)",
}

# Trava: edicao por script ja transformou \b em byte de backspace duas vezes, e o
# padrao continua compilando -- so para de casar. Se acontecer de novo, quebra aqui.
for _m, _p in PADROES.items():
    _ruim = [hex(ord(c)) for c in _p if ord(c) < 32]
    if _ruim:
        raise SystemExit("padrao %s tem caractere de controle %s: o \b virou byte" % (_m, _ruim))

NEGA = re.compile(r"pessoa\s+f[íi]sica\s+apenas|somente\s+para\s+pessoa\s+f[íi]sica|poupan[çc]a|"
                  r"cookies?\b|pol[íi]tica\s+de\s+privacidade|seu\s+navegador|LGPD|"
                  r"termos\s+de\s+uso|mapa\s+do\s+site|consignado|\bINSS\b|aposentad|pensionist", re.I)


def frases(texto):
    """Só frase conta. Rótulo de menu — "Educação Financeira" sozinho no rodapé —
    não é afirmação sobre produto, e era de onde vinha o grosso do falso positivo."""
    for linha in texto.split("\n"):
        for f in re.split(r"(?<=[.!?])\s+", linha):
            f = f.strip()
            if 18 <= len(f) <= 300 and len(f.split()) >= 5:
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
