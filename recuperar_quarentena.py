"""Segunda chance para o que a sanitização mandou para a quarentena.

A URL publicada dá no 404 do próprio banco — é o caso do Banrisul, que registrou
no dado regulado um endereço que o site dele não serve mais. A descoberta por
link parte da mesma raiz e procura o produto no menu: o endereço continua saindo
do domínio publicado, não de busca aberta.

Uso:  python recuperar_quarentena.py
"""
import json, os, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from coletor_paginas import guardar
from coletor_sites import para_texto, titulo
from recuperar_paginas import descobrir, subir, aquecida

QUA = os.path.join("dados", "paginas", "quarentena.json")


def main():
    qua = json.load(open(QUA, encoding="utf-8"))
    salvos, perdidos = [], []
    for k, v in sorted(qua["paginas"].items()):
        produto = v["produto"].split("-")[0]
        doc = final = None
        for tatica, fn in (("subir", lambda: subir(v["url"])),
                           ("descobrir", lambda: descobrir(v["url"], produto))):
            try:
                r = fn()
            except Exception:
                r = None
            if r:
                doc, final = r if isinstance(r, tuple) else (r, v["url"])
                break
        if not doc:
            perdidos.append((v["instituicao"], produto, v["url"]))
            print(f"  nada   {v['instituicao'][:24]:24} {produto:10} {v['url'][:48]}")
            continue
        texto = para_texto(doc)
        if len(texto) < 600 or "não encontrado" in texto[:500].lower():
            perdidos.append((v["instituicao"], produto, v["url"]))
            print(f"  erro   {v['instituicao'][:24]:24} {produto:10} {final[:48]}")
            continue
        guardar({"instituicao": v["instituicao"], "produto": v["produto"],
                 "url": final, "titulo": titulo(doc), "texto": texto})
        salvos.append((v["instituicao"], produto, final, len(texto)))
        print(f"  ACHOU  {v['instituicao'][:24]:24} {produto:10} {len(texto):6}b  {final[:52]}")
        time.sleep(0.8)
    print(f"\n{len(salvos)} recuperadas · {len(perdidos)} seguem sem página")
    for i, p, u, n in salvos:
        qua["paginas"] = {k: x for k, x in qua["paginas"].items()
                          if not (x["instituicao"] == i and x["produto"].split("-")[0] == p)}
    json.dump(qua, open(QUA, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
