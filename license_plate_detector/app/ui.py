"""
ui.py — HTML_PAGE string served by the FastAPI GET / route.
This is the complete single-page web interface.
"""

HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8"/>
  <meta name="viewport" content="width=device-width,initial-scale=1.0"/>
  <title>Parking Management System</title>
  <style>
    *,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
    body{font-family:'Segoe UI',sans-serif;background:#0f172a;color:#e2e8f0;min-height:100vh;padding:32px 16px}
    h1{font-size:1.9rem;font-weight:700;color:#f8fafc;text-align:center;margin-bottom:4px}
    .sub{text-align:center;color:#94a3b8;font-size:.9rem;margin-bottom:36px}
    .card{background:#1e293b;border:1px solid #334155;border-radius:14px;padding:28px;max-width:780px;margin:0 auto 28px}
    label{display:block;font-size:.85rem;color:#94a3b8;margin-bottom:6px}
    input[type=text],input[type=number]{width:100%;background:#0f172a;border:1px solid #475569;border-radius:8px;padding:11px 14px;color:#f1f5f9;font-size:.95rem;outline:none;transition:border-color .2s}
    input[type=text]:focus,input[type=number]:focus{border-color:#38bdf8}
    .row{display:flex;gap:12px;margin-top:16px;align-items:flex-end;flex-wrap:wrap}
    .field{flex:1;min-width:120px}
    .btn{padding:11px 24px;border:none;border-radius:8px;font-size:.95rem;font-weight:600;cursor:pointer;transition:opacity .2s;white-space:nowrap}
    .btn-primary{background:linear-gradient(135deg,#0ea5e9,#6366f1);color:#fff}
    .btn-primary:hover{opacity:.85}
    .btn-primary:disabled{opacity:.4;cursor:not-allowed}
    .hint{font-size:.78rem;color:#64748b;margin-top:6px}
    #progress-wrap{display:none;margin-top:20px}
    .prog-bar-bg{background:#0f172a;border-radius:6px;height:10px;overflow:hidden;margin-top:8px}
    .prog-bar{height:10px;border-radius:6px;background:linear-gradient(90deg,#0ea5e9,#6366f1);transition:width .3s}
    .prog-label{font-size:.82rem;color:#94a3b8;margin-top:6px;text-align:center}
    .stats{display:flex;gap:12px;flex-wrap:wrap;margin-bottom:20px}
    .stat-box{flex:1;min-width:120px;background:#0f172a;border-radius:10px;padding:14px;text-align:center}
    .stat-num{font-size:1.7rem;font-weight:700}
    .stat-lbl{font-size:.78rem;color:#64748b;margin-top:2px}
    .green{color:#22c55e} .red{color:#ef4444} .blue{color:#38bdf8}
    #results-wrap{display:none}
    h2{font-size:1.05rem;color:#f1f5f9;margin-bottom:14px}
    .plate-grid{display:flex;flex-direction:column;gap:10px}
    .plate-row{display:flex;align-items:center;gap:14px;background:#0f172a;border-radius:10px;padding:12px 16px;border-left:4px solid transparent;flex-wrap:wrap}
    .plate-row.auth{border-left-color:#22c55e}
    .plate-row.unauth{border-left-color:#ef4444}
    .crop-img{width:90px;height:36px;object-fit:cover;border-radius:5px;background:#1e293b;flex-shrink:0}
    .crop-placeholder{width:90px;height:36px;border-radius:5px;background:#1e293b;display:flex;align-items:center;justify-content:center;font-size:.7rem;color:#475569;flex-shrink:0}
    .plate-badge{font-family:'Courier New',monospace;font-size:1.25rem;font-weight:700;letter-spacing:2px;padding:4px 14px;border-radius:6px;min-width:130px;text-align:center}
    .plate-badge.auth{background:#166534;color:#bbf7d0}
    .plate-badge.unauth{background:#7f1d1d;color:#fecaca}
    .auth-badge{font-size:.75rem;font-weight:700;padding:3px 10px;border-radius:20px;white-space:nowrap}
    .auth-badge.auth{background:#166534;color:#86efac}
    .auth-badge.unauth{background:#7f1d1d;color:#fca5a5}
    .meta{font-size:.78rem;color:#64748b}
    #error-box{display:none;background:#450a0a;border:1px solid #7f1d1d;border-radius:8px;padding:14px;color:#fca5a5;margin-top:14px;font-size:.88rem}
    input[type=file]{display:none}
    .upload-label{display:block;background:#0f172a;border:2px dashed #475569;border-radius:8px;padding:20px;text-align:center;cursor:pointer;color:#94a3b8;transition:border-color .2s;font-size:.9rem}
    .upload-label:hover{border-color:#38bdf8;color:#38bdf8}
    .upload-label.has-file{border-color:#22c55e;color:#22c55e}
  </style>
</head>
<body>

<h1>🅿️ Parking Management System</h1>
<p class="sub">YOLO + BotSORT + EasyOCR — Upload a video to detect &amp; authorize plates</p>

<div class="card">
  <label>Upload Video File</label>
  <input type="file" id="videoFile" accept="video/*" onchange="onFileChange(this)"/>
  <label class="upload-label" for="videoFile" id="uploadLabel">
    📁 Click to browse or drag &amp; drop your video here
  </label>
  <p class="hint">Supported formats: .mp4 .avi .mov .mkv</p>

  <div class="row" style="margin-top:16px">
    <div class="field">
      <label>YOLO confidence threshold</label>
      <input type="number" id="confVal" value="0.3" min="0.1" max="1.0" step="0.05" style="width:110px"/>
    </div>
    <button class="btn btn-primary" id="runBtn" onclick="runPipeline()">▶ Run Detection</button>
  </div>

  <div id="progress-wrap">
    <div class="prog-bar-bg"><div class="prog-bar" id="progBar" style="width:0%"></div></div>
    <p class="prog-label" id="progLabel">Uploading &amp; processing…</p>
  </div>

  <div id="error-box"></div>
</div>

<div class="card" id="results-wrap">
  <div class="stats" id="statsRow"></div>
  <h2>🔍 Detected Plates</h2>
  <div class="plate-grid" id="plateGrid"></div>
</div>

<script>
function onFileChange(input) {
  const label = document.getElementById('uploadLabel');
  if (input.files && input.files[0]) {
    label.textContent = '✅ ' + input.files[0].name;
    label.classList.add('has-file');
  } else {
    label.textContent = '📁 Click to browse or drag & drop your video here';
    label.classList.remove('has-file');
  }
}

async function runPipeline() {
  const fileInput = document.getElementById('videoFile');
  const conf      = parseFloat(document.getElementById('confVal').value) || 0.3;
  const btn       = document.getElementById('runBtn');
  const err       = document.getElementById('error-box');
  const prog      = document.getElementById('progress-wrap');
  const bar       = document.getElementById('progBar');
  const lbl       = document.getElementById('progLabel');
  const res       = document.getElementById('results-wrap');

  if (!fileInput.files || !fileInput.files[0]) {
    showError('Please select a video file first.'); return;
  }

  btn.disabled = true;
  err.style.display = 'none';
  res.style.display = 'none';
  prog.style.display = 'block';
  bar.style.width = '5%';
  lbl.textContent = 'Uploading video…';

  let fakeP = 5;
  const ticker = setInterval(() => {
    if (fakeP < 90) { fakeP += 0.5; bar.style.width = fakeP + '%'; }
  }, 600);

  const formData = new FormData();
  formData.append('file', fileInput.files[0]);
  formData.append('conf', conf);

  try {
    lbl.textContent = 'Running detection pipeline…';
    const resp = await fetch('/process', { method: 'POST', body: formData });
    clearInterval(ticker);

    if (!resp.ok) {
      const e = await resp.json().catch(() => ({ detail: resp.statusText }));
      throw new Error(e.detail || resp.statusText);
    }

    const data = await resp.json();
    bar.style.width = '100%';
    lbl.textContent = `Done in ${data.elapsed_sec}s`;
    renderResults(data);

  } catch (e) {
    clearInterval(ticker);
    showError(e.message);
  } finally {
    btn.disabled = false;
  }
}

function renderResults(data) {
  const res   = document.getElementById('results-wrap');
  const stats = document.getElementById('statsRow');
  const grid  = document.getElementById('plateGrid');
  const total  = data.detections.length;
  const auths  = data.detections.filter(d => d.authorized).length;
  const unauths = total - auths;

  stats.innerHTML = `
    <div class="stat-box"><div class="stat-num blue">${data.total_frames}</div><div class="stat-lbl">Frames</div></div>
    <div class="stat-box"><div class="stat-num blue">${total}</div><div class="stat-lbl">Unique plates</div></div>
    <div class="stat-box"><div class="stat-num green">${auths}</div><div class="stat-lbl">Authorized</div></div>
    <div class="stat-box"><div class="stat-num red">${unauths}</div><div class="stat-lbl">Unauthorized</div></div>
    <div class="stat-box"><div class="stat-num blue">${data.elapsed_sec}s</div><div class="stat-lbl">Time</div></div>`;

  grid.innerHTML = '';
  if (total === 0) {
    grid.innerHTML = '<p style="color:#64748b;text-align:center;padding:20px">No plates detected. Try a lower confidence threshold.</p>';
  } else {
    const sorted = [...data.detections].sort((a, b) => b.authorized - a.authorized);
    sorted.forEach(d => {
      const cls  = d.authorized ? 'auth' : 'unauth';
      const icon = d.authorized ? '✅' : '🚫';
      const img  = d.crop_b64
        ? `<img class="crop-img" src="data:image/jpeg;base64,${d.crop_b64}" alt="plate"/>`
        : `<div class="crop-placeholder">no crop</div>`;
      grid.innerHTML += `
        <div class="plate-row ${cls}">
          ${img}
          <div class="plate-badge ${cls}">${d.plate}</div>
          <div>
            <span class="auth-badge ${cls}">${icon} ${d.authorized ? 'AUTHORIZED' : 'UNAUTHORIZED'}</span>
            <div class="meta" style="margin-top:4px">Track #${d.track_id} &nbsp;·&nbsp; OCR ${Math.round(d.ocr_conf*100)}% &nbsp;·&nbsp; ${d.frames_seen} frames</div>
          </div>
        </div>`;
    });
  }
  res.style.display = 'block';
}

function showError(msg) {
  const el = document.getElementById('error-box');
  el.textContent = '⚠️ ' + msg;
  el.style.display = 'block';
  document.getElementById('progress-wrap').style.display = 'none';
}
</script>
</body>
</html>"""
