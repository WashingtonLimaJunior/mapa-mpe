"""Amplia o corpus: todas as URLs de cada produto, mais um salto de link dentro do site.

O coletor original pegava só o primeiro endereço de cada par instituição×produto.
São 160 endereços mapeados para 92 pares — o resto estava parado. E banco costuma
espalhar o mecanismo em subpágina: a página de crédito lista os produtos, e o
"5 dias sem juros" mora na página do produto.

Aqui cada página vira:
  variante 0..n  — todas as URLs que o dado regulado publica para aquele produto
  salto 1        — links internos cujo texto casa com o produto, no máximo 3 por página

Uso:  python expandir_corpus.py            tudo
      python expandir_corpus.py --so caixa só uma instituição
"""
import json, os, re, sys, time
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import coletor_paginas
from coletor_paginas import ler_manifesto
from coletor_sites import alvo, para_texto, titulo
from recuperar_paginas import aquecida, links, PALAVRAS, SOLTAS

DIR = os.path.join("dados", "paginas")
RUIM = re.compile(r"ouvidoria|privacidade|cookie|trabalhe|imprensa|investidor|\.pdf$|\.zip$|"
                  r"facebook|twitter|instagram|youtube|linkedin|whatsapp\.com|/busca|/mapa-do-site", re.I)


def guardar_variante(inst, produto, variante, url, doc):
    """Grava com chave própria para não sobrescrever a página principal."""
    texto = para_texto(doc)
    if len(texto) < 300:
        return 0
    nome = produto if variante == 0 else f"{produto}-{variante}"
    coletor_paginas.guardar({"instituicao": inst, "produto": nome, "url": url,
                             "titulo": titulo(doc), "texto": texto})
    return len(texto)


def vale_seguir(href, txt, produto, host):
    if urllib.parse.urlsplit(href).netloc != host or RUIM.search(href):
        return False
    alvos = PALAVRAS.get(produto, []) + SOLTAS.get(produto, [])
    alvo_txt = (txt or "").lower()
    return any(a in alvo_txt or a in href.lower() for a in alvos)


def main():
    so = None
    if "--so" in sys.argv:
        so = sys.argv[sys.argv.index("--so") + 1].lower()
    tudo = alvo()
    man = ler_manifesto()["paginas"]
    jafeito = {v["url"] for v in man.values()}
    novas = vazias = saltos = 0
    for (inst, produto), urls in sorted(tudo.items()):
        if so and so not in inst.lower():
            continue
        host_visto = set()
        for i, u in enumerate(urls):
            if u in jafeito or RUIM.search(u):
                continue
            try:
                doc, final = aquecida(u)
            except Exception as e:
                continue
            n = guardar_variante(inst, produto, i, final, doc)
            if n:
                novas += 1
                jafeito.add(u)
            else:
                vazias += 1
                continue
            # salto de um nível: subpáginas do mesmo produto
            host = urllib.parse.urlsplit(final).netloc
            if host in host_visto:
                continue
            host_visto.add(host)
            cand, vistos = [], set()
            for href, txt in links(doc, final):
                href = href.split("#")[0]
                if href in jafeito or href in vistos or not vale_seguir(href, txt, produto, host):
                    continue
                vistos.add(href)
                cand.append((len(txt), href, txt))
            cand.sort(reverse=True)
            for k, (_, href, txt) in enumerate(cand[:3]):
                try:
                    d2, f2 = aquecida(href)
                except Exception:
                    continue
                if guardar_variante(inst, produto, f"s{i}{k}", f2, d2):
                    saltos += 1
                    jafeito.add(href)
                time.sleep(0.6)
            time.sleep(0.6)
    print(f"\n{novas} páginas novas de endereço publicado · {saltos} de salto de link · {vazias} vieram vazias")
    man = ler_manifesto()["paginas"]
    print(f"corpus agora: {len(man)} páginas, {len({v['instituicao'] for v in man.values()})} instituições")


if __name__ == "__main__":
    main()
