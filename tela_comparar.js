/* ---- Por instituição: panorama de um banco e confronto entre bancos ---------
   Confronto não é pôr dois lado a lado: é dizer onde diferem, quem tem o que o
   outro não tem, e quanto dessa diferença se sustenta. Uma linha só entra na
   conta da diferença quando as páginas dos dois lados foram lidas. Se um lado é
   dívida de captura, a linha vai para "não dá para comparar" e não conta para
   ninguém — senão o banco que lemos melhor ganharia por termos lido melhor. */
(function(){
var C=window.COMP; if(!C) return;
function $(i){return document.getElementById(i);}
function esc(s){return String(s==null?"":s).replace(/[&<>"']/g,function(c){
  return {"&":"&amp;","<":"&lt;",">":"&gt;","\"":"&quot;","'":"&#39;"}[c];});}
var MAX=4, sel=[], prod="geral", filtro="", so="tudo";
var INST=C.instituicoes, byK={}; INST.forEach(function(i){byK[i.chave]=i;});
var MEC={}; C.mecanismos.forEach(function(m){MEC[m.id]=m;});

function pos(v){return v==null?"":Math.round(v*100)+"%";}

/* o estado de uma célula, e por que ela está vazia quando está */
function celula(inst,pid,mid){
  var pr=inst.produtos[pid];
  if(!pr) return {cls:"de",txt:"?",t:"Produto não mapeado para esta instituição no dado regulado"};
  if(pr.mec[mid]) return {cls:"sim",txt:"✓",t:"Declarado na página oficial"};
  if(pr.estado==="lida") return {cls:"nao",txt:"–",t:"Página lida: não menciona este mecanismo. Não é prova de que o banco não ofereça."};
  if(pr.estado==="url_falhou") return {cls:"dn",txt:"?",t:(pr.falha?pr.falha.motivo:"página não capturada")+" — dívida do projeto"};
  return {cls:"de",txt:"?",t:"Sem endereço no dado regulado — dívida do emissor"};
}

/* classifica a linha: é diferença, é empate, ou não dá para comparar */
function classifica(mid){
  var dec=[], lidos=[], dev=[];
  sel.forEach(function(k){
    var pr=byK[k].produtos[prod];
    if(!pr||pr.estado!=="lida"){dev.push(k);return;}
    lidos.push(k);
    if(pr.mec[mid]) dec.push(k);
  });
  var tipo = lidos.length<2 ? "inc"
           : dec.length===lidos.length ? "uni"
           : dec.length===0 ? "zero" : "dif";
  return {dec:dec, lidos:lidos, dev:dev, tipo:tipo};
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

/* ---- o placar: o que a comparação concluiu, antes da tabela ---------------- */
function placar(linhas){
  var conta={dif:0,uni:0,zero:0,inc:0};
  linhas.forEach(function(l){conta[l.c.tipo]++;});
  var porBanco={};
  sel.forEach(function(k){porBanco[k]={tem:0,base:0};});
  linhas.forEach(function(l){
    if(l.c.tipo==="inc") return;
    l.c.lidos.forEach(function(k){porBanco[k].base++;});
    l.c.dec.forEach(function(k){porBanco[k].tem++;});
  });

  var cards=sel.map(function(k){
    var b=porBanco[k], pr=byK[k].produtos[prod];
    var pc=pr&&pr.preco_posicao!=null?pr.preco_posicao:null;
    return '<div class="pl-card"><b>'+esc(byK[k].curto)+'</b>'+
      '<span class="n">'+b.tem+'<i>de '+b.base+' comparáveis</i></span>'+
      '<span class="pz">'+(pc!=null?'preço na posição '+pos(pc):'sem preço publicado')+'</span></div>';
  }).join("");

  /* veredito em uma frase, e só do que se sustenta */
  var frase;
  if(!conta.dif&&!conta.uni){
    frase="Nada a comparar aqui: nenhuma das páginas lidas declara mecanismo deste produto.";
  }else{
    var ord=sel.slice().sort(function(a,b){return porBanco[b].tem-porBanco[a].tem;});
    var top=byK[ord[0]].curto, n0=porBanco[ord[0]].tem, n1=porBanco[ord[1]]?porBanco[ord[1]].tem:null;
    frase = (n1!=null&&n0===n1)
      ? "Empate em mecanismo declarado: "+n0+" para cada lado."
      : esc(top)+" declara mais mecanismo que os demais aqui ("+n0+(n1!=null?" contra "+n1:"")+").";
    var sep = conta.dif===0 ? "Nenhuma linha separa os lados"
            : conta.dif===1 ? "1 linha separa os lados"
            : conta.dif+" linhas separam os lados";
    var com = conta.uni===0 ? "nenhuma é comum"
            : conta.uni===1 ? "1 é comum"
            : conta.uni+" são comuns";
    frase+=" "+sep+", "+com+".";
  }
  /* o preço entra no veredito, porque mecanismo sem preço não decide nada */
  var comPreco=sel.filter(function(k){var p=byK[k].produtos[prod];return p&&p.preco_posicao!=null;});
  if(comPreco.length>1){
    var barato=comPreco.slice().sort(function(a,b){
      return byK[a].produtos[prod].preco_posicao-byK[b].produtos[prod].preco_posicao;})[0];
    frase+=" No preço, "+esc(byK[barato].curto)+" está melhor colocado ("+
      pos(byK[barato].produtos[prod].preco_posicao)+" do mercado).";
  }
  var aviso = conta.inc
    ? '<p class="pl-aviso">'+conta.inc+' mecanismo'+(conta.inc===1?'':'s')+
      ' ficaram fora da conta: de um dos lados a página não foi capturada, e diferença medida contra página não lida seria diferença inventada.</p>'
    : '';
  return '<div class="placar"><div class="pl-cards">'+cards+'</div>'+
    '<p class="pl-frase">'+frase+'</p>'+aviso+'</div>';
}

var GRUPO=[
  ["dif",  "Onde diferem", "Um lado declara e o outro não, com as duas páginas lidas. É aqui que a escolha muda."],
  ["uni",  "Os dois lados declaram", "Mecanismo comum: não desempata, mas confirma que o produto tem."],
  ["zero", "Nenhum declara, e lemos os dois", "Lacuna de mercado ou silêncio das páginas — não é diferencial de ninguém."],
  ["inc",  "Não dá para comparar", "Falta página de pelo menos um lado. Fica fora do placar."]
];

function confronto(){
  var mecs=C.mecanismos.filter(function(m){return m.produtos.indexOf(prod)>=0;});
  if(!mecs.length) return '<p class="vazio">o catálogo não tem mecanismo aplicável a '+esc(C.produtos[prod])+'</p>';
  if(sel.length<2) return panorama();

  var linhas=mecs.map(function(m){return {m:m, c:classifica(m.id)};});
  var h=placar(linhas);

  h+='<div class="chips filtros" id="cmp-so">'+
    [["tudo","Tudo"],["dif","Só onde diferem"],["comp","Só o que dá para comparar"]].map(function(f){
      return '<button type="button" data-s="'+f[0]+'" aria-pressed="'+(so===f[0])+'">'+f[1]+'</button>';
    }).join("")+'</div>';

  var mostra=linhas.filter(function(l){
    return so==="tudo" ? true : so==="dif" ? l.c.tipo==="dif" : l.c.tipo!=="inc";
  });
  if(!mostra.length) return h+'<p class="vazio">nenhuma linha neste filtro</p>';

  h+='<div class="scroll"><table class="mx"><thead><tr><th class="m">Mecanismo</th>'+
    sel.map(function(k){return '<th class="b">'+esc(byK[k].curto)+'</th>';}).join("")+
    '</tr></thead><tbody>';
  h+='<tr class="famrow"><td>Preço · posição no mercado</td>'+sel.map(function(k){
    var pr=byK[k].produtos[prod];
    return '<td class="c">'+(pr&&pr.preco_posicao!=null?pos(pr.preco_posicao):"—")+'</td>';
  }).join("")+'</tr>';

  GRUPO.forEach(function(g){
    var ls=mostra.filter(function(l){return l.c.tipo===g[0];});
    if(!ls.length) return;
    h+='<tr class="grow '+g[0]+'"><td colspan="'+(sel.length+1)+'"><b>'+esc(g[1])+'</b> <span>'+
      ls.length+' · '+esc(g[2])+'</span></td></tr>';
    ls.forEach(function(l){
      h+='<tr class="r-'+l.c.tipo+'"><td class="m">'+esc(l.m.rotulo)+
        '<code>'+esc(l.m.familia_rotulo)+'</code></td>'+
        sel.map(function(k){
          var c=celula(byK[k],prod,l.m.id);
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
$("cmp-saida").addEventListener("click",function(e){
  var b=e.target.closest("button[data-s]"); if(!b) return;
  so=b.getAttribute("data-s"); render();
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
