"""Tira do corpus o que não é página de produto: erro, 404 e tela de bloqueio.

O coletor guarda o que o servidor devolve com HTTP 200. Banco devolve 200 em
página de erro — o Banrisul serve o próprio "Endereço não encontrado" assim.
Guardado, isso vira cobertura falsa: o mapa diz que tem a página do giro do
Banrisul e o que tem é o 404 dele.

Quem some daqui vai para dados/paginas/quarentena.json com o motivo, para o
recuperador tentar de novo por outro caminho — não é descarte silencioso.

Uso:  python sanear_corpus.py --ver     só lista
      python sanear_corpus.py           move para a quarentena
"""
import json, os, re, sys

DIR = os.path.join("dados", "paginas")
MAN = os.path.join(DIR, "manifesto.json")
QUA = os.path.join(DIR, "quarentena.json")

ERRO = [
    (re.compile(r"endere[çc]o\s+n[ãa]o\s+encontrado|p[áa]gina\s+n[ãa]o\s+(?:encontrada|existe)|"
                r"algo\s+deu\s+errado|erro\s+404|\b404\b.{0,20}not\s+found|page\s+not\s+found|"
                r"conte[úu]do\s+n[ãa]o\s+(?:encontrado|dispon[íi]vel)", re.I), "página de erro do próprio site"),
    (re.compile(r"acesso\s+negado|access\s+denied|forbidden|request\s+blocked|"
                r"verificando\s+se\s+voc[êe]|enable\s+javascript\s+and\s+cookies", re.I), "bloqueio de borda"),
    (re.compile(r"^\s*$"), "vazia"),
]
# erro só conta perto do começo: "404" no rodapé de página boa não vale
CABECA = 900


def julgar(texto):
    cab = texto[:CABECA]
    for rx, motivo in ERRO:
        if rx.search(cab):
            return motivo
    if len(texto.strip()) < 500:
        return "curta demais para descrever produto"
    return None


def main():
    man = json.load(open(MAN, encoding="utf-8"))
    qua = json.load(open(QUA, encoding="utf-8")) if os.path.exists(QUA) else {"paginas": {}}
    fora, ver = {}, "--ver" in sys.argv
    for k, v in sorted(man["paginas"].items()):
        try:
            t = open(v["arquivo"], encoding="utf-8").read()
        except FileNotFoundError:
            fora[k] = dict(v, motivo="arquivo sumiu")
            continue
        m = julgar(t)
        if m:
            fora[k] = dict(v, motivo=m, bytes=len(t))
    print(f"{len(fora)} de {len(man['paginas'])} páginas não descrevem produto\n")
    for k, v in sorted(fora.items(), key=lambda x: x[1]["motivo"]):
        print(f"  {v['motivo']:38} {v['instituicao'][:24]:24} {v['produto']:10} {v['url'][:52]}")
    if ver:
        return
    for k, v in fora.items():
        qua["paginas"][k] = v
        man["paginas"].pop(k, None)
        try:
            os.remove(v["arquivo"])
        except (OSError, KeyError):
            pass
    json.dump(man, open(MAN, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(qua, open(QUA, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"\ncorpus agora: {len(man['paginas'])} páginas · quarentena: {len(qua['paginas'])}")


if __name__ == "__main__":
    main()
