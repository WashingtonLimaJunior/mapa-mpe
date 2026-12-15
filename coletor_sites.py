"""Baixa as páginas oficiais dos produtos e guarda o texto em dados/paginas/.

O endereço de cada página vem do campo termsConditions do dado regulado do Open
Finance, não de busca aberta. A leitura é feita daqui mesmo, com cabeçalho de
navegador, cookie e redirecionamento — o que falha por requisição remota costuma
passar por requisição local.

Uso:  python coletor_sites.py            baixa tudo que está no alvo
      python coletor_sites.py --so bb    só as instituições que casam com o texto
      python coletor_sites.py --listar   mostra o alvo sem baixar

Só biblioteca padrão, como o resto do projeto.
"""
import glob, gzip, html, http.cookiejar, io, json, os, re, ssl, sys, time
import urllib.error, urllib.parse, urllib.request
from collections import defaultdict
from html.parser import HTMLParser

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from coletor_paginas import guardar  # reaproveita o manifesto e o hash

DADOS = "dados"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
CABECALHO = {
    "User-Agent": UA,
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
    "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8",
    "Accept-Encoding": "gzip, deflate",
    "Upgrade-Insecure-Requests": "1",
    "Sec-Fetch-Dest": "document", "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-Site": "none", "Sec-Fetch-User": "?1",
}
PULAR = ("ignora som e vídeo, ouvidoria e política: nada disso descreve produto",
         re.compile(r"ouvidoria|politica-de-privacidade|/privacidade|\.(pdf|zip|jpg|png|mp4)$", re.I))


# ------------------------------------------------------------------ rede
CIFRAS_CHROME = (
    "TLS_AES_128_GCM_SHA256:TLS_AES_256_GCM_SHA384:TLS_CHACHA20_POLY1305_SHA256:"
    "ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:"
    "ECDHE-RSA-AES256-GCM-SHA384:ECDHE-ECDSA-CHACHA20-POLY1305:ECDHE-RSA-CHACHA20-POLY1305:"
    "ECDHE-RSA-AES128-SHA:ECDHE-RSA-AES256-SHA:AES128-GCM-SHA256:AES256-GCM-SHA384:AES128-SHA:AES256-SHA")


def contexto_chrome():
    """Alguns WAF olham a assinatura TLS, não só o cabeçalho. Isto imita o Chrome."""
    c = ssl.create_default_context()
    try:
        c.set_ciphers(CIFRAS_CHROME)
        c.set_alpn_protocols(["http/1.1"])
    except Exception:
        pass
    return c


def contextos():
    out = []
    try:
        out.append(("chrome", contexto_chrome()))
    except Exception:
        pass
    ca = os.path.join("ca", "ca_br.pem")
    if os.path.exists(ca):
        try:
            out.append(("icp-brasil", ssl.create_default_context(cafile=ca)))
        except Exception:
            pass
    try:
        import certifi
        out.append(("certifi", ssl.create_default_context(cafile=certifi.where())))
    except Exception:
        pass
    out.append(("padrão", ssl.create_default_context()))
    return out


CTX = contextos()


def baixar(url, tentativas=3):
    """Devolve (html, url_final). Cookie e redirecionamento ligados."""
    erro = None
    for tentativa in range(tentativas):
        for _, ctx in CTX:
            jar = http.cookiejar.CookieJar()
            op = urllib.request.build_opener(
                urllib.request.HTTPCookieProcessor(jar),
                urllib.request.HTTPSHandler(context=ctx),
                urllib.request.HTTPRedirectHandler())
            cab = dict(CABECALHO)
            p = urllib.parse.urlsplit(url)
            cab["Referer"] = f"{p.scheme}://{p.netloc}/"
            try:
                with op.open(urllib.request.Request(url, headers=cab), timeout=45) as r:
                    bruto = r.read()
                    if r.headers.get("Content-Encoding") == "gzip":
                        bruto = gzip.decompress(bruto)
                    cs = r.headers.get_content_charset() or "utf-8"
                    return bruto.decode(cs, "replace"), r.geturl()
            except Exception as e:
                erro = f"{type(e).__name__}: {str(e)[:70]}"
        time.sleep(1.5 * (tentativa + 1))
    raise RuntimeError(erro or "sem resposta")


# ------------------------------------------------------------------ html -> texto
BLOCO = {"h1", "h2", "h3", "h4", "h5", "p", "li", "dd", "dt", "td", "th", "strong", "div", "section"}
MUDO = {"script", "style", "noscript", "svg", "template", "iframe"}


