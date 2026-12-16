"""Nome curto da instituição, num lugar só.

A razão social do dado regulado não cabe em cabeçalho de tabela nem em eixo de
gráfico. Esta tabela é a única fonte do apelido, para as telas não divergirem.

Duas regras que a versão anterior não tinha, e por isso o Banco do Nordeste
aparecia rotulado como Banco do Brasil:

  1. a chave casa por palavra inteira, não por pedaço de palavra. "PAN" não
     pode casar dentro de "COMPANHIA", e "BRASIL" não pode engolir
     "BCO DO NORDESTE DO BRASIL".
  2. a ordem vai do específico para o genérico, e `confere()` acusa quando duas
     razões sociais diferentes caem no mesmo apelido.
"""
import re

# ordem importa: o específico vem antes do genérico
MARCA = [
    (r"NORDESTE", "Banco do Nordeste"),
    (r"MERCANTIL", "Mercantil"),
    (r"AMAZONIA", "Banco da Amazônia"),
    (r"ESTADO DO RS|BANRISUL", "Banrisul"),
    (r"BRADESCO\s+FINANC", "Bradesco Financ."),
    (r"BANCO DO BRASIL|BCO DO BRASIL|BANCO DO BRASIL S\.?A", "Banco do Brasil"),
    (r"SICREDI", "Sicredi"), (r"SICOOB", "Sicoob"), (r"UNICRED", "Unicred"),
    (r"SISPRIME", "Sisprime"), (r"BRADESCO", "Bradesco"), (r"CAIXA", "Caixa"),
    (r"SANTANDER", "Santander"), (r"ITAU", "Itaú"), (r"SAFRA", "Safra"),
    (r"VOTORANTIM|\bBV\b", "BV"), (r"SOFISA", "Sofisa"), (r"GUANABARA", "Guanabara"),
    (r"\bBTG\b", "BTG"), (r"NU PAGAMENTOS|NUBANK", "Nubank"),
    (r"MERCADO PAGO", "Mercado Pago"), (r"STONE", "Stone"), (r"CIELO", "Cielo"),
    (r"GETNET", "Getnet"), (r"PAGSEGURO|PAGBANK", "PagBank"), (r"CLOUDWALK", "CloudWalk"),
    (r"PICPAY", "PicPay"), (r"CREFISA", "Crefisa"), (r"\bAGORA\b", "Ágora"),
    (r"^ASA\b|\bASA\b", "ASA"), (r"\bBMG\b", "BMG"), (r"\bBRB\b", "BRB"),
    (r"\bPAN\b", "Pan"), (r"\bXP\b", "XP"), (r"DIGIO", "Digio"),
    (r"HYUNDAI", "Hyundai"), (r"MIDWAY", "Midway"), (r"\bNEON\b", "Neon"),
    (r"QI SCD|QI SOCIEDADE", "QI"), (r"RECARGAPAY", "RecargaPay"),
    (r"SHOPEE", "Shopee"), (r"CITIBANK", "Citibank"), (r"AYMORE", "Aymoré"),
    (r"\bINTER\b|INTERMEDIUM", "Inter"),
]
RX = [(re.compile(k), v) for k, v in MARCA]


def curto(nome):
    alto = re.sub(r"[.\-/]", " ", nome.upper())
    for rx, marca in RX:
        if rx.search(alto):
            return marca
    s = re.sub(r"\bS[./]?A\.?|LTDA|CFI|SCFI|INSTITUICAO DE PAGAMENTO|\bBCO\b", "", nome, flags=re.I)
    s = " ".join(s.replace("-", " ").split()[:2])
    return s.title()


def confere(nomes):
    """Devolve os apelidos que mais de uma razão social reivindica."""
    visto = {}
    for n in nomes:
        visto.setdefault(curto(n), []).append(n)
    return {k: v for k, v in visto.items() if len(v) > 1}
