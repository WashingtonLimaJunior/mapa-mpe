# -*- coding: utf-8 -*-
"""Página da vantagem: preço x mecanismo, por perfil de empresa."""
import io, json, re

v = json.load(open("vantagem.json", encoding="utf-8"))

from nomes import curto


for l in v["linhas"]:
    l["curto"] = curto(l["instituicao"])
tax = json.load(open("taxonomia.json", encoding="utf-8"))
mec = {m["id"]: m for m in tax["mecanismos"]}
prod = tax["produtos"]

HTML = r"""<title>Vantagem por perfil</title>
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans+Condensed:wght@600;700&family=IBM+Plex+Sans:wght@400;500&family=Newsreader:ital,opsz,wght@0,6..72,400;1,6..72,400&display=swap">
<style>
:root{
  --ground:#EDF0EE; --surface:#FAFBFA; --surface-2:#E4E9E6;
  --ink:#101B19; --ink-2:#3C4A47; --muted:#5F706B; --line:#CFD7D4; --line-2:#BCC6C2;
  --accent:#0A6A5F; --ok:#0A6A5F; --ok-bg:#D6E6E2; --ok2:#4C9C8C;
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
  --accent:#49BCA8; --ok:#49BCA8; --ok-bg:#16302C; --ok2:#2E7F72;
  --dif:#D7A33F; --dif-bg:#2E2614; --mau:#DE8060; --mau-bg:#2E1C15; --vazio:#4A5B57;
  --on-accent:#07100F;}}
:root[data-theme="dark"]{
  --ground:#0C1312; --surface:#121C1A; --surface-2:#1A2523;
  --ink:#E4EBE8; --ink-2:#C2CECA; --muted:#8BA09A; --line:#24322F; --line-2:#32433F;
  --accent:#49BCA8; --ok:#49BCA8; --ok-bg:#16302C; --ok2:#2E7F72;
  --dif:#D7A33F; --dif-bg:#2E2614; --mau:#DE8060; --mau-bg:#2E1C15; --vazio:#4A5B57;
  --on-accent:#07100F;}
*{box-sizing:border-box}
body{margin:0;background:var(--ground);color:var(--ink);font-family:var(--sans);font-size:15px;line-height:1.5;-webkit-font-smoothing:antialiased}
.wrap{max-width:1060px;margin:0 auto;padding-inline:18px}
a{color:var(--accent)}
header.top{background:var(--surface);border-bottom:1px solid var(--line)}
.hd{padding-block:26px 20px;display:flex;flex-wrap:wrap;gap:20px 40px;align-items:flex-end}
.hd .t{flex:1 1 340px;min-width:0}
h1{font-family:var(--cond);font-weight:700;font-size:clamp(1.55rem,1.1rem + 1.7vw,2.2rem);letter-spacing:-.015em;margin:0 0 6px}
.lede{margin:0;color:var(--ink-2);font-size:14.5px;max-width:66ch}
.lede b{color:var(--ink);font-weight:500}
.stats{display:flex;flex-wrap:wrap;gap:12px 26px;list-style:none;margin:0;padding:0}
.stats li{display:flex;flex-direction:column}
.stats b{font-family:var(--mono);font-weight:500;font-size:20px;font-variant-numeric:tabular-nums}
.eyebrow,.stats span{font-family:var(--cond);font-weight:600;font-size:10.5px;letter-spacing:.09em;text-transform:uppercase;color:var(--muted)}
section{padding-block:28px 8px}
section+section{border-top:1px solid var(--line)}
h2{font-family:var(--cond);font-weight:700;font-size:20px;margin:4px 0 4px}
.intro{margin:0 0 16px;color:var(--muted);font-size:13.5px;max-width:74ch}
.perfis{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:14px}
.perfis button{appearance:none;cursor:pointer;background:var(--surface);color:var(--ink-2);border:1px solid var(--line);
  border-radius:2px;padding:7px 13px;font-family:var(--cond);font-weight:600;font-size:13.5px}
.perfis button[aria-pressed="true"]{background:var(--accent);border-color:var(--accent);color:var(--on-accent)}
.quem{font-family:var(--serif);font-size:15px;color:var(--ink-2);margin:0 0 14px;max-width:68ch}
.mapa{display:grid;grid-template-columns:minmax(0,1fr) 250px;gap:22px;align-items:start}
svg{width:100%;height:auto;display:block;overflow:visible}
.leg{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:7px}
.leg li{display:flex;gap:8px;align-items:flex-start;font-size:13px}
.leg i{width:11px;height:11px;border-radius:50%;flex:none;margin-top:4px}
.leg b{font-family:var(--cond);font-weight:700;display:block;font-size:13.5px}
.leg span{color:var(--ink-2);font-size:12.5px;line-height:1.35}
.aviso{border-left:2px solid var(--dif);padding-left:12px;margin-top:16px}
.aviso b{display:block;font-family:var(--cond);font-weight:700;font-size:14px}
.aviso p{margin:2px 0 0;font-size:13px;color:var(--ink-2);line-height:1.45}
.scroll{overflow-x:auto;border:1px solid var(--line);background:var(--surface);margin-top:18px}
table{border-collapse:collapse;width:100%;min-width:700px}
th,td{text-align:left;padding:8px 12px;border-bottom:1px solid var(--line);vertical-align:top}
thead th{font-family:var(--cond);font-weight:600;font-size:10.5px;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);background:var(--surface-2);border-bottom:1px solid var(--line-2)}
tbody tr:last-child td{border-bottom:0}
td.n{font-family:var(--mono);font-variant-numeric:tabular-nums;text-align:right;white-space:nowrap}
.q{display:inline-block;font-family:var(--cond);font-weight:700;font-size:10px;letter-spacing:.06em;text-transform:uppercase;padding:1px 6px;border:1px solid currentColor}
.q.barato_completo{color:var(--ok);background:var(--ok-bg)}
.q.barato_pelado{color:var(--ok2)}
.q.caro_completo{color:var(--dif);background:var(--dif-bg)}
.q.caro_pelado{color:var(--mau);background:var(--mau-bg)}
.q.nao_sabemos{color:var(--vazio);border-style:dashed}
.mecs{display:block;font-family:var(--mono);font-size:11px;color:var(--muted);margin-top:3px;line-height:1.4}
.falta{color:var(--mau)}
footer{border-top:1px solid var(--line);margin-top:26px;padding-block:18px 38px;color:var(--muted);font-size:12.5px}
footer p{margin:0 0 6px;max-width:80ch}
@media (max-width:760px){.mapa{grid-template-columns:1fr}}
</style>

<header class="top"><div class="wrap hd">
  <div class="t">
    <h1>Vantagem por perfil</h1>
    <p class="lede">Preço e mecanismo são coisas diferentes, e <b>vantagem depende de quem pergunta</b>. Esta tela cruza os dois eixos e deixa o peso de cada mecanismo mudar conforme a necessidade da empresa.</p>
  </div>
  <ul class="stats" id="stats"></ul>
</div></header>

<main class="wrap">
  <section>
    <p class="eyebrow">Escolha a necessidade</p>
    <h2 id="h-perfil"></h2>
    <div class="perfis" id="perfis"></div>
    <p class="quem" id="quem"></p>
    <div class="mapa">
      <div><svg id="grafico" viewBox="0 0 560 420" role="img" aria-labelledby="g-titulo"><title id="g-titulo">Mapa de preço contra mecanismo</title></svg></div>
      <div>
        <ul class="leg" id="legenda"></ul>
        <div class="aviso" id="aviso"></div>
      </div>
    </div>
    <div class="scroll"><table id="tabela"></table></div>
  </section>

  <section>
    <p class="eyebrow">Como a nota sai</p>
    <h2>O que entra em cada eixo</h2>
    <p class="intro"><b>Eixo horizontal, preço:</b> a posição média da instituição dentro de cada produto que ela publica, entre todas as que publicam o mesmo produto. Esquerda é melhor colocado. Não é preço absoluto — produtos em unidades diferentes só são comparáveis por posição.</p>
    <p class="intro"><b>Eixo vertical, mecanismo:</b> soma dos pesos dos mecanismos encontrados na página oficial, dividida pelo total possível para aquele produto <i>naquele perfil</i>. Mecanismo que não pesa no perfil não entra na conta nem como ganho nem como falta.</p>
    <p class="intro"><b>O corte:</b> horizontal em metade do mercado; vertical na mediana do mecanismo entre as instituições com página, com piso de 20%. Quadrante é rótulo de leitura, não veredito.</p>
    <div class="scroll"><table id="t-pesos"></table></div>
  </section>
</main>

<footer><div class="wrap">
  <p id="foot"></p>
  <p>Mecanismo vem de página oficial e vale como <b>declarado</b>: a instituição afirma, ninguém conferiu. Preço vem do dado regulado, com o selo de conferência de cada número. As duas coisas não se somam num número só de propósito.</p>
</div></footer>

<script>window.V=__V__;window.MEC=__MEC__;window.PROD=__PROD__;</script>
<script>
(function(){
"use strict";
var V=window.V,MEC=window.MEC,PROD=window.PROD;
var nf=new Intl.NumberFormat("pt-BR");
function esc(s){return String(s==null?"":s).replace(/[&<>"']/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c];});}
function $(i){return document.getElementById(i);}
var CORQ={barato_completo:"var(--ok)",barato_pelado:"var(--ok2)",caro_completo:"var(--dif)",caro_pelado:"var(--mau)"};
var QT={barato_completo:"Preço bom, mecanismo bom",barato_pelado:"Preço bom, pouco mecanismo",
        caro_completo:"Preço ruim, mecanismo bom",caro_pelado:"Preço ruim, pouco mecanismo"};
var perfil=Object.keys(V.perfis)[0];

var totalPares=V.linhas.length, comPagina=V.linhas.filter(function(l){return l.tem_pagina;}).length;
$("stats").innerHTML=[[totalPares,"pares banco e produto"],[comPagina,"com página oficial"],
  [totalPares-comPagina,"sem como avaliar"],[Object.keys(V.perfis).length,"perfis"]]
  .map(function(s){return "<li><b>"+s[0]+"</b><span>"+esc(s[1])+"</span></li>";}).join("");
$("foot").textContent="Gerado em "+V.gerado_em+" · preço de "+totalPares+" pares instituição e produto · mecanismo de "+comPagina+" com página capturada.";

$("perfis").innerHTML=Object.keys(V.perfis).map(function(k){
  return '<button type="button" data-p="'+k+'" aria-pressed="'+(k===perfil)+'">'+esc(V.perfis[k].rotulo)+"</button>";}).join("");
$("perfis").onclick=function(e){var b=e.target.closest("[data-p]");if(!b)return;perfil=b.dataset.p;desenha();};

function desenha(){
  var P=V.perfis[perfil];
  $("h-perfil").textContent=P.rotulo;
  $("quem").textContent=P.quem;
  Array.prototype.forEach.call($("perfis").children,function(b){b.setAttribute("aria-pressed",b.dataset.p===perfil);});

  var pts=V.linhas.filter(function(l){var p=l.perfis[perfil];return p&&p.quadrante!=="nao_sabemos";});
  var fora=V.linhas.filter(function(l){var p=l.perfis[perfil];return p&&p.quadrante==="nao_sabemos";});

  var W=560,H=420,L=52,R=16,T=16,B=46,iw=W-L-R,ih=H-T-B;
  var x=function(v){return L+v*iw;}, y=function(v){return T+(1-v)*ih;};
  var s=['<rect x="'+L+'" y="'+T+'" width="'+iw+'" height="'+ih+'" fill="none" stroke="var(--line)"/>'];
  var notas=pts.map(function(l){return l.perfis[perfil].nota;}).sort(function(a,b){return a-b;});
  var corteY=Math.max(0.2,notas.length?notas[Math.floor(notas.length/2)]:0.2);
  s.push('<line x1="'+x(.5)+'" y1="'+T+'" x2="'+x(.5)+'" y2="'+(T+ih)+'" stroke="var(--line-2)" stroke-dasharray="4 4"/>');
  s.push('<line x1="'+L+'" y1="'+y(corteY)+'" x2="'+(L+iw)+'" y2="'+y(corteY)+'" stroke="var(--line-2)" stroke-dasharray="4 4"/>');
  s.push('<text x="'+(L+6)+'" y="'+(y(corteY)-6)+'" font-size="10.5" fill="var(--muted)" font-family="var(--mono)">corte do mecanismo: '+Math.round(corteY*100)+'%</text>');
  [[0,"melhor"],[.5,"meio"],[1,"pior"]].forEach(function(t){
    s.push('<text x="'+x(t[0])+'" y="'+(T+ih+20)+'" text-anchor="middle" font-size="11" fill="var(--muted)" font-family="var(--mono)">'+t[1]+"</text>");});
  [[0,"0%"],[.5,"50%"],[1,"100%"]].forEach(function(t){
    s.push('<text x="'+(L-8)+'" y="'+(y(t[0])+4)+'" text-anchor="end" font-size="11" fill="var(--muted)" font-family="var(--mono)">'+t[1]+"</text>");});
  s.push('<text x="'+(L+iw/2)+'" y="'+(H-8)+'" text-anchor="middle" font-size="12" fill="var(--muted)">posição no preço, entre quem publica o mesmo produto</text>');
  s.push('<text transform="translate(14,'+(T+ih/2)+') rotate(-90)" text-anchor="middle" font-size="12" fill="var(--muted)">mecanismo entregue, pelo peso do perfil</text>');

  pts.sort(function(a,b){return a.perfis[perfil].nota-b.perfis[perfil].nota;});
  pts.forEach(function(l){
    var p=l.perfis[perfil],cx=x(l.preco_posicao),cy=y(p.nota);
    s.push('<circle cx="'+cx.toFixed(1)+'" cy="'+cy.toFixed(1)+'" r="7" fill="'+CORQ[p.quadrante]+
      '" fill-opacity=".85" stroke="var(--surface)" stroke-width="2"><title>'+
      esc(l.instituicao+" · "+(PROD[l.produto]||l.produto)+" — preço "+Math.round(l.preco_posicao*100)+
      "%, mecanismo "+Math.round(p.nota*100)+"%")+"</title></circle>");});
  var topo=pts.filter(function(l){return l.perfis[perfil].quadrante==="barato_completo";}).slice(-4);
  topo.forEach(function(l){
    var p=l.perfis[perfil],cx=x(l.preco_posicao),cy=y(p.nota);
    s.push('<text x="'+(cx+10).toFixed(1)+'" y="'+(cy-9).toFixed(1)+'" font-size="12" fill="var(--ink)" font-family="var(--cond)" font-weight="700">'+esc(l.curto||l.instituicao)+"</text>");});
  $("grafico").innerHTML='<title id="g-titulo">Preço contra mecanismo, perfil '+esc(P.rotulo)+"</title>"+s.join("");

  var cont={};pts.forEach(function(l){var q=l.perfis[perfil].quadrante;cont[q]=(cont[q]||0)+1;});
  $("legenda").innerHTML=Object.keys(QT).map(function(q){
    return '<li><i style="background:'+CORQ[q]+'"></i><div><b>'+esc(QT[q])+" · "+(cont[q]||0)+"</b></div></li>";}).join("");
  $("aviso").innerHTML="<b>"+fora.length+" pares ficaram fora do mapa</b><p>Não capturamos a página oficial desses produtos, então eles apareceriam com zero mecanismo. Isso seria um buraco nosso virando nota ruim do banco — por isso não entram.</p>";

  var linhas=pts.slice().sort(function(a,b){
    var qa={barato_completo:0,caro_completo:1,barato_pelado:2,caro_pelado:3}[a.perfis[perfil].quadrante];
    var qb={barato_completo:0,caro_completo:1,barato_pelado:2,caro_pelado:3}[b.perfis[perfil].quadrante];
    return qa-qb||a.preco_posicao-b.preco_posicao;});
  $("tabela").innerHTML="<thead><tr><th>Instituição</th><th>Produto</th><th class='n'>Preço</th><th class='n'>Mecanismo</th><th>Leitura</th><th>O que tem, o que falta</th></tr></thead><tbody>"+
    linhas.map(function(l){var p=l.perfis[perfil];
      return "<tr><td title=\""+esc(l.instituicao)+"\"><b>"+esc(l.curto||l.instituicao)+"</b></td><td>"+esc(PROD[l.produto]||l.produto)+
        "</td><td class='n'>"+Math.round(l.preco_posicao*100)+"%</td><td class='n'>"+Math.round(p.nota*100)+
        "%</td><td><span class='q "+p.quadrante+"'>"+esc(QT[p.quadrante])+"</span></td><td>"+
        "<span class='mecs'>"+(p.tem.length?p.tem.map(function(m){return esc((MEC[m]||{}).rotulo||m);}).join(" · "):"nenhum do perfil")+"</span>"+
        (p.falta.length?"<span class='mecs falta'>falta: "+p.falta.map(function(m){return esc((MEC[m]||{}).rotulo||m);}).join(" · ")+"</span>":"")+
        "</td></tr>";}).join("")+"</tbody>";
}

$("t-pesos").innerHTML="<thead><tr><th>Mecanismo</th>"+Object.keys(V.perfis).map(function(k){
  return "<th class='n'>"+esc(V.perfis[k].rotulo)+"</th>";}).join("")+"</tr></thead><tbody>"+
  Object.keys(MEC).filter(function(m){return Object.keys(V.perfis).some(function(k){return V.perfis[k].pesos[m];});})
  .sort(function(a,b){var sa=0,sb=0;Object.keys(V.perfis).forEach(function(k){sa+=V.perfis[k].pesos[a]||0;sb+=V.perfis[k].pesos[b]||0;});return sb-sa;})
  .map(function(m){return "<tr><td>"+esc(MEC[m].rotulo)+"<span class='mecs'>"+esc(MEC[m].resolve)+"</span></td>"+
    Object.keys(V.perfis).map(function(k){var p=V.perfis[k].pesos[m]||0;
      return "<td class='n'"+(p>=4?" style='color:var(--accent);font-weight:500'":p===0?" style='color:var(--muted)'":"")+">"+(p||"—")+"</td>";}).join("")+"</tr>";}).join("")+"</tbody>";

desenha();
})();
</script>
"""

HTML = HTML.replace("__V__", json.dumps(v, ensure_ascii=False, separators=(",", ":")))
HTML = HTML.replace("__MEC__", json.dumps(mec, ensure_ascii=False, separators=(",", ":")))
HTML = HTML.replace("__PROD__", json.dumps(prod, ensure_ascii=False, separators=(",", ":")))
io.open("vantagem_pj.html", "w", encoding="utf-8").write(HTML)
print("vantagem_pj.html", len(HTML), "bytes")
