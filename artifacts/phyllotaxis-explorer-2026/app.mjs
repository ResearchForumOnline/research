// SPDX-License-Identifier: MIT
import { calculatePattern, compareCsv, goldenAngle } from './model.mjs';

const form = document.getElementById('controls');
const angle = document.getElementById('angle');
const count = document.getElementById('count');
const feedback = document.getElementById('feedback');
const download = document.getElementById('download');
let comparison;

function draw(canvas, pattern) {
  const bounds = canvas.getBoundingClientRect();
  const displaySize = Math.max(1, Math.round(Math.min(bounds.width, bounds.height)));
  const ratio = window.devicePixelRatio || 1;
  canvas.width = Math.round(displaySize * ratio);
  canvas.height = canvas.width;
  const ctx = canvas.getContext('2d');
  ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
  const center = displaySize / 2;
  const scale = center * 0.90 / Math.sqrt(pattern.points.length - 0.5);
  const project = (p) => [center + p.x * scale, center - p.y * scale];

  ctx.strokeStyle = '#c5d1df';
  ctx.beginPath();
  ctx.arc(center, center, center * 0.90, 0, Math.PI * 2);
  ctx.stroke();

  const highlight = new Set(pattern.closestPair);
  const dotRadius = Math.max(1.4, Math.min(4.2, displaySize / Math.sqrt(pattern.points.length) / 7));
  const [start, end] = pattern.closestPair.map(i => project(pattern.points[i]));
  ctx.strokeStyle = '#a44124';
  ctx.lineWidth = 1.75;
  ctx.beginPath();
  ctx.moveTo(...start);
  ctx.lineTo(...end);
  ctx.stroke();

  pattern.points.forEach((point, i) => {
    const [x, y] = project(point);
    ctx.fillStyle = highlight.has(i) ? '#a44124' : '#1456ad';
    ctx.beginPath();
    ctx.arc(x, y, highlight.has(i) ? dotRadius + 0.75 : dotRadius, 0, Math.PI * 2);
    ctx.fill();
  });
}

function drawComparison() {
  if (!comparison) return;
  draw(document.getElementById('selected-plot'), comparison.selected);
  draw(document.getElementById('reference-plot'), comparison.reference);
}

function update() {
  const n = count.valueAsNumber;
  const degrees = angle.valueAsNumber;
  try {
    const selected = calculatePattern(n, degrees);
    const reference = calculatePattern(n, goldenAngle);
    comparison = {n, degrees, selected, reference};
    for (const [key, metric] of Object.entries({
      'selected-angle': degrees.toFixed(6),
      'selected-minimum': selected.closestDistance.toFixed(6),
      'selected-mean': selected.meanNearest.toFixed(6),
      'reference-minimum': reference.closestDistance.toFixed(6),
      'reference-mean': reference.meanNearest.toFixed(6)
    })) document.getElementById(key).textContent = metric;
    drawComparison();
    download.disabled = false;
    feedback.textContent = `Showing ${n} points at ${degrees.toFixed(6)}° alongside the golden angle.`;
  } catch (error) {
    feedback.textContent = error instanceof RangeError ? error.message : 'The comparison could not be calculated.';
    download.disabled = true;
  }
}

form.addEventListener('submit', (event) => {
  event.preventDefault();
  update();
});

for (const button of form.querySelectorAll('button[data-angle]')) {
  button.addEventListener('click', () => {
    angle.value = button.dataset.angle === 'golden' ? goldenAngle : Number(button.dataset.angle);
    update();
  });
}

download.addEventListener('click', () => {
  if (!comparison) return;
  const {n, degrees, selected, reference} = comparison;
  const file = new Blob([compareCsv(n, degrees, selected, reference)], {type: 'text/csv;charset=utf-8'});
  const url = URL.createObjectURL(file);
  const link = document.createElement('a');
  link.href = url;
  link.download = 'phyllotaxis-comparison.csv';
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1500);
});

window.addEventListener('resize', drawComparison);
update();
