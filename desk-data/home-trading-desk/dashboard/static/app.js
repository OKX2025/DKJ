(() => {
  const $ = (id) => document.getElementById(id);
  let state = null;
  let focusMint = null;

  function fmtSol(v) {
    if (v == null || Number.isNaN(v)) return "—";
    return Number(v).toFixed(6) + " SOL";
  }
  function fmtUsd(v) {
    if (v == null || Number.isNaN(v)) return "—";
    const n = Number(v);
    if (n >= 1) return "$" + n.toFixed(4);
    return "$" + n.toPrecision(4);
  }
  function shortMint(m) {
    if (!m) return "—";
    return m.slice(0, 4) + "…" + m.slice(-4);
  }

  async function api(path, opts) {
    const res = await fetch(path, opts);
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      const err = new Error(data.message || data.error || res.statusText);
      err.payload = data;
      err.status = res.status;
      throw err;
    }
    return data;
  }

  function drawWheel(seats) {
    const canvas = $("wheel");
    const ctx = canvas.getContext("2d");
    const w = canvas.width, h = canvas.height;
    ctx.clearRect(0, 0, w, h);
    const cx = w / 2, cy = h / 2, r = Math.min(w, h) * 0.42;
    const n = seats.length || 10;
    const colors = {
      pass: "#3ddc97",
      fail: "#ff5d6c",
      blind: "#7c6cff",
      pending: "#5b6b7c",
      skip: "#3a4654",
    };
    for (let i = 0; i < n; i++) {
      const a0 = (-Math.PI / 2) + (i * 2 * Math.PI) / n;
      const a1 = a0 + (2 * Math.PI) / n;
      const seat = seats[i] || { status: "pending", name: "?" };
      ctx.beginPath();
      ctx.moveTo(cx, cy);
      ctx.arc(cx, cy, r, a0, a1);
      ctx.closePath();
      ctx.fillStyle = "#15202b";
      ctx.fill();
      ctx.strokeStyle = "#243445";
      ctx.stroke();
      // status arc
      ctx.beginPath();
      ctx.arc(cx, cy, r - 8, a0 + 0.05, a1 - 0.05);
      ctx.strokeStyle = colors[seat.status] || colors.pending;
      ctx.lineWidth = 10;
      ctx.stroke();
      // label
      const mid = (a0 + a1) / 2;
      const lx = cx + Math.cos(mid) * (r * 0.62);
      const ly = cy + Math.sin(mid) * (r * 0.62);
      ctx.fillStyle = "#e7eef7";
      ctx.font = "12px sans-serif";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(seat.name || "", lx, ly);
    }
    // hub
    ctx.beginPath();
    ctx.arc(cx, cy, r * 0.32, 0, Math.PI * 2);
    ctx.fillStyle = "#0b121a";
    ctx.fill();
    ctx.strokeStyle = "#243445";
    ctx.lineWidth = 2;
    ctx.stroke();
  }

  function drawChart(ohlcv, fills) {
    const canvas = $("chart");
    const ctx = canvas.getContext("2d");
    const w = canvas.width, h = canvas.height;
    ctx.clearRect(0, 0, w, h);
    ctx.fillStyle = "#0a1017";
    ctx.fillRect(0, 0, w, h);
    const candles = (ohlcv && ohlcv.candles) || [];
    $("chartErr").textContent = (ohlcv && ohlcv.error) ? ("K线: " + ohlcv.error) : "";
    if (!candles.length) {
      ctx.fillStyle = "#8aa0b5";
      ctx.font = "14px sans-serif";
      ctx.fillText("暂无可用的 1 分钟 K 线（数据源失败或池太新）", 24, h / 2);
      return;
    }
    const pad = { l: 50, r: 16, t: 16, b: 28 };
    const ww = w - pad.l - pad.r;
    const hh = h - pad.t - pad.b;
    let minP = Infinity, maxP = -Infinity;
    for (const c of candles) {
      minP = Math.min(minP, c.l);
      maxP = Math.max(maxP, c.h);
    }
    if (!(maxP > minP)) { maxP = minP + 1e-12; }
    const xStep = ww / Math.max(candles.length, 1);
    const y = (p) => pad.t + ((maxP - p) / (maxP - minP)) * hh;
    // grid
    ctx.strokeStyle = "#1a2532";
    ctx.beginPath();
    for (let i = 0; i < 4; i++) {
      const gy = pad.t + (hh * i) / 3;
      ctx.moveTo(pad.l, gy); ctx.lineTo(w - pad.r, gy);
    }
    ctx.stroke();
    candles.forEach((c, i) => {
      const x = pad.l + i * xStep + xStep / 2;
      const up = c.c >= c.o;
      ctx.strokeStyle = up ? "#3ddc97" : "#ff5d6c";
      ctx.fillStyle = ctx.strokeStyle;
      ctx.beginPath();
      ctx.moveTo(x, y(c.h));
      ctx.lineTo(x, y(c.l));
      ctx.stroke();
      const bodyTop = y(Math.max(c.o, c.c));
      const bodyBot = y(Math.min(c.o, c.c));
      const bw = Math.max(2, xStep * 0.55);
      ctx.fillRect(x - bw / 2, bodyTop, bw, Math.max(1, bodyBot - bodyTop));
    });
    // axis labels
    ctx.fillStyle = "#8aa0b5";
    ctx.font = "11px monospace";
    ctx.textAlign = "left";
    ctx.fillText(fmtUsd(maxP), 4, pad.t + 10);
    ctx.fillText(fmtUsd(minP), 4, h - pad.b);
    // real fills only
    if (fills && fills.length) {
      ctx.fillStyle = "#f0b429";
      ctx.font = "11px sans-serif";
      ctx.fillText("仅标注已证实成交（当前 " + fills.length + "）", pad.l, 14);
    }
  }

  function renderChecks(focus) {
    const box = $("checks");
    box.innerHTML = "";
    if (!focus) return;
    const c = focus.checks || {};
    const rows = [
      ["量能 3×", c.volume_3x],
      ["LP 锁仓", c.lp_lock],
      ["聪明钱≥3", (c.holders || {}).smart_wallets],
      ["狙击≤20%", (c.holders || {}).sniper_bundler],
    ];
    for (const [label, obj] of rows) {
      const el = document.createElement("div");
      el.className = "check";
      let st = "pending";
      let detail = "";
      if (!obj) { st = "blind"; detail = "无数据"; }
      else if (obj.blind || obj.status === "BLIND") { st = "blind"; detail = obj.reason || "盲区"; }
      else if (obj.pass === true) { st = "pass"; detail = obj.reason || (obj.ratio != null ? ("倍数 " + obj.ratio) : "通过"); }
      else if (obj.pass === false) { st = "fail"; detail = obj.reason || "未通过"; }
      el.innerHTML = `<span>${label}</span><span class="st ${st}">${st}</span><span>${detail}</span>`;
      box.appendChild(el);
    }
  }

  function renderSeats(focus) {
    const seats = (focus && focus.seats) || [];
    drawWheel(seats.length ? seats : Array.from({ length: 10 }, (_, i) => ({ name: "—", status: "pending" })));
    const ul = $("seatList");
    ul.innerHTML = "";
    for (const s of seats) {
      const li = document.createElement("li");
      li.innerHTML = `<span>${s.name}</span><span class="st ${s.status}">${s.status}</span><span>${s.detail || ""}</span>`;
      ul.appendChild(li);
    }
  }

  function render(stateIn) {
    state = stateIn;
    $("modeLabel").textContent = (state.mode && state.mode.label) || "—";
    $("clock").textContent = (state.server_time || "") + " Asia/Shanghai";
    const w = state.wallet || {};
    let bal = `钱包 ${fmtSol(w.sol)} · USDC ${w.usdc == null ? "—" : Number(w.usdc).toFixed(2)}`;
    if (w.error) bal += " · 余额误差: " + w.error;
    $("walletBal").textContent = bal;
    $("capPill").textContent = "单笔上限 " + ((state.operator && state.operator.notional_cap_sol) || "—") + " SOL · live=" + !!(state.operator && state.operator.live_enabled);
    $("cycleInfo").textContent = "最近轮询: " + (state.last_cycle_at || "—") + (state.cycle_error ? (" · " + state.cycle_error) : "");
    $("footerNote").textContent = (state.mode && state.mode.note) || "";

    const tokens = state.tokens || [];
    if (!focusMint && state.focus) focusMint = state.focus.mint;
    if (!focusMint && tokens[0]) focusMint = tokens[0].mint;
    const focus = tokens.find((t) => t.mint === focusMint) || state.focus || tokens[0] || null;
    if (focus) focusMint = focus.mint;

    const strip = $("tokenStrip");
    strip.innerHTML = "";
    for (const t of tokens.slice(0, 24)) {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "token-chip" + (t.mint === focusMint ? " active" : "");
      b.innerHTML = `${t.symbol || shortMint(t.mint)} <span class="d ${t.decision}">${t.decision}</span>`;
      b.onclick = async () => {
        focusMint = t.mint;
        try { await api("/api/focus", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ mint: t.mint }) }); } catch (_) {}
        render(state);
      };
      strip.appendChild(b);
    }

    $("focusSymbol").textContent = focus ? `${focus.symbol} · ${shortMint(focus.mint)}` : "未选中";
    $("wheelSym").textContent = focus ? (focus.symbol || "—") : "—";
    const dec = focus ? focus.decision : "—";
    const badge = $("decisionBadge");
    badge.textContent = dec;
    badge.className = "wc-dec " + (dec || "");
    $("decisionText").textContent = focus ? `${focus.decision}（${(focus.reasons || []).join("；") || "—"}）` : "—";
    $("tokName").textContent = focus ? `${focus.symbol} · ${focus.name || ""}` : "—";
    $("tokMint").textContent = focus ? focus.mint : "—";
    $("tokPx").textContent = focus ? `价格 ${fmtUsd(focus.price_usd)} · 流动性 ${fmtUsd(focus.liquidity_usd)}` : "价格 —";
    const link = $("tokLink");
    if (focus && focus.url) { link.href = focus.url; link.style.display = ""; }
    else { link.removeAttribute("href"); link.style.display = "none"; }
    $("buyNote").textContent = (focus && focus.buy_note) || "买入需要稍后人工批准；本看板不会发送链上交易。";

    renderSeats(focus);
    renderChecks(focus);
    drawChart(focus && focus.ohlcv, state.fills || []);

    const src = $("sources");
    src.innerHTML = "<div>数据源状态</div>";
    for (const [k, v] of Object.entries(state.sources || {})) {
      const ok = v && v.ok;
      const div = document.createElement("div");
      div.className = ok ? "src-ok" : "src-bad";
      div.textContent = `${k}: ${ok ? "正常" : "失败"} ${v && v.error ? ("· " + v.error) : ""} · ${v && v.updated_at ? v.updated_at : ""}`;
      src.appendChild(div);
    }
  }

  async function refreshLog() {
    try {
      const data = await api("/api/log?n=250");
      $("logView").textContent = (data.lines || []).join("\n");
      $("logView").scrollTop = $("logView").scrollHeight;
    } catch (e) {
      $("logView").textContent = "日志读取失败: " + e.message;
    }
  }

  async function tick() {
    try {
      const s = await api("/api/state");
      render(s);
    } catch (e) {
      $("modeLabel").textContent = "看板离线: " + e.message;
    }
    refreshLog();
  }

  document.querySelectorAll(".actions .btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const action = btn.getAttribute("data-action");
      $("actionMsg").textContent = "处理中…";
      try {
        const data = await api("/api/action", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ action, mint: focusMint }),
        });
        $("actionMsg").textContent = data.message || (data.ok ? "已记录跳过" : JSON.stringify(data));
      } catch (e) {
        const p = e.payload || {};
        $("actionMsg").textContent = p.message || e.message;
      }
      refreshLog();
    });
  });

  tick();
  setInterval(tick, 5000);
})();
