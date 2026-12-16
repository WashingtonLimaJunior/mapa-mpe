# -*- coding: utf-8 -*-
"""Monta a página da taxonomia com os dois JSON embutidos."""
import io, json

tax = json.load(open("taxonomia.json", encoding="utf-8"))
dec = json.load(open("declarado.json", encoding="utf-8"))
auto = json.load(open("declarado_auto.json", encoding="utf-8"))
comp = json.load(open("comparar.json", encoding="utf-8"))

HTML = r"""<meta charset="utf-8">
<title>Taxonomia PJ</title>
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans+Condensed:wght@600;700&family=IBM+Plex+Sans:wght@400;500&family=Newsreader:ital,opsz,wght@0,6..72,400;1,6..72,400&display=swap">
<style>
:root{
  --ground:#EDF0EE; --surface:#FAFBFA; --surface-2:#E4E9E6;
  --ink:#101B19; --ink-2:#3C4A47; --muted:#5F706B; --line:#CFD7D4; --line-2:#BCC6C2;
  --accent:#0A6A5F; --ok:#0A6A5F; --ok-bg:#D6E6E2; --ok2:#4C9C8C; --ok2-bg:#E3EFEB;
  --dif:#9A6B0E; --dif-bg:#F2E6CC; --mau:#9E3B1D; --mau-bg:#F0DFD8; --vazio:#9AA8A4;
  --on-accent:#fff;
  --sans:"IBM Plex Sans",system-ui,-apple-system,"Segoe UI",sans-serif;
  --cond:"IBM Plex Sans Condensed","IBM Plex Sans",system-ui,sans-serif;
  --mono:"IBM Plex Mono",ui-monospace,Consolas,monospace;
  --serif:"Newsreader",Georgia,"Times New Roman",serif;
}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){
  --ground:#0C1312; --surface:#121C1A; --surface-2:#1A2523;
  --ink:#E4EBE8; --ink-2:#C2CECA; --muted:#8BA09A; --line:#24322F; --line-2:#32433F;
  --accent:#49BCA8; --ok:#49BCA8; --ok-bg:#16302C; --ok2:#2E7F72; --ok2-bg:#142825;
  --dif:#D7A33F; --dif-bg:#2E2614; --mau:#DE8060; --mau-bg:#2E1C15; --vazio:#4A5B57;
  --on-accent:#07100F;}}
:root[data-theme="dark"]{
  --ground:#0C1312; --surface:#121C1A; --surface-2:#1A2523;
  --ink:#E4EBE8; --ink-2:#C2CECA; --muted:#8BA09A; --line:#24322F; --line-2:#32433F;
  --accent:#49BCA8; --ok:#49BCA8; --ok-bg:#16302C; --ok2:#2E7F72; --ok2-bg:#142825;
  --dif:#D7A33F; --dif-bg:#2E2614; --mau:#DE8060; --mau-bg:#2E1C15; --vazio:#4A5B57;
  --on-accent:#07100F;}
*{box-sizing:border-box}
body{margin:0;background:var(--ground);color:var(--ink);font-family:var(--sans);font-size:15px;line-height:1.5;-webkit-font-smoothing:antialiased}
.wrap{max-width:1080px;margin:0 auto;padding-inline:18px}
a{color:var(--accent)}
header.top{background:var(--surface);border-bottom:1px solid var(--line)}
.hd{padding-block:26px 20px;display:flex;flex-wrap:wrap;gap:20px 40px;align-items:flex-end}
.hd .t{flex:1 1 340px;min-width:0}
h1{font-family:var(--cond);font-weight:700;font-size:clamp(1.55rem,1.1rem + 1.7vw,2.2rem);letter-spacing:-.015em;margin:0 0 6px}
.lede{margin:0;color:var(--ink-2);font-size:14.5px;max-width:66ch}
.stats{display:flex;flex-wrap:wrap;gap:12px 26px;list-style:none;margin:0;padding:0}
.stats li{display:flex;flex-direction:column}
.stats b{font-family:var(--mono);font-weight:500;font-size:20px;font-variant-numeric:tabular-nums}
.eyebrow,.stats span{font-family:var(--cond);font-weight:600;font-size:10.5px;letter-spacing:.09em;text-transform:uppercase;color:var(--muted)}
section{padding-block:30px 8px}
section + section{border-top:1px solid var(--line)}
h2{font-family:var(--cond);font-weight:700;font-size:20px;margin:4px 0 4px}
.intro{margin:0 0 16px;color:var(--muted);font-size:13.5px;max-width:72ch}
.niveis{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:14px;margin-bottom:8px}
.niv{border-left:2px solid var(--line-2);padding-left:12px}
.niv.validado{border-color:var(--ok)}.niv.corroborado{border-color:var(--ok2)}
.niv.declarado{border-color:var(--dif)}.niv.inferido{border-color:var(--vazio)}.niv.ausente{border-color:var(--line)}
.niv b{display:block;font-family:var(--cond);font-weight:700;font-size:14.5px}
.niv p{margin:2px 0 0;font-size:13px;color:var(--ink-2);line-height:1.4}
.scroll{overflow-x:auto;border:1px solid var(--line);background:var(--surface)}
table{border-collapse:collapse;width:100%;min-width:720px}
th,td{text-align:left;padding:8px 12px;border-bottom:1px solid var(--line);vertical-align:top}
thead th{font-family:var(--cond);font-weight:600;font-size:10.5px;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);background:var(--surface-2);border-bottom:1px solid var(--line-2)}
tbody tr:last-child td{border-bottom:0}
td.id{font-family:var(--mono);font-size:12px;color:var(--ink-2);white-space:nowrap}
td .def{display:block;font-size:12.5px;color:var(--muted);margin-top:2px;max-width:46ch}
.tag{display:inline-block;font-family:var(--mono);font-size:10.5px;padding:1px 5px;border:1px solid var(--line-2);color:var(--muted);margin:1px 2px 1px 0;white-space:nowrap}
.tag.regulado,.tag.registro{color:var(--ok);border-color:var(--ok)}
.tag.emissor{color:var(--dif);border-color:var(--dif)}
.tag.mercado{color:var(--ok2);border-color:var(--ok2)}
.tag.regra{color:var(--vazio)}
.eixo-h{font-family:var(--cond);font-weight:700;font-size:15px;background:var(--surface-2)}
.cap{display:flex;flex-direction:column;gap:16px}
.capt{border:1px solid var(--line);background:var(--surface);padding:14px 16px}
.capt h3{font-family:var(--cond);font-weight:700;font-size:16.5px;margin:0 0 2px}
.capt .src{font-family:var(--mono);font-size:11.5px;color:var(--muted);margin:0 0 10px;word-break:break-all}
.at{display:grid;grid-template-columns:168px 1fr;gap:3px 16px;padding:7px 0;border-top:1px solid var(--line)}
.at .k{font-family:var(--mono);font-size:12px;color:var(--ink-2)}
.at .v{font-weight:500;font-size:14px}
.at q{display:block;font-family:var(--serif);font-size:14px;color:var(--ink-2);quotes:"“" "”";margin-top:1px}
.div{border-left:2px solid var(--mau);padding-left:13px;margin-bottom:16px}
.div b{display:block;font-family:var(--cond);font-weight:700;font-size:15px}
.div .par{display:flex;flex-wrap:wrap;gap:6px 24px;margin:5px 0 4px;font-family:var(--mono);font-size:13px}
.div .par i{font-style:normal;color:var(--muted);font-size:11px;display:block;text-transform:uppercase;letter-spacing:.07em;font-family:var(--cond);font-weight:600}
.div p{margin:0;font-size:13.5px;color:var(--ink-2);line-height:1.45}
.falhas{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px}
.falhas li{border-left:2px solid var(--dif);padding-left:12px}
.falhas b{font-family:var(--cond);font-weight:700;font-size:14px;display:block}
.falhas span{font-size:13px;color:var(--ink-2)}
.falhas code{font-family:var(--mono);font-size:11.5px;color:var(--muted);word-break:break-all}
.fam{margin-bottom:22px}
.fam>h3{font-family:var(--cond);font-weight:700;font-size:16px;margin:0 0 8px;padding-bottom:4px;border-bottom:1px solid var(--line)}
.mec{display:grid;grid-template-columns:200px 1fr;gap:3px 18px;padding:9px 0;border-bottom:1px solid var(--line)}
.mec:last-child{border-bottom:0}
.mec .n{font-family:var(--cond);font-weight:700;font-size:14.5px}
.mec .n code{display:block;font-family:var(--mono);font-weight:400;font-size:11px;color:var(--muted)}
.mec .faz{font-size:14px}
.mec .res{display:block;font-family:var(--serif);font-size:14.5px;color:var(--ink-2);margin-top:2px}
.mec .ps{margin-top:3px}
@media (max-width:620px){.mec{grid-template-columns:1fr;gap:2px}}
footer{border-top:1px solid var(--line);margin-top:26px;padding-block:18px 38px;color:var(--muted);font-size:12.5px}
footer p{margin:0 0 6px;max-width:80ch}
@media (max-width:620px){.at{grid-template-columns:1fr;gap:1px}}
nav.jump{position:sticky;top:0;z-index:30;background:var(--surface);border-bottom:1px solid var(--line)}
nav.jump ul{display:flex;flex-wrap:wrap;gap:0;list-style:none;margin:0;padding:0}
nav.jump a{display:block;padding:10px 12px;font-family:var(--cond);font-weight:600;font-size:11px;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);text-decoration:none;white-space:nowrap;border-bottom:2px solid transparent}
nav.jump a:hover{color:var(--ink)}
nav.jump a.aqui{color:var(--accent);border-bottom-color:var(--accent)}
section{scroll-margin-top:46px}
.ctl{display:flex;flex-wrap:wrap;gap:16px 22px;margin-bottom:18px}
.ctl>div{flex:1 1 300px;min-width:0}
.ctl .rot{font-family:var(--cond);font-weight:600;font-size:10.5px;letter-spacing:.09em;text-transform:uppercase;color:var(--muted);display:block;margin-bottom:5px}
input.busca{width:100%;padding:7px 10px;margin-bottom:6px;border:1px solid var(--line-2);background:var(--surface);color:var(--ink);font-family:var(--sans);font-size:13.5px}
input.busca:focus{outline:2px solid var(--accent);outline-offset:-1px}
.chips{display:flex;flex-wrap:wrap;gap:5px}
.lista{max-height:148px;overflow-y:auto;padding:7px;border:1px solid var(--line);background:var(--surface)}
.chips button{font-family:var(--cond);font-weight:600;font-size:12px;padding:3px 9px;border:1px solid var(--line-2);background:transparent;color:var(--ink-2);cursor:pointer;white-space:nowrap}
.chips button:hover{border-color:var(--accent);color:var(--ink)}
.chips button[aria-pressed="true"]{background:var(--accent);border-color:var(--accent);color:var(--on-accent)}
.chips button .q{font-family:var(--mono);font-weight:400;font-size:10.5px;opacity:.72;margin-left:5px}
.chips button:disabled{opacity:.34;cursor:default}
table.mx{min-width:600px}
table.mx th.m{width:240px}
table.mx td.m{font-family:var(--cond);font-weight:600;font-size:13.5px;line-height:1.3}
table.mx td.m code{display:block;font-family:var(--mono);font-weight:400;font-size:10.5px;color:var(--muted)}
table.mx th.b{text-align:center;font-size:10.5px}
table.mx td.c{text-align:center;border-left:1px solid var(--line);font-family:var(--mono);font-size:13px;width:92px;vertical-align:middle}
.c.sim{background:var(--ok-bg);color:var(--ok);font-weight:500}
.c.nao{color:var(--vazio)}
.c.dn{background:repeating-linear-gradient(135deg,transparent,transparent 4px,var(--dif-bg) 4px,var(--dif-bg) 9px);color:var(--dif)}
.c.de{color:var(--vazio);background:var(--surface-2)}
.famrow td{background:var(--surface-2);font-family:var(--cond);font-weight:700;font-size:12.5px;letter-spacing:.02em}
.leg{display:flex;flex-wrap:wrap;gap:8px 18px;margin:12px 0 0;list-style:none;padding:0}
.leg li{display:flex;gap:7px;align-items:flex-start;font-size:12.5px;color:var(--ink-2);flex:0 1 250px}
.leg i{flex:none;width:20px;height:20px;border:1px solid var(--line-2);display:grid;place-items:center;font-family:var(--mono);font-style:normal;font-size:12px}
.pan{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:16px;margin-top:4px}
.pcard{border:1px solid var(--line);background:var(--surface);padding:13px 15px}
.pcard h3{font-family:var(--cond);font-weight:700;font-size:15.5px;margin:0 0 1px}
.pcard .pq{font-family:var(--mono);font-size:11.5px;color:var(--muted);margin:0 0 9px}
.pcard .est{display:inline-block;font-family:var(--cond);font-weight:600;font-size:10.5px;letter-spacing:.07em;text-transform:uppercase;padding:1px 6px;border:1px solid var(--line-2);color:var(--muted);margin-bottom:9px}
.pcard .est.lida{color:var(--ok);border-color:var(--ok)}
.pcard .est.url_falhou{color:var(--dif);border-color:var(--dif)}
.pcard ul{list-style:none;margin:0;padding:0}
.pcard li{border-top:1px solid var(--line);padding:6px 0}
.pcard li b{font-family:var(--cond);font-weight:700;font-size:13.5px;display:block}
.pcard li q{display:block;font-family:var(--serif);font-size:13.5px;color:var(--ink-2);quotes:"\201C" "\201D";line-height:1.4}
.pcard li a{font-family:var(--mono);font-size:10.5px;word-break:break-all}
.pcard .divida{font-size:13px;color:var(--ink-2);margin:0;line-height:1.45}
.pcard .divida code{font-family:var(--mono);font-size:11px;color:var(--muted);word-break:break-all;display:block;margin-top:3px}
.prova{margin-top:22px}
.prova h3{font-family:var(--cond);font-weight:700;font-size:15px;margin:0 0 8px;padding-bottom:4px;border-bottom:1px solid var(--line)}
.prova .pl{border-left:2px solid var(--ok);padding-left:12px;margin-bottom:12px}
.prova .pl ul{list-style:none;margin:4px 0 0;padding:0}
.prova .pl li{padding:3px 0}
.prova .pl b{font-family:var(--cond);font-weight:700;font-size:13.5px}
.prova .pl q{display:block;font-family:var(--serif);font-size:14px;color:var(--ink-2);quotes:"\201C" "\201D";margin:1px 0}
.prova .pl a{font-family:var(--mono);font-size:10.5px;word-break:break-all}
.vazio{color:var(--muted);font-size:13.5px;border:1px dashed var(--line-2);padding:14px;text-align:center}
@media (max-width:620px){.ctl>div{flex:1 1 100%}}
.panh{font-family:var(--cond);font-weight:700;font-size:17px;margin:20px 0 10px;padding-bottom:4px;border-bottom:1px solid var(--line)}
</style>

<header class="top"><div class="wrap hd">
  <div class="t">
    <h1>Taxonomia PJ</h1>
    <p class="lede">Um vocabulário comum para os benefícios e as características dos produtos financeiros de empresa — e a regra de que todo valor anda colado na fonte que o sustenta e no nível de prova que aquela fonte permite.</p>
  </div>
  <ul class="stats" id="stats"></ul>
</div></header>

<nav class="jump"><div class="wrap"><ul>
  <li><a href="#porinst">Por instituição</a></li>
  <li><a href="#regua">A régua</a></li>
  <li><a href="#origens">Origens</a></li>
  <li><a href="#vocab">Atributos</a></li>
  <li><a href="#mecs-s">Mecanismos</a></li>
  <li><a href="#varredura">Varredura</a></li>
  <li><a href="#achados">Achados</a></li>
  <li><a href="#piloto">Piloto</a></li>
  <li><a href="#cruza">Cruzamento</a></li>
  <li><a href="#limites">Limites</a></li>
</ul></div></nav>

<main class="wrap">
  <section id="porinst">
    <p class="eyebrow">Por instituição</p>
    <h2>Um banco, todos os seus produtos — e o confronto com os outros</h2>
    <p class="intro">Escolha uma instituição para ver o que ela declara em cada produto. Marque mais de uma e a tela vira confronto, mecanismo a mecanismo. <b>Célula sem marca não quer dizer que o banco não ofereça</b>: a tela separa o que lemos e não achamos do que ainda não lemos, e diz de quem é a dívida.</p>
    <div class="ctl">
      <div>
        <span class="rot">Instituições <span id="cmp-n"></span></span>
        <input class="busca" id="cmp-busca" type="search" placeholder="filtrar por nome" autocomplete="off">
        <div class="chips lista" id="cmp-bancos"></div>
      </div>
      <div>
        <span class="rot">Produto</span>
        <div class="chips" id="cmp-prod"></div>
        <span class="rot" style="margin-top:14px">Como ler</span>
        <ul class="leg">
          <li><i class="sim">&#10003;</i><span><b>Declarado</b> na página oficial, com a frase e o link abaixo.</span></li>
          <li><i class="nao">&ndash;</i><span><b>Lemos e não achamos.</b> Ausência fraca: a página não menciona, o que não prova que o banco não faça.</span></li>
          <li><i class="dn">?</i><span><b>Dívida nossa.</b> O emissor publicou endereço e a página não veio.</span></li>
          <li><i class="de">?</i><span><b>Dívida do emissor.</b> Nenhum endereço no dado regulado para esse produto.</span></li>
        </ul>
      </div>
    </div>
    <div id="cmp-saida"></div>
  </section>

  <section id="regua">
    <p class="eyebrow">A régua</p>
    <h2>Cinco níveis de prova</h2>
    <p class="intro">O nível acompanha o <b>valor</b>, nunca o atributo. O mesmo campo pode estar validado num banco e apenas declarado em outro, porque as origens disponíveis são diferentes.</p>
    <div class="niveis" id="niveis"></div>
  </section>

  <section id="origens">
    <p class="eyebrow">De onde vem</p>
    <h2>Cinco origens, e o teto de prova de cada uma</h2>
    <p class="intro">Material comercial entra no mapa, mas com teto: o melhor que ele alcança é <b>declarado</b>. Nenhuma página de banco promove um número a validado.</p>
    <div class="scroll"><table id="t-origens"></table></div>
  </section>

  <section id="vocab">
    <p class="eyebrow">O vocabulário</p>
    <h2>Os atributos, por eixo</h2>
    <p class="intro">Quatro eixos: o que a empresa paga, quem pode contratar, como funciona no dia a dia, e o que ela ganha além do produto. Cada atributo diz em que produtos faz sentido e de que origens pode ser preenchido.</p>
    <div class="scroll"><table id="t-atrib"></table></div>
  </section>

  <section id="mecs-s">
    <p class="eyebrow">O que o banco deixa fazer</p>
    <h2>Mecanismos: a alavanca, não a especificação</h2>
    <p class="intro" id="mec-intro"></p>
    <div id="mecs"></div>
  </section>

  <section id="varredura">
    <p class="eyebrow">Varredura do corpus</p>
    <h2>O que a extração automática achou</h2>
    <p class="intro" id="auto-intro"></p>
    <div class="scroll"><table id="t-auto"></table></div>
    <p class="intro" id="auto-nota" style="margin-top:12px"></p>
  </section>

  <section id="achados">
    <p class="eyebrow">Mecanismos achados nas páginas</p>
    <h2>Quem oferece o quê, com a frase que prova</h2>
    <p class="intro">Cada linha é um mecanismo do catálogo encontrado na página oficial da instituição. Nível de prova: declarado.</p>
    <div class="cap" id="mecobs"></div>
  </section>

  <section id="piloto">
    <p class="eyebrow">Captura piloto</p>
    <h2>O que as páginas oficiais entregaram</h2>
    <p class="intro" id="metodo"></p>
    <div class="cap" id="capturas"></div>
  </section>

  <section id="cruza">
    <p class="eyebrow">O que o cruzamento achou</p>
    <h2>O site diz uma coisa, a API regulada diz outra</h2>
    <p class="intro">Conferência que não depende do Banco Central: o que a instituição anuncia na página dela contra o que ela publica no dado aberto. Onde os dois discordam, quem compara pela API chega à conclusão errada.</p>
    <div id="divs"></div>
  </section>

  <section id="limites">
    <p class="eyebrow">Limites do método</p>
    <h2>Por que isto não escala sozinho</h2>
    <p class="intro">A URL de cada página vem do registro regulado, não de busca aberta — esse problema está resolvido. O que não está é o acesso.</p>
    <ul class="falhas" id="falhas"></ul>
  </section>
</main>

<footer><div class="wrap">
  <p id="foot"></p>
  <p>Trechos citados são curtos e servem de prova do que foi lido, com link para a página de origem. Nada aqui é preenchido por inferência: atributo sem fonte fica ausente.</p>
</div></footer>

<script>window.TAX=__TAX__;window.DEC=__DEC__;window.AUTO=__AUTO__;window.COMP=__COMP__;</script>
<script>
(function(){
"use strict";
var T=window.TAX,D=window.DEC;
function esc(s){return String(s==null?"":s).replace(/[&<>"']/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c];});}
function $(i){return document.getElementById(i);}
var nAt=T.atributos.length, nProd=Object.keys(T.produtos).length;
var nCap=D.capturas.length, nVal=D.capturas.reduce(function(a,c){return a+c.atributos.length;},0);

$("stats").innerHTML=[[nAt,"atributos"],[Object.keys(T.eixos).length,"eixos"],[nProd,"produtos"],
  [T.mecanismos.length,"mecanismos"],[nVal,"valores capturados"],
  [(window.AUTO.mecanismos_observados||[]).reduce(function(a,o){return a+o.achados.length;},0),"mecanismos achados"],
  [window.AUTO.paginas,"páginas lidas"],
  [D.divergencias.length,"divergências"]]
  .map(function(s){return "<li><b>"+s[0]+"</b><span>"+esc(s[1])+"</span></li>";}).join("");

$("niveis").innerHTML=Object.keys(T.evidencia).map(function(k){
  return '<div class="niv '+k+'"><b>'+esc(k)+"</b><p>"+esc(T.evidencia[k])+"</p></div>";}).join("");

$("t-origens").innerHTML="<thead><tr><th>Origem</th><th>O que é</th><th>Teto de prova</th><th>Onde mora</th></tr></thead><tbody>"+
  Object.keys(T.origens).map(function(k){var o=T.origens[k];
    return "<tr><td class='id'>"+esc(o.rotulo)+"</td><td>"+esc(o.o_que_e)+"</td><td><span class='tag "+k+"'>"+
      esc(o.evidencia_max)+"</span></td><td class='id'>"+esc(o.fonte_tipo)+"</td></tr>";}).join("")+"</tbody>";

var porEixo={};T.atributos.forEach(function(a){(porEixo[a.eixo]=porEixo[a.eixo]||[]).push(a);});
var h="<thead><tr><th>Atributo</th><th>Tipo</th><th>Produtos</th><th>Origens possíveis</th></tr></thead><tbody>";
Object.keys(T.eixos).forEach(function(e){
  h+="<tr><td colspan='4' class='eixo-h'>"+esc(T.eixos[e])+"</td></tr>";
  (porEixo[e]||[]).forEach(function(a){
    h+="<tr><td><b>"+esc(a.rotulo)+"</b><span class='def'>"+esc(a.definicao)+
      (a.norma?" <i>"+esc(a.norma)+"</i>":"")+"</span></td>"+
      "<td class='id'>"+esc(a.tipo)+(a.unidade?" · "+esc(a.unidade):"")+"</td>"+
      "<td>"+a.produtos.map(function(p){return "<span class='tag'>"+esc(T.produtos[p]||p)+"</span>";}).join("")+"</td>"+
      "<td>"+a.origem.map(function(o){return "<span class='tag "+o+"'>"+esc(o)+"</span>";}).join("")+"</td></tr>";});});
$("t-atrib").innerHTML=h+"</tbody>";

var A=window.AUTO||{mecanismos_observados:[]};
var linhasA=[];A.mecanismos_observados.forEach(function(p){p.achados.forEach(function(a){
  linhasA.push({i:p.instituicao,pr:p.produto,id:a.id,t:a.trecho,f:p.fonte,e:p.escopo,n:p.produtos_da_pagina});});});
var freq={};linhasA.forEach(function(l){freq[l.id]=(freq[l.id]||0)+1;});
$("auto-intro").innerHTML="O coletor baixa a página oficial de cada produto — endereço vindo do campo regulado — e guarda o texto em disco. A extração roda em cima desse corpus, sem tocar em site: <b>"+
  A.paginas+" páginas guardadas</b>, <b>"+linhasA.length+" ocorrências</b> de <b>"+Object.keys(freq).length+" mecanismos distintos</b>. Cada linha traz a frase exata.";
var catM={};T.mecanismos.forEach(function(m){catM[m.id]=m;});
linhasA.sort(function(a,b){return (freq[b.id]-freq[a.id])||a.id.localeCompare(b.id)||a.i.localeCompare(b.i);});
$("t-auto").innerHTML="<thead><tr><th>Mecanismo</th><th>Instituição</th><th>Produto</th><th>O que a página diz</th><th>Escopo</th></tr></thead><tbody>"+
  linhasA.map(function(l){var m=catM[l.id]||{rotulo:l.id};
    return "<tr><td class='id'>"+esc(m.rotulo)+"</td><td>"+esc(l.i)+"</td><td class='id'>"+esc(T.produtos[l.pr]||l.pr)+
      "</td><td><q>"+esc(l.t)+"</q><span class='def'><a href='"+esc(l.f)+"' target='_blank' rel='noopener'>"+
      esc((l.f||'').replace(/^https?:\/\//,'').split('/')[0])+" ↗</a></span></td><td class='id'>"+
      (l.e==="pagina"?"<span class='tag emissor'>página serve "+l.n+" produtos</span>":"<span class='tag'>produto</span>")+
      "</td></tr>";}).join("")+"</tbody>";
$("auto-nota").innerHTML="<b>Escopo importa.</b> Quando o banco publica a mesma URL para vários produtos, o mecanismo vale para a página, não para o produto específico — e a coluna diz isso. Atribuir ao produto seria inventar precisão que a fonte não tem.";
$("mec-intro").textContent=T.o_que_e_mecanismo;
var fams={};T.mecanismos.forEach(function(m){(fams[m.familia]=fams[m.familia]||{rot:m.familia_rotulo,itens:[]}).itens.push(m);});
$("mecs").innerHTML=Object.keys(fams).map(function(f){var g=fams[f];
  return '<div class="fam"><h3>'+esc(g.rot)+"</h3>"+g.itens.map(function(m){
    return '<div class="mec"><span class="n">'+esc(m.rotulo)+"<code>"+esc(m.id)+'</code></span><span class="faz">'+
      esc(m.mecanismo)+'<span class="res">'+esc(m.resolve)+'</span><span class="ps">'+
      m.produtos.map(function(p){return "<span class='tag'>"+esc(T.produtos[p]||p)+"</span>";}).join("")+
      "</span></span></div>";}).join("")+"</div>";}).join("");

var cat={};T.mecanismos.forEach(function(m){cat[m.id]=m;});
$("mecobs").innerHTML=(D.mecanismos_observados||[]).map(function(o){
  return '<div class="capt"><h3>'+esc(o.instituicao)+" · "+esc(T.produtos[o.produto]||o.produto)+
    (o.subproduto?" · "+esc(o.subproduto):"")+"</h3>"+
    '<p class="src"><a href="'+esc(o.fonte)+'" target="_blank" rel="noopener">'+esc(o.fonte)+"</a> · lido em "+esc(o.lido_em)+"</p>"+
    o.achados.map(function(a){var m=cat[a.id]||{rotulo:a.id,resolve:""};
      return '<div class="at"><span class="k">'+esc(a.id)+'</span><span class="v">'+esc(m.rotulo)+
        "<q>"+esc(a.trecho)+"</q></span></div>";}).join("")+"</div>";}).join("");

$("metodo").textContent=D.metodo;
$("capturas").innerHTML=D.capturas.map(function(c){
  return '<div class="capt"><h3>'+esc(c.instituicao)+" · "+esc(T.produtos[c.produto]||c.produto)+
    (c.subproduto?" · "+esc(c.subproduto):"")+"</h3>"+
    '<p class="src"><a href="'+esc(c.fonte)+'" target="_blank" rel="noopener">'+esc(c.fonte)+"</a> · lido em "+esc(c.lido_em)+"</p>"+
    c.atributos.map(function(a){
      var v=a.valor;
      if(Array.isArray(v))v=v.join(", ");
      else if(v&&typeof v==="object")v=Object.keys(v).filter(function(k){return k!=="unidade";})
        .map(function(k){return k+" "+v[k];}).join(" a ")+(v.unidade?" "+v.unidade:"");
      else if(v===true)v="sim";else if(v===false)v="não";
      return '<div class="at"><span class="k">'+esc(a.id)+'</span><span class="v">'+esc(v)+
        "<q>"+esc(a.trecho)+"</q></span></div>";}).join("")+"</div>";}).join("");

$("divs").innerHTML=D.divergencias.map(function(d){
  return '<div class="div"><b>'+esc(d.instituicao)+" · "+esc(d.atributo)+"</b>"+
    '<span class="par"><span><i>página oficial</i>'+esc(d.site)+"</span>"+
    "<span><i>API regulada</i>"+esc(d.api_regulada)+"</span></span>"+
    "<p>"+esc(d.nota)+"</p></div>";}).join("");

$("falhas").innerHTML=D.falhas_de_acesso.map(function(f){
  return "<li><b>"+esc(f.tipo)+"</b><span>"+esc((f.instituicoes||[]).join(", "))+
    (f.nota?" — "+esc(f.nota):"")+"</span>"+(f.exemplo?"<br><code>"+esc(f.exemplo)+"</code>":"")+"</li>";}).join("");

$("foot").textContent="Taxonomia versão "+T.versao+", criada em "+T.criada_em+
  " · captura piloto de "+D.capturado_em+" · "+nAt+" atributos, "+nVal+" valores declarados em "+nCap+" páginas oficiais.";
})();

/* ---- Por instituição: panorama de um banco e confronto entre bancos ---------
   A ausência de marca nunca vira afirmação. Cada célula sabe por que está
   vazia: lemos e não achamos, ou ainda não lemos — e de quem é a dívida. */
(function(){
var C=window.COMP; if(!C) return;
function $(i){return document.getElementById(i);}
function esc(s){return String(s==null?"":s).replace(/[&<>"']/g,function(c){
  return {"&":"&amp;","<":"&lt;",">":"&gt;","\"":"&quot;","'":"&#39;"}[c];});}
var MAX=4, sel=[], prod="geral", filtro="";
var INST=C.instituicoes, byK={}; INST.forEach(function(i){byK[i.chave]=i;});
var MEC={}; C.mecanismos.forEach(function(m){MEC[m.id]=m;});

function pos(v){return v==null?"":Math.round(v*100)+"%";}

function celula(inst,pid,mid){
  var pr=inst.produtos[pid];
  if(!pr) return {cls:"de",txt:"?",t:"Produto não mapeado para esta instituição no dado regulado"};
  if(pr.mec[mid]) return {cls:"sim",txt:"✓",t:"Declarado na página oficial"};
  if(pr.estado==="lida") return {cls:"nao",txt:"–",t:"Página lida: não menciona este mecanismo. Não é prova de que o banco não ofereça."};
  if(pr.estado==="url_falhou") return {cls:"dn",txt:"?",t:(pr.falha?pr.falha.motivo:"página não capturada")+" — dívida do projeto"};
  return {cls:"de",txt:"?",t:"Sem endereço no dado regulado — dívida do emissor"};
}

function botoesBanco(){
  var f=filtro.toLowerCase();
  var ls=INST.filter(function(i){
    return !f || i.curto.toLowerCase().indexOf(f)>=0 || i.nome.toLowerCase().indexOf(f)>=0;});
  $("cmp-bancos").innerHTML=ls.map(function(i){
    var on=sel.indexOf(i.chave)>=0;
    var trava=(!on&&sel.length>=MAX)?" disabled":"";
    return '<button type="button" data-k="'+esc(i.chave)+'" aria-pressed="'+on+'"'+trava+
      ' title="'+esc(i.nome)+'">'+esc(i.curto)+'<span class="q">'+i.n_mecanismos+'</span></button>';
  }).join("") || '<span class="vazio" style="border:0">nenhuma instituição com esse nome</span>';
  $("cmp-n").textContent=sel.length?"· "+sel.length+" de "+MAX:"· escolha até "+MAX;
}

function botoesProduto(){
  var h=['<button type="button" data-p="geral" aria-pressed="'+(prod==="geral")+'">Visão geral</button>'];
  Object.keys(C.produtos).forEach(function(p){
    if(!INST.some(function(i){return i.produtos[p];})) return;
    var n=0; sel.forEach(function(k){if(byK[k].produtos[p])n++;});
    h.push('<button type="button" data-p="'+esc(p)+'" aria-pressed="'+(prod===p)+'">'+
      esc(C.produtos[p])+(sel.length>1?'<span class="q">'+n+'/'+sel.length+'</span>':'')+'</button>');
  });
  $("cmp-prod").innerHTML=h.join("");
}

function provaDe(pr){
  return Object.keys(pr.mec).map(function(m){
    var cat=MEC[m]||{rotulo:m};
    return '<li><b>'+esc(cat.rotulo)+'</b><q>'+esc(pr.mec[m].trecho)+'</q>'+
      '<a href="'+esc(pr.mec[m].fonte)+'" target="_blank" rel="noopener">'+esc(pr.mec[m].fonte)+'</a></li>';
  }).join("");
}

function panorama(){
  var h="";
  sel.forEach(function(k){
    var inst=byK[k];
    h+='<h3 class="panh">'+esc(inst.nome)+'</h3>';
    var ps=Object.keys(C.produtos).filter(function(p){return inst.produtos[p];});
    if(!ps.length){h+='<p class="vazio">nenhum produto mapeado para esta instituição</p>';return;}
    h+='<div class="pan">'+ps.map(function(p){
      var pr=inst.produtos[p], n=Object.keys(pr.mec).length, corpo;
      var preco=pr.preco_posicao!=null
        ? '<p class="pq">preço na posição '+pos(pr.preco_posicao)+' do mercado'+
          (pr.rotulo_preco?' · '+esc(pr.rotulo_preco):'')+'</p>'
        : '<p class="pq">sem preço no dado regulado</p>';
      var rot=pr.estado==="lida"?"página lida":pr.estado==="url_falhou"?"dívida nossa":"dívida do emissor";
      if(n){
        corpo='<ul>'+provaDe(pr)+'</ul>';
      }else if(pr.estado==="lida"){
        corpo='<p class="divida">Lemos a página e ela não descreve nenhum mecanismo do catálogo. '+
          'Pode ser página institucional, ou o banco não publica o detalhe — não é prova de que o produto não os tenha.'+
          (pr.fontes[0]?'<code>'+esc(pr.fontes[0].url)+'</code>':'')+'</p>';
      }else{
        corpo='<p class="divida">'+esc(pr.falha?pr.falha.motivo:"sem endereço no dado regulado")+'. '+
          (pr.estado==="url_falhou"
            ? "Dívida do projeto: o emissor publicou endereço e a página não veio."
            : "Dívida do emissor: ele não publicou endereço para este produto.")+
          (pr.falha&&pr.falha.url?'<code>'+esc(pr.falha.url)+'</code>':'')+'</p>';
      }
      return '<div class="pcard"><h3>'+esc(C.produtos[p])+'</h3>'+preco+
        '<span class="est '+pr.estado+'">'+rot+(n?' · '+n+' mecanismo'+(n>1?'s':''):'')+'</span>'+corpo+'</div>';
    }).join("")+'</div>';
  });
  return h;
}

function confronto(){
  var mecs=C.mecanismos.filter(function(m){return m.produtos.indexOf(prod)>=0;});
  if(!mecs.length) return '<p class="vazio">o catálogo não tem mecanismo aplicável a '+esc(C.produtos[prod])+'</p>';
  var ordem=[], porFam={};
  mecs.forEach(function(m){
    if(!porFam[m.familia]){porFam[m.familia]=[];ordem.push(m);}
    porFam[m.familia].push(m);
  });
  var h='<div class="scroll"><table class="mx"><thead><tr><th class="m">Mecanismo</th>'+
    sel.map(function(k){return '<th class="b">'+esc(byK[k].curto)+'</th>';}).join("")+
    '</tr></thead><tbody>';
  h+='<tr class="famrow"><td>Preço · posição no mercado</td>'+sel.map(function(k){
    var pr=byK[k].produtos[prod];
    return '<td class="c">'+(pr&&pr.preco_posicao!=null?pos(pr.preco_posicao):"—")+'</td>';
  }).join("")+'</tr>';
  ordem.forEach(function(f){
    h+='<tr class="famrow"><td colspan="'+(sel.length+1)+'">'+esc(f.familia_rotulo)+'</td></tr>';
    porFam[f.familia].forEach(function(m){
      h+='<tr><td class="m">'+esc(m.rotulo)+'<code>'+esc(m.id)+'</code></td>'+
        sel.map(function(k){
          var c=celula(byK[k],prod,m.id);
          return '<td class="c '+c.cls+'" title="'+esc(c.t)+'">'+c.txt+'</td>';
        }).join("")+'</tr>';
    });
  });
  h+='</tbody></table></div>';
  var pv="";
  sel.forEach(function(k){
    var pr=byK[k].produtos[prod];
    if(!pr||!Object.keys(pr.mec).length) return;
    pv+='<div class="pl"><b>'+esc(byK[k].curto)+'</b><ul>'+provaDe(pr)+'</ul></div>';
  });
  h+=pv?'<div class="prova"><h3>O que sustenta cada marca</h3>'+pv+'</div>'
       :'<div class="prova"><h3>O que sustenta cada marca</h3><p class="vazio">nenhuma das instituições marcadas tem mecanismo declarado neste produto</p></div>';
  return h;
}

function render(){
  botoesBanco(); botoesProduto();
  var o=$("cmp-saida");
  if(!sel.length){
    o.innerHTML='<p class="vazio">Escolha uma instituição acima. Com duas ou mais, escolha um produto para ver o confronto.</p>';
    return;
  }
  o.innerHTML = prod==="geral" ? panorama() : confronto();
}

$("cmp-bancos").addEventListener("click",function(e){
  var b=e.target.closest("button[data-k]"); if(!b||b.disabled) return;
  var k=b.getAttribute("data-k"), i=sel.indexOf(k);
  if(i>=0) sel.splice(i,1); else if(sel.length<MAX) sel.push(k);
  render();
});
$("cmp-prod").addEventListener("click",function(e){
  var b=e.target.closest("button[data-p]"); if(!b) return;
  prod=b.getAttribute("data-p"); render();
});
$("cmp-busca").addEventListener("input",function(e){filtro=e.target.value;botoesBanco();});

sel=[INST[0].chave]; render();

/* a navegação marca a seção em que o leitor está */
var alvos=[].slice.call(document.querySelectorAll("main section[id]"));
var elos={};
[].slice.call(document.querySelectorAll("nav.jump a")).forEach(function(a){
  elos[a.getAttribute("href").slice(1)]=a;
});
if(window.IntersectionObserver && alvos.length){
  var io=new IntersectionObserver(function(es){
    es.forEach(function(en){
      if(!en.isIntersecting) return;
      var a=elos[en.target.id]; if(!a) return;
      Object.keys(elos).forEach(function(k){elos[k].classList.remove("aqui");});
      a.classList.add("aqui");
    });
  },{rootMargin:"-46px 0px -70% 0px"});
  alvos.forEach(function(t){io.observe(t);});
}
})();
</script>
"""

HTML = HTML.replace("__TAX__", json.dumps(tax, ensure_ascii=False, separators=(",", ":")))
HTML = HTML.replace("__DEC__", json.dumps(dec, ensure_ascii=False, separators=(",", ":")))
HTML = HTML.replace("__AUTO__", json.dumps(auto, ensure_ascii=False, separators=(",", ":")))
HTML = HTML.replace("__COMP__", json.dumps(comp, ensure_ascii=False, separators=(",", ":")))
io.open("taxonomia_pj.html", "w", encoding="utf-8").write(HTML)
print("taxonomia_pj.html", len(HTML), "bytes ·", len(tax["atributos"]), "atributos ·",
      sum(len(c["atributos"]) for c in dec["capturas"]), "valores")
