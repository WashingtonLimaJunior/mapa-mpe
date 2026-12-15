"""Tenta de novo o que falhou em coletor_sites.py, caso a caso.

Três táticas, nesta ordem:
  1. sessão aquecida  — pega a raiz do domínio antes, guarda cookie, e pede a
     página com Referer e cabeçalho de navegador completo. Resolve boa parte dos 403.
  2. endereço canônico — se o site redireciona o conteúdo para outro caminho,
     tenta o caminho novo antes de desistir.
  3. descoberta por link — quando a URL publicada dá 404, varre a raiz e as
     seções de empresa atrás de um link cujo texto case com o produto.

Nada é inventado: se nenhuma tática achar a página, a falha fica registrada.

Uso:  python recuperar_paginas.py
"""
import gzip, html, http.cookiejar, json, os, re, ssl, sys, time
import urllib.error, urllib.parse, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from coletor_paginas import guardar
from coletor_sites import CTX, para_texto, titulo

REL = os.path.join("dados", "paginas", "relatorio.json")

CAB = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
    "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7",
    "Accept-Encoding": "gzip, deflate",
    "Cache-Control": "max-age=0",
    "Upgrade-Insecure-Requests": "1",
    "sec-ch-ua": '"Chromium";v="131", "Not_A Brand";v="24", "Google Chrome";v="131"',
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": '"Windows"',
    "Sec-Fetch-Dest": "document", "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-Site": "same-origin", "Sec-Fetch-User": "?1",
}

PALAVRAS = {
    "conta": ["conta corrente", "conta pj", "conta empresa", "conta digital", "conta empresarial"],
    "giro": ["capital de giro", "empréstimo", "emprestimo", "crédito para empresa", "microcrédito"],
    "cheque": ["cheque empresa", "cheque especial", "limite da conta", "conta garantida", "limites em conta"],
    "antecipa": ["antecipação", "antecipacao", "desconto de duplicatas", "recebíveis", "recebiveis"],
    "cartao": ["cartão empresarial", "cartao empresarial", "cartões", "cartoes", "cartão de crédito"],
    "bem": ["financiamento", "aquisição de", "veículos", "veiculos", "equipamento", "finame"],
    "maquininha": ["maquininha", "máquina de cartões", "adquirência", "pos "],
}


def sessao():
    jar = http.cookiejar.CookieJar()
    for _, ctx in CTX:
        yield urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(jar),
            urllib.request.HTTPSHandler(context=ctx),
            urllib.request.HTTPRedirectHandler()), jar


def pegar(op, url, referer=None, timeout=35, saltos=4):
    cab = dict(CAB)
    p = urllib.parse.urlsplit(url)
    cab["Referer"] = referer or f"{p.scheme}://{p.netloc}/"
    cab["Host"] = p.netloc
    try:
        with op.open(urllib.request.Request(url, headers=cab), timeout=timeout) as r:
            b = r.read()
            if r.headers.get("Content-Encoding") == "gzip":
                b = gzip.decompress(b)
            return b.decode(r.headers.get_content_charset() or "utf-8", "replace"), r.geturl()
    except urllib.error.HTTPError as e:
        destino = e.headers.get("Location") if e.code in (301, 302, 303, 307, 308) else None
        if destino and saltos > 0:
            return pegar(op, urllib.parse.urljoin(url, destino), referer=url,
                         timeout=timeout, saltos=saltos - 1)
        raise


def aquecida(url):
    """Visita a raiz, guarda cookie, e só então pede a página."""
    p = urllib.parse.urlsplit(url)
    raiz = f"{p.scheme}://{p.netloc}/"
    erro = None
    for op, _ in sessao():
        try:
            try:
                pegar(op, raiz, timeout=25)
                time.sleep(1.2)
            except Exception:
                pass
            return pegar(op, url, referer=raiz)
        except Exception as e:
            erro = f"{type(e).__name__}: {str(e)[:60]}"
    raise RuntimeError(erro or "sem resposta")


def links(doc, base):
    for m in re.finditer(r'<a\b[^>]*href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', doc, re.S | re.I):
        href, txt = m.group(1), re.sub(r"<[^>]+>", " ", m.group(2))
        txt = html.unescape(re.sub(r"\s+", " ", txt)).strip().lower()
        if not txt or len(txt) > 70:
            continue
        yield urllib.parse.urljoin(base, href), txt


SOLTAS = {"conta": ["conta"], "giro": ["giro", "empréstimo", "emprestimo", "crédito", "credito"],
          "cheque": ["cheque", "limite"], "antecipa": ["antecip", "desconto", "recebív", "receb"],
          "cartao": ["cartão", "cartao", "cart"], "bem": ["financiamento", "veículo", "veiculo", "finame"],
          "maquininha": ["maquininha", "máquina", "maquina", "pos"]}


