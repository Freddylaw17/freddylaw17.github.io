/* Export the current map as one image that can be read on its own (1600 x 900, for a slide).
   Shared by the London and Hong Kong maps. No outside code. The map is redrawn from the
   Leaflet layers themselves, not copied from the screen, so it does not depend on window size.
   exportMapImage(map, L, cfg) -> Promise<{blob, canvas, text}>
   cfg: {title:[..], legend:{title, mean, swatches:[css colours], lo, hi, notes:[..]}, footer:[..],
         url, sel:{lat,lng}|null, bg, ink} */
(function () {
  const W = 1600, H = 900, HEAD = 104, FOOT = 92, MH = H - HEAD - FOOT;
  const CJK = /[⺀-鿿豈-﫿＀-￯]/;
  function tokens(t) { const out = []; let w = ''; for (const ch of String(t)) { if (ch === ' ') { if (w) out.push(w); w = ''; out.push(' '); } else if (CJK.test(ch)) { if (w) out.push(w); w = ''; out.push(ch); } else w += ch; } if (w) out.push(w); return out; }
  function wrap(ctx, text, maxW) { const lines = []; let cur = ''; for (const tk of tokens(text)) { const next = cur + tk; if (ctx.measureText(next.trim()).width > maxW && cur.trim()) { lines.push(cur.trim()); cur = tk === ' ' ? '' : tk; } else cur = next; } if (cur.trim()) lines.push(cur.trim()); return lines; }
  function rr(ctx, x, y, w, h, r) { ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r); ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath(); }
  const zOf = (map, name) => { const p = map.getPane(name); const z = p ? parseInt(getComputedStyle(p).zIndex, 10) : NaN; return isNaN(z) ? 400 : z; };
  const shown = el => { if (!el) return false; const c = getComputedStyle(el); return c.display !== 'none' && c.visibility !== 'hidden' && +c.opacity > 0.05; };

  function drawMap(ctx, map, L, cfg) {
    const z = map.getZoom(), c = map.project(map.getCenter(), z), sz = map.getSize();
    const s = Math.min(W / sz.x, MH / sz.y), ox = W / 2, oy = HEAD + MH / 2;
    const P = ll => { const p = map.project(ll, z); return [(p.x - c.x) * s + ox, (p.y - c.y) * s + oy]; };
    const inView = (x, y, pad) => x > -pad && x < W + pad && y > HEAD - pad && y < H - FOOT + pad;
    const items = []; let n = 0;
    map.eachLayer(l => { n++;
      if (L.TileLayer && l instanceof L.TileLayer) items.push([zOf(map, l.options.pane || 'tilePane') + (l.options.zIndex || 0) / 1000, n, 'tile', l]);
      else if (L.CircleMarker && l instanceof L.CircleMarker) items.push([zOf(map, l.options.pane || 'overlayPane'), n, 'circle', l]);
      else if (L.Polyline && l instanceof L.Polyline) items.push([zOf(map, l.options.pane || 'overlayPane'), n, 'path', l]);
      else if (L.Tooltip && l instanceof L.Tooltip) { if (l.options.permanent) items.push([zOf(map, 'tooltipPane'), n, 'label', l]); }
      else if (L.Marker && l instanceof L.Marker) items.push([zOf(map, l.options.pane || 'markerPane'), n, 'label', l]);
    });
    items.sort((a, b) => a[0] - b[0] || a[1] - b[1]);
    ctx.save(); ctx.beginPath(); ctx.rect(0, HEAD, W, MH); ctx.clip();
    ctx.fillStyle = cfg.bg || '#eef0f3'; ctx.fillRect(0, HEAD, W, MH);
    const stroke = o => { if (o.stroke === false || !(o.weight > 0) || o.opacity === 0) return; ctx.globalAlpha = o.opacity == null ? 1 : o.opacity; ctx.strokeStyle = o.color || '#3388ff'; ctx.lineWidth = Math.max(.5, o.weight * s); ctx.lineJoin = 'round'; ctx.stroke(); ctx.globalAlpha = 1; };
    const fill = (o, rule) => { if (!o.fill || o.fillOpacity === 0) return; ctx.globalAlpha = o.fillOpacity == null ? .2 : o.fillOpacity; ctx.fillStyle = o.fillColor || o.color || '#3388ff'; ctx.fill(rule || 'nonzero'); ctx.globalAlpha = 1; };
    /* a few dots are drawn large enough to find on a slide; thousands keep their screen size */
    const nC = items.filter(i => i[2] === 'circle').length, minR = nC > 400 ? 1.5 : nC > 60 ? 3 : 4.5;
    const labels = [];
    for (const [, , kind, l] of items) {
      if (kind === 'tile') { const ts = l.getTileSize(), op = l.options.opacity == null ? 1 : l.options.opacity; if (!op) continue;
        for (const k in (l._tiles || {})) { const t = l._tiles[k], el = t.el; if (!el || !el.complete || !el.naturalWidth) continue;
          let same = false; try { const u = new URL(el.currentSrc || el.src, location.href); same = u.origin === location.origin || u.protocol === 'data:' || u.protocol === 'blob:'; } catch (e) {}
          if (!same) continue;
          const sc = map.getZoomScale(z, t.coords.z), x = (t.coords.x * ts.x * sc - c.x) * s + ox, y = (t.coords.y * ts.y * sc - c.y) * s + oy, w = ts.x * sc * s, h = ts.y * sc * s;
          if (!inView(x + w / 2, y + h / 2, Math.max(w, h))) continue;
          ctx.globalAlpha = op; try { ctx.drawImage(el, x, y, w + .6, h + .6); } catch (e) {} ctx.globalAlpha = 1; } }
      else if (kind === 'circle') { const o = l.options, ll = l.getLatLng(); if (!ll) continue; const [x, y] = P(ll), r = Math.max(minR, (l._radius || o.radius || 4) * s);
        if (!inView(x, y, r + 4)) continue; ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); fill(Object.assign({fill: true}, o)); stroke(o); }
      else if (kind === 'path') { const o = l.options, isPoly = L.Polygon && l instanceof L.Polygon;
        try { const b = l.getBounds(); if (b && b.isValid()) { const [x1, y1] = P(b.getNorthWest()), [x2, y2] = P(b.getSouthEast()); if (x2 < 0 || x1 > W || y2 < HEAD || y1 > H - FOOT) continue; } } catch (e) {}
        const rings = []; (function walk(a) { if (!a || !a.length) return; if (a[0] && a[0].lat !== undefined) rings.push(a); else a.forEach(walk); })(l.getLatLngs());
        ctx.beginPath(); for (const ring of rings) { ring.forEach((ll, i) => { const [x, y] = P(ll); i ? ctx.lineTo(x, y) : ctx.moveTo(x, y); }); if (isPoly) ctx.closePath(); }
        if (isPoly) fill(Object.assign({fill: true}, o), 'evenodd'); stroke(o); }
      else { const el = kind === 'label' && (l._icon || l._container), ll = l.getLatLng ? l.getLatLng() : l._latlng; if (!el || !ll || !shown(el)) continue;
        const inner = el.firstElementChild && shown(el.firstElementChild) ? el.firstElementChild : el; const txt = (el.textContent || '').replace(/\s+/g, ' ').trim(); if (!txt || txt.length > 60) continue;
        const cs = getComputedStyle(inner), [x, y] = P(ll); if (!inView(x, y, 40)) continue; labels.push([x, y, txt, parseFloat(cs.fontSize) || 12, cs.fontWeight || '600']); }
    }
    if (cfg.sel) { const [x, y] = P(cfg.sel); ctx.beginPath(); ctx.arc(x, y, 9 * Math.max(1, s * .8), 0, Math.PI * 2); ctx.lineWidth = 6; ctx.strokeStyle = '#fff'; ctx.stroke(); ctx.lineWidth = 3; ctx.strokeStyle = '#17142e'; ctx.stroke(); }
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
    for (const [x, y, txt, fs, fw] of labels) { ctx.font = `${fw} ${Math.round(Math.min(22, Math.max(13, fs * s)))}px ${cfg.font}`; ctx.lineWidth = 4; ctx.strokeStyle = 'rgba(255,255,255,.92)'; ctx.strokeText(txt, x, y); ctx.fillStyle = '#1c2030'; ctx.fillText(txt, x, y); }
    ctx.restore();
    return {labels: labels.length, layers: items.length};
  }

  function drawLegend(ctx, cfg) { const g = cfg.legend; if (!g || !g.title) return;
    const bw = 430, pad = 16, iw = bw - pad * 2, rows = []; ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
    const add = (text, font, color, gap) => { ctx.font = font; wrap(ctx, text, iw).forEach((ln, i) => rows.push({ln, font, color, h: parseInt(font.match(/(\d+)px/)[1], 10) * 1.32 + (i ? 0 : gap || 0)})); };
    add(g.title, `700 19px ${cfg.font}`, '#17142e', 0);
    if (g.mean) add(g.mean, `600 16px ${cfg.font}`, '#17142e', 4);
    const hasBar = g.swatches && g.swatches.length > 1; if (hasBar) rows.push({bar: 1, h: 44});
    (g.notes || []).filter(Boolean).forEach(t => add(t, `500 14px ${cfg.font}`, '#4a5063', 6));
    const bh = rows.reduce((a, r) => a + r.h, 0) + pad * 2 - 4, x = 20, y = H - FOOT - 20 - bh;
    ctx.save(); ctx.shadowColor = 'rgba(0,0,0,.18)'; ctx.shadowBlur = 14; ctx.shadowOffsetY = 3; rr(ctx, x, y, bw, bh, 12); ctx.fillStyle = 'rgba(255,255,255,.96)'; ctx.fill(); ctx.restore();
    let cy = y + pad;
    for (const r of rows) { if (r.bar) { const sw = iw / g.swatches.length; g.swatches.forEach((c, i) => { ctx.fillStyle = c; ctx.fillRect(x + pad + i * sw, cy + 6, sw + .5, 16); });
        ctx.strokeStyle = 'rgba(0,0,0,.25)'; ctx.lineWidth = 1; ctx.strokeRect(x + pad, cy + 6, iw, 16);
        ctx.font = `500 13px ${cfg.font}`; ctx.fillStyle = '#4a5063'; ctx.textAlign = 'left'; ctx.fillText(g.lo || '', x + pad, cy + 38); ctx.textAlign = 'right'; ctx.fillText(g.hi || '', x + pad + iw, cy + 38); ctx.textAlign = 'left'; }
      else { ctx.font = r.font; ctx.fillStyle = r.color; ctx.fillText(r.ln, x + pad, cy + r.h - 5); }
      cy += r.h; }
  }

  function drawChrome(ctx, cfg) {
    ctx.fillStyle = '#fff'; ctx.fillRect(0, 0, W, HEAD); ctx.fillRect(0, H - FOOT, W, FOOT);
    ctx.fillStyle = '#d9dce4'; ctx.fillRect(0, HEAD - 1, W, 1); ctx.fillRect(0, H - FOOT, W, 1);
    const title = cfg.title.filter(Boolean).join('  ｜  '); let fs = 30, lines; ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
    do { ctx.font = `700 ${fs}px ${cfg.font}`; lines = wrap(ctx, title, W - 56); fs -= 2; } while (lines.length > 2 && fs >= 18);
    fs += 2; lines = lines.slice(0, 3); const lh = fs * 1.28, top = (HEAD - lines.length * lh) / 2;
    ctx.fillStyle = '#17142e'; lines.forEach((ln, i) => ctx.fillText(ln, 28, top + lh * (i + 1) - fs * .22));
    ctx.font = `500 16px ${cfg.font}`; ctx.fillStyle = '#4a5063'; const fl = []; cfg.footer.filter(Boolean).forEach(t => wrap(ctx, t, W - 56).forEach(l => fl.push(l)));
    fl.slice(0, 2).forEach((ln, i) => ctx.fillText(ln, 28, H - FOOT + 28 + i * 22));
    if (cfg.url) { let us = 17; do { ctx.font = `600 ${us}px ui-monospace,Menlo,Consolas,monospace`; us--; } while (ctx.measureText(cfg.url).width > W - 56 && us > 9); ctx.fillStyle = '#3b2a8c'; ctx.fillText(cfg.url, 28, H - 14); }
  }

  window.exportMapImage = function (map, L, cfg) {
    cfg = Object.assign({font: getComputedStyle(document.body).fontFamily || 'sans-serif', title: [], footer: []}, cfg);
    const cv = document.createElement('canvas'); cv.width = W; cv.height = H; const ctx = cv.getContext('2d');
    ctx.fillStyle = '#fff'; ctx.fillRect(0, 0, W, H);
    const stats = drawMap(ctx, map, L, cfg); drawLegend(ctx, cfg); drawChrome(ctx, cfg);
    const text = [cfg.title.filter(Boolean).join(' ｜ '), cfg.legend && [cfg.legend.title, cfg.legend.mean].concat(cfg.legend.notes || []).filter(Boolean).join(' · '), cfg.footer.filter(Boolean).join(' · '), cfg.url].filter(Boolean).join('\n');
    return new Promise((res, rej) => { try { cv.toBlob(b => b ? res({blob: b, canvas: cv, text, stats}) : rej(new Error('The image could not be made')), 'image/png'); } catch (e) { rej(e); } });
  };
  window.saveMapImage = function (r, name) { const u = URL.createObjectURL(r.blob), a = document.createElement('a'); a.href = u; a.download = name; document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(u), 4000); };
})();
