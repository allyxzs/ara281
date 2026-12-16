"""Página do ARA 281: mural índigo com lima, dúvidas em cartões."""
from __future__ import annotations

PAGINA = """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 281 · Alunos Conectados</title>
<style>
*{box-sizing:border-box}body{margin:0;font-family:system-ui,sans-serif;color:#f4f2ff;
background:radial-gradient(900px 500px at 85% -10%,#4338ca55,transparent),
radial-gradient(700px 420px at -10% 110%,#65a30d33,transparent),#171233}
main{max-width:1120px;margin:0 auto;padding:28px 20px 48px}
.pilulas{display:flex;gap:8px;flex-wrap:wrap}.pilula{padding:7px 14px;border-radius:999px;
border:1px solid #ffffff2b;background:#ffffff12;font-size:13px}
.pilula.ativa{background:#b6f09c;color:#1a2e05;font-weight:700;border-color:transparent}
h1{font-size:42px;margin:14px 0 4px;letter-spacing:-.02em}h1 em{color:#b6f09c;font-style:normal}
.sub{color:#a5a0d8;margin:0 0 22px}
.numeros{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:14px}
.num{background:linear-gradient(150deg,#ffffff1c,#ffffff08);border:1px solid #ffffff24;
border-radius:22px;padding:18px;backdrop-filter:blur(8px)}
.num b{font-size:40px;display:block;line-height:1}.num span{color:#a5a0d8;font-size:13px}
.num.destaque b{color:#b6f09c}
h2{margin:30px 0 12px;font-size:20px}
.mural{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:14px}
.cartao{background:#221a4d;border:1px solid #ffffff1f;border-radius:20px;padding:16px;
transform:rotate(-.4deg)}.cartao:nth-child(even){transform:rotate(.5deg)}
.cartao .tema{color:#b6f09c;font-size:12px;font-weight:700;text-transform:uppercase;letter-spacing:.08em}
.cartao p{margin:8px 0;font-size:16px;line-height:1.35}
.cartao small{color:#a5a0d8}.urg{float:right;background:#f43f5e;color:#fff;border-radius:999px;
padding:2px 9px;font-size:12px;font-weight:700}
.proj{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:14px}
.barra{height:10px;background:#ffffff1a;border-radius:99px;overflow:hidden;margin:10px 0 6px}
.barra i{display:block;height:100%;background:linear-gradient(90deg,#818cf8,#b6f09c);border-radius:99px}
textarea{width:100%;min-height:130px;border-radius:16px;border:1px solid #ffffff2b;
background:#100b28;color:#f4f2ff;padding:14px;font-family:ui-monospace,monospace}
button{background:#b6f09c;color:#1a2e05;border:0;border-radius:999px;padding:11px 22px;
font-weight:700;cursor:pointer;margin-top:10px}
pre{white-space:pre-wrap;background:#100b28;border-radius:16px;padding:16px;color:#d9f99d}
footer{color:#a5a0d8;font-size:13px;margin-top:34px}
</style></head><body><main>
<nav class="pilulas"><span class="pilula ativa">Mural de dúvidas</span>
<span class="pilula">Projetos</span><span class="pilula">Turmas</span>
<span class="pilula">127.0.0.1:2810 · local</span></nav>
<h1>Alunos <em>Conectados</em></h1>
<p class="sub">Turmas, dúvidas e projetos entre estudantes — sem sair da sua máquina.</p>
<section class="numeros" id="numeros"></section>
<h2>📌 Responder primeiro</h2><section class="mural" id="mural"></section>
<h2>🚀 Projetos das turmas</h2><section class="proj" id="projetos"></section>
<h2>Analisar o seu mural (JSON)</h2>
<textarea id="entrada" aria-label="JSON do mural"></textarea>
<button id="analisar">Analisar mural</button>
<pre id="saida">Carregando a demo…</pre>
<footer>ARA 281 · dados fictícios na demo · nenhum dado sai de 127.0.0.1</footer>
</main><script>
const esc=s=>String(s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
function desenha(a){
 const r=a.resumo;
 numeros.innerHTML=[[r.alunos,"alunos em "+r.turmas+" turmas",""],
  [r.abertas,"dúvidas abertas","destaque"],[r.sem_resposta,"sem resposta",""],
  [r.taxa_resolucao_pct+"%","taxa de resolução","destaque"],
  [r.projetos_em_risco,"projetos em risco",""]].map(
  n=>`<div class="num ${n[2]}"><b>${n[0]}</b><span>${n[1]}</span></div>`).join("");
 mural.innerHTML=a.prioridades.map(d=>`<article class="cartao">
  <span class="urg">urgência ${d.urgencia}</span><span class="tema">${esc(d.tema)}</span>
  <p>${esc(d.titulo)}</p><small>${esc(d.turma)} · perguntou ${esc(d.autor)}</small></article>`).join("")
  ||"<p>Mural em dia 🎉</p>";
 projetos.innerHTML=a.projetos.map(p=>`<article class="cartao"><span class="tema">${esc(p.turma)}</span>
  <p>${esc(p.nome)}</p><div class="barra"><i style="width:${p.progresso}%"></i></div>
  <small>${p.progresso}% · prazo em ${p.prazo_dias}d · risco ${esc(p.risco)} · ${p.membros} membros</small></article>`).join("");
}
fetch("/api/demo").then(r=>r.json()).then(a=>{desenha(a);
 saida.textContent="Demo carregada. Cole o JSON da sua turma e clique em Analisar.";});
analisar.onclick=async()=>{try{
 const r=await fetch("/api/analisar",{method:"POST",headers:{"Content-Type":"application/json"},
  body:entrada.value||"{}"});const a=await r.json();
 if(!r.ok)throw new Error(a.erro||r.status);desenha(a);
 saida.textContent=JSON.stringify(a.resumo,null,2);
}catch(e){saida.textContent="Erro: "+e.message;}};
</script></body></html>
"""