class Texto(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.saida, self.buf, self.mudo = [], [], 0

    def handle_starttag(self, tag, attrs):
        if tag in MUDO:
            self.mudo += 1
        elif tag in BLOCO:
            self.fecha()

    def handle_endtag(self, tag):
        if tag in MUDO:
            self.mudo = max(0, self.mudo - 1)
        elif tag in BLOCO:
            self.fecha()

    def handle_data(self, d):
        if not self.mudo:
            self.buf.append(d)

    def fecha(self):
        t = re.sub(r"\s+", " ", "".join(self.buf)).strip()
        self.buf = []
        if 14 <= len(t) <= 400:
            self.saida.append(t)


def para_texto(doc):
    p = Texto()
    try:
        p.feed(doc)
    except Exception:
        pass
    p.fecha()
    vistos, out = set(), []
    for t in p.saida:
        if t in vistos:
            continue
        vistos.add(t)
        out.append(t)
    return "\n".join(out)


# ------------------------------------------------------------------ alvo
def alvo():
    """instituição × produto × url, a partir do termsConditions do dado regulado."""
    sys.path.insert(0, ".")
    from resumo_pj import produtos_de
    MPE = {"CONTA_DEPOSITO_A_VISTA": "conta", "CONTA_PAGAMENTO_PRE_PAGA": "conta",
           "EMPRESTIMO_CAPITAL_GIRO_PRAZO_VENCIMENTO_ATE_365_DIAS": "giro",
           "EMPRESTIMO_CAPITAL_GIRO_PRAZO_VENCIMENTO_SUPERIOR_365_DIAS": "giro",
           "EMPRESTIMO_CAPITAL_GIRO_ROTATIVO": "giro", "EMPRESTIMO_CONTA_GARANTIDA": "giro",
           "EMPRESTIMO_MICROCREDITO_PRODUTIVO_ORIENTADO": "giro",
           "EMPRESTIMO_CHEQUE_ESPECIAL": "cheque", "DESCONTO_DUPLICATAS": "antecipa",
           "DESCONTO_CHEQUES": "antecipa", "ANTECIPACAO_FATURA_CARTAO_CREDITO": "antecipa",
           "FINANCIAMENTO_AQUISICAO_BENS_VEICULOS_AUTOMOTORES": "bem",
           "FINANCIAMENTO_AQUISICAO_BENS_OUTROS_BENS": "bem"}
    FAM = {"opendata-creditcards_business-credit-cards": "cartao",
           "opendata-unarranged_business-unarranged-account-overdraft": "cheque",
           "opendata-acquiring-services_businesses": "maquininha"}
    vistos = defaultdict(set)
    for f in glob.glob(os.path.join(DADOS, "of", "*", "*.json")):
        d = json.load(open(f, encoding="utf-8"))
        for it in produtos_de(d):
            if not isinstance(it, dict):
                continue
            cat = MPE.get(it.get("type")) or FAM.get(d.get("familia"))
            if not cat:
                continue
            tc = it.get("termsConditions")
            urls = []
            if isinstance(tc, str):
                urls = re.findall(r"https?://[^\s,\"']+", tc)
            elif isinstance(tc, dict):
                for v in tc.values():
                    if isinstance(v, str):
                        urls += re.findall(r"https?://[^\s,\"']+", v)
            for u in urls:
                u = u.rstrip(".,;")
                if PULAR[1].search(u):
                    continue
                vistos[(d["instituicao"], cat)].add(u)
    return {k: sorted(v) for k, v in vistos.items()}


def main():
    arg = sys.argv[1:]
    so = arg[arg.index("--so") + 1].lower() if "--so" in arg else None
    tudo = alvo()
    pares = [(i, c, us) for (i, c), us in sorted(tudo.items()) if not so or so in i.lower()]
    print(f"{len(pares)} pares instituição×produto · {sum(len(u) for _, _, u in pares)} URLs")
    if "--listar" in arg:
        for i, c, us in pares:
            print(f"  {i[:30]:30} {c:11} {us[0][:70]}")
        return
    ok = falha = 0
    rel = []
    for i, c, us in pares:
        u = us[0]
        try:
            doc, final = baixar(u)
            txt = para_texto(doc)
            guardar({"instituicao": i, "produto": c, "url": final, "titulo": titulo(doc), "texto": txt})
            ok += 1
            rel.append({"instituicao": i, "produto": c, "url": final, "caracteres": len(txt), "ok": True})
        except Exception as e:
            falha += 1
            print(f"  FALHOU {i[:26]:26} {c:10} {type(e).__name__}: {str(e)[:50]}")
            rel.append({"instituicao": i, "produto": c, "url": u, "erro": str(e)[:90], "ok": False})
        time.sleep(0.8)
    print(f"\n{ok} páginas guardadas, {falha} falharam")
    json.dump(rel, open(os.path.join(DADOS, "paginas", "relatorio.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)


def titulo(doc):
    m = re.search(r"<title[^>]*>(.*?)</title>", doc, re.S | re.I)
    return html.unescape(re.sub(r"\s+", " ", m.group(1)).strip())[:120] if m else ""


if __name__ == "__main__":
    main()
