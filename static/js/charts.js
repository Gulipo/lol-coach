document.addEventListener("DOMContentLoaded", () => {
  initTabs();
  initGauges();
  initRadar();
});

function initTabs() {
  const buttons = document.querySelectorAll(".tab-btn");
  const panels = document.querySelectorAll(".tab-panel");
  buttons.forEach((btn) => {
    btn.addEventListener("click", () => {
      buttons.forEach((b) => b.classList.remove("is-active"));
      panels.forEach((p) => p.classList.remove("is-active"));
      btn.classList.add("is-active");
      const panel = document.querySelector(`.tab-panel[data-panel="${btn.dataset.tab}"]`);
      if (panel) panel.classList.add("is-active");
    });
  });
}

// Jauges en anneau (façon DPM.lol). Remplissage = gauge_pct calculé côté
// serveur à partir du z-score vs MA moyenne perso (voir web/comparison.py).
// Pas de donnée -> anneau gris uni "N/A", pas d'implication bon/mauvais :
// la couleur indique juste la direction (au-dessus / en-dessous de ma moyenne).
function initGauges() {
  const trackColor = "#2a2a33";
  const colors = { above: "#f2a03d", below: "#4fb0ff", equal: "#7c5cff" };

  document.querySelectorAll(".gauge-canvas").forEach((canvas) => {
    const pctRaw = canvas.dataset.gaugePct;
    const direction = canvas.dataset.direction || "none";
    const hasData = pctRaw !== "" && pctRaw !== undefined;
    const pct = hasData ? parseFloat(pctRaw) : 0;
    const fillColor = hasData ? colors[direction] || colors.equal : trackColor;

    new Chart(canvas, {
      type: "doughnut",
      data: {
        datasets: [
          {
            data: hasData ? [pct, 100 - pct] : [1],
            backgroundColor: hasData ? [fillColor, trackColor] : [trackColor],
            borderWidth: 0,
          },
        ],
      },
      options: {
        cutout: "72%",
        rotation: -90,
        circumference: 360,
        plugins: { legend: { display: false }, tooltip: { enabled: false } },
        animation: { duration: 400 },
      },
    });
  });
}

// Radar de l'onglet Overview : un axe par catégorie, score 0-100 = intensité
// moyenne de l'écart à ma moyenne perso dans cette catégorie (magnitude
// seulement, voir web/comparison.py::category_score).
function initRadar() {
  const canvas = document.getElementById("radar-chart");
  if (!canvas) return;

  const labels = JSON.parse(canvas.dataset.labels || "[]");
  const scores = JSON.parse(canvas.dataset.scores || "[]");

  new Chart(canvas, {
    type: "radar",
    data: {
      labels,
      datasets: [
        {
          label: "Écart à ma moyenne",
          data: scores,
          backgroundColor: "rgba(124, 92, 255, 0.25)",
          borderColor: "#7c5cff",
          pointBackgroundColor: "#7c5cff",
        },
      ],
    },
    options: {
      scales: {
        r: {
          min: 0,
          max: 100,
          ticks: { display: false, stepSize: 25 },
          grid: { color: "#2a2a33" },
          angleLines: { color: "#2a2a33" },
          pointLabels: { color: "#ececef", font: { size: 12 } },
        },
      },
      plugins: { legend: { display: false } },
    },
  });
}
