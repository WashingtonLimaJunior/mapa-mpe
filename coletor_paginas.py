"""Guarda o texto das páginas oficiais em dados/paginas/ e mantém um manifesto.

A captura em si precisa do navegador — os sites recusam requisição automatizada.
Mas o que o navegador lê entra aqui e fica: a partir daí, extrair atributo e
mecanismo é trabalho local, repetível e sem tocar no site de novo.

Uso:  python coletor_paginas.py guardar <arquivo-ou-padrao.json>
      python coletor_paginas.py listar
      python coletor_paginas.py mudou      compara hash com a última captura

O JSON de entrada: {"instituicao","produto","url","titulo","texto"}
"""
import hashlib, json, os, re, sys, unicodedata
from datetime import date

DIR = os.path.join("dados", "paginas")
MAN = os.path.join(DIR, "manifesto.json")


def chave(inst, produto):
    s = unicodedata.normalize("NFD", f"{inst}-{produto}").encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:70]


def ler_manifesto():
    try:
        with open(MAN, encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {"paginas": {}}


def guardar(p):
    os.makedirs(DIR, exist_ok=True)
    k = chave(p["instituicao"], p["produto"])
    texto = (p.get("texto") or "").strip()
    if len(texto) < 200:
        print(f"  texto curto demais ({len(texto)} caracteres), não guardei: {k}")
        return
    h = hashlib.sha1(texto.encode("utf-8")).hexdigest()[:12]
    man = ler_manifesto()
    antes = man["paginas"].get(k)
    caminho = os.path.join(DIR, k + ".txt")
    with open(caminho, "w", encoding="utf-8") as f:
        f.write(texto)
    man["paginas"][k] = {"instituicao": p["instituicao"], "produto": p["produto"],
                         "url": p["url"], "titulo": p.get("titulo", ""),
                         "hash": h, "caracteres": len(texto),
                         "lido_em": date.today().isoformat(), "arquivo": caminho,
                         "hash_anterior": (antes or {}).get("hash"),
                         "mudou": bool(antes and antes.get("hash") != h)}
    with open(MAN, "w", encoding="utf-8") as f:
        json.dump(man, f, ensure_ascii=False, indent=1)
    estado = "mudou desde a última" if man["paginas"][k]["mudou"] else ("nova" if not antes else "igual")
    print(f"  {k}: {len(texto)} caracteres, {estado}")


def listar():
    man = ler_manifesto()
    print(f"{len(man['paginas'])} páginas guardadas")
    for k, v in sorted(man["paginas"].items()):
        print(f"  {v['lido_em']}  {v['caracteres']:6d}  {k}")


def mudou():
    man = ler_manifesto()
    ch = [v for v in man["paginas"].values() if v.get("mudou")]
    print(f"{len(ch)} páginas mudaram desde a captura anterior")
    for v in ch:
        print(f"  {v['instituicao']} · {v['produto']} · {v['url']}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "listar"
    if cmd == "guardar":
        import glob
        alvos = []
        for padrao in (sys.argv[2:] or ["pagina_*.json"]):
            alvos += sorted(glob.glob(padrao))
        if not alvos:
            print("nenhum arquivo casou com o padrão")
        for arq in alvos:
            with open(arq, encoding="utf-8") as f:
                dados = json.load(f)
            for p in (dados if isinstance(dados, list) else [dados]):
                guardar(p)
    elif cmd == "mudou":
        mudou()
    else:
        listar()
