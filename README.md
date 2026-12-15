# Mapa PJ

Duas telas sobre o mesmo dado: **[Arquivo PJ](arquivo_pj.html)**, o explorador 3D de cartas onde se marca uma instituição e se compara tudo que ela publica contra o mercado, e **[Produtos MPE por banco](mpe_pj.html)**, o recorte de micro e pequena empresa com a prova de cada número.

Programa no ar: **https://washingtonlimajunior.github.io/mapa-mpe/**

---

## Produtos MPE por banco

Oito produtos que uma micro ou pequena empresa usa de fato — conta, maquininha, antecipação de recebíveis, capital de giro, cheque especial, cartão, financiamento de bem e sobra de caixa — em 43 instituições financeiras brasileiras, **com o nível de prova de cada número**.

Catálogo lido em 11/12/2026 do Open Finance dados abertos. Conferência feita em 13 e 15/12/2026.

## O que a página responde

Não "qual banco é melhor", e sim **em quais números dá para confiar**. Cada par de banco e produto cai em um de quatro estados:

| Estado | Pares | Significado |
| --- | ---: | --- |
| Validado | 36 | Outra fonte oficial publica o mesmo objeto e o número bate |
| Corroborado | 14 | Base oficial mede o mercado e o valor cabe na faixa |
| Contradito | 27 | A fonte existe e diz outra coisa |
| Sem fonte | 106 | Ninguém publica nada com que comparar |

São 1.421 conferências individuais por trás desses selos.

## As fontes

Tudo de registro público, sem raspagem.

**Catálogo**
- [Open Finance — dados abertos](https://data.directory.openbankingbrasil.org.br/participants), 446 endpoints nas famílias PJ

**Validação** (fonte independente sobre o mesmo objeto)
- [Registro de tarifas do BC](https://olinda.bcb.gov.br/olinda/servico/Informes_ListaTarifasPorInstituicaoFinanceira/versao/v1/odata/) — 43.379 tarifas de 1.147 instituições
- Mesmo registro, agregado pelas singulares de Sicoob (262), Sicredi (102), Cresol (53) e Unicred (22) — é assim que se confere o que a confederação publica
- [Taxas de juros de crédito do BC](https://dadosabertos.bcb.gov.br/dataset/taxas-de-juros-de-operacoes-de-credito) — 26 semanas, 12 modalidades PJ

**Corroboração** (base oficial agregada)
- [Taxa de desconto de cartões do BC](https://dadosabertos.bcb.gov.br/dataset/estatisticas-meios-pagamentos) — régua de mercado para maquininha
- [Operações do BNDES por agente financeiro](https://dadosabertos.bndes.gov.br/dataset/operacoes-financiamento) — 8.192 contratos com micro e pequena empresa

## Como ler o teste

O registro de tarifas do BC é **teto autorizado**, não preço praticado. Então: valor igual ao registrado = validado; abaixo do teto = coerente; **acima do teto = contradição real** — e são 96 casos.

Para juros, as faixas têm que se cruzar. Comparar a média apurada pelo BC com o máximo publicado pelo banco reprova quase tudo sem motivo.

## O que não tem conserto pela via oficial

Cartão PJ e CDB não têm fonte alguma além da API do próprio banco: o BC não apura anuidade de cartão PJ nem remuneração de CDB por emissor. Instituição de pagamento não registra tarifa. Esses 106 pares não são falha de método — é dado que não existe.

## Arquivo PJ

Carta = instituição × produto, uma por par, só onde pelo menos duas instituições publicam o mesmo produto: **527 cartas, 43 produtos, 45 instituições**. A cor vai de creme (melhor posição do mercado) a vermelho (pior), e cada carta leva o glifo do selo de confiança. A lupa marca até três instituições e a cena fica só com as cartas delas.

Formações: espiral das condições, esferas por bloco, torres por instituição, régua de posições e parede aberta.

## Arquivos

- `index.html` — porta de entrada com as duas telas
- `arquivo_pj.html` + `dados_pj.js` — o explorador 3D
- `mpe_pj.html` + `mpe.js` — o recorte MPE

Nenhum build: abrir o HTML no navegador funciona, desde que o `.js` ao lado esteja na mesma pasta.

## Limitação do recorte

O dado aberto não traz faturamento do cliente, então "MPE" aqui é recorte por **tipo de produto**, não por porte declarado. Um capital de giro publicado serve tanto para a padaria quanto para a indústria — o que separa é o valor da operação, e isso o banco não publica.
