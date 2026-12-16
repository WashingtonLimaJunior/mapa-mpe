"""Monta a visão por instituição: todos os produtos de um banco, lado a lado com outros.

A regra que vale aqui é a mesma do resto do mapa, e é o ponto todo desta tela:
ausência de mecanismo não é ausência no produto. Por isso cada par
instituição×produto carrega o estado da captura, e são três estados diferentes:

  lida        — a página oficial foi lida. Se o mecanismo não aparece, é absence
                fraca: não achamos na página, o que não prova que o banco não faz.
  url_falhou  — o emissor publicou endereço e a página não veio (parede técnica,
                404 do próprio site, ou endereço que não serve o produto).
                Dívida nossa.
  sem_url     — o dado regulado não traz endereço nenhum para esse produto.
                Dívida do emissor.

Uso:  python comparar.py        escreve comparar.json
"""
import json, os, sys, datetime
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from coletor_sites import alvo
from nomes import curto, confere
from coletor_paginas import ler_manifesto
import vantagem as V

QUA = os.path.join("dados", "paginas", "quarentena.json")


def main():
    tax = json.load(open("taxonomia.json", encoding="utf-8"))
    van = json.load(open("vantagem.json", encoding="utf-8"))
    mec_obs, cat = V.mecanismos()
    man = ler_manifesto()["paginas"]
    qua = json.load(open(QUA, encoding="utf-8"))["paginas"] if os.path.exists(QUA) else {}

    urls = {(V.norm(i), p): us for (i, p), us in alvo().items()}
    # páginas lidas, com a fonte de cada uma
    lidas = defaultdict(list)
    for v in man.values():
        lidas[(V.norm(v["instituicao"]), v["produto"].split("-")[0])].append(
            {"url": v["url"], "lido_em": v["lido_em"], "titulo": (v.get("titulo") or "")[:90]})
    falhas = {}
    for v in qua.values():
        falhas.setdefault((V.norm(v["instituicao"]), v["produto"].split("-")[0]),
                          {"motivo": v.get("motivo", "não veio"), "url": v["url"]})

    # nome bonito: o do dado de preço, senão o do manifesto
    nome = {}
    for l in van["linhas"]:
        nome.setdefault(V.norm(l["instituicao"]), l["instituicao"])
    for v in man.values():
        nome.setdefault(V.norm(v["instituicao"]), v["instituicao"])
    for (i, _p) in urls:
        nome.setdefault(i, i)

    preco = {(V.norm(l["instituicao"]), l["produto"]): l for l in van["linhas"]}

    inst = {}
    chaves = set(preco) | set(lidas) | set(urls) | set(falhas)
    for (ni, prod) in sorted(chaves):
        if prod not in tax["produtos"]:
            continue
        d = inst.setdefault(ni, {"nome": nome.get(ni, ni), "produtos": {}})
        p = preco.get((ni, prod))
        if (ni, prod) in lidas:
            estado = "lida"
        elif (ni, prod) in urls or (ni, prod) in falhas:
            estado = "url_falhou"
        else:
            estado = "sem_url"
        d["produtos"][prod] = {
            "estado": estado,
            "fontes": lidas.get((ni, prod), []),
            "falha": falhas.get((ni, prod)) or
                     ({"motivo": "endereço publicado, página não capturada",
                       "url": urls[(ni, prod)][0]} if estado == "url_falhou" else None),
            "preco_posicao": p["preco_posicao"] if p else None,
            "selo_preco": p["selo_preco"] if p else None,
            "valor": p["melhor_valor"] if p else None,
            "unidade": p["unidade"] if p else None,
            "rotulo_preco": p["melhor_produto"] if p else None,
            "mec": {k: {"trecho": x["trecho"], "fonte": x["fonte"], "escopo": x["escopo"]}
                    for k, x in mec_obs.get((ni, prod), {}).items()},
        }

    linhas = []
    for ni, d in inst.items():
        n_mec = len({k for pr in d["produtos"].values() for k in pr["mec"]})
        n_lidas = sum(len(pr["fontes"]) for pr in d["produtos"].values())
        com_preco = sum(1 for pr in d["produtos"].values() if pr["preco_posicao"] is not None)
        linhas.append({"chave": ni, "nome": d["nome"], "curto": curto(d["nome"]), "produtos": d["produtos"],
                       "n_mecanismos": n_mec, "n_paginas": n_lidas, "n_preco": com_preco})
    col = confere([l["nome"] for l in linhas])
    if col:
        raise SystemExit("apelido repetido, a tela ficaria ambigua: %s" % col)
    linhas.sort(key=lambda x: (-x["n_mecanismos"], -x["n_preco"], x["nome"]))

    saida = {
        "gerado_em": datetime.date.today().isoformat(),
        "produtos": tax["produtos"],
        "mecanismos": [{k: m[k] for k in ("id", "rotulo", "familia", "familia_rotulo",
                                          "mecanismo", "resolve", "produtos")}
                       for m in tax["mecanismos"]],
        "estados": {
            "lida": "Página oficial lida. Mecanismo que não aparece aqui não foi encontrado na página — não é prova de que o banco não ofereça.",
            "url_falhou": "O emissor publicou endereço e a página não veio. Dívida do projeto, não do produto.",
            "sem_url": "O dado regulado não traz endereço para este produto. Dívida do emissor.",
        },
        "instituicoes": linhas,
    }
    json.dump(saida, open("comparar.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    est = defaultdict(int)
    for l in linhas:
        for pr in l["produtos"].values():
            est[pr["estado"]] += 1
    print(f"{len(linhas)} instituições · {sum(len(l['produtos']) for l in linhas)} pares produto")
    print("  " + " · ".join(f"{k} {v}" for k, v in sorted(est.items())))
    print(f"  {sum(l['n_mecanismos'] for l in linhas)} mecanismos declarados somados")
    print("\nmais cobertas:")
    for l in linhas[:8]:
        print(f"   {l['nome'][:34]:34} {l['n_mecanismos']:3} mec · {l['n_paginas']:3} pág · "
              f"{len(l['produtos'])} produtos")


if __name__ == "__main__":
    main()
