const history = [];
const maxPoints = 40;

function pct(value) {
  return `${Math.round(value * 100)}%`;
}

function drawTrend() {
  const canvas = document.getElementById("trend");
  const ctx = canvas.getContext("2d");
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.strokeStyle = "rgba(255,255,255,0.12)";
  ctx.lineWidth = 1;
  for (let y = 40; y < canvas.height; y += 40) {
    ctx.beginPath();
    ctx.moveTo(0, y);
    ctx.lineTo(canvas.width, y);
    ctx.stroke();
  }
  drawLine(ctx, "cpu", "#60f0b2");
  drawLine(ctx, "memory", "#4bb2ff");
  drawLine(ctx, "disk", "#ffd166");
}

function drawLine(ctx, key, color) {
  if (history.length < 2) return;
  ctx.strokeStyle = color;
  ctx.lineWidth = 3;
  ctx.beginPath();
  history.forEach((point, index) => {
    const x = (index / (maxPoints - 1)) * ctx.canvas.width;
    const y = ctx.canvas.height - point[key] * ctx.canvas.height;
    if (index === 0) ctx.moveTo(x, y);
    else ctx.lineTo(x, y);
  });
  ctx.stroke();
}

async function refresh() {
  const response = await fetch("/api/snapshot", { cache: "no-store" });
  const data = await response.json();
  const snapshot = data.snapshot;
  document.getElementById("risk").textContent = data.risk.toUpperCase();
  document.getElementById("cpu").textContent = pct(snapshot.cpu_load_ratio);
  document.getElementById("memory").textContent = pct(snapshot.memory_pressure_ratio);
  document.getElementById("disk").textContent = pct(snapshot.disk_usage_ratio);

  history.push({
    cpu: Math.min(snapshot.cpu_load_ratio, 1),
    memory: snapshot.memory_pressure_ratio,
    disk: snapshot.disk_usage_ratio,
  });
  if (history.length > maxPoints) history.shift();
  drawTrend();

  document.getElementById("findings").innerHTML = data.findings
    .map(
      (finding) => `
        <div class="finding ${finding.severity}">
          <h3>${finding.title}</h3>
          <p>${finding.detail}</p>
          <p><strong>Next:</strong> ${finding.recommendation}</p>
        </div>
      `,
    )
    .join("");
}

refresh();
setInterval(refresh, 2500);