def subir(url):
    """Caminhos pais da URL, do mais específico ao mais raso."""
    p = urllib.parse.urlsplit(url)
    partes = [x for x in p.path.split("/") if x]
    for i in range(len(partes) - 1, 0, -1):
        base = "/".join(partes[:i])
        for sufixo in ("/index.shtm", "/", ""):
            yield f"{p.scheme}://{p.netloc}/{base}{sufixo}"


def sem_subdominio(host):
    """site.getnet.com.br -> www.getnet.com.br; faq.x.com.br -> www.x.com.br"""
    partes = host.split(".")
    if len(partes) > 3 and partes[0] not in ("www",):
        return "www." + ".".join(partes[-3:])
    return None


def descobrir(url, produto):
    """Sobe na árvore do caminho, depois varre a raiz atrás de link do produto."""
    p = urllib.parse.urlsplit(url)
    raiz = f"{p.scheme}://{p.netloc}/"
    outro = sem_subdominio(p.netloc)
    if outro:
        for partida in (f"https://{outro}/empresas", f"https://{outro}/"):
            try:
                doc, final = aquecida(partida)
                if len(para_texto(doc)) > 400:
                    return doc, final, f"domínio principal {outro}"
            except Exception:
                continue
    # tática 2: caminho pai
    for pai in subir(url):
        try:
            doc, final = aquecida(pai)
            if len(para_texto(doc)) > 400:
                return doc, final, "caminho pai"
        except Exception:
            continue
    alvos = PALAVRAS.get(produto, []) + SOLTAS.get(produto, [])
    candidatos = []
    for partida in (raiz, raiz + "empresas", raiz + "pj", raiz + "empresa", raiz + "para-empresa"):
        try:
            doc, final = aquecida(partida)
        except Exception:
            continue
        for href, txt in links(doc, final):
            if urllib.parse.urlsplit(href).netloc != p.netloc:
                continue
            alvo_href = href.lower()
            for a in alvos:
                if a in txt or a in alvo_href:
                    peso = len(a) + (12 if any(x in alvo_href for x in ("empresa", "pj", "negocio")) else 0)
                    candidatos.append((peso, href, txt))
        if len(candidatos) >= 3:
            break
    if not candidatos:
        return None
    candidatos.sort(reverse=True)
    for _, href, txt in candidatos[:4]:
        try:
            doc, final = aquecida(href)
            if len(para_texto(doc)) > 400:
                return doc, final, txt
        except Exception:
            continue
    return None


def main():
    rel = json.load(open(REL, encoding="utf-8"))
    falhas = [x for x in rel if not x["ok"]]
    print(f"{len(falhas)} falhas para tentar\n")
    novo, perdido = [], []
    for f in falhas:
        inst, prod, url = f["instituicao"], f["produto"], f["url"]
        p = urllib.parse.urlsplit(url).netloc
        if not p or p in ("example.com",) or "empresaa1.com" in p:
            print(f"  {inst[:24]:24} {prod:9} endereço de exemplo publicado pelo banco, nada a recuperar")
            perdido.append({**f, "motivo": "URL de exemplo ou domínio inexistente"})
            continue
        doc = final = via = None
        try:
            doc, final = aquecida(url)
            via = "sessão aquecida"
        except Exception as e:
            achou = descobrir(url, prod)
            if achou:
                doc, final, texto_link = achou
                via = f"link '{texto_link}'"
            else:
                print(f"  {inst[:24]:24} {prod:9} não recuperou · {str(e)[:46]}")
                perdido.append({**f, "motivo": str(e)[:90]})
                continue
        txt = para_texto(doc)
        if len(txt) < 300:
            print(f"  {inst[:24]:24} {prod:9} página veio vazia ({len(txt)} caracteres)")
            perdido.append({**f, "motivo": f"texto curto: {len(txt)}"})
            continue
        guardar({"instituicao": inst, "produto": prod, "url": final,
                 "titulo": titulo(doc), "texto": txt})
        print(f"  {inst[:24]:24} {prod:9} RECUPERADA por {via} · {len(txt)} caracteres")
        novo.append({"instituicao": inst, "produto": prod, "url": final, "via": via, "caracteres": len(txt)})
        time.sleep(1.0)
    print(f"\n{len(novo)} recuperadas · {len(perdido)} seguem sem página")
    json.dump({"recuperadas": novo, "perdidas": perdido},
              open(os.path.join("dados", "paginas", "recuperacao.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
