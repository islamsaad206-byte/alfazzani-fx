DASHBOARD_HTML = """<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>الفزاني — للحوالات وصرف العملة</title>
  <style>
    :root {
      --bg-dark: #062118;
      --bg-mid: #0b3627;
      --card-bg: rgba(244, 248, 246, 0.94);
      --card-border: #1b7a52;
      --ink: #0b261c;
      --muted: #3f6254;
      --emerald: #0f7648;
      --emerald-bright: #19a968;
      --gold: #d4af37;
      --ring: rgba(25, 169, 104, 0.25);
    }

    body {
      font-family: system-ui, -apple-system, sans-serif;
      background:
        radial-gradient(circle at 85% 10%, rgba(25, 169, 104, 0.22), transparent 40%),
        radial-gradient(circle at 15% 85%, rgba(212, 175, 55, 0.14), transparent 45%),
        linear-gradient(160deg, var(--bg-dark), var(--bg-mid));
      color: var(--ink);
      margin: 0;
      padding: 16px;
      min-height: 100vh;
      position: relative;
      overflow-x: hidden;
    }

    /* خلفية زخرفية ثابتة تحت الخيارات مستوحاة من الشعار */
    .bg-watermark {
      position: fixed;
      inset: 0;
      pointer-events: none;
      z-index: 0;
      background-image:
        linear-gradient(160deg, rgba(6, 33, 24, 0.88), rgba(11, 54, 39, 0.90)),
        none;
      background-size: cover, min(92vw, 680px);
      background-position: center, center 42%;
      background-repeat: no-repeat, no-repeat;
      opacity: 0.96;
      filter: saturate(1.08);
    }

    .container {
      max-width: 820px;
      margin: auto;
      position: relative;
      z-index: 1;
    }

    .brand-header {
      background: linear-gradient(135deg, #063826 0%, #0f6b42 55%, #063826 100%);
      border: 2px solid var(--gold);
      border-radius: 22px;
      padding: 16px;
      margin-bottom: 14px;
      box-shadow: 0 12px 30px rgba(0, 0, 0, 0.35), inset 0 0 0 2px rgba(255, 255, 255, 0.25);
      display: flex;
      align-items: center;
      gap: 14px;
      flex-wrap: wrap;
      color: #f8fafc;
    }

    .brand-title {
      font-size: 1.5rem;
      font-weight: 800;
      letter-spacing: 0.3px;
      text-shadow: 0 2px 6px rgba(0, 0, 0, 0.45);
    }

    .brand-sub {
      font-size: 0.86rem;
      color: #d1fae5;
      margin-top: 2px;
    }

    .brand-name-bar {
      display: flex;
      gap: 8px;
      align-items: center;
      margin-top: 8px;
      flex-wrap: wrap;
    }

    .brand-name-bar input {
      max-width: 240px;
      margin-bottom: 0;
      padding: 6px 10px;
      background: rgba(255, 255, 255, 0.94);
      color: var(--ink);
    }

    .card {
      background: var(--card-bg);
      border: 1.5px solid var(--card-border);
      border-radius: 16px;
      padding: 14px;
      margin-bottom: 12px;
      box-shadow: 0 8px 22px rgba(0, 0, 0, 0.22);
      backdrop-filter: blur(4px);
    }

    .card strong {
      color: #064e31;
      font-size: 1rem;
    }

    .badge {
      display: inline-block;
      padding: 3px 10px;
      border-radius: 999px;
      font-size: 0.8rem;
      font-weight: bold;
      background: #d1fae5;
      color: #064e31;
      border: 1px solid #10b981;
    }
    .moderate { background: #fef3c7; color: #92400e; border-color: #d97706; }
    .elevated { background: #fee2e2; color: #991b1b; border-color: #dc2626; }
    .calm { background: #d1fae5; color: #065f46; border-color: #059669; }

    table { width: 100%; border-collapse: collapse; margin-top: 8px; font-size: 0.9rem; }
    th, td { padding: 7px; border-bottom: 1px solid #cde3d8; text-align: right; color: var(--ink); }
    th { background: #e6f4ed; color: #064e31; }

    button {
      background: linear-gradient(180deg, #169c5f, #0a5c38);
      color: #fff;
      border: 1px solid var(--gold);
      padding: 8px 14px;
      border-radius: 10px;
      cursor: pointer;
      font-size: 0.9rem;
      font-weight: 700;
      margin-left: 6px;
      box-shadow: 0 3px 8px rgba(6, 56, 38, 0.25);
    }
    button.secondary {
      background: linear-gradient(180deg, #eef6f2, #d4e6dd);
      color: #064e31;
      border: 1px solid #1b7a52;
    }

    input, select {
      background: #ffffff;
      color: var(--ink);
      border: 1.5px solid #86b9a1;
      border-radius: 10px;
      padding: 7px 10px;
      font-size: 0.9rem;
      width: 100%;
      box-sizing: border-box;
      margin-bottom: 8px;
    }
    input:focus, select:focus {
      outline: none;
      border-color: var(--emerald);
      box-shadow: 0 0 0 3px var(--ring);
    }

    label { color: var(--muted) !important; font-weight: 600; }

    .grid3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; }
    @media (max-width: 640px) { .grid3 { grid-template-columns: 1fr; } }

    .hist-item {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
      padding: 8px 0;
      border-bottom: 1px solid #cde3d8;
      font-size: 0.88rem;
    }
    .hist-item:last-child { border-bottom: none; }
    .err { color: #b91c1c; font-size: 0.85rem; font-weight: 700; }

    #note-editor {
      min-height: 120px;
      background: #ffffff !important;
      color: var(--ink) !important;
      border: 1.5px solid #1b7a52 !important;
      border-radius: 10px;
      padding: 10px;
      line-height: 1.6;
    }
  </style>
  <link rel="manifest" href="/static/manifest.json">
  <meta name="theme-color" content="#063826">
</head>
<body>
  <div class="bg-watermark" aria-hidden="true"></div>
  <div class="container">
    <div class="brand-header">
      <img src="/static/logo.png" alt="شعار الفزاني" style="width:92px;height:92px;object-fit:cover;border-radius:50%;border:2px solid var(--gold);box-shadow:0 6px 16px rgba(0,0,0,0.35);" onerror="this.style.display='none';" />
      <div style="flex:1;min-width:220px;">
        <div id="brand-display" class="brand-title">الفزاني — للحوالات وصرف العملة</div>
        <div class="brand-sub">لوحة متابعة — المركزي، السوق السوداء، سوق المشير، الشموع، وإشارات التوقع</div>
        
    </div>

    <div style="margin-bottom:12px;">
      <button type="button" onclick="loadAll()">تحديث التقرير</button>
      <button type="button" class="secondary" onclick="loadHistory()">سجل التقارير</button>
    </div>

    <div class="card">
      <strong>إدخال سريع: المركزي / السوق السوداء / سوق المشير</strong>
      <div class="grid3" style="margin-top:8px;">
        <div>
          <label style="font-size:0.8rem;">مصرف ليبيا المركزي (CBL — تلقائي/تعديل يدوي)</label>
          <input id="in-cbl" type="number" step="0.01" placeholder="مثال: 4.85" />
          <button type="button" onclick="saveBucket('cbl')">حفظ CBL</button>
        </div>
        <div>
          <label style="font-size:0.8rem;">السوق السوداء العام (تلقائي/تعديل يدوي)</label>
          <input id="in-black" type="number" step="0.01" placeholder="مثال: 7.15" />
          <button type="button" onclick="saveBucket('black')">حفظ العام</button>
        </div>
        <div>
          <label style="font-size:0.8rem;">سوق المشير (أولاً بأول)</label>
          <input id="in-mushir" type="number" step="0.01" placeholder="مثال: 7.22" />
          <button type="button" onclick="saveBucket('mushir')">حفظ المشير + شمعة</button>
        </div>
      </div>
      <div style="margin-top:8px;display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
        <select id="admin-shock" style="max-width:340px;margin-bottom:0;" onchange="loadSignals()">
          <option value="auto" selected>تلقائي حسب التحليل الإخباري والفني</option>
          <option value="-2">يدوي: هبوط قوي (-2)</option>
          <option value="-1">يدوي: هبوط خفيف (-1)</option>
          <option value="0">يدوي: محايد (0)</option>
          <option value="1">يدوي: صعود خفيف (+1)</option>
          <option value="2">يدوي: صعود قوي (+2)</option>
        </select>
        <span id="save-msg" style="font-size:0.85rem;color:#065f46;font-weight:700;"></span>
      </div>
      <div id="signal-box" style="margin-top:10px;font-size:0.9rem;">جارٍ تحميل الإشارة...</div>
    </div>

    <div class="card">
      <strong>شموع سوق المشير (OHLC) والأسهم المرجعية</strong>
      <div id="candles-svg" style="margin-top:8px;"></div>
      <div id="watchlist-box" style="margin-top:8px;font-size:0.85rem;color:#1f4736;"></div>
    </div>

    <div class="card">
      <strong>حاسبة الربح والخسارة وتبديل العملات</strong>
      <div class="grid3" style="margin-top:8px;">
        <div>
          <label style="font-size:0.8rem;">العملة المراد تداولها</label>
          <select id="calc-ccy" onchange="calcPnL()">
            <option value="USD" selected>USD</option>
            <option value="EUR">EUR</option>
            <option value="GBP">GBP</option>
            <option value="SAR">SAR</option>
            <option value="AED">AED</option>
            <option value="KWD">KWD</option>
            <option value="TRY">TRY</option>
          </select>
        </div>
        <div>
          <label style="font-size:0.8rem;">الكمية</label>
          <input id="calc-qty" type="number" step="0.01" value="1000" oninput="calcPnL()" />
        </div>
        <div>
          <label style="font-size:0.8rem;">عمولة تقديرية (%)</label>
          <input id="calc-fee" type="number" step="0.1" value="0.5" oninput="calcPnL()" />
        </div>
      </div>
      <div class="grid3">
        <div>
          <label style="font-size:0.8rem;">سعر الدخول (LYD)</label>
          <input id="calc-entry" type="number" step="0.01" placeholder="7.10" oninput="calcPnL()" />
        </div>
        <div>
          <label style="font-size:0.8rem;">سعر الخروج (LYD)</label>
          <input id="calc-exit" type="number" step="0.01" placeholder="7.25" oninput="calcPnL()" />
        </div>
        <div>
          <label style="font-size:0.8rem;">تحويل إلى</label>
          <select id="conv-target" onchange="calcPnL()">
            <option value="LYD" selected>LYD</option>
            <option value="USD">USD</option>
            <option value="EUR">EUR</option>
            <option value="GBP">GBP</option>
          </select>
        </div>
      </div>
      <div id="calc-result" style="margin-top:6px;font-size:0.9rem;color:#065f46;font-weight:700;">أدخل سعر الدخول والخروج لحساب الربح أو الخسارة.</div>
    </div>

    <div class="card">
      <strong>دفتر التسجيل والتحليل (واجهة شبيهة بالورد)</strong>
      <input id="note-title" type="text" placeholder="عنوان الملاحظة أو الجلسة..." style="margin-top:8px;" />
      <div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:8px;">
        <button type="button" class="secondary" onclick="fmtDoc('bold')">B</button>
        <button type="button" class="secondary" onclick="fmtDoc('italic')">I</button>
        <button type="button" class="secondary" onclick="fmtDoc('underline')">U</button>
        <button type="button" class="secondary" onclick="fmtDoc('insertUnorderedList')">قائمة</button>
        <button type="button" onclick="saveNote()">حفظ</button>
        <button type="button" class="secondary" onclick="newNote()">جديد</button>
        <button type="button" class="secondary" onclick="exportNoteTxt()">TXT</button>
      </div>
      <div id="note-editor" contenteditable="true"></div>
      <div id="note-status" style="font-size:0.82rem;color:#065f46;margin-top:6px;font-weight:700;"></div>
      <div id="notes-list" style="margin-top:10px;">جارٍ تحميل الملاحظات...</div>
    </div>

    <div id="content">جارٍ تحميل البيانات...</div>

    
  </div>

  <script>
    let activeNoteId = null;
    let latestRefRates = {};

    function applyBrandName() {
      const val = document.getElementById("brand-input").value.trim();
      if (!val) return;
      localStorage.setItem("radar_brand_name", val);
      document.getElementById("brand-display").textContent = val;
      document.title = val;
    }

    function initBrandName() {
      const saved = localStorage.getItem("radar_brand_name");
      if (saved) {
        document.getElementById("brand-display").textContent = saved;
        document.getElementById("brand-input").value = saved;
        document.title = saved;
      }
    }

    function fmtDate(iso) {
      if (!iso) return "-";
      const d = new Date(iso);
      return isNaN(d.getTime()) ? iso : d.toLocaleString("ar-LY");
    }

    async function fetchJson(url, opts = {}) {
      const ctrl = new AbortController();
      const t = setTimeout(() => ctrl.abort(), 7000);
      try {
        const res = await fetch(url, { ...opts, signal: ctrl.signal });
        if (!res.ok) throw new Error(`HTTP ${res.status} (${url})`);
        return await res.json();
      } finally {
        clearTimeout(t);
      }
    }

    async function saveBucket(kind) {
      const msg = document.getElementById("save-msg");
      const map = {
        cbl: { id: "in-cbl", source: "CBL-تقدير", note: "CBL" },
        black: { id: "in-black", source: "عام-سوق-موازي", note: "عام" },
        mushir: { id: "in-mushir", source: "المشير-لحظي", note: "المشير" },
      };
      const cfg = map[kind];
      const val = parseFloat(document.getElementById(cfg.id).value);
      if (!val || val <= 0) { msg.textContent = "أدخل رقماً صحيحاً."; return; }
      try {
        msg.textContent = "جارٍ الحفظ...";
        await fetchJson("/fx/parallel", {
          method: "POST",
          headers: {"Content-Type": "application/json"},
          body: JSON.stringify({currency: "LYD", rate_per_usd: val, source: cfg.source, note: cfg.note})
        });
        if (kind === "mushir") {
          await fetchJson("/fx/candles", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({market: "mushir", bucket_label: new Date().toLocaleTimeString("ar-LY"), open_rate: val, high_rate: val + 0.03, low_rate: val - 0.03, close_rate: val})
          });
        }
        document.getElementById(cfg.id).value = "";
        msg.textContent = "تم الحفظ";
        await loadSignals();
      } catch (e) {
        msg.textContent = "خطأ: " + e.message;
      }
    }

    function renderCandles(candles) {
      const box = document.getElementById("candles-svg");
      if (!candles || !candles.length) {
        box.innerHTML = "<div style='color:#3f6254;font-size:0.85rem;'>لا توجد شموع محفوظة بعد.</div>";
        return;
      }
      const lows = candles.map(c => c.low_rate);
      const highs = candles.map(c => c.high_rate);
      const minV = Math.min(...lows), maxV = Math.max(...highs);
      const span = (maxV - minV) || 0.1;
      const w = 680, h = 150, pad = 16;
      const step = (w - pad * 2) / candles.length;
      const yOf = v => h - pad - ((v - minV) / span) * (h - pad * 2);
      const bars = candles.map((c, i) => {
        const x = pad + i * step + step * 0.5;
        const yO = yOf(c.open_rate), yC = yOf(c.close_rate);
        const yH = yOf(c.high_rate), yL = yOf(c.low_rate);
        const color = c.close_rate >= c.open_rate ? "#16a34a" : "#dc2626";
        const bodyY = Math.min(yO, yC);
        const bodyH = Math.max(4, Math.abs(yC - yO));
        return `<line x1="${x}" y1="${yH}" x2="${x}" y2="${yL}" stroke="${color}" stroke-width="2"/><rect x="${x - 6}" y="${bodyY}" width="12" height="${bodyH}" fill="${color}"/>`;
      }).join("");
      box.innerHTML = ``;
    }

    async function loadSignals() {
      const box = document.getElementById("signal-box");
      try {
        const shock = document.getElementById("admin-shock").value;
        const d = await fetchJson(`/signals/libya-fx?admin_shock=${encodeURIComponent(shock)}&news_limit=5`);
        const b = d.buckets || {};
        const s = d.signal || {};
        const meta = d.admin_shock_meta || {};
        const sync = d.auto_sync || {};
        const updCount = (sync.auto_updates || []).length;
        const autoOpt = document.querySelector('#admin-shock option[value="auto"]');
        if (autoOpt && meta.auto_shock !== undefined) {
          const sign = meta.auto_shock > 0 ? "+" : "";
          autoOpt.textContent = `تلقائي حسب التحليل (${sign}${meta.auto_shock})`;
        }
        const cbl = b.cbl_model ? b.cbl_model.rate_per_usd : "-";
        const black = b.black_general ? b.black_general.rate_per_usd : "-";
        const mushir = b.mushir ? b.mushir.rate_per_usd : "-";
        box.innerHTML = `
          <div>المركزي (CBL): <strong>${cbl}</strong> · السوق العام: <strong>${black}</strong> · المشير: <strong>${mushir}</strong></div>
          <div style="margin-top:4px;color:#92400e;font-weight:700;">الفارق عن المركزي: ${s.spread_pct_vs_cbl ?? "-"}% · فرق المشير عن العام: ${s.mushir_diff_vs_black ?? "-"}</div>
          <div style="margin-top:4px;">الإشارة: <span class="badge ${s.bias === 'up' ? 'elevated' : (s.bias === 'down' ? 'calm' : 'moderate')}">${s.action_hint || "-"}</span> (ثقة ${s.confidence_pct ?? "-"}%)</div>
          <div style="margin-top:4px;font-size:0.82rem;color:#065f46;font-weight:700;">تقدير القرار الإداري/البنكي: ${meta.effective_shock ?? 0} (${meta.mode === "manual" ? "يدوي" : "تلقائي"}) — ${meta.auto_reason || ""}</div>
          <div style="margin-top:4px;font-size:0.8rem;color:#0f766e;font-weight:700;">مزامنة تلقائية (عتبة 0.01 LYD): ${updCount ? `تم تحديث ${updCount} خانة` : "مستقر (أقل من قرش)"}</div>
          <div style="margin-top:4px;font-size:0.8rem;color:#3f6254;">${(s.reasons || []).join(" · ")} — ${s.disclaimer || ""}</div>
        `;
        renderCandles(d.candles || []);
        const wl = (d.stocks_watchlist || []).map(x => `${x.symbol} (${x.name})`).join(" · ");
        document.getElementById("watchlist-box").textContent = "مراقبة الأصول: " + wl;
      } catch (e) {
        box.innerHTML = `<div class="err">تعذر تحميل الإشارة: ${e.message}</div>`;
      }
    }

    function renderBrief(d, label = "") {
      const el = document.getElementById("content");
      const rates = (d.fx_reference_snapshot && d.fx_reference_snapshot.rates) || {};
      latestRefRates = rates;
      calcPnL();
      const rows = Object.entries(rates).map(([k, v]) => `<tr><td>${k}</td><td>${v}</td></tr>`).join("");
      const deltasObj = (d.fx_deltas && d.fx_deltas.deltas) || {};
      const deltaRows = Object.entries(deltasObj).map(([k, v]) =>
        `<tr><td>${k}</td><td>${v.previous}</td><td>${v.latest}</td><td>${v.pct_change}%</td></tr>`
      ).join("") || "<tr><td colspan='4'>لا توجد فروقات مقارنة متاحة بعد</td></tr>";
      const rel = d.relevance_counts || {};
      const headlines = (d.high_impact_headlines || []).map(h => `<li>${h}</li>`).join("") || "<li>لا توجد عناوين عالية التأثير حالياً</li>";
      const energy = (d.energy_watch && d.energy_watch.headlines && d.energy_watch.headlines.length)
        ? d.energy_watch.headlines.map(h => `<li>${h}</li>`).join("")
        : "<li>لا توجد أخبار طاقة مطابقة حالياً</li>";
      el.innerHTML = `
        <div class="card">
          <div>مستوى الضغط الإخباري: <span class="badge ${d.news_pressure_level}">${d.news_pressure_level}</span> ${label}</div>
          <div style="margin-top:6px;font-size:0.85rem;color:#1f4736;">الأهمية: عالية (${rel.high ?? 0}) · متوسطة-عالية (${rel["medium-high"] ?? 0}) · عادية (${rel.standard ?? 0})</div>
          <div style="margin-top:6px;font-size:0.85rem;color:#3f6254;">وقت التوليد: ${fmtDate(d.generated_at_utc)}</div>
        </div>
        <div class="card"><strong>أسعار الصرف المرجعية (مقابل USD)</strong><table><thead><tr><th>العملة</th><th>السعر</th></tr></thead><tbody>${rows}</tbody></table></div>
        <div class="card"><strong>فروقات أسعار الصرف بين آخر لقطتين</strong><table><thead><tr><th>العملة</th><th>السابق</th><th>الأحدث</th><th>التغير %</th></tr></thead><tbody>${deltaRows}</tbody></table></div>
        <div class="card"><strong>العناوين عالية التأثير</strong><ul>${headlines}</ul></div>
        <div class="card"><strong>رادار الطاقة والنفط</strong><ul>${energy}</ul></div>`;
    }

    async function loadBrief() {
      const el = document.getElementById("content");
      try {
        const d = await fetchJson("/intelligence/pre-market-libya?news_limit=5&energy_limit=3&persist=false");
        renderBrief(d);
      } catch (e) {
        el.innerHTML = `<div class="card err">تعذر تحميل التقرير: ${e.message}</div>`;
      }
    }

    async function loadHistory() {
      const box = document.getElementById("history-list");
      try {
        const data = await fetchJson("/intelligence/history?limit=5");
        const items = data.items || [];
        if (!items.length) { box.innerHTML = "لا توجد تقارير محفوظة بعد."; return; }
        window.__radarHistory = items;
        box.innerHTML = items.map((item, idx) => `
          <div class="hist-item">
            <div><strong>تقرير #${item.id}</strong> · <span class="badge ${item.news_pressure_level}">${item.news_pressure_level}</span><div style="font-size:0.78rem;color:#3f6254;">${fmtDate(item.generated_at_utc)}</div></div>
            <button type="button" class="secondary" onclick="openHistory(${idx})">عرض</button>
          </div>
        `).join("");
      } catch (e) {
        box.innerHTML = `<div class="err">تعذر تحميل السجل: ${e.message}</div>`;
      }
    }

    function openHistory(idx) {
      const item = (window.__radarHistory || [])[idx];
      if (item && item.brief) renderBrief(item.brief, `(محفوظ #${item.id})`);
    }

    function calcPnL() {
      const qty = parseFloat(document.getElementById("calc-qty").value) || 0;
      const entry = parseFloat(document.getElementById("calc-entry").value) || 0;
      const exit = parseFloat(document.getElementById("calc-exit").value) || 0;
      const feePct = parseFloat(document.getElementById("calc-fee").value) || 0;
      const targetCcy = document.getElementById("conv-target").value;
      const box = document.getElementById("calc-result");
      if (!qty || !entry || !exit) {
        box.textContent = "أدخل الكمية وسعر الدخول وسعر الخروج لحساب الربح أو الخسارة.";
        return;
      }
      const grossLyd = (exit - entry) * qty;
      const feeLyd = Math.abs(exit * qty) * (feePct / 100);
      const netLyd = grossLyd - feeLyd;
      const chgPct = ((exit - entry) / entry) * 100;
      let convertedText = "";
      if (latestRefRates.LYD) {
        const netUsd = netLyd / latestRefRates.LYD;
        const rateTarget = targetCcy === "LYD" ? 1 : (latestRefRates[targetCcy] || 1);
        const valTarget = targetCcy === "LYD" ? netLyd : (netUsd * rateTarget);
        convertedText = ` · (${targetCcy}): ${valTarget.toFixed(2)}`;
      }
      const color = netLyd >= 0 ? "#065f46" : "#b91c1c";
      box.innerHTML = `<span style="color:${color};font-weight:800;">الصافي: ${netLyd.toFixed(2)} LYD (${chgPct.toFixed(2)}%)</span> · العمولة: ${feeLyd.toFixed(2)} LYD${convertedText}`;
    }

    function fmtDoc(cmd) {
      document.execCommand(cmd, false, null);
      document.getElementById("note-editor").focus();
    }

    function newNote() {
      activeNoteId = null;
      document.getElementById("note-title").value = "";
      document.getElementById("note-editor").innerHTML = "";
      document.getElementById("note-status").textContent = "ملاحظة جديدة";
    }

    async function saveNote() {
      const title = document.getElementById("note-title").value;
      const html = document.getElementById("note-editor").innerHTML;
      const data = await fetchJson("/journal/notes", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({id: activeNoteId, title, content_html: html})
      });
      activeNoteId = data.id;
      document.getElementById("note-status").textContent = `تم الحفظ (#${data.id})`;
      await loadNotes();
    }

    function exportNoteTxt() {
      const title = document.getElementById("note-title").value || "note";
      const text = document.getElementById("note-editor").innerText || "";
      const blob = new Blob([title + "\n\n" + text], {type: "text/plain;charset=utf-8"});
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = `${title}.txt`;
      a.click();
    }

    async function loadNotes() {
      const box = document.getElementById("notes-list");
      try {
        const data = await fetchJson("/journal/notes?limit=10");
        const items = data.items || [];
        window.__radarNotes = items;
        if (!items.length) { box.innerHTML = "<div style='color:#3f6254;font-size:0.85rem;'>لا توجد ملاحظات محفوظة بعد.</div>"; return; }
        box.innerHTML = items.map((n, i) => `
          <div class="hist-item">
            <div><strong>${n.title}</strong> <span style="color:#3f6254;font-size:0.78rem;">(${fmtDate(n.updated_at_utc)})</span></div>
            <div>
              <button type="button" class="secondary" onclick="openNote(${i})">فتح</button>
              <button type="button" class="secondary" onclick="delNote(${n.id})">حذف</button>
            </div>
          </div>
        `).join("");
      } catch (e) {
        box.innerHTML = `<div class="err">تعذر تحميل الملاحظات: ${e.message}</div>`;
      }
    }

    function openNote(i) {
      const n = (window.__radarNotes || [])[i];
      if (!n) return;
      activeNoteId = n.id;
      document.getElementById("note-title").value = n.title;
      document.getElementById("note-editor").innerHTML = n.content_html;
      document.getElementById("note-status").textContent = `مفتوح #${n.id}`;
    }

    async function delNote(id) {
      await fetchJson(`/journal/notes/${id}`, {method: "DELETE"});
      if (activeNoteId === id) newNote();
      await loadNotes();
    }

    async function loadAll() {
      await Promise.allSettled([loadBrief(), loadSignals(), loadNotes()]);
    }

    
    setTimeout(() => {
      ["notes-list", "content"].forEach(id => {
        const el = document.getElementById(id);
        if (el && el.textContent.includes("جارٍ تحميل")) {
          el.innerHTML = "<div class='err'>تأخر التحميل — اضغط تحديث التقرير</div>";
        }
      });
    }, 5000);
    loadAll();
  </script>
</body>
</html>
"""
