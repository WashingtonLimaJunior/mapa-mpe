"""Cruza preço e mecanismo para dizer o que é mais ou menos vantajoso — e para quem.

Três regras que seguram o método de pé:

  1. preço e mecanismo não viram um número só. Um produto barato e pelado é
     diferente de um caro e completo, e a tela mostra os dois eixos.
  2. ausência no corpus não é ausência no produto. Instituição sem página
     capturada não entra no ranking de mecanismo: entra como "não sabemos".
  3. vantagem depende da necessidade. O peso de cada mecanismo muda por perfil,
     e o perfil fica declarado.

Uso:  python vantagem.py
"""
import json, os, sys
from collections import defaultdict

TAX = "taxonomia.json"
AUTO = "declarado_auto.json"
CARTAS = "dados_pj.js"

# Quanto cada mecanismo vale, por perfil de empresa. 0 = não pesa.
PERFIS = {
    "aperto": {
        "rotulo": "Caixa apertado",
        "quem": "A empresa recebe depois de pagar. O que vale é adiar saída e antecipar entrada.",
        "pesos": {"juros_carencia_limite": 5, "juros_dias_uteis": 4, "encargo_sobre_uso": 4,
                  "limite_recomposto": 3, "carencia_primeira_parcela": 4, "validade_limite": 1,
                  "data_encargo_escolhida": 2, "antecipacao_imediata": 5, "antecipacao_automatica": 3,
                  "devolucao_encargos": 3, "parcelamento_fatura": 2, "recebimento_d0": 3,
                  "sem_garantia_adicional": 3, "taxa_por_relacionamento": 1, "iof_zero": 2,
                  "microcredito_orientado": 3, "fundo_aval": 3, "linha_fomento": 2,
                  "pagamento_por_retencao": 5, "prazo_longo": 4, "parcela_fixa": 2,
                  "portabilidade_credito": 4, "pix_venda_sem_taxa": 2, "iof_no_total": 1,
                  "garantia_real_melhora_taxa": 2, "credito_pre_aprovado": 4,
                  "quitacao_antecipada": 2, "prorrogacao_parcela": 4},
    },
    "cartao": {
        "rotulo": "Vive de vender no cartão",
        "quem": "A maior parte da receita entra por maquininha. Custo de receber e prazo mandam.",
        "pesos": {"antecipacao_imediata": 5, "antecipacao_automatica": 5, "recebimento_d0": 5,
                  "antecipacao_outras_credenciadoras": 4, "aluguel_zero": 4, "opt_in_agenda": 2,
                  "conciliacao": 3, "api_erp": 2, "taxa_por_relacionamento": 2,
                  "juros_carencia_limite": 1, "pontos_programa": 1,
                  "pix_venda_sem_taxa": 5, "pagamento_por_retencao": 4,
                  "cashback_compras": 2, "clube_vantagens": 1, "credito_pre_aprovado": 2},
    },
    "enxuta": {
        "rotulo": "Enxuta e digital",
        "quem": "Pouca gente, nenhum tempo para agência. O que vale é resolver sozinho e não pagar tarifa.",
        "pesos": {"contratacao_digital_produto": 5, "isencao_por_cesta": 5, "pix_pj": 4,
                  "boleto_canais": 3, "api_erp": 3, "conciliacao": 3, "multiusuario_alcada": 3,
                  "plataforma_pj": 3, "fopag_digital": 2, "anuidade_por_uso": 2,
                  "gestao_cobranca": 2, "educacao": 1, "gerente_dedicado": 0,
                  "agregacao_open_finance": 4, "pix_venda_sem_taxa": 3,
                  "credito_pre_aprovado": 3, "cashback_compras": 2, "clube_vantagens": 1},
    },
    "investir": {
        "rotulo": "Quer investir e crescer",
        "quem": "Vai comprar máquina, veículo ou estoque grande. Prazo, garantia e funding mandam.",
        "pesos": {"linha_fomento": 5, "fundo_aval": 5, "carencia_primeira_parcela": 4,
                  "taxa_por_garantia": 3, "sem_garantia_adicional": 3, "microcredito_orientado": 3,
                  "assessoria": 2, "gerente_dedicado": 2, "iof_zero": 2, "seguro_incluso": 1,
                  "prazo_longo": 5, "garantia_real_melhora_taxa": 4, "parcela_fixa": 3,
                  "portabilidade_credito": 2, "cota_capital": 2, "iof_no_total": 1,
                  "cambio_liquidacao_rapida": 2, "quitacao_antecipada": 2, "protecao_preco": 1},
    },
}


def norm(s):
    return " ".join(str(s).upper().replace(".", "").replace(",", "").split())


def cartas():
    """preço por instituição e categoria, a partir do bundle do Arquivo PJ."""
    s = open(CARTAS, encoding="utf-8").read()
    pj = json.loads(s[len("window.PJ="):].rstrip(";"))
    inst = pj["n"]
    por = defaultdict(list)
    for tp, bi, u, lista, tb, alto in pj["t"]:
        n = len(lista)
        for c in lista:
            i, lo, hi, sc, selo, fonte, data, ben, desc, cat, nome, fora = c[:12]
            if not cat:
                continue
            por[(norm(inst[i]), cat)].append({"inst": inst[i], "tipo": nome or tp, "sc": sc,
                                              "lo": lo, "hi": hi, "u": u, "selo": selo,
                                              "rank": lista.index(c) + 1, "n": n})
    return por


