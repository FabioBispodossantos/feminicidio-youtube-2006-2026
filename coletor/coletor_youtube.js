/*
 * Coletor de resultados de busca do YouTube (executado no console do navegador)
 * ---------------------------------------------------------------------------
 * Não usa API nem chave de acesso: lê apenas o que a página de resultados
 * exibe (título, canal, visualizações, data relativa, duração e link).
 *
 * Como usar:
 *   1. Abra https://www.youtube.com em um navegador desktop.
 *   2. Abra o console (F12 > Console), cole este arquivo inteiro e pressione Enter.
 *   3. Rode:  await coletar(TERMOS)        (TERMOS está em termos_de_busca.json)
 *   4. Ao final, rode:  baixarColeta()     para salvar coleta_bruta.json
 *   5. Gere a base:  python scripts/montar_base.py dados/coleta_bruta.json
 *
 * A coleta fica salva no localStorage do youtube.com; pode ser interrompida
 * e retomada sem perder o que já foi coletado.
 */
const espera = (ms) => new Promise((r) => setTimeout(r, ms));

function lerResultados(termo) {
  const base = JSON.parse(localStorage.__fem || "{}");
  let novos = 0;
  document.querySelectorAll("ytd-search ytd-video-renderer").forEach((el) => {
    const a = el.querySelector("a#thumbnail");
    if (!a || !a.href) return;
    const id = new URL(a.href).searchParams.get("v");
    if (!id || base[id]) return;
    const meta = [...el.querySelectorAll("#metadata-line span")].map((s) => s.textContent.trim());
    base[id] = {
      t: el.querySelector("#video-title")?.textContent.trim() || "",
      c: el.querySelector("ytd-channel-name #text")?.textContent.trim() || "",
      v: meta[0] || "",
      p: meta[1] || "",
      du: el.querySelector("#time-status #text, badge-shape")?.textContent.trim() || "",
      ds: el.querySelector(".metadata-snippet-text, #description-text")?.textContent.trim() || "",
      q: termo,
    };
    novos++;
  });
  localStorage.__fem = JSON.stringify(base);
  return novos;
}

function buscar(termo) {
  // navegação interna do próprio YouTube (sem recarregar a página)
  document.querySelector("ytd-app").dispatchEvent(
    new CustomEvent("yt-navigate", {
      bubbles: true,
      composed: true,
      detail: {
        endpoint: {
          commandMetadata: {
            webCommandMetadata: {
              url: "/results?search_query=" + encodeURIComponent(termo).replace(/%20/g, "+"),
              webPageType: "WEB_PAGE_TYPE_SEARCH",
              rootVe: 4724,
            },
          },
          searchEndpoint: { query: termo },
        },
      },
    })
  );
}

async function coletar(termos, { rolagens = 1, pausa = 3000 } = {}) {
  for (const termo of termos) {
    buscar(termo);
    await espera(pausa);
    for (let i = 0; i < rolagens; i++) {
      window.scrollTo(0, document.documentElement.scrollHeight);
      await espera(pausa);
    }
    const n = lerResultados(termo);
    console.log(`${termo}: +${n} (total ${Object.keys(JSON.parse(localStorage.__fem)).length})`);
    window.scrollTo(0, 0);
  }
}

function baixarColeta() {
  const d = JSON.parse(localStorage.__fem || "{}");
  const qs = [...new Set(Object.values(d).map((v) => v.q))];
  const rows = Object.entries(d).map(([id, v]) => [id, v.t, v.c, v.v, v.p, v.du, qs.indexOf(v.q), v.ds]);
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([JSON.stringify({ qs, rows })], { type: "application/json" }));
  a.download = "coleta_bruta.json";
  a.click();
}
