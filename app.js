const moduleResults = {};

async function refreshTrustScore() {
  const out = document.getElementById('trustScoreOut');
  if (!out) return;
  try {
    const response = await fetch('/api/trust-score', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ results: moduleResults })
    });
    const data = await response.json();
    if (data.error) { out.innerHTML = `<p class="bad">${escapeHtml(data.error)}</p>`; return; }

    const modules = Object.entries(data.module_risks || {})
      .map(([name, risk]) => `<div class="trust-row"><span>${escapeHtml(name)}</span><b>${risk}/100 risk</b></div>`).join('');
    const reasons = (data.explanations || []).map(x => `<li>${escapeHtml(x)}</li>`).join('');
    const pending = (data.not_assessed || []).length
      ? `<p class="note">Not completed: ${data.not_assessed.map(escapeHtml).join(', ')}</p>` : '';
    const completed = (data.completed_modules || []).length
      ? `<p class="muted">Completed modules: ${data.completed_modules.map(escapeHtml).join(', ')}</p>` : '';
    const score = data.trust_score === null ? '—' : `${data.trust_score}<small>/100</small>`;
    const scoreLabel = data.trust_score === null ? 'No scoreable results yet' : escapeHtml(data.label);

    out.innerHTML = `<div class="trust-score-number">${score}</div>
      <h3>${scoreLabel}</h3>
      <p class="muted">Modules Count: ${data.completed_count} of ${data.total_modules} (${data.coverage}% completed)</p>
      ${completed}<div class="trust-rows">${modules}</div><ul>${reasons}</ul>${pending}
      <p class="note">${escapeHtml(data.notice)}</p>`;
  } catch (error) {
    out.innerHTML = '<p class="bad">Could not calculate the score. Check that the Flask server is running.</p>';
  }
}

function saveModuleResult(name, data) {
  if (!data.error) { moduleResults[name] = data; refreshTrustScore(); }
}

async function show(id, data) {
  const e = document.getElementById(id);
  if (!e) return;

  if (data.error) {
    e.innerHTML = '<p class="bad">' + escapeHtml(data.error) + '</p>';
    return;
  }

  const rows = Object.entries(data)
    .filter(([k]) => !['method', 'research_note'].includes(k))
    .map(([k, v]) => {
      const value = Array.isArray(v) ? (v.join(', ') || 'None') : v;
      return `<div><small>${escapeHtml(k.replaceAll('_', ' '))}</small><b>${escapeHtml(String(value))}</b></div>`;
    }).join('');

  e.innerHTML = `
    <div class="result">${rows}</div>
    <small>${escapeHtml(data.method?.join(' → ') || '')}</small>
    <p class="note">${escapeHtml(data.research_note || '')}</p>
  `;
}

function escapeHtml(value) {
  return value
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#039;');
}

async function runNews() {
  const text = document.getElementById('newsText').value.trim();

  if (!text) {
    show('newsOut', { error: 'Enter news text first.' });
    return;
  }

  const r = await fetch('/api/news', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text })
  });

  const data = await r.json();
  show('newsOut', data);
  saveModuleResult('news', data);
}

async function runURL() {
  const url = document.getElementById('urlInput').value.trim();

  if (!url) {
    show('urlOut', { error: 'Enter a URL first.' });
    return;
  }

  const r = await fetch('/api/url', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ url })
  });

  const data = await r.json();
  show('urlOut', data);
  saveModuleResult('url', data);
}

async function runFile(api, inputId, outputId, fieldName) {
  const input = document.getElementById(inputId);
  const file = input.files[0];

  if (!file) {
    show(outputId, { error: 'Please choose a file.' });
    return;
  }

  const formData = new FormData();
  formData.append(fieldName, file);

  const r = await fetch(api, {
    method: 'POST',
    body: formData
  });

  const data = await r.json();
  show(outputId, data);
  const moduleName = fieldName === 'logo' ? 'logo' : fieldName === 'qr' ? 'qr' : 'product';
  saveModuleResult(moduleName, data);
}
