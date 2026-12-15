"""Página do ARA 595: mesa de madeira com vela, incenso e diário aberto.

Sem CDN, sem fontes externas — CSS/JS embutidos, dados via /api/demo e
/api/analisar no próprio servidor local.
"""

PAGINA = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 595 · Esoterismo &amp; Bem-estar</title>
<style>
  * { box-sizing: border-box; }
  body {
    margin: 0; min-height: 100vh; color: #3d2a18;
    font-family: Georgia, "Times New Roman", serif;
    /* tampo da mesa: tábuas de madeira com veios */
    background:
      repeating-linear-gradient(90deg, rgba(0,0,0,.16) 0 2px, transparent 2px 148px),
      repeating-linear-gradient(0deg, rgba(255,220,170,.05) 0 3px, transparent 3px 9px),
      linear-gradient(180deg, #7a5230, #6b4526 55%, #5d3b20);
    padding: 26px 16px 40px;
  }
  header { text-align: center; color: #f3e3c2; text-shadow: 0 1px 2px rgba(0,0,0,.5); }
  header h1 { margin: 0; font-size: 30px; letter-spacing: .04em; font-weight: normal; }
  header p { margin: 6px 0 0; font-style: italic; color: #e4cda1; }
  .mesa {
    max-width: 1080px; margin: 22px auto 0; display: grid;
    grid-template-columns: 150px 1fr 130px; gap: 18px; align-items: end;
  }
  /* ---- vela ---- */
  .vela-wrap { text-align: center; padding-bottom: 8px; }
  .halo {
    width: 130px; height: 130px; margin: 0 auto -78px; border-radius: 50%;
    background: radial-gradient(circle, rgba(255,190,90,.55), rgba(255,170,60,0) 68%);
    animation: respirar 3.2s ease-in-out infinite;
  }
  @keyframes respirar { 0%,100% { transform: scale(1); opacity:.85 } 50% { transform: scale(1.12); opacity:1 } }
  .chama {
    width: 22px; height: 44px; margin: 0 auto; position: relative; z-index: 2;
    background: radial-gradient(ellipse at 50% 78%, #fff6d8 0 22%, #ffc94d 45%, #e07b24 78%, rgba(224,123,36,0) 100%);
    border-radius: 50% 50% 50% 50% / 62% 62% 38% 38%;
    transform-origin: 50% 100%; animation: tremular 1.6s ease-in-out infinite;
  }
  @keyframes tremular {
    0%,100% { transform: rotate(-2.5deg) scaleY(1) }
    30% { transform: rotate(2deg) scaleY(1.07) }
    60% { transform: rotate(-1deg) scaleY(.95) }
  }
  .pavio { width: 3px; height: 9px; background: #2c1c0e; margin: -3px auto 0; }
  .cera {
    width: 74px; height: 150px; margin: 0 auto; position: relative;
    background: linear-gradient(90deg, #e8d9b8, #fbf3dd 38%, #e2cfa6 78%, #cbb27f);
    border-radius: 8px 8px 5px 5px; box-shadow: inset 0 10px 14px rgba(255,190,90,.55), 0 8px 14px rgba(0,0,0,.4);
  }
  .cera::before { /* cera escorrendo */
    content: ""; position: absolute; left: 9px; top: 0; width: 11px; height: 52px;
    background: #f6ecd2; border-radius: 0 0 8px 8px;
  }
  .cera::after {
    content: ""; position: absolute; right: 12px; top: 0; width: 8px; height: 34px;
    background: #f1e2c2; border-radius: 0 0 7px 7px;
  }
  .pires {
    width: 118px; height: 16px; margin: -4px auto 0; border-radius: 50%;
    background: radial-gradient(ellipse, #9a6a3e, #6e4a28 72%);
    box-shadow: 0 6px 10px rgba(0,0,0,.45);
  }
  .legenda { color: #e4cda1; font-style: italic; font-size: 13px; margin-top: 10px; }
  /* ---- incenso ---- */
  .incenso-wrap { text-align: center; padding-bottom: 8px; }
  .fumaca { display: block; margin: 0 auto; overflow: visible; }
  .fumaca path {
    fill: none; stroke: rgba(240,235,225,.75); stroke-width: 3.5;
    stroke-linecap: round; stroke-dasharray: 6 9;
    animation: subir 5s linear infinite;
  }
  .fumaca path:nth-child(2) { stroke-width: 2.5; opacity: .6; animation-duration: 7s; }
  @keyframes subir { from { stroke-dashoffset: 0 } to { stroke-dashoffset: -150 } }
  .vareta {
    width: 4px; height: 150px; margin: -6px auto 0; transform: rotate(14deg);
    transform-origin: bottom center;
    background: linear-gradient(180deg, #d84f26 0 12px, #8a4a2a 12px 62%, #c9a06a 62%);
    border-radius: 2px;
  }
  .brasa { width: 9px; height: 9px; border-radius: 50%; background: #ff7a33;
           box-shadow: 0 0 12px 4px rgba(255,110,40,.65); margin: 0 auto; position: relative; left: 19px; }
  .incensario {
    width: 104px; height: 30px; margin: 2px auto 0;
    background: linear-gradient(180deg, #a9743f, #7c5228);
    border-radius: 6px 6px 44px 44px; box-shadow: 0 7px 12px rgba(0,0,0,.45);
    color: #f3e3c2; font-size: 11px; letter-spacing: .22em; padding-top: 7px;
  }
  /* ---- caderno aberto ---- */
  .caderno {
    display: grid; grid-template-columns: 1fr 1fr; position: relative;
    background: #5d3b20; padding: 10px; border-radius: 6px 14px 14px 6px;
    box-shadow: 0 18px 34px rgba(0,0,0,.5);
  }
  .pagina {
    min-height: 470px; padding: 22px 26px 18px;
    background:
      repeating-linear-gradient(180deg, transparent 0 27px, rgba(140,110,70,.28) 27px 28px),
      linear-gradient(90deg, rgba(120,85,45,.20), transparent 14%),
      #f8efdb;
    line-height: 28px; font-size: 15px;
  }
  .pagina.esq { border-radius: 4px 0 0 4px; box-shadow: inset -22px 0 26px -18px rgba(90,60,30,.55); }
  .pagina.dir { border-radius: 0 4px 4px 0; box-shadow: inset 22px 0 26px -18px rgba(90,60,30,.55);
                background:
      repeating-linear-gradient(180deg, transparent 0 27px, rgba(140,110,70,.28) 27px 28px),
      linear-gradient(-90deg, rgba(120,85,45,.20), transparent 14%),
      #f6ead2; }
  .pagina h2 { margin: 0 0 4px; font-size: 19px; font-weight: normal; color: #6e3f1d;
               border-bottom: 1px solid #b3542e; line-height: 27px; }
  .entrada { margin: 6px 0 12px; }
  .entrada b { color: #8a4a1f; font-weight: normal; font-variant: small-caps; letter-spacing: .05em; }
  .entrada .data { color: #9a7a52; font-size: 13px; }
  .entrada p { margin: 0; }
  .temas { font-size: 13px; color: #7a6a2f; font-style: italic; }
  .numero { font-size: 30px; color: #b3542e; line-height: 28px; }
  table { width: 100%; border-collapse: collapse; line-height: 26px; }
  td:last-child { text-align: right; }
  .barra { height: 9px; background: rgba(140,110,70,.25); border-radius: 5px; margin: 4px 0 8px; }
  .barra i { display: block; height: 100%; border-radius: 5px; background: #b3542e; }
  .semana { display: flex; gap: 6px; align-items: flex-end; height: 74px; margin-top: 6px; }
  .semana div { flex: 1; text-align: center; font-size: 11px; color: #7a5c3e; line-height: 15px; }
  .semana i { display: block; margin: 0 auto 3px; width: 62%; background: #7a6a2f; border-radius: 3px 3px 0 0; }
  /* ---- bilhete de registro + ressalva ---- */
  .bilhete {
    max-width: 1080px; margin: 20px auto 0; background: #f3e6c8; color: #4a3220;
    border-radius: 3px; padding: 14px 18px; box-shadow: 0 8px 18px rgba(0,0,0,.4);
    transform: rotate(-.4deg); display: flex; flex-wrap: wrap; gap: 10px; align-items: end;
  }
  .bilhete label { font-size: 13px; font-style: italic; display: grid; gap: 3px; }
  .bilhete input, .bilhete select {
    font: inherit; font-size: 14px; padding: 5px 8px; color: #3d2a18;
    background: #fdf8ea; border: 1px solid #b99b6b; border-radius: 3px;
  }
  .bilhete button {
    font: inherit; cursor: pointer; padding: 6px 16px; border-radius: 3px;
    background: #b3542e; color: #fdf3e0; border: 1px solid #8a3f20;
  }
  .bilhete button:hover { background: #9c4725; }
  .ressalva {
    max-width: 1080px; margin: 16px auto 0; color: #e9d6ae; font-style: italic;
    font-size: 13.5px; text-align: center; line-height: 1.55;
  }
  @media (max-width: 820px) {
    .mesa { grid-template-columns: 1fr; }
    .caderno { grid-template-columns: 1fr; }
    .vela-wrap, .incenso-wrap { display: none; }
  }
</style>
</head>
<body>
<header>
  <h1>ARA 595 · Esoterismo &amp; Bem-estar</h1>
  <p>rituais, autoconhecimento e práticas de bem-estar — na sua mesa, só para você</p>
</header>

<div class="mesa">
  <div class="vela-wrap" aria-hidden="true">
    <div class="halo"></div><div class="chama"></div><div class="pavio"></div>
    <div class="cera"></div><div class="pires"></div>
    <div class="legenda">a vela marca<br>o começo da pausa</div>
  </div>

  <main class="caderno">
    <section class="pagina esq">
      <h2>Diário de reflexões</h2>
      <div id="diario">abrindo o caderno…</div>
    </section>
    <section class="pagina dir">
      <h2>Rotina da semana</h2>
      <div id="rotina">contando os dias…</div>
    </section>
  </main>

  <div class="incenso-wrap" aria-hidden="true">
    <svg class="fumaca" width="90" height="190" viewBox="0 0 90 190">
      <path d="M48 188 C 30 150, 66 128, 46 94 C 28 64, 60 44, 44 8"/>
      <path d="M56 188 C 44 156, 72 136, 56 104 C 42 76, 66 52, 54 18"/>
    </svg>
    <div class="brasa"></div><div class="vareta"></div>
    <div class="incensario">INCENSO</div>
    <div class="legenda">a fumaça sobe,<br>o registro fica</div>
  </div>
</div>

<form class="bilhete" id="registro">
  <label>prática
    <select id="tipo">
      <option>meditação</option><option>respiração</option>
      <option>alongamento</option><option>ritual da manhã</option>
      <option>leitura contemplativa</option>
    </select></label>
  <label>duração (min) <input id="duracao" type="number" min="1" max="1440" value="15"></label>
  <label>data <input id="data" type="date" value="2026-12-15"></label>
  <button type="submit">registrar no caderno</button>
  <span id="aviso" role="status"></span>
</form>

<p class="ressalva">Ressalva honesta: sem promessa de efeito — esotérico, terapêutico ou de
saúde. Este agente só organiza seus registros de práticas e reflexões, 100% local
(127.0.0.1:5950), e <strong>não substitui cuidado de saúde nem acompanhamento
profissional</strong>. Se algo pesa, procure uma pessoa profissional de confiança.</p>

<script>
let dados = null;
const esc = s => String(s).replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));

function desenhar(a) {
  const d = a.diario, r = a.rotina, p = a.praticas;
  document.getElementById("diario").innerHTML =
    d.entradas.slice().reverse().map(e =>
      `<div class="entrada"><span class="data">${esc(e.data)}</span>
       <b>${esc(e.titulo || "sem título")}</b><p>${esc(e.texto)}</p>
       <span class="temas">${e.temas.map(t => "#" + esc(t)).join(" ")}</span></div>`).join("")
    + `<p class="temas">${d.total_entradas} entradas · ${d.total_palavras} palavras ·
       temas: ${d.temas.map(t => esc(t.tema) + " (" + t.entradas + ")").join(", ")}</p>`;
  const maxDia = Math.max(...r.por_dia.map(x => x.minutos), 1);
  document.getElementById("rotina").innerHTML = `
    <p><span class="numero">${r.sequencia.atual_dias}</span> dias seguidos de prática
       (maior sequência: ${r.sequencia.maior_dias})</p>
    <p>Últimos 7 dias: <b>${r.dias_ativos_7d}</b> dias ativos de meta ${r.meta_semanal_dias}
       — ${r.meta_percentual}% ${r.meta_atingida ? "· meta atingida ✓" : ""}<br>
       ${r.sessoes_7d} sessões · ${r.minutos_7d} minutos na semana</p>
    <div class="semana">${r.por_dia.map(x =>
      `<div><i style="height:${Math.max(4, 52 * x.minutos / maxDia)}px"></i>${esc(x.data.slice(5))}<br>${x.minutos}min</div>`).join("")}</div>
    <p>Equilíbrio entre práticas: <b>${r.equilibrio.indice}/100</b>
       (dominante: ${esc(r.equilibrio.dominante || "—")})</p>
    <div class="barra"><i style="width:${r.equilibrio.indice}%"></i></div>
    <table>${p.por_tipo.map(t =>
      `<tr><td>${esc(t.tipo)}</td><td>${t.sessoes}×</td><td>${t.minutos} min · ${t.percentual_minutos}%</td></tr>`).join("")}</table>
    <p class="temas">total: ${p.total_sessoes} sessões · ${p.total_minutos} min ·
       média ${p.media_min_por_sessao} min/sessão · referência ${esc(a.referencia)}</p>`;
}

fetch("/api/demo").then(r => r.json()).then(a => { dados = a.dados; desenhar(a); });

document.getElementById("registro").addEventListener("submit", ev => {
  ev.preventDefault();
  if (!dados) return;
  dados.praticas.push({
    tipo: document.getElementById("tipo").value,
    duracao_min: Number(document.getElementById("duracao").value),
    data: document.getElementById("data").value });
  fetch("/api/analisar", { method: "POST", headers: {"Content-Type": "application/json"},
    body: JSON.stringify(dados) })
    .then(r => r.json())
    .then(a => {
      if (a.erro) { document.getElementById("aviso").textContent = "erro: " + a.erro; return; }
      document.getElementById("aviso").textContent = "registrado ✓ (só nesta sessão local)";
      desenhar(a);
    });
});
</script>
</body>
</html>
"""
