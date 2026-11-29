// Proof atlas, standalone page version (/proof-atlas/, 29 Nov 2026). Forked from proof-atlas.js (the essay's embed,
// left unchanged) to add: every field labelled or named on hover/tap with its gloss and share of the proof's steps,
// unused fields faded, and the proof menu and summary bars grouped (data-groups) into AI-found and human proofs.
// Glosses: static/proof-atlas/atlas-glosses.json (from the pipeline's map.json).
// One fixed map of mathematical fields; pick a proof and see it as lines between fields,
// or as a dot that walks the proof step by step at a steady rate.
// Data: static/proof-atlas/atlas-embed.json, built by the atlas pipeline (scripts/embed_data.py).
(function () {
  'use strict';
  var DURATION = 24000; // ms for the dot to sweep a whole proof, the same for every proof

  function init(root) {
    var canvas = root.querySelector('canvas'), select = root.querySelector('select'),
        note = root.querySelector('.pa-note'), status = root.querySelector('.pa-status'),
        btnLines = root.querySelector('[data-mode="lines"]'), btnDot = root.querySelector('[data-mode="dot"]'),
        btnReplay = root.querySelector('.pa-replay');
    var groups = JSON.parse(root.getAttribute('data-groups') || '[]'), tip = root.querySelector('.pa-tip'), glosses = [];
    var S = { hover: -1, pin: -1, data: null, proof: null, mode: 'lines', t0: 0, t: 1, raf: 0, playing: false, visible: true, pre: null };

    function css(name, fallback) {
      var v = getComputedStyle(document.documentElement).getPropertyValue(name).trim();
      return v || fallback;
    }
    function dark() { return document.documentElement.getAttribute('data-theme') === 'dark' || document.body.classList.contains('dark'); }
    function palette() {
      var d = dark();
      return {
        bg: css('--entry', d ? '#2e2e33' : '#fefefc'), ink: css('--primary', d ? '#dadadb' : '#1e1e1e'),
        sub: css('--secondary', d ? '#9b9c9d' : '#6c6c6c'), city: d ? '#3d4a4c' : '#e3ebe6', cityLine: d ? '#56686b' : '#c4d6cf',
        cityOn: d ? '#4f7a7c' : '#a9d3c8', cityEdge: d ? '#7fb3b0' : '#5f9e90', dot: d ? '#ffd27a' : '#c2410c', halo: d ? 'rgba(255,210,122,.35)' : 'rgba(194,65,12,.25)'
      };
    }
    function hue(f) { return 'hsl(' + (178 - 162 * f) + ' 61% ' + (dark() ? '58%' : '42%') + ')'; }

    function size() {
      var r = canvas.getBoundingClientRect(), d = window.devicePixelRatio || 1;
      canvas.width = Math.max(1, Math.round(r.width * d)); canvas.height = Math.max(1, Math.round(r.height * d));
      var ctx = canvas.getContext('2d'); ctx.setTransform(d, 0, 0, d, 0, 0);
      return { ctx: ctx, w: r.width, h: r.height };
    }

    // Per-proof precomputation: screen positions, city-to-city transitions, labels.
    function prepare(w, h) {
      var cs = S.data.cities, p = S.proof, phone = w < 500;
      var xs = cs.map(function (c) { return c.x; }), ys = cs.map(function (c) { return c.y; });
      var x0 = Math.min.apply(null, xs), x1 = Math.max.apply(null, xs), y0 = Math.min.apply(null, ys), y1 = Math.max.apply(null, ys);
      var padX = phone ? 26 : Math.min(70, w * 0.09), padY = phone ? 24 : 34;
      function xy(x, y) { return [padX + (x - x0) / (x1 - x0) * (w - 2 * padX), padY + (y - y0) / (y1 - y0) * (h - 2 * padY)]; }
      var maxP = Math.max.apply(null, cs.map(function (c) { return c.papers; }));
      var cities = cs.map(function (c) {
        var q = xy(c.x, c.y);
        return { name: c.name, x: q[0], y: q[1], r: Math.sqrt((phone ? 20 : 30) + (phone ? 150 : 260) * c.papers / maxP), on: false, n: 0 };
      });
      var pts = p.pts.map(function (a) { var q = xy(a[0], a[1]); return { x: q[0], y: q[1], c: a[2], s: a[3] }; });
      pts.forEach(function (q, k) { cities[q.c].on = true; cities[q.c].n += (k + 1 < pts.length ? pts[k + 1].s : p.steps) - q.s; });
      var trans = [];
      for (var i = 1; i < pts.length; i++) if (pts[i].c !== pts[i - 1].c) trans.push({ s: pts[i].s, a: pts[i - 1].c, b: pts[i].c });
      S.pre = { w: w, h: h, phone: phone, cities: cities, pts: pts, trans: trans, labels: placeLabels(cities, w, h, phone) };
    }

    function placeLabels(cities, w, h, phone) {
      var ctx = canvas.getContext('2d'), font = (phone ? '600 10px' : '600 11px') + ' system-ui, -apple-system, sans-serif',
          fontOff = (phone ? '9.5px' : '10.5px') + ' system-ui, -apple-system, sans-serif';
      var boxes = cities.map(function (c) { return [c.x - c.r - 1, c.y - c.r - 1, c.x + c.r + 1, c.y + c.r + 1]; }), out = [];
      function hit(a, b) { return a[0] < b[2] + 2 && a[2] + 2 > b[0] && a[1] < b[3] + 2 && a[3] + 2 > b[1]; }
      var byR = function (a, b) { return cities[b].r - cities[a].r; }, idx = cities.map(function (c, i) { return i; });
      var order = idx.filter(function (i) { return cities[i].on; }).sort(byR)
        .concat(phone ? [] : idx.filter(function (i) { return !cities[i].on; }).sort(byR));
      order.forEach(function (i) {
        var c = cities[i], f = c.on ? font : fontOff; ctx.font = f;
        var tw = ctx.measureText(c.name).width + 6, bh = 14, best = null;
        (c.on ? [c.r + 9, c.r + 18, c.r + 30, c.r + 46, c.r + 66] : [c.r + 7, c.r + 14, c.r + 24]).forEach(function (rad) {
          for (var k = 0; k < 12; k++) {
            var a = Math.PI / 2 + k * Math.PI / 6, x = c.x + Math.cos(a) * rad, y = c.y + Math.sin(a) * rad * 0.8;
            x = Math.max(tw / 2 + 2, Math.min(w - tw / 2 - 2, x)); y = Math.max(bh / 2 + 2, Math.min(h - bh / 2 - 2, y));
            var box = [x - tw / 2, y - bh / 2, x + tw / 2, y + bh / 2];
            if (boxes.some(function (b) { return hit(box, b); })) continue;
            var d = Math.hypot(x - c.x, y - c.y);
            if (!best || d < best.d) best = { x: x, y: y, box: box, d: d };
          }
        });
        if (best) { boxes.push(best.box); out.push({ i: i, x: best.x, y: best.y, far: best.d > c.r + 24, font: f }); }
      });
      return out;
    }

    function draw() {
      if (!S.proof) return;
      var g = size(), ctx = g.ctx, P = palette();
      if (!S.pre || S.pre.w !== g.w || S.pre.h !== g.h || S.pre.key !== S.proof.key) { prepare(g.w, g.h); S.pre.key = S.proof.key; }
      var pre = S.pre, cities = pre.cities, pts = pre.pts, N = S.proof.steps, sel = S.pin >= 0 ? S.pin : S.hover;
      var upto = S.mode === 'dot' ? S.t * (N - 1) : N; // steps drawn so far
      ctx.clearRect(0, 0, g.w, g.h);

      // Field circles; the ones this proof visits are tinted.
      cities.forEach(function (c, i) {
        ctx.beginPath(); ctx.arc(c.x, c.y, c.r, 0, 2 * Math.PI);
        ctx.fillStyle = c.on ? P.cityOn : P.city; ctx.globalAlpha = c.on ? 1 : 0.4; ctx.fill();
        ctx.strokeStyle = c.on ? P.cityEdge : P.cityLine; ctx.lineWidth = c.on ? 1.4 : 1; ctx.stroke(); ctx.globalAlpha = 1;
      });

      // Steps inside one field: faint short strokes.
      ctx.lineWidth = 0.7;
      for (var i = 1; i < pts.length && pts[i].s <= upto; i++) {
        if (pts[i].c !== pts[i - 1].c) continue;
        ctx.beginPath(); ctx.moveTo(pts[i - 1].x, pts[i - 1].y); ctx.lineTo(pts[i].x, pts[i].y);
        ctx.strokeStyle = hue(pts[i].s / N); ctx.globalAlpha = 0.12; ctx.stroke();
      }
      ctx.globalAlpha = 1;

      // Moves between fields: one curved line per pair of fields, wider when used more often.
      var arcs = {};
      for (var j = 0; j < pre.trans.length && pre.trans[j].s <= upto; j++) {
        var tr = pre.trans[j], a = Math.min(tr.a, tr.b), b = Math.max(tr.a, tr.b), k = a + '|' + b;
        var v = arcs[k] || (arcs[k] = { a: a, b: b, n: 0, sum: 0 }); v.n++; v.sum += tr.s / N;
      }
      Object.keys(arcs).map(function (k) { return arcs[k]; }).sort(function (u, v) { return u.n - v.n; }).forEach(function (v) {
        var p = cities[v.a], q = cities[v.b], dx = q.x - p.x, dy = q.y - p.y, len = Math.hypot(dx, dy) || 1, bend = Math.min(22, len * 0.12);
        ctx.beginPath(); ctx.moveTo(p.x, p.y);
        ctx.quadraticCurveTo((p.x + q.x) / 2 - dy / len * bend, (p.y + q.y) / 2 + dx / len * bend, q.x, q.y);
        ctx.strokeStyle = hue(v.sum / v.n); ctx.globalAlpha = 0.32; ctx.lineWidth = 0.9 + Math.min(3.4, Math.log2(v.n + 1) * 0.5); ctx.stroke();
      });
      ctx.globalAlpha = 1;

      // The moving dot, its recent trail and the field it is in.
      var cur = null;
      if (S.mode === 'dot') {
        var lo = 0, hi = pts.length - 1;
        while (lo < hi) { var mid = (lo + hi + 1) >> 1; if (pts[mid].s <= upto) lo = mid; else hi = mid - 1; }
        var A = pts[lo], B = pts[Math.min(lo + 1, pts.length - 1)], f = B.s > A.s ? Math.min(1, (upto - A.s) / (B.s - A.s)) : 0;
        cur = { x: A.x + (B.x - A.x) * f, y: A.y + (B.y - A.y) * f, c: f > 0.5 ? B.c : A.c, step: Math.round(upto) + 1 };
        var c = cities[cur.c];
        ctx.beginPath(); ctx.arc(c.x, c.y, c.r + 3, 0, 2 * Math.PI); ctx.strokeStyle = P.dot; ctx.lineWidth = 2; ctx.stroke();
        for (var z = Math.max(1, lo - 40); z <= lo; z++) {
          ctx.beginPath(); ctx.moveTo(pts[z - 1].x, pts[z - 1].y); ctx.lineTo(pts[z].x, pts[z].y);
          ctx.strokeStyle = P.dot; ctx.globalAlpha = 0.15 + 0.6 * (z - lo + 40) / 40; ctx.lineWidth = 1.6; ctx.stroke();
        }
        ctx.globalAlpha = 1;
        ctx.beginPath(); ctx.arc(cur.x, cur.y, 9, 0, 2 * Math.PI); ctx.fillStyle = P.halo; ctx.fill();
        ctx.beginPath(); ctx.arc(cur.x, cur.y, 4.5, 0, 2 * Math.PI); ctx.fillStyle = P.dot; ctx.fill();
        ctx.strokeStyle = P.bg; ctx.lineWidth = 1.5; ctx.stroke();
      }

      // Labels for the fields this proof visits.
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      pre.labels.forEach(function (L) {
        var c = cities[L.i];
        if (L.far) { ctx.beginPath(); ctx.moveTo(c.x, c.y); ctx.lineTo(L.x, L.y); ctx.strokeStyle = P.sub; ctx.globalAlpha = 0.45; ctx.lineWidth = 0.7; ctx.stroke(); ctx.globalAlpha = 1; }
        ctx.font = L.font; ctx.fillStyle = cur && cur.c === L.i ? P.dot : c.on ? P.ink : P.sub; ctx.globalAlpha = c.on || L.i === sel ? 1 : 0.7;
        ctx.shadowColor = P.bg; ctx.shadowBlur = 4; ctx.fillText(c.name, L.x, L.y); ctx.shadowBlur = 0; ctx.globalAlpha = 1;
      });
      if (sel >= 0) {
        var hc = cities[sel];
        ctx.beginPath(); ctx.arc(hc.x, hc.y, hc.r + 3.5, 0, 2 * Math.PI); ctx.strokeStyle = P.ink; ctx.lineWidth = 1.5; ctx.stroke();
      }
      showTip();

      status.textContent = cur
        ? 'Step ' + cur.step.toLocaleString('en-US') + ' of ' + N.toLocaleString('en-US') + ' · ' + S.data.cities[cur.c].name
        : '';
    }

    // Hover (mouse) or tap (touch) a circle: its field name, a plain gloss and how much of this proof lies there.
    function cityAt(e, slack) {
      if (!S.pre) return -1;
      var r = canvas.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top, best = -1, bd = 1e9;
      S.pre.cities.forEach(function (c, i) { var d = Math.hypot(c.x - x, c.y - y) - c.r; if (d < slack && d < bd) { bd = d; best = i; } });
      return best;
    }
    function showTip() {
      var i = S.pin >= 0 ? S.pin : S.hover;
      if (i < 0 || !S.pre) { tip.hidden = true; return; }
      var c = S.pre.cities[i], N = S.proof.steps, pct = 100 * c.n / N, name = S.proof.label.split(' (')[0];
      tip.innerHTML = '<b></b><span class="pa-tip-gloss"></span><span class="pa-tip-use"></span>';
      tip.querySelector('b').textContent = c.name;
      tip.querySelector('.pa-tip-gloss').textContent = glosses[i] || '';
      tip.querySelector('.pa-tip-use').textContent = c.on
        ? (pct < 1 ? 'Under 1%' : Math.round(pct) + '%') + ' of the steps of ' + name
        : 'Not used by ' + name;
      tip.classList.toggle('off', !c.on); tip.hidden = false;
      var w = tip.offsetWidth, h = tip.offsetHeight, W = S.pre.w;
      var left = Math.max(2, Math.min(W - w - 2, c.x - w / 2)), top = c.y - c.r - h - 8;
      if (top < 2) top = c.y + c.r + 8;
      tip.style.left = left + 'px'; tip.style.top = top + 'px';
    }
    canvas.addEventListener('pointermove', function (e) {
      if (e.pointerType !== 'mouse') return;
      var i = cityAt(e, 6); canvas.style.cursor = i >= 0 ? 'pointer' : '';
      if (i !== S.hover) { S.hover = i; if (!S.playing) draw(); else showTip(); }
    });
    canvas.addEventListener('pointerleave', function () { if (S.hover >= 0) { S.hover = -1; if (!S.playing) draw(); else showTip(); } });
    canvas.addEventListener('click', function (e) { // a tap (or click) pins the name; tapping empty space clears it
      var i = cityAt(e, 14); S.pin = i === S.pin ? -1 : i; if (!S.playing) draw(); else showTip();
    });

    function frame(now) {
      if (!S.playing) return;
      S.t = Math.min(1, (now - S.t0) / DURATION);
      draw();
      if (S.t >= 1) { S.playing = false; btnReplay.textContent = 'Replay'; return; }
      S.raf = requestAnimationFrame(frame);
    }
    function play() {
      cancelAnimationFrame(S.raf); S.t = 0; S.t0 = performance.now(); S.playing = true; btnReplay.textContent = 'Restart';
      S.raf = requestAnimationFrame(frame);
    }
    function setMode(m) {
      S.mode = m; btnLines.setAttribute('aria-pressed', m === 'lines'); btnDot.setAttribute('aria-pressed', m === 'dot');
      btnReplay.hidden = m !== 'dot';
      if (m === 'dot') play(); else { S.playing = false; cancelAnimationFrame(S.raf); S.t = 1; draw(); }
    }
    function setProof(k) {
      S.proof = S.data.proofs.filter(function (p) { return p.key === k; })[0]; S.pre = null; S.pin = -1;
      note.textContent = S.proof.fields + ' fields, ' + S.proof.steps.toLocaleString('en-US') + ' steps. ' + S.proof.note;
      markSummary();
      if (S.mode === 'dot') play(); else draw();
    }

    // Summary bars under the map: one bar per proof for two measures that do not depend on step order.
    // Data: static/proof-atlas/atlas-summary.json (pipeline scripts/summary_measures.py). Rows also pick the proof.
    var sumRoot = root.querySelector('.pa-summary'), sumRows = [];
    var SCALE = { eff: 12, cross: 0.4 }; // fixed linear axes from 0: 12 fields is the most any proof here touches
    function markSummary() {
      sumRows.forEach(function (r) { var on = S.proof && r.key === S.proof.key; r.el.classList.toggle('on', on); r.el.setAttribute('aria-pressed', on); });
    }
    function buildSummary(sd) {
      sumRoot.querySelectorAll('.pa-sum-panel').forEach(function (panel) {
        var m = panel.getAttribute('data-measure'), box = panel.querySelector('.pa-sum-rows');
        var list = groups.length ? [] : sd.proofs;
        groups.forEach(function (g, gi) {
          var head = document.createElement('div'); head.className = 'pa-sum-group pa-g' + gi; head.textContent = g.label; box.appendChild(head);
          g.keys.forEach(function (k) { var p = sd.proofs.filter(function (q) { return q.key === k; })[0]; if (p) { addRow(p, gi); } });
        });
        list.forEach(addRow);
        function addRow(p, gi) {
          var v = p[m], el = document.createElement('button');
          el.type = 'button'; el.className = 'pa-sum-row' + (gi === undefined ? '' : ' pa-g' + gi);
          var txt = m === 'eff' ? v.toFixed(1) : Math.round(v * 100) + '%';
          el.title = m === 'eff'
            ? p.short + ': ' + v.toFixed(1) + ' effective fields (steps in ' + p.fields + ' fields, ' + p.steps.toLocaleString('en-US') + ' steps)'
            : p.short + ': ' + p.crossEdges.toLocaleString('en-US') + ' of ' + p.edges.toLocaleString('en-US') + ' dependencies link two fields (' + txt + ')';
          el.setAttribute('aria-label', el.title);
          el.innerHTML = '<span class="pa-sum-name"></span><span class="pa-sum-track"><span class="pa-sum-bar"></span></span><span class="pa-sum-val"></span>';
          el.querySelector('.pa-sum-name').textContent = p.short;
          el.querySelector('.pa-sum-val').textContent = txt;
          el.querySelector('.pa-sum-bar').style.width = Math.min(100, 100 * v / SCALE[m]) + '%';
          el.addEventListener('click', function () { select.value = p.key; setProof(p.key); });
          box.appendChild(el); sumRows.push({ key: p.key, el: el });
        }
      });
      markSummary();
    }

    fetch(root.getAttribute('data-src')).then(function (r) { return r.json(); }).then(function (d) {
      S.data = d;
      var opt = function (p) { return p ? '<option value="' + p.key + '">' + p.label + '</option>' : ''; },
          byKey = function (k) { return d.proofs.filter(function (p) { return p.key === k; })[0]; };
      select.innerHTML = groups.length
        ? groups.map(function (g) { return '<optgroup label="' + g.label + '">' + g.keys.map(function (k) { return opt(byKey(k)); }).join('') + '</optgroup>'; }).join('')
        : d.proofs.map(opt).join('');
      var gsrc = root.getAttribute('data-glosses');
      if (gsrc) fetch(gsrc).then(function (r) { return r.json(); }).then(function (g) { glosses = g.glosses || []; showTip(); }).catch(function () {});
      select.addEventListener('change', function () { setProof(select.value); });
      btnLines.addEventListener('click', function () { setMode('lines'); });
      btnDot.addEventListener('click', function () { setMode('dot'); });
      btnReplay.addEventListener('click', play);
      // A #atlas=dot&proof=rh hash wins; otherwise the page's own default (shortcode mode=/proof=), else lines and the first proof.
      var mode = (location.hash.match(/atlas=(\w+)/) || [])[1] || root.getAttribute('data-mode'),
          pk = (location.hash.match(/proof=(\w+)/) || [])[1] || root.getAttribute('data-proof');
      if (pk) select.value = pk;
      setProof(select.value);
      if (mode === 'dot') setMode('dot');
      var tm = (location.hash.match(/t=([\d.]+)/) || [])[1]; // for screenshots: freeze the dot at a fraction of the proof
      if (tm && S.mode === 'dot') { S.playing = false; cancelAnimationFrame(S.raf); S.t = +tm; draw(); }
      if (sumRoot) fetch(sumRoot.getAttribute('data-src')).then(function (r) { return r.json(); }).then(buildSummary)
        .catch(function () { sumRoot.hidden = true; });
      var rt; window.addEventListener('resize', function () { clearTimeout(rt); rt = setTimeout(function () { S.pre = null; draw(); }, 80); });
      new MutationObserver(function () { S.pre = null; draw(); }).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
    }).catch(function (e) { note.textContent = 'The figure could not load (' + e + ').'; });
  }
  document.querySelectorAll('.pa-embed').forEach(init);
})();