def mecanismos():
    tax = json.load(open(TAX, encoding="utf-8"))
    cat = {m["id"]: m for m in tax["mecanismos"]}
    auto = json.load(open(AUTO, encoding="utf-8"))
    por = defaultdict(dict)
    for p in auto["mecanismos_observados"]:
        # giro, giro-1 e giro-s20 são a mesma oferta lida em páginas diferentes:
        # a variante nasceu da expansão do corpus e precisa somar no mesmo par.
        k = (norm(p["instituicao"]), p["produto"].split("-")[0])
        for a in p["achados"]:
            if a["id"] not in cat:
                continue
            # o primeiro trecho que provou fica; escopo de página é marcado
            por[k].setdefault(a["id"], {"trecho": a["trecho"], "escopo": p.get("escopo", "produto"),
                                        "fonte": p["fonte"]})
    return por, cat


def main():
    preco = cartas()
    mec, cat = mecanismos()
    paginas = {k for k in mec}
    linhas = []
    for (ni, c), lista in sorted(preco.items()):
        achados = mec.get((ni, c), {})
        tem_pagina = (ni, c) in paginas
        melhor = min(lista, key=lambda x: x["sc"])
        util = [x for x in lista if x["selo"] in (1, 2, 5)]
        linha = {"instituicao": lista[0]["inst"], "produto": c,
                 "preco_posicao": round(sum(x["sc"] for x in lista) / len(lista), 3),
                 "melhor_produto": melhor["tipo"], "melhor_rank": melhor["rank"], "melhor_n": melhor["n"],
                 "melhor_valor": [melhor["lo"], melhor["hi"]], "unidade": melhor["u"],
                 "selo_preco": melhor["selo"], "itens": len(lista),
                 "com_prova": len(util), "tem_pagina": tem_pagina,
                 "mecanismos": sorted(achados.keys()), "perfis": {}}
        for pid, perf in PERFIS.items():
            possiveis = {m: p for m, p in perf["pesos"].items()
                         if p > 0 and c in cat.get(m, {}).get("produtos", [])}
            if not possiveis:
                continue
            ganho = sum(p for m, p in possiveis.items() if m in achados)
            total = sum(possiveis.values())
            linha["perfis"][pid] = {"nota": round(ganho / total, 3) if total else None,
                                    "tem": [m for m in possiveis if m in achados],
                                    "falta": [m for m in possiveis if m not in achados],
                                    "avaliavel": tem_pagina}
        linhas.append(linha)

    # quadrante: preço bom = posição <= 0,34; mecanismo bom = nota >= mediana do produto
    for pid in PERFIS:
        por_prod = defaultdict(list)
        for l in linhas:
            n = l["perfis"].get(pid, {}).get("nota")
            if n is not None and l["tem_pagina"]:
                por_prod[l["produto"]].append(n)
        corte = {k: sorted(v)[len(v) // 2] if v else 0 for k, v in por_prod.items()}
        for l in linhas:
            p = l["perfis"].get(pid)
            if not p:
                continue
            if not l["tem_pagina"] or p["nota"] is None:
                p["quadrante"] = "nao_sabemos"
            else:
                barato = l["preco_posicao"] <= 0.5
                completo = p["nota"] >= max(0.2, corte.get(l["produto"], 0))
                p["quadrante"] = ("barato_completo" if barato and completo else
                                  "barato_pelado" if barato else
                                  "caro_completo" if completo else "caro_pelado")

    saida = {"gerado_em": "2026-12-15", "perfis": PERFIS, "linhas": linhas,
             "quadrantes": {"barato_completo": "Bem posicionado no preço e com as alavancas que o perfil pede",
                            "barato_pelado": "Preço bom, pouca alavanca declarada",
                            "caro_completo": "Preço ruim, mas entrega mecanismo",
                            "caro_pelado": "Preço ruim e pouca alavanca",
                            "nao_sabemos": "Sem página capturada: a ausência é nossa, não do produto"}}
    json.dump(saida, open("vantagem.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    print(f"{len(linhas)} pares instituição×produto com preço")
    print(f"{sum(1 for l in linhas if l['tem_pagina'])} têm página no corpus, "
          f"{sum(1 for l in linhas if not l['tem_pagina'])} entram como 'não sabemos'")
    for pid, perf in PERFIS.items():
        q = defaultdict(int)
        for l in linhas:
            p = l["perfis"].get(pid)
            if p:
                q[p["quadrante"]] += 1
        print(f"\n{perf['rotulo']}: " + " · ".join(f"{k} {v}" for k, v in sorted(q.items())))
        bons = sorted([l for l in linhas if l["perfis"].get(pid, {}).get("quadrante") == "barato_completo"],
                      key=lambda x: (x["preco_posicao"], -x["perfis"][pid]["nota"]))[:5]
        for b in bons:
            print(f"    {b['instituicao'][:28]:28} {b['produto']:10} posição {b['preco_posicao']*100:3.0f}% "
                  f"· mecanismo {b['perfis'][pid]['nota']*100:3.0f}% · {len(b['mecanismos'])} achados")


if __name__ == "__main__":
    main()
