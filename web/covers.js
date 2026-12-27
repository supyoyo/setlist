/* Forty invented record sleeves, painted in code. Defines window.SAMPLE_ALBUMS only.
   Every cover is drawn in a 1000 x 1000 unit space and scaled to the asked size. */
(function () {
  'use strict';
  const PI = Math.PI, TAU = PI * 2, { sin, cos, abs, min, max, floor, sqrt, pow, hypot } = Math;
  const SANS = '"Helvetica Neue",Helvetica,Arial,sans-serif', SERIF = 'Georgia,"Times New Roman",serif',
    MONO = 'ui-monospace,Menlo,"Courier New",monospace';
  const list = [];

  // ---------- helpers ----------
  function prng(a) {
    a = (a * 2654435761) >>> 0;
    return function (lo, hi) {
      a = (a + 0x6D2B79F5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      t = ((t ^ (t >>> 14)) >>> 0) / 4294967296;
      return lo === undefined ? t : lo + (hi - lo) * t;
    };
  }
  const canvas = n => { const k = document.createElement('canvas'); k.width = k.height = n; return k; };
  const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v;
  const mix = (a, b, t) => a + (b - a) * t;
  const ss = (a, b, v) => { v = clamp((v - a) / (b - a)); return v * v * (3 - 2 * v); };
  const rgb = h => [1, 3, 5].map(i => parseInt(h.substr(i, 2), 16));

  // value noise
  const V = new Float32Array(65536);
  { const r = prng(77); for (let i = 0; i < 65536; i++) V[i] = r(); }
  function noise(x, y) {
    const xi = floor(x), yi = floor(y); let u = x - xi, v = y - yi;
    u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v);
    const x0 = xi & 255, x1 = (xi + 1) & 255, y0 = (yi & 255) << 8, y1 = ((yi + 1) & 255) << 8;
    const a = V[y0 + x0], b = V[y0 + x1], c = V[y1 + x0], d = V[y1 + x1];
    return a + (b - a) * u + (c - a + (a - b - c + d) * u) * v;
  }
  function fbm(x, y, o) {
    let s = 0, a = .5;
    for (; o--; a *= .5) { s += a * noise(x, y); x = x * 2.03 + 17.1; y = y * 2.03 + 9.7; }
    return s;
  }
  // colour ramp lookup: ramp('#hex', '#hex', ...) evenly spaced, or [pos,'#hex'] pairs
  function ramp(...st) {
    st = st.map((v, i) => Array.isArray(v) ? [v[0], rgb(v[1])] : [i / (st.length - 1), rgb(v)]);
    const T = new Float32Array(771);
    for (let i = 0, k = 0; i < 257; i++) {
      const t = i / 256;
      while (k < st.length - 2 && t > st[k + 1][0]) k++;
      const f = clamp((t - st[k][0]) / (st[k + 1][0] - st[k][0]));
      for (let j = 0; j < 3; j++) T[i * 3 + j] = mix(st[k][1][j], st[k + 1][1][j], f);
    }
    return (t, o) => { const i = floor(clamp(t) * 256) * 3; o[0] = T[i]; o[1] = T[i + 1]; o[2] = T[i + 2]; };
  }
  const tint = (o, col, t) => { for (let j = 0; j < 3; j++) o[j] += (col[j] - o[j]) * t; };
  const gain = (o, k) => { o[0] *= k; o[1] *= k; o[2] *= k; };
  // per-pixel picture, fn(x, y, out, index) with x,y in 0..1, laid over the whole sleeve
  function pixels(c, n, fn) {
    const k = canvas(n), x = k.getContext('2d'), d = x.createImageData(n, n), o = [0, 0, 0];
    for (let j = 0, i = 0; j < n; j++) for (let q = 0; q < n; q++, i++) {
      fn((q + .5) / n, (j + .5) / n, o, i);
      d.data[i * 4] = o[0]; d.data[i * 4 + 1] = o[1]; d.data[i * 4 + 2] = o[2]; d.data[i * 4 + 3] = 255;
    }
    x.putImageData(d, 0, 0);
    c.drawImage(k, 0, 0, 1000, 1000);
  }
  function field(n, fn) {
    const f = new Float32Array(n * n);
    for (let j = 0, i = 0; j < n; j++) for (let q = 0; q < n; q++) f[i++] = fn((q + .5) / n, (j + .5) / n);
    return f;
  }
  let tile;
  function grain(c, amt, mode) {
    if (!tile) {
      tile = canvas(256);
      const x = tile.getContext('2d'), d = x.createImageData(256, 256), r = prng(5);
      for (let i = 0; i < 65536; i++) {
        d.data[i * 4] = d.data[i * 4 + 1] = d.data[i * 4 + 2] = 127 + (r() + r() + r() - 1.5) * 150;
        d.data[i * 4 + 3] = 255;
      }
      x.putImageData(d, 0, 0);
    }
    c.save();
    c.globalAlpha = amt * min(1, .25 + unit(c));
    c.globalCompositeOperation = mode || 'overlay';
    const g = max(1, Math.round(unit(c) * 1.6)) / unit(c); // whole device pixels, so the grain never beats
    c.scale(g, g);
    c.fillStyle = c.createPattern(tile, 'repeat');
    c.fillRect(0, 0, 1000 / g, 1000 / g);
    c.restore();
  }
  const unit = c => { const m = c.getTransform(); return hypot(m.a, m.b); }; // device px per unit
  const rect = (c, col, x, y, w, h) => { c.fillStyle = col; c.fillRect(x, y, w, h); };
  const disc = (c, col, x, y, r, ry, a) => {
    c.fillStyle = col; c.beginPath(); c.ellipse(x, y, r, ry || r, a || 0, 0, TAU); c.fill();
  };
  const poly = (c, col, p) => {
    c.fillStyle = col; c.beginPath();
    for (let i = 0; i < p.length; i += 2) c.lineTo(p[i], p[i + 1]);
    c.closePath(); c.fill();
  };
  const shape = (c, col, d, rule) => { c.fillStyle = col; c.fill(new Path2D(d), rule || 'nonzero'); };
  const line = (c, col, w, d) => {
    c.strokeStyle = col; c.lineWidth = w; c.lineCap = c.lineJoin = 'round'; c.stroke(new Path2D(d));
  };
  const stops = (g, a) => { a.forEach((v, i) => g.addColorStop(i / (a.length - 1), v)); return g; };
  const lin = (c, x0, y0, x1, y1, ...a) => stops(c.createLinearGradient(x0, y0, x1, y1), a);
  const rad = (c, x, y, r, ...a) => stops(c.createRadialGradient(x, y, 0, x, y, r), a);
  const shadow = (c, col, blur, dx, dy) => {
    const k = unit(c);
    c.shadowColor = col || 'transparent'; c.shadowBlur = (blur || 0) * k;
    c.shadowOffsetX = (dx || 0) * k; c.shadowOffsetY = (dy || 0) * k;
  };
  const at = (c, x, y, a, k, fn) => {
    c.save(); c.translate(x, y); c.rotate(a || 0); c.scale(k || 1, k || 1); fn(); c.restore();
  };
  // text. o: f family, w weight, i italic, a align, s letter-spacing, max = shrink to, fit = stretch to
  function text(c, str, x, y, size, col, o = {}) {
    c.save();
    c.fillStyle = col; c.textBaseline = 'alphabetic'; c.textAlign = 'left';
    c.font = (o.i ? 'italic ' : '') + (o.w || 400) + ' ' + size + 'px ' + (o.f || SANS);
    const sp = o.s || 0, ch = [...str], ws = sp ? ch.map(q => c.measureText(q).width + sp) : null;
    const w = sp ? ws.reduce((a, b) => a + b) - sp : c.measureText(str).width;
    const k = o.fit ? o.fit / w : o.max && w > o.max ? o.max / w : 1;
    c.translate(x - (o.a === 'c' ? w * k / 2 : o.a === 'r' ? w * k : 0), y);
    c.scale(k, 1);
    if (sp) { let p = 0; ch.forEach((q, i) => { c.fillText(q, p, 0); p += ws[i]; }); } else c.fillText(str, 0, 0);
    c.restore();
  }
  function add(name, artist, paint) {
    const n = list.length + 1;
    list.push({
      id: 's' + n, name, artist, type: 'album',
      draw(ctx, s) {
        ctx.save();
        ctx.beginPath(); ctx.rect(0, 0, s, s); ctx.clip();
        ctx.scale(s / 1000, s / 1000);
        ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
        ctx.imageSmoothingEnabled = true; ctx.imageSmoothingQuality = 'high';
        shadow(ctx); ctx.setLineDash([]);
        paint(ctx, prng(n + 100));
        ctx.restore();
      }
    });
  }

  // ---------- 1. vermilion silk ----------
  add('Carmine Weather', 'Odile Marchetta', c => {
    const n = 440, m = n + 1, R = ramp([0, '#3a0209'], [.26, '#a00a0e'], [.5, '#e8230f'], [.74, '#ff4a1f'], [.9, '#ff8a5c'], [1, '#ffd9c0']);
    const H = field(m, (x, y) => {
      const w = fbm(x * 1.5 + 3, y * 1.5 + 8, 2), t = x * 1.5 + y * 2.3 + w * 5.2;
      return .1 * sin(t * 2.1) + .045 * sin(t * 4.7 + w * 6) + .012 * sin(t * 13 + x * 5) + .03 * w;
    });
    pixels(c, n, (x, y, o, i) => {
      i += floor(i / n);
      const gx = (H[i + 1] - H[i]) * n, gy = (H[i + m] - H[i]) * n;
      const l = 1 / sqrt(gx * gx + gy * gy + 1), d = (gx * .55 + gy * .5 + .72) * l;
      R(.04 + .66 * max(0, d) + .3 * pow(max(0, d), 26) + H[i] * .75, o);
    });
    grain(c, .22);
    text(c, 'Carmine', 62, 146, 104, '#fff1e4', { f: SERIF, i: 1, max: 500 });
    text(c, 'Weather', 62, 246, 104, '#fff1e4', { f: SERIF, i: 1, max: 500 });
    text(c, 'ODILE MARCHETTA', 66, 306, 24, '#fff1e4', { w: 500, s: 6 });
  });

  // ---------- 2. nested cut paper ----------
  add('Room Inside a Room', 'Paper Admiral', (c, r) => {
    const cols = ['#ffce2b', '#ff86ad', '#f6f0e1', '#12a27b', '#1b4fdc'];
    const w = [r(0, 6), r(0, 6), r(0, 6)];
    rect(c, '#101a48', 0, 0, 1000, 1000);
    for (let i = 0; i < 26; i++) disc(c, '#f6f0e1', r(330, 680), r(330, 680), r(1.5, 4.5));
    disc(c, '#ff5a36', 520, 500, 84);
    disc(c, '#101a48', 552, 478, 74);
    for (let k = cols.length - 1; k >= 0; k--) {
      const R = 595 - k * 88;
      let d = 'M-90-90H1090V1090H-90Z';
      for (let i = 0; i <= 200; i++) {
        const a = i / 200 * TAU;
        const q = R * (1 + .13 * sin(3 * a + w[0] + k * .6) + .075 * sin(5 * a + w[1] - k * .8) + .035 * sin(8 * a + w[2] + k));
        d += (i ? 'L' : 'M') + (505 + q * cos(a)).toFixed(1) + ' ' + (505 + q * sin(a)).toFixed(1);
      }
      shadow(c, 'rgba(8,10,40,.55)', 34, 9, 16);
      shape(c, cols[k], d + 'Z', 'evenodd');
      shadow(c);
      line(c, 'rgba(255,255,255,.35)', 2.5, d.slice(d.indexOf('Z') + 1) + 'Z');
    }
    grain(c, .16);
  });

  // ---------- 3. house in the snow ----------
  add('The Last House on Linnet Road', 'Halvard & Moss', (c, r) => {
    const S = ramp([0, '#071a33'], [.35, '#123f63'], [.62, '#3f7f93'], [.8, '#a9b9ae'], [1, '#f2c9a0']);
    const N = ramp('#12345a', '#3a6d95', '#86b0c8', '#dfeaec'), p = [0, 0, 0];
    const tree = q => .555 + .03 * noise(q * 4, 3) - .05 * pow(noise(q * 38, 9), 2) - .022 * noise(q * 120, 4);
    pixels(c, 420, (x, y, o) => {
      const h = .625 + .035 * sin(x * 3.2 + .6) + .012 * noise(x * 6, 2);
      S(y / .6 + (fbm(x * 3, y * 9, 4) - .47) * .35, o);
      const t = tree(x); tint(o, [9, 30, 50], .95 * ss(t, t + .005, y));
      if (y < h - .004) return;
      const d = max(0, y - h), u = x + .25 * d, a = fbm(u * 1.7 + 4, d * 6 + 2.4, 2), b = fbm(u * 1.7 + 4.12, d * 6 + 2.7, 2);
      N(.74 - d * 1.05 + (a - b) * 1.9 + (noise(x * 90, y * 160) - .5) * .05, p);
      const g = hypot((x - .672 + d * .3) * 3.1, (y - .69) * 3.1); tint(p, [255, 186, 96], .85 * pow(clamp(1 - g / .7), 1.6));
      tint(o, p, ss(h - .003, h + .002, y));
    });
    for (let i = 0; i < 130; i++) disc(c, 'rgba(235,244,250,' + r(.25, .95).toFixed(2) + ')', r(0, 1000), pow(r(), 1.5) * 430, r(.8, 2.6));
    disc(c, rad(c, 668, 610, 300, 'rgba(255,176,80,.4)', 'rgba(255,176,80,.12)', 'rgba(255,176,80,.03)', 'rgba(255,176,80,0)'), 668, 610, 300);
    for (let i = 0; i < 15; i++) disc(c, 'rgba(20,56,96,.5)', 737 - i * 13 - i * i * 1.7 + (i & 1 ? 8 + i : 0), 684 + i * 7 + i * i * 1.05, 3 + i * .55, 1.6 + i * .32);
    poly(c, '#0a1c30', [548, 560, 548, 672, 775, 672, 775, 560, 700, 478, 620, 478]);
    poly(c, '#142d47', [548, 560, 620, 478, 620, 672, 548, 672]);
    poly(c, '#dbe8ec', [532, 568, 616, 470, 706, 470, 792, 568, 775, 566, 700, 486, 622, 486, 548, 566]);
    poly(c, '#b9d0da', [622, 486, 700, 486, 775, 566, 640, 566]);
    rect(c, '#0a1c30', 716, 440, 24, 62); rect(c, '#e8f1f2', 712, 434, 32, 9);
    rect(c, rad(c, 668, 622, 60, '#fff0bd', '#ffb648'), 640, 592, 56, 58);
    rect(c, '#40210f', 666, 592, 4, 58); rect(c, '#40210f', 640, 619, 56, 4);
    rect(c, '#e08a35', 722, 604, 26, 68);
    for (let i = 0; i < 26; i++) disc(c, `rgba(200,220,226,${.13 - i * .004})`, 728 + i * i * .22 + 9 * sin(i * .45), 426 - i * 10, 8 + i * 1.3);
    grain(c, .3);
  });

  // ---------- 4. type only ----------
  add('Ask Me Again on Sunday', 'Velour Parliament', c => {
    rect(c, '#b9dc8f', 0, 0, 1000, 1000);
    const o = '#5b0f22', q = { w: 900, fit: 900 };
    [['ASK ME', 232, 250], ['AGAIN', 520, 350], ['ON', 610, 96], ['SUNDAY', 930, 395]].forEach(([t, y, h], i) => {
      if (i === 2) return;
      c.save(); c.translate(50, y); c.scale(1, h / 300); text(c, t, 0, 0, 300, o, q); c.restore();
    });
    rect(c, o, 50, 552, 900, 6); rect(c, o, 50, 622, 900, 6);
    text(c, 'on', 500, 607, 62, o, { f: SERIF, i: 1, a: 'c' });
    text(c, 'Velour', 54, 603, 36, o, { w: 700 });
    text(c, 'Parliament', 946, 603, 36, o, { w: 700, a: 'r' });
  });

  // ---------- 5. still life ----------
  add('Quiet Objects', 'Tomasz Wren', c => {
    const n = 400;
    const pot = (x, b, col, pr) => {
      const f = new Float32Array(n + 1), top = pr[0][0];
      for (let j = 0; j <= n; j++) {
        const y = j / n; let k = 0;
        while (k < pr.length - 2 && y > pr[k + 1][0]) k++;
        const t = clamp((y - pr[k][0]) / (pr[k + 1][0] - pr[k][0]));
        f[j] = mix(pr[k][1], pr[k + 1][1], t * t * (3 - 2 * t));
      }
      return { x, b, col: rgb(col), f, top, rt: pr[0][1], rb: pr[pr.length - 1][1] };
    };
    const P = [
      pot(.36, .70, '#e9e2d3', [[.17, .036], [.2, .03], [.34, .032], [.45, .098], [.7, .096]]),
      pot(.585, .715, '#7d93a0', [[.36, .06], [.4, .05], [.5, .125], [.6, .13], [.715, .07]]),
      pot(.765, .73, '#d9a441', [[.27, .026], [.3, .022], [.5, .026], [.6, .065], [.73, .062]]),
      pot(.215, .765, '#c98a86', [[.55, .092], [.57, .082], [.7, .078], [.765, .055]]),
      pot(.47, .80, '#f4f0e8', [[.655, .05], [.67, .058], [.77, .055], [.8, .04]])];
    pixels(c, n, (x, y, o) => {
      const e = .605 + .004 * noise(x * 4, 1);
      const w = 1.02 - .32 * x + (fbm(x * 5, y * 5, 4) - .47) * .22;
      if (y < e) { o[0] = 186; o[1] = 178; o[2] = 160; gain(o, w * (.78 + .3 * y)); }
      else { o[0] = 214; o[1] = 196; o[2] = 176; gain(o, w * (1.08 - (y - e) * .5) * (.72 + .28 * ss(e, e + .035, y))); }
      for (const p of P) { // cast shadows
        const dx = x - p.x, dy = y - p.b + .008;
        if (y > e - .02 && dx > -p.rb * 1.1) {
          const v = 1 - ss(.55, 1.15, hypot(dy - dx * .06, 0) / (p.rb * .34 + dx * .05)), t = 1 - ss(p.rb, p.rb + .3, dx);
          gain(o, 1 - .5 * v * t * ss(-p.rb * 1.2, -p.rb * .4, dx));
        }
      }
      for (const p of P) {
        const dx = x - p.x; if (abs(dx) > .14 || y < p.top - .03) continue;
        const ry = p.rt * .24, el = hypot(dx / p.rt, (y - p.top) / ry);
        const r0 = p.f[floor(clamp(y) * n)], u0 = clamp(dx / p.rb, -1, 1), bot = p.b + sqrt(1 - u0 * u0) * p.rb * .16;
        const put = (r, g, b, a) => { o[0] += (r - o[0]) * a; o[1] += (g - o[1]) * a; o[2] += (b - o[2]) * a; };
        const q = p.col, cov = clamp((r0 - abs(dx)) * n + .5) * clamp((bot - y) * n + .5) * (y > p.top ? 1 : 0);
        if (cov > 0) {
          const u = clamp(dx / r0, -1, 1), jj = floor(y * n), sl = (p.f[min(n, jj + 3)] - p.f[max(0, jj - 3)]) * n / 6;
          const nz = sqrt(1 - u * u), l = 1 / sqrt(1 + sl * sl), d = (-u * .72 + nz * .5) * l - sl * l * .42;
          const k = .34 + .78 * max(0, d) + .1 * max(0, u) * (1 - nz) + (fbm(x * 30, y * 30, 2) - .37) * .1;
          const sp = pow(max(0, (-u * .5 + nz * .86) * l), 60) * 100;
          put(q[0] * k + sp, q[1] * k + sp, q[2] * k + sp, cov);
        }
        const rim = clamp((1 - el) * p.rt * n * .5 + .5); if (rim > 0) put(q[0] * 1.06, q[1] * 1.06, q[2] * 1.06, rim);
        const hole = clamp((.84 - el) * p.rt * n * .5 + .5), k = .34 + .22 * dx / p.rt; if (hole > 0) put(q[0] * k, q[1] * k, q[2] * k, hole);
      }
    });
    grain(c, .22);
  });

  // ---------- 6. op-art ribbons ----------
  add('Dizzy Is a Direction', 'Understudy Parade', c => {
    rect(c, '#f7b9cd', 0, 0, 1000, 1000);
    const f = (i, y) => {
      const v = y / 1000, b = i / 30 * 1000, k = Math.exp(-pow((v - .5) / .27, 2));
      return b + 150 * k * sin(b / 1000 * TAU + v * 5.5) * sin(b / 1000 * PI) + 22 * sin(v * TAU + b * .004);
    };
    for (let i = -2; i < 33; i += 2) {
      const p = [];
      for (let y = 0; y <= 1000; y += 10) p.push(f(i, y), y);
      for (let y = 1000; y >= 0; y -= 10) p.push(f(i + 1, y), y);
      poly(c, '#0c4a3a', p);
    }
  });

  // ---------- 7. halftone portrait ----------
  add('Half of Marguerite', 'Coral Dispatch', c => {
    rect(c, '#ffd9cf', 0, 0, 1000, 1000);
    disc(c, '#ffe14d', 560, 430, 372);
    const k = canvas(400), x = k.getContext('2d', { willReadFrequently: true });
    x.scale(.4, .4);
    rect(x, '#fff', 0, 0, 1000, 1000);
    const face = 'M455 190C400 230 372 300 366 352C362 384 350 402 336 430C322 458 300 484 304 500C308 514 336 512 342 522C348 534 328 548 326 562C326 574 344 578 344 586C344 594 330 602 332 616C334 630 352 634 354 650C356 676 350 706 384 722C420 736 470 722 500 716C516 760 508 830 470 870C400 910 260 930 210 1010H900C880 930 800 890 742 860C706 820 700 740 716 660L700 300Z';
    shape(x, lin(x, 300, 0, 700, 0, '#4a4a4a', '#c4c4c4', '#f0f0f0', '#a0a0a0', '#444'), face);
    shape(x, lin(x, 420, 740, 760, 960, '#333', '#666', '#222', '#111'), 'M210 1010C260 930 400 910 470 870C520 920 640 920 742 860C800 890 880 930 900 1010Z');
    shape(x, lin(x, 470, 0, 740, 0, '#222', '#6a6a6a', '#333'), 'M440 724C540 716 640 690 700 620L716 690L742 860C640 920 520 920 470 870C508 830 516 760 500 722Z');
    shape(x, '#141414', 'M372 330C360 220 440 130 570 130C720 130 800 240 792 380C786 500 740 590 690 640C640 676 604 640 598 588C592 540 560 520 556 470C552 400 520 330 372 330Z');
    disc(x, '#1a1a1a', 800, 210, 98); disc(x, '#555', 775, 180, 40);
    line(x, '#666', 9, 'M420 250C520 230 640 300 690 420M470 190C580 180 700 250 740 380');
    shape(x, '#cfcfcf', 'M560 470C590 440 626 470 612 520C602 556 580 580 566 560Z');
    line(x, '#000', 13, 'M378 402C398 388 424 388 442 398M392 438C404 446 420 448 436 440');
    line(x, '#fff', 12, 'M578 600A34 34 0 1 0 580 600');
    const d = x.getImageData(0, 0, 400, 400).data, g = 10.5;
    c.fillStyle = '#1a2a8f'; c.beginPath();
    for (let i = -70; i < 70; i++) for (let j = -70; j < 70; j++) {
      const px = 500 + (i + j) * g * .7071, py = 500 + (i - j) * g * .7071;
      if (px < 0 || py < 0 || px > 999 || py > 999) continue;
      const v = 1 - d[(floor(py * .4) * 400 + floor(px * .4)) * 4] / 255, q = sqrt(v) * g * .72;
      if (q > .9) { c.moveTo(px + q, py); c.arc(px, py, q, 0, TAU); }
    }
    c.fill();
    text(c, 'Half of', 60, 116, 62, '#1a2a8f', { w: 800 });
    text(c, 'Marguerite', 60, 180, 62, '#1a2a8f', { w: 800 });
  });

  // ---------- 8. dunes ----------
  add('Long Way to Water', 'Sable Ferreira', c => {
    const sky = ramp('#4f9fc4', '#8fc6d4', '#e2e4d2'), sand = ramp([0, '#5d3a2c'], [.3, '#a5683f'], [.6, '#e3ab66'], [.85, '#f8d99c'], [1, '#fff0cc']);
    const D = [[.40, .035, 5, .1, .35], [.47, .06, 3.1, 2.2, .72], [.60, .10, 2.2, 4.2, .33]];
    const T = (k, x) => { const [b, a, f, p, cx] = D[k]; return b - a * (cos((x - cx) * f) + .25 * sin(x * f * 2.3 + p)) + .006 * noise(x * 9, k); }, p = [0, 0, 0];
    pixels(c, 370, (x, y, o) => {
      sky(y / .45, o);
      for (let k = 0; k < 3; k++) {
        const e = T(k, x), dep = y - e; if (dep < 0 || (k < 2 && y > T(k + 1, x) + .004)) continue;
        const cx = D[k][4], rx = cx + .5 * dep * sin(dep * 9 + 1.2) + dep * (k === 2 ? .9 : .5) + .004 * noise(y * 40, k);
        const lit = ss(-.004, .004 + dep * .02, rx - x), rip = sin((y * 190 + x * 46 + 22 * fbm(x * 5, y * 7, 2)) * (1.3 - .25 * k)) * (.02 + .035 * ss(0, .3, dep));
        sand(lit * (.72 + rip + .12 * (1 - dep * 2)) + (1 - lit) * (.24 + rip * .4 + dep * .25) + (fbm(x * 7, y * 14, 3) - .44) * .22, p);
        tint(p, [214, 214, 200], [.42, .16, 0][k]); tint(o, p, ss(0, .004, dep));
      }
    });
    grain(c, .28);
    text(c, 'LONG WAY TO WATER', 500, 90, 30, '#17384a', { w: 600, s: 15, a: 'c' });
  });

  // ---------- 9. swiss ----------
  add('Konstrukt 5', 'Ensemble Nord', c => {
    rect(c, '#f1f1ee', 0, 0, 1000, 1000);
    at(c, 560, 470, -PI / 6, 1, () => {
      for (let i = 0; i < 6; i++) rect(c, '#121212', -700 + i * i * 7, -330 + i * 92, 900 - i * 104, 66 - i * 9);
    });
    disc(c, '#e3131b', 690, 640, 236);
    c.globalCompositeOperation = 'multiply';
    disc(c, '#f3c300', 850, 420, 128);
    c.globalCompositeOperation = 'source-over';
    text(c, 'konstrukt 5', 50, 104, 58, '#121212', { w: 700 });
    text(c, 'ensemble nord', 50, 154, 34, '#121212');
  });

  // ---------- 10. fronds ----------
  add('Understory', 'Ines Okonjo-Reyes', (c, r) => {
    rect(c, rad(c, 520, 460, 760, '#1f5a41', '#0c2f26', '#061a17'), 0, 0, 1000, 1000);
    const leaf = (x, y, a, len, w, col, lite) => at(c, x, y, a, 1, () => {
      shadow(c, 'rgba(0,18,14,.55)', 26, 8, 14);
      shape(c, lin(c, 0, -w, 0, w, lite, col), 'M0 0C' + [len * .2, -w * 1.25, len * .72, -w * 1.05, len, 0, len * .72, w * 1.05, len * .2, w * 1.25, 0, 0].join(' ') + 'Z');
      shadow(c);
      line(c, 'rgba(240,250,205,.5)', 3.5, 'M-30 0H' + len * .97);
      for (let i = 1; i < 11; i++) {
        const p = i / 11 * len, h = w * .86 * sin(PI * pow(i / 11.5, .8));
        line(c, 'rgba(240,250,205,.22)', 2, 'M' + p + ' 0Q' + (p + h * .3) + ' ' + -h * .7 + ' ' + (p + h * .75) + ' ' + -h + 'M' + p + ' 0Q' + (p + h * .3) + ' ' + h * .7 + ' ' + (p + h * .75) + ' ' + h);
      }
    });
    const fern = (x, y, a, len, col) => at(c, x, y, a, 1, () => {
      line(c, col, 5, 'M0 0Q' + len / 2 + ' -40 ' + len + ' 0');
      for (let i = 2; i < 34; i++) {
        const t = i / 34, px = t * len, py = -80 * t * (1 - t), l = len * .3 * sin(PI * pow(t, .55)) + 8;
        for (const s of [-1, 1]) at(c, px, py, s * 1.12, 1, () => disc(c, col, l / 2, 0, l / 2, 3.5 + l * .026));
      }
    });
    fern(60, 1020, -1.15, 900, '#2c7a55'); fern(990, 960, -2.35, 860, '#22684c'); fern(1010, 80, 2.7, 700, '#2f7f5d');
    leaf(-40, 420, -.5, 560, 120, '#1c6b45', '#6fae5c'); leaf(1040, 640, -2.7, 600, 135, '#14573f', '#3f9468');
    leaf(300, 1060, -1.25, 620, 128, '#3a8a4a', '#b7cf62'); leaf(640, -50, 1.9, 430, 95, '#1b6048', '#57a377');
    leaf(1020, 1030, -2.2, 480, 105, '#5aa050', '#d9df7c'); fern(-30, 60, .45, 560, '#8fc06a');
    for (const [x, y, k] of [[585, 470, 1], [690, 372, .62], [470, 330, .5]]) at(c, x, y, .2, k, () => {
      for (let i = 0; i < 6; i++) at(c, 0, 0, i * TAU / 6, 1, () => shape(c, lin(c, 0, 0, 125, 0, '#ff6d8a', '#ffe0dc'), 'M0 0C30 -58 92 -56 128 0C92 56 30 58 0 0Z'));
      disc(c, '#ffc531', 0, 0, 21);
    });
    grain(c, .22);
  });

  // ---------- 11. pink stairs ----------
  add('Casa Sin Relojes', 'Patio Doble', c => {
    rect(c, lin(c, 0, 0, 0, 700, '#1f77c9', '#69b5e6'), 0, 0, 1000, 1000);
    rect(c, '#f59a9f', 0, 260, 620, 740);
    poly(c, '#cf5a72', [620, 260, 1000, 80, 1000, 1000, 620, 1000]);
    poly(c, '#f9b7b0', [0, 260, 620, 260, 1000, 80, 960, 80, 604, 246, 0, 246]);
    shape(c, '#a93a5c', 'M120 1000V560A120 120 0 0 1 360 560V1000Z');
    shape(c, '#6d1f45', 'M170 1000V560A95 105 0 0 1 360 560V1000Z');
    poly(c, '#e5788a', [360, 260, 620, 260, 620, 640]);
    for (let i = 0; i < 9; i++) {
      const x = 440 + i * 62, y = 940 - i * 62;
      rect(c, '#ffd3c0', x, y, 640, 62); rect(c, '#e98b8f', x, y + 14, 640, 48); rect(c, '#fff0e2', x, y, 640, 7);
    }
    poly(c, '#b8405f', [440, 1002, 440, 954, 502, 954, 502, 1000]);
    rect(c, '#f7c9a5', 0, 950, 440, 50);
    disc(c, '#ffe9b0', 210, 130, 46);
    grain(c, .2);
  });

  // ---------- 12. thin moon ----------
  add('Nothing, Then Everything', 'Low Lantern', c => {
    pixels(c, 440, (x, y, o) => {
      const dx = (x - .5) / .19, dy = (y - .44) / .19, q = dx * dx + dy * dy;
      const b = 13 + 7 * fbm(x * 3, y * 3, 3); o[0] = b; o[1] = b * 1.02; o[2] = b * 1.12;
      const gl = .5 * Math.exp(-max(0, sqrt(q) - 1) * 2.6) * ss(-1.4, 1.2, dx + dy * .3); o[0] += 26 * gl; o[1] += 25 * gl; o[2] += 22 * gl;
      if (q < 1) {
        const z = sqrt(1 - q), h = fbm(dx * 3 + 9, dy * 3 + 4, 5), h2 = fbm(dx * 3 + 9.05, dy * 3 + 4.02, 5);
        const d = dx * .93 + dy * .22 - z * .34 + (h - h2) * 2.4, l = pow(clamp(d * 1.7), .8) * (.62 + .75 * h);
        const e = ss(1, .96, sqrt(q)); tint(o, [255 * l + 17, 246 * l + 17, 226 * l + 20], e);
      }
    });
    grain(c, .3, 'soft-light');
  });

  // ---------- 13. quilt ----------
  add('Hand-Me-Down', 'Birdie Calloway', (c, r) => {
    const A = ['#e8b23a', '#2f6d8c', '#b8322f', '#f4ead5', '#87a878', '#25364f', '#e79aa0'], n = 6, w = 1000 / n;
    rect(c, '#f4ead5', 0, 0, 1000, 1000);
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
      const bi = i >> 1, bj = j >> 1, k = (bi * 2 + bj * 3) % 7, a = A[(k + 1) % 7 === 3 ? 0 : (k + 1) % 7], b = (bi + bj) % 2 ? '#f4ead5' : '#ead9ba';
      at(c, (i + .5) * w, (j + .5) * w, ((i & 1) + (j & 1) * (i & 1 ? 1 : 3)) * PI / 2 + ((bi + bj) % 2 ? PI : 0), 1, () => {
        const h = w / 2; rect(c, b, -h, -h, w + 1, w + 1);
        poly(c, a, [-h, h, h, -h, h, h]); poly(c, A[(k + 4) % 7], [0, h, h, 0, h, h]);
        c.setLineDash([9, 8]); line(c, 'rgba(255,255,255,.55)', 2.4, `M${-h + 26} ${h - 9}L${h - 9} ${-h + 26}`); line(c, 'rgba(60,40,20,.28)', 2.4, `M${-h + 10} ${h - 32}L${h - 32} ${-h + 10}`); c.setLineDash([]);
      });
    }
    c.globalCompositeOperation = 'multiply';
    for (let i = 0; i <= n; i++) {
      const g = (x0, y0, x1, y1) => lin(c, x0, y0, x1, y1, 'rgba(90,60,40,0)', 'rgba(90,60,40,.24)', 'rgba(90,60,40,0)');
      rect(c, g(i * w - 13, 0, i * w + 13, 0), i * w - 13, 0, 26, 1000); rect(c, g(0, i * w - 13, 0, i * w + 13), 0, i * w - 13, 1000, 26);
    }
    c.globalCompositeOperation = 'source-over';
    grain(c, .4);
  });

  // ---------- 14. silver sea ----------
  add('Tidal Manners', 'Agnes Thorvald', c => {
    const G = ramp('#15181a', '#4e5557', '#a3a9a8', '#ececE6');
    pixels(c, 440, (x, y, o) => {
      const h = .42;
      if (y < h) G(.86 - y * .42 + (fbm(x * 2.2 + 5, y * 7, 5) - .47) * .55 + .22 * Math.exp(-pow((x - .56) / .22, 2)) * y / h, o);
      else {
        const d = y - h, k = .16 / (d + .025), w = fbm(x * k * 7, k * 26, 3) * .6 + fbm(x * k * 22 + 5, k * 70, 2) * .5;
        const s = Math.exp(-pow((x - .56) / (.07 + d * .42), 2));
        G(.2 + (w - .42) * .55 + .3 * (1 - ss(0, .1, d)) + s * pow(clamp(w * 1.75 - .1), 5) * 1.5, o);
      }
    });
    shape(c, '#1c2022', 'M196 402H292L280 422H206ZM214 402V380H222V366H244V380H250V402ZM258 402L270 340L274 402Z');
    grain(c, .42);
    text(c, 'Agnes Thorvald', 60, 90, 34, '#191c1e', { f: SERIF }); text(c, 'Tidal Manners', 940, 90, 34, '#191c1e', { f: SERIF, i: 1, a: 'r' });
  });

  // ---------- 15. giant ampersand ----------
  add('And, And, And', 'Pilar & the Commas', c => {
    rect(c, '#c9b8ee', 0, 0, 1000, 1000);
    text(c, '&', 490, 868, 1120, '#d8371f', { f: SERIF, w: 700, a: 'c', max: 890 });
    text(c, 'and,', 56, 104, 50, '#2b1650', { f: SERIF, w: 700 }); text(c, 'and,', 944, 104, 50, '#2b1650', { f: SERIF, w: 700, a: 'r' }); text(c, 'and', 944, 956, 50, '#2b1650', { f: SERIF, w: 700, a: 'r' });
  });

  // ---------- 16. lemons on gingham ----------
  add('Picnic for One', 'Sunny Delgado', c => {
    rect(c, '#f8fbfb', 0, 0, 1000, 1000);
    for (let i = 0; i < 10; i += 2) { rect(c, 'rgba(58,140,196,.5)', i * 100, 0, 100, 1000); rect(c, 'rgba(58,140,196,.5)', 0, i * 100, 1000, 100); }
    const lemon = (x, y, a, k) => {
      at(c, x + 24, y + 40, a, k, () => { c.scale(1, .7); disc(c, rad(c, 0, 0, 250, 'rgba(12,42,80,.65)', 'rgba(12,42,80,.6)', 'rgba(12,42,80,.4)', 'rgba(12,42,80,0)'), 0, 0, 250); });
      at(c, x, y, a, k, () => {
        const p = 'M-218 0C-206 -22 -186 -30 -168 -62C-130 -128 -60 -146 8 -142C84 -138 140 -98 168 -46C184 -26 214 -22 222 2C214 26 186 28 168 52C134 112 74 142 0 142C-70 142 -134 118 -168 58C-184 28 -206 22 -218 0Z';
        c.save(); c.clip(new Path2D(p));
        const ca = cos(-a), sa = sin(-a), lx = -50 * ca + 62 * sa, ly = -50 * sa - 62 * ca;
        rect(c, rad(c, lx, ly, 300, '#fff27a', '#ffdf28', '#f6bd0c', '#cf8500'), -240, -160, 480, 320);
        const r = prng(9); for (let i = 0; i < 240; i++) disc(c, i % 2 ? 'rgba(190,120,0,.2)' : 'rgba(255,255,220,.25)', r(-210, 210), r(-140, 140), r(2, 5));
        disc(c, rad(c, lx, ly, 62, 'rgba(255,255,255,.85)', 'rgba(255,255,255,0)'), lx, ly, 62);
        c.restore();
      });
    };
    const lf = (x, y, a, k) => at(c, x, y, a, k, () => {
      shadow(c, 'rgba(12,42,80,.45)', 18, 10, 18); shape(c, lin(c, 0, -60, 0, 60, '#4f9a45', '#236032'), 'M0 0C50 -84 170 -84 250 0C170 70 50 74 0 0Z'); shadow(c);
      line(c, 'rgba(225,245,170,.7)', 4, 'M4 0Q120 -14 240 0M60 -6L95 -44M110 -9L150 -46M75 -6L110 34M130 -8L170 26');
    });
    lf(470, 318, -.75, 1); lf(300, 690, 2.5, .8);
    lemon(355, 395, .45, 1.08); lemon(690, 560, -.75, 1); lemon(395, 770, -.12, .86);
  });

  // ---------- 17. clouds ----------
  add('Cumulus Honey', 'Baby Meridian', c => {
    const n = 380, K = ramp([0, '#c0627f'], [.35, '#f08d92'], [.65, '#ffc6a6'], [1, '#fff6df']), sky = ramp('#0f8f97', '#45bab0', '#b5e3c8');
    const D = field(n, (x, y) => {
      const b = max(1 - hypot((x - .42) / .46, (y - .62) / .3), 1 - hypot((x - .6) / .3, (y - .4) / .27), 1 - hypot((x - .8) / .36, (y - .74) / .2), 1 - hypot((x - .1) / .3, (y - .82) / .17), (y - .74) * 3.2);
      return b * .85 + (fbm(x * 5 + 2, y * 5 + 7, 5) - .5) * 1.15;
    });
    pixels(c, n, (x, y, o, i) => {
      sky(y, o); const d = D[i]; if (d < 0) return;
      const q = i % n, a = D[max(q, i - n * 9 - min(q, 7))], b = D[max(q, i - n * 26 - min(q, 18))];
      const p = [0, 0, 0]; K(.5 + (d - a) * .95 + (d - b) * .5 + .1 * (.6 - y), p); tint(o, p, ss(0, .13, d));
    });
    grain(c, .24);
    text(c, 'cumulus honey', 60, 120, 62, '#fff6df', { w: 300 });
  });

  // ---------- 18. interlocking arcs ----------
  add('Loop Lane', 'Motorpool', c => {
    const A = [[.92, '#f3e7c9'], [.8, '#1f7a4d'], [.67, '#a9cf54'], [.55, '#ef7f1a'], [.45, '#a9cf54'], [.33, '#1f7a4d'], [.2, '#f3e7c9'], [.08, '#143c2b']], w = 1000 / 3;
    rect(c, '#143c2b', 0, 0, 1000, 1000);
    const k = unit(c), e = q => Math.round(q * w * k) / k; // whole pixels: no hairlines between tiles
    [0, 1, 0, 1, 1, 0, 0, 0, 1].forEach((f, i) => { const q = i % 3, j = floor(i / 3); c.save(); c.beginPath(); c.rect(e(q), e(j), e(q + 1) - e(q), e(j + 1) - e(j)); c.clip(); at(c, (i % 3 + .5) * w, (floor(i / 3) + .5) * w, f * PI / 2, 1, () => {
      for (const s of [-1, 1]) { disc(c, '#143c2b', s * w / 2, s * w / 2, w); for (const [r, col] of A) disc(c, col, s * w / 2, s * w / 2, r * w); }
    }); c.restore(); });
    grain(c, .14);
  });

  // ---------- 19. heron ----------
  add('Standing Water', 'Yun Harrowgate', (c, r) => {
    rect(c, lin(c, 0, 0, 0, 1000, '#a9cdb9', '#cfe0c4', '#8fbcae'), 0, 0, 1000, 1000);
    disc(c, '#f0663f', 672, 330, 150);
    for (let i = 0; i < 16; i++) { const y = 742 + i * i * 1.15, w = r(120, 520); rect(c, 'rgba(244,250,238,.55)', r(-60, 800), y, w, 2.5 + i * .3); }
    for (let i = 0; i < 6; i++) rect(c, '#f0663f', 672 - 130 + r(0, 30) + i * 10, 760 + i * 22, 230 - i * 34, 8);
    const ink = '#17343a';
    line(c, ink, 9, 'M452 660L470 800L462 880M500 655L540 742L505 880');
    shape(c, '#fbfaf2', 'M690 760C640 700 600 640 560 560C520 500 440 470 408 500C380 540 396 620 440 660C500 700 560 660 600 690C640 716 660 740 690 760Z');
    line(c, '#fbfaf2', 34, 'M430 530C360 480 470 400 440 320C426 276 396 262 372 268');
    disc(c, '#fbfaf2', 372, 268, 32, 25); poly(c, '#e8a12c', [352, 256, 224, 290, 352, 284]);
    line(c, ink, 7, 'M352 254C390 238 440 250 482 286'); disc(c, ink, 364, 264, 5);
    line(c, '#b9ccc6', 6, 'M450 540C500 560 560 620 610 684M430 580C490 610 540 640 580 680');
    for (let i = 0; i < 22; i++) { const x = i < 13 ? r(-10, 230) : r(800, 1010), h = r(300, 640), b = r(-60, 60); line(c, i % 3 ? ink : '#3f7468', r(5, 10), `M${x} 1010Q${x} ${1000 - h * .6} ${x + b} ${1000 - h}`); if (i % 3 === 0) at(c, x + b, 1000 - h, b / 260, 1, () => disc(c, '#5b3a26', 0, 0, 13, 52)); }
    grain(c, .2);
  });

  // ---------- 20. window light ----------
  add('Four in the Afternoon', 'Elio Brandt', c => {
    const W = [[.74, .9, -2.0, .5, 0], [.7, .74, -2.75, .2], [.68, .7, -1.2, .16], [.65, .62, -2.85, .19], [.635, .58, -1.05, .17], [.6, .5, -2.5, .17], [.59, .48, -1.25, .15]];
    W[0][3] = .03;
    pixels(c, 420, (x, y, o) => {
      const w = .92 + (fbm(x * 6, y * 6, 4) - .47) * .22; o[0] = 74; o[1] = 78; o[2] = 52; gain(o, w * (1.1 - .55 * hypot(x - .45, y - .4)));
      const u = (x - .26) / .5, v = (y - .16 - x * .3) / .48, e = .012 + .02 * v;
      const b = (p, a, q) => ss(a - e, a + e, p) * (1 - ss(q - e, q + e, p));
      let l = (b(u, 0, .47) + b(u, .53, 1)) * (b(v, 0, .3) + b(v, .345, .65) + b(v, .695, 1));
      let f = 0;
      if (l > 0) for (const [p, q, a, r] of W) { const X = (x - p) * cos(a) + (y - q) * sin(a), Y = (y - q) * cos(a) - (x - p) * sin(a), t = X / r; if (t > -.1 && t < 1.05) f = max(f, 1 - ss(-.006, .008, abs(Y) - r * .2 * sin(PI * clamp(pow(clamp(t), .8))))); }
      l *= 1 - .8 * f;
      o[0] += 178 * l * w; o[1] += 126 * l * w; o[2] += 58 * l * w;
      if (y > .9) gain(o, .62 + .1 * noise(x * 50, 2)); else if (y > .893) gain(o, 1.25);
    });
    grain(c, .34);
  });

  // ---------- 21. contour map ----------
  add('Index Contour', 'Fathom Club', c => {
    rect(c, '#0f6f7c', 0, 0, 1000, 1000);
    const n = 100, H = field(n + 1, (x, y) => fbm(x * 2.5 + 21, y * 2.5 + 40, 2) * 1.12 + .28 * Math.exp(-pow(hypot(x - .62, y - .4) / .28, 2))), w = 1000 / n, N = 24;
    const seg = l => {
      let d = '';
      for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
        const a = H[j * (n + 1) + i] - l, b = H[j * (n + 1) + i + 1] - l, e = H[(j + 1) * (n + 1) + i + 1] - l, f = H[(j + 1) * (n + 1) + i] - l, p = [];
        if (a * b < 0) p.push([i + a / (a - b), j]); if (b * e < 0) p.push([i + 1, j + b / (b - e)]);
        if (f * e < 0) p.push([i + f / (f - e), j + 1]); if (a * f < 0) p.push([i, j + a / (a - f)]);
        for (let k = 0; k + 1 < p.length; k += 2) d += `M${(p[k][0] * w).toFixed(1)} ${(p[k][1] * w).toFixed(1)}L${(p[k + 1][0] * w).toFixed(1)} ${(p[k + 1][1] * w).toFixed(1)}`;
      }
      return d;
    };
    for (let k = 0; k < N; k++) line(c, k % 4 ? '#bfe3cf' : '#ffe38a', k % 4 ? 3.6 : 8, seg(.16 + k * .036));
    rect(c, '#ffe38a', 60, 812, 330, 128); text(c, 'INDEX CONTOUR', 84, 868, 42, '#0f4d58', { w: 800, max: 282 }); text(c, 'Fathom Club', 84, 912, 30, '#0f4d58');
  });

  // ---------- 22. jazz blocks ----------
  add('Quartet for Stairwell', 'The Leopold Ames Four', c => {
    rect(c, '#1746c7', 0, 0, 1000, 1000);
    for (let i = 0; i < 9; i++) {
      const x = 60 + i * 98, y = 700 - i * 62 + (i % 3) * 24;
      rect(c, i === 5 ? '#ff5c8a' : '#f4f1e6', x, y, 90, 940 - y);
      if (i % 7 !== 2 && i < 8 && i !== 6) rect(c, '#0b1230', x + 64, y - 34, 58, (940 - y) * .55);
    }
    text(c, 'QUARTET', 60, 152, 106, '#f4f1e6', { w: 900, fit: 520 });
    text(c, 'FOR STAIRWELL', 60, 222, 62, '#f4f1e6', { w: 900, fit: 520 });
    text(c, 'the leopold ames four', 62, 276, 38, '#ff9db9', { w: 600, max: 516 });
  });

  // ---------- 23. meadow ----------
  add('Everyone Brought Flowers', 'Wildrye', (c, r) => {
    rect(c, lin(c, 0, 0, 0, 1000, '#f2e3b3', '#d9d58b', '#7ea04d', '#3d6b36'), 0, 0, 1000, 1000);
    const dab = (cols, x, y, a, l, w) => { c.globalAlpha = r(.65, 1); at(c, x, y, a, 1, () => disc(c, cols[floor(r() * cols.length)], 0, 0, l, w)); c.globalAlpha = 1; };
    for (let i = 0; i < 260; i++) dab(['#f6d9a4', '#f9eccb', '#efc9a5', '#e6e2c0', '#c9dccb'], r(0, 1000), r(-10, 330), r(-.25, .25), r(30, 80), r(6, 15));
    for (let i = 0; i < 120; i++) dab(['#6d9a86', '#87ab86', '#54806f'], r(0, 1000), 335 + r(-24, 18), r(-.1, .1), r(20, 60), r(8, 20));
    for (let i = 0; i < 1500; i++) {
      const t = i / 1500, y = 340 + pow(t, 1.3) * 690, k = .3 + t * 1.25;
      dab(t < .4 ? ['#a9b85a', '#8fae55', '#c3c56a', '#739a4c'] : ['#5f8f3e', '#3f7538', '#86a845', '#2c5a35', '#a8b94d'], r(0, 1000), y, -PI / 2 + r(-.35, .35), 34 * k, 5 * k);
      if (i % 3 === 0) dab([['#e4303a', '#f2543d', '#d6203f'], ['#f7f1e4', '#ffffff'], ['#7b62c9', '#5d5fd0'], ['#ffcb2e', '#f8a72a']][floor(pow(r(), 1.5) * 4)], r(0, 1000), y - 10 * k, r(-.6, .6), 15 * k, 11 * k);
    }
    grain(c, .22);
  });

  // ---------- 24. brush strokes ----------
  add('Wet Paint', 'Ultra Marta', (c, r) => {
    rect(c, '#ece7dc', 0, 0, 1000, 1000);
    const stroke = (x0, y0, x1, y1, bend, w, cols) => {
      const a = Math.atan2(y1 - y0, x1 - x0), nx = -sin(a), ny = cos(a), n = 90;
      for (let i = 0; i < n; i++) {
        const o = (i / (n - 1) - .5) * w, m = 1 - pow(abs(o / w * 2), 6), s = r(-14, 10), e = r(.82, 1.02) * (.9 + .1 * m);
        const ex = x0 + (x1 - x0) * e, ey = y0 + (y1 - y0) * e, sx = x0 + cos(a) * s, sy = y0 + sin(a) * s;
        c.globalAlpha = r(.7, 1);
        const g = c.createLinearGradient(sx, sy, ex, ey), q = cols[floor(r() * cols.length)];
        g.addColorStop(0, q); g.addColorStop(r(.55, .8), q); g.addColorStop(1, q + '00');
        c.strokeStyle = g; c.lineWidth = r(1.2, 3.4) * w / n; c.lineCap = 'butt';
        c.beginPath(); c.moveTo(sx + nx * o, sy + ny * o);
        c.quadraticCurveTo((sx + ex) / 2 + nx * (o + bend), (sy + ey) / 2 + ny * (o + bend), ex + nx * o, ey + ny * o + r(-3, 3)); c.stroke();
      }
      c.globalAlpha = 1;
    };
    const B = ['#1a23b8', '#2433d6', '#10177f', '#3c4fe6', '#1a23b8'];
    stroke(90, 250, 960, 190, -40, 210, B); stroke(930, 480, 60, 520, 40, 220, B);
    stroke(110, 790, 900, 730, -30, 200, B); stroke(640, 40, 560, 980, 60, 130, ['#ff7a59', '#ff9474', '#f4603f', '#ffb199']);
    grain(c, .24);
  });

  // ---------- 25. apartment block ----------
  add('Neighbours', 'Third Floor Left', (c, r) => {
    rect(c, '#7b3f3a', 0, 0, 1000, 1000);
    for (let j = 0; j < 84; j++) for (let i = -1; i < 26; i++) rect(c, `rgba(${r() < .5 ? '40,14,16' : '205,130,105'},${r(.02, .2).toFixed(2)})`, i * 40 + (j & 1) * 20, j * 12, 38, 10.5);
    const L = ['#ffcf6b', '#1c2a3d', '#ff9e4f', '#24364a', '#ffe6a6', '#1c2a3d', '#8fd0c4', '#24364a'];
    for (let j = 0; j < 4; j++) for (let i = 0; i < 4; i++) {
      const x = 62 + i * 232, y = 50 + j * 242, k = [1, 0, 2, 5, 4, 5, 0, 1, 7, 2, 1, 6, 0, 3, 4, 5][j * 4 + i], lit = !(k & 1), q = j * 4 + i;
      rect(c, 'rgba(30,8,10,.4)', x + 10, y + 12, 180, 178); rect(c, '#e9dcc6', x - 12, y - 10, 204, 14); rect(c, '#e9dcc6', x - 14, y + 172, 208, 18);
      rect(c, '#f2eadb', x, y, 180, 172); rect(c, lit ? rad(c, x + 90, y + 40, 170, L[k], L[k], '#d0752f') : lin(c, x, y, x + 160, y + 170, L[k], '#4d6a80', L[k]), x + 10, y + 10, 160, 152);
      c.save(); c.beginPath(); c.rect(x + 10, y + 10, 160, 152); c.clip();
      const s = '#3a1f28';
      if (q === 2) { disc(c, s, x + 62, y + 74, 24); shape(c, s, `M${x + 18} ${y + 170}Q${x + 22} ${y + 100} ${x + 62} ${y + 100}Q${x + 104} ${y + 100} ${x + 108} ${y + 170}Z`); }
      if (q === 1) { line(c, s, 4, `M${x + 90} ${y}V${y + 44}`); poly(c, s, [x + 62, y + 70, x + 76, y + 42, x + 104, y + 42, x + 118, y + 70]); }
      if (q === 6) { shape(c, s, `M${x + 96} ${y + 164}V${y + 122}Q${x + 100} ${y + 98} ${x + 122} ${y + 102}L${x + 126} ${y + 88}L${x + 136} ${y + 98}L${x + 146} ${y + 88}L${x + 150} ${y + 112}Q${x + 140} ${y + 126} ${x + 140} ${y + 164}Z`); line(c, s, 7, `M${x + 98} ${y + 158}Q${x + 60} ${y + 160} ${x + 66} ${y + 126}`); }
      if (q === 4 || q === 12) { rect(c, 'rgba(255,255,255,.55)', x + 10, y, 44, 180); rect(c, 'rgba(255,255,255,.55)', x + 126, y, 44, 180); }
      if (q === 9) for (let b = 0; b < 9; b++) rect(c, 'rgba(120,45,20,.55)', x, y + 10 + b * 12, 180, 6);
      if (q === 11 || q === 14) { rect(c, '#a4452d', x + 52, y + 132, 40, 34); for (let b = -2; b < 3; b++) line(c, '#2d5a3a', 9, `M${x + 72} ${y + 134}Q${x + 72 + b * 10} ${y + 90} ${x + 72 + b * 24} ${y + 74 + abs(b) * 12}`); }
      c.restore();
      rect(c, '#f2eadb', x + 86, y, 8, 172); rect(c, '#f2eadb', x, y + 62, 180, 7);
    }
    grain(c, .26);
  });

  // ---------- 26. pines in mist ----------
  add('Low Cloud, High Ground', 'Fennimore Pike', (c, r) => {
    rect(c, lin(c, 0, 0, 0, 1000, '#e7e6dc', '#cfd6cd', '#9fb0a6'), 0, 0, 1000, 1000);
    const far = [207, 214, 206], near = [22, 44, 40];
    for (let k = 0; k < 7; k++) {
      const t = k / 6, col = far.map((v, j) => floor(mix(v, near[j], pow(t, 1.15) * .97 + .03))), f = `rgb(${col})`, b = 250 + k * 105;
      const y = x => b + 120 * (1 - t * .5) * (fbm(x * .0032 + k * 7.3, k * 3.1, 3) - .5) * 2 - (k === 1 ? 170 * Math.exp(-pow((x - 640) / 210, 2)) : 0);
      const p = [0, 1000]; for (let x = 0; x <= 1000; x += 8) p.push(x, y(x)); p.push(1000, 1000); poly(c, f, p);
      if (k > 1) for (let x = r(0, 10); x < 1010; x += r(5, 13) * (.6 + t * 2)) {
        const h = r(24, 60) * (.35 + t * 2.1), g = y(x) + 6, w = h * .2;
        c.beginPath(); c.moveTo(x, g - h);
        for (let s = 1; s < 8; s++) { c.lineTo(x + w * s / 7 * r(.8, 1.15), g - h + h * s / 7); c.lineTo(x + w * s / 13, g - h + h * s / 7 - 2); }
        for (let s = 7; s > 0; s--) { c.lineTo(x - w * s / 13, g - h + h * s / 7 - 2); c.lineTo(x - w * s / 7 * r(.8, 1.15), g - h + h * s / 7); }
        c.closePath(); c.fill();
      }
      if (k < 6) rect(c, lin(c, 0, b - 10, 0, b + 210, 'rgba(226,229,220,0)', 'rgba(226,229,220,.62)', 'rgba(226,229,220,.5)'), 0, b - 10, 1000, 1100);
    }
    grain(c, .34);
  });

  // ---------- 27. pool ----------
  add('No Running', 'Chlorine Dept.', c => {
    pixels(c, 440, (x, y, o) => {
      const wx = (fbm(x * 6, y * 6, 2) - .37) * .05, wy = (fbm(x * 6 + 9, y * 6 + 3, 2) - .37) * .05, X = x + wx, Y = y + wy;
      o[0] = 22; o[1] = 168; o[2] = 196; gain(o, 1.08 - .3 * y);
      const gx = abs(X * 14 % 1 - .5), gy = abs(Y * 14 % 1 - .5); if (gx > .465 || gy > .465) tint(o, [150, 226, 232], .3);
      tint(o, [10, 40, 92], .86 * ss(.0575, .0535, abs(X - .3)));
      const a = 1 - abs(2 * noise(X * 7 + 3 * wx * 30, Y * 7 + 5) - 1), b = 1 - abs(2 * noise(X * 11 + 40, Y * 11 + 2 + wy * 40) - 1), q = pow(a, 9) * .7 + pow(b, 11) * .55;
      tint(o, [240, 255, 246], clamp(q));
          });
    const f = 'rgba(8,50,96,.35)';
    line(c, f, 26, 'M700 -20V420M850 -20V420M700 130H850M700 250H850M700 370H850');
    for (const [w, col] of [[24, '#8fa3a8'], [15, '#e8f0f0'], [5, '#ffffff']]) line(c, col, w, 'M660 -20V390M810 -20V390M660 110H810M660 230H810M660 350H810');
    text(c, 'NO RUNNING', 940, 940, 92, '#0a285c', { w: 900, a: 'r', max: 540 });
    grain(c, .14);
  });

  // ---------- 28. chair ----------
  add('Sit With It', 'Dov Lindqvist', c => {
    rect(c, '#e2a81c', 0, 0, 1000, 690); rect(c, '#c98a12', 0, 690, 1000, 310);
    poly(c, 'rgba(90,45,0,.35)', [330, 842, 660, 842, 980, 760, 960, 720, 760, 730, 640, 760, 400, 800]);
    const k = '#23201f';
    line(c, k, 17, 'M400 560L352 842M610 560L664 842'); line(c, '#4a4340', 14, 'M432 556L420 772M590 556L604 772');
    line(c, k, 15, 'M612 560C640 470 652 380 650 270M424 556C400 480 392 380 398 270');
    shape(c, '#b3261e', 'M372 232C440 206 610 206 676 232C690 300 688 360 672 402C610 382 440 382 380 402C362 360 358 300 372 232Z');
    shape(c, '#d23a2c', 'M372 232C440 206 610 206 676 232C680 250 682 262 683 276C610 250 440 250 367 276C368 262 369 250 372 232Z');
    shape(c, '#b3261e', 'M352 540C420 512 610 512 676 540C694 566 690 590 668 600C590 616 430 616 360 600C338 588 336 564 352 540Z');
    shape(c, '#d23a2c', 'M352 540C420 512 610 512 676 540C684 554 684 566 676 574C590 592 430 592 354 574C344 564 344 552 352 540Z');
    text(c, 'Sit With It', 60, 118, 60, k, { w: 700 }); text(c, 'Dov Lindqvist', 60, 940, 34, k);
    grain(c, .2);
  });

  // ---------- 29. planet ----------
  add('Soft Orbit', 'Kepler Avenue', c => {
    const B = ramp('#f7e8d8', '#eab7a8', '#f4d9bd', '#8fc3c0', '#e9efe2', '#d88f8f', '#f6dcc0', '#5e9fa8', '#f2e4d2');
    pixels(c, 440, (x, y, o) => {
      o[0] = 216; o[1] = 210; o[2] = 232; gain(o, 1.05 - .14 * y);
      const dx = (x - .62) / .56, dy = (y - .66) / .56, q = dx * dx + dy * dy; if (q > 1.02) return;
      const z = sqrt(max(0, 1 - q)), t = dy * .92 - dx * .38, lo = Math.atan2(dx * .92 + dy * .38, z + .02), p = [0, 0, 0];
      B((t + 1) / 2 + (fbm(lo * 2.4 + 5, t * 13, 4) - .47) * .13, p);
      const d = clamp(-dx * .62 - dy * .5 + z * .62), k = .2 + .95 * d; p[0] *= k; p[1] *= k * .98; p[2] = p[2] * k + 26 * (1 - d);
      tint(o, p, ss(1.012, .99, q));
    });
    disc(c, rad(c, 180, 186, 88, '#ff9a72', '#e2604a', '#8c3148'), 200, 208, 50);
    grain(c, .3);
  });

  // ---------- 30. confetti pattern ----------
  add('Lunch Break Disco', 'Squeaky Floor', (c, r) => {
    rect(c, '#fdfbf6', 0, 0, 1000, 1000);
    const C = ['#ff5d8f', '#13b5a6', '#ffc62b', '#111111', '#3d6bff'];
    let i = 0;
    for (let j = 0; j < 6; j++) for (let q = 0; q < 6; q++, i++) at(c, q * 190 + 25 + (j & 1) * 60 + r(-18, 18), j * 190 + 25 + r(-18, 18), r(0, TAU), 1, () => {
      const col = C[(i * 3 + j) % 5];
      switch ((i * 5 + j * 2) % 6) {
        case 0: line(c, col, 17, 'M-70 0Q-52 -44 -35 0T0 0T35 0T70 0'); break;
        case 1: poly(c, col, [-52, 40, 52, 40, 0, -52]); break;
        case 2: c.beginPath(); c.arc(0, 0, 52, 0, PI); c.fillStyle = col; c.fill(); break;
        case 3: for (let a = 0; a < 9; a++) disc(c, col, (a % 3 - 1) * 32, (floor(a / 3) - 1) * 32, 8.5); break;
        case 4: line(c, col, 17, 'M-60 34L-30 -30L0 34L30 -30L60 34'); break;
        default: c.lineWidth = 17; c.strokeStyle = col; c.beginPath(); c.arc(0, 0, 38, 0, TAU); c.stroke();
      }
    });
  });

  // ---------- 31. line drawing ----------
  add('Vase, Unfinished', 'Mina Castellan', c => {
    rect(c, '#dfe5ea', 0, 0, 1000, 1000);
    shape(c, '#f2a33c', 'M330 250C420 150 560 200 590 300C620 410 520 470 430 450C330 430 260 340 330 250Z');
    shape(c, '#e98fa6', 'M560 300C640 220 760 270 760 370C760 470 650 500 590 450C540 410 510 350 560 300Z');
    shape(c, '#7fa38c', 'M250 470C330 440 420 500 430 580C350 600 270 560 250 470Z');
    line(c, '#1d2433', 7, 'M396 640C360 700 350 780 384 850C410 896 590 896 616 850C650 780 640 700 604 640C600 622 610 610 600 604C540 590 460 590 400 604C390 612 402 624 396 640C450 656 550 656 604 640' +
      'M470 598C460 520 450 470 440 392M440 392C400 420 340 380 366 330C330 290 380 230 430 262C460 210 530 230 520 290C570 320 540 390 490 376C480 400 456 404 440 392M440 340C420 320 440 296 462 306C484 320 470 350 446 344' +
      'M520 596C540 540 590 500 640 440M640 440C590 430 580 370 626 358C630 310 690 300 706 344C752 350 750 410 706 416C700 446 662 456 640 440M652 384C660 370 684 376 678 394C670 404 654 400 652 384' +
      'M480 600C450 570 420 560 400 556C340 560 290 530 268 486C330 470 384 500 400 556M268 486C310 500 350 520 400 556M556 600C580 570 640 540 720 560C700 600 640 620 580 590M372 740C440 760 560 760 628 740');
    text(c, 'mina castellan', 500, 950, 32, '#1d2433', { f: SERIF, i: 1, a: 'c' });
  });

  // ---------- 32. pivot farmland from the air ----------
  add('Flyover States of Mind', 'The Combine Sisters', (c, r) => {
    rect(c, '#a8925f', 0, 0, 1000, 1000);
    const A = ['#4f7a3a', '#7d9a45', '#c9b06a', '#2f5c3a', '#b7a25a', '#94733f', '#d8c98a', '#6b8a3c', '#3f6e4a'];
    at(c, 500, 500, -.1, 1, () => {
      for (let j = -3; j < 3; j++) for (let i = -3; i < 3; i++) {
        const x = i * 212 + 6, y = j * 212 + 6; rect(c, A[floor(r() * 9)], x, y, 200, 200);
        const cx = x + 100, cy = y + 100;
        if (r() < .74) {
          const g = A[floor(r() * 9)], a = r(0, TAU), b = a + r(1, 4.4);
          disc(c, g, cx, cy, 97); c.fillStyle = A[floor(r() * 9)]; c.beginPath(); c.moveTo(cx, cy); c.arc(cx, cy, 97, a, b); c.fill();
          for (let q = 12; q < 97; q += 9) { c.strokeStyle = 'rgba(40,40,10,.17)'; c.lineWidth = 3; c.beginPath(); c.arc(cx, cy, q, 0, TAU); c.stroke(); }
          line(c, 'rgba(255,250,225,.8)', 2.5, `M${cx} ${cy}L${cx + 97 * cos(a)} ${cy + 97 * sin(a)}`);
        } else for (let q = 8; q < 200; q += 13) rect(c, 'rgba(50,40,10,.2)', x + (i & 1 ? q : 0), y + (i & 1 ? 0 : q), i & 1 ? 4 : 200, i & 1 ? 200 : 4);
      }
      rect(c, '#e6dcc0', -700, 206, 1400, 9); rect(c, '#e6dcc0', 206, -700, 6, 1400);
      line(c, '#25565c', 26, 'M-720 40C-520 -60 -420 120 -300 60S-180 -210 -40 -230S60 -480 160 -700'); line(c, '#4d8a8c', 10, 'M-720 38C-520 -62 -420 118 -300 58S-180 -212 -40 -232S60 -482 160 -700');
    });
    c.globalCompositeOperation = 'soft-light'; c.globalAlpha = .7;
    pixels(c, 200, (x, y, o) => { const v = 255 * clamp((fbm(x * 6, y * 6, 5) - .25) * 2); o[0] = o[1] = o[2] = v; });
    c.globalAlpha = 1; c.globalCompositeOperation = 'source-over';
    grain(c, .4);
  });

  // ---------- 33. sardines ----------
  add('Small Fry', 'Tin & Tide', c => {
    rect(c, '#f0452f', 0, 0, 1000, 1000);
    const rr = (col, x, y, w, h, q) => { c.fillStyle = col; c.beginPath(); c.moveTo(x + q, y); c.arcTo(x + w, y, x + w, y + h, q); c.arcTo(x + w, y + h, x, y + h, q); c.arcTo(x, y + h, x, y, q); c.arcTo(x, y, x + w, y, q); c.fill(); };
    shadow(c, 'rgba(90,0,0,.5)', 40, 14, 26); rr('#dfe6ea', 110, 150, 780, 700, 120); shadow(c);
    rr('#a9b7bf', 130, 170, 740, 660, 104); rr('#f3b63a', 146, 186, 708, 628, 92);
    for (let i = 0; i < 5; i++) at(c, 232 + i * 134, 500, i === 3 ? PI : 0, 1, () => {
      disc(c, 'rgba(130,60,0,.35)', 12, 10, 64, 278);
      shape(c, lin(c, -62, 0, 62, 0, '#1f4b63', '#4e8aa0', '#dbe9ea', '#f6faf6', '#a9c3c8'), 'M0 -286C52 -240 70 -130 58 0C50 110 30 180 14 226L46 284Q0 262 -46 284L-14 226C-34 180 -56 110 -60 0C-70 -130 -50 -240 0 -286Z');
      line(c, 'rgba(20,55,75,.6)', 5, 'M-54 -176Q0 -140 54 -176'); disc(c, '#fff', 6, -222, 15); disc(c, '#10222c', 6, -222, 8);
      for (let q = 0; q < 6; q++) line(c, 'rgba(20,60,80,.35)', 4, `M-34 ${-110 + q * 46}q18 22 36 0q18 22 34 0`);
    });
    text(c, 'SMALL FRY', 500, 108, 74, '#fff3da', { w: 900, a: 'c', s: 10 }); text(c, 'TIN & TIDE', 500, 938, 46, '#fff3da', { w: 700, a: 'c', s: 14 });
  });

  // ---------- 34. light leak ----------
  add('Left in the Sun', 'June Static', c => {
    const M = [[.1, .15, 247, 240, 214, .5], [.85, .1, 60, 140, 110, .5], [.3, .62, 255, 138, 40, .42], [.8, .7, 236, 60, 110, .4], [.05, .95, 26, 74, 90, .5], [.6, .38, 255, 214, 92, .3], [.95, .98, 88, 20, 60, .42]];
    pixels(c, 160, (x, y, o) => {
      const X = x + (fbm(x * 2, y * 2, 2) - .37) * .5, Y = y + (fbm(x * 2 + 8, y * 2 + 3, 2) - .37) * .5; let s = 0, a = 0, b = 0, d = 0;
      for (const m of M) { const q = hypot(X - m[0], Y - m[1]) / m[5], w = Math.exp(-q * q * 2.6) + 1e-5; s += w; a += m[2] * w; b += m[3] * w; d += m[4] * w; }
      o[0] = a / s; o[1] = b / s; o[2] = d / s;
    });
    grain(c, .55);
    text(c, 'JUNE STATIC', 60, 92, 26, '#1d3b34', { f: MONO, w: 600 }); text(c, 'LEFT IN THE SUN', 60, 128, 26, '#1d3b34', { f: MONO, w: 600 });
  });

  // ---------- 35. wires ----------
  add('Party Line', 'Cass Ellery', (c, r) => {
    rect(c, lin(c, 0, 0, 0, 1000, '#b7aea9', '#d8cbbf', '#eadccb'), 0, 0, 1000, 1000);
    for (let k = 0; k < 4; k++) {
      const x = [850, 560, 385, 282][k], h = [900, 540, 330, 205][k], a = [1, .72, .46, .26][k], q = h / 900, b = 930 - k * 26 + (k ? 0 : 60);
      c.globalAlpha = a; rect(c, '#2f2b30', x - 12 * q, b - h, 24 * q, h + 60); rect(c, '#2f2b30', x - 130 * q, b - h + 60 * q, 260 * q, 18 * q); rect(c, '#2f2b30', x - 95 * q, b - h + 130 * q, 190 * q, 16 * q);
      for (const p of [-120, -60, 60, 120]) rect(c, '#2f2b30', x + p * q - 5 * q, b - h + 36 * q, 10 * q, 26 * q);
    }
    c.globalAlpha = 1;
    const T = [[850, 90, 1], [560, 364, .6], [385, 548, .367], [282, 647, .228]], w = [];
    for (const p of [-120, -60, 60, 120]) {
      let d = `M${850 + p} 126`; for (let k = 1; k < 4; k++) { const x1 = T[k][0] + p * T[k][2], y1 = T[k][1] + 36 * T[k][2], x0 = T[k - 1][0] + p * T[k - 1][2], y0 = T[k - 1][1] + 36 * T[k - 1][2]; d += `Q${(x0 + x1) / 2} ${(y0 + y1) / 2 + 90 / k} ${x1} ${y1}`; }
      line(c, 'rgba(47,43,48,.75)', 3, d); line(c, 'rgba(47,43,48,.85)', 4, `M${850 + p} 126Q${1000 + p * .5} 150 1100 70`);
    }
    for (const t of [.3, .41, .52, .74]) { const x = mix(mix(730, 609, t), mix(609, 488, t), t), y = mix(mix(126, 345.8, t), mix(345.8, 385.6, t), t); disc(c, '#2f2b30', x, y - 13, 9, 16, .35); disc(c, '#2f2b30', x - 5, y - 30, 7.5); line(c, '#2f2b30', 5, `M${x + 3} ${y}L${x + 9} ${y + 16}`); }
    rect(c, lin(c, 0, 760, 0, 1000, 'rgba(226,212,196,0)', 'rgba(226,212,196,.95)', '#cbbba9'), 0, 760, 1000, 240);
    grain(c, .4);
    text(c, 'Party Line', 60, 118, 66, '#a8322a', { f: SERIF });
  });

  // ---------- 36. woven rug ----------
  add('Warp & Weft', 'Sister Loom', c => {
    const n = 50, w = 1000 / n, A = ['#1f2f56', '#e9dcc0', '#c53b2c', '#dc9a2b', '#3f7f7a'];
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
      const u = abs(i - 24.5) + .5, v = abs(j - 24.5) + .5, d = u + v, e = abs((j + 5) % 10 - 4.5) + abs((i % 10) - 4.5);
      let k = d < 5 ? 3 : d < 9 ? 0 : d < 12 ? 1 : d < 19 ? 2 : d < 21 ? 1 : d < 26 ? 0 : 4;
      if (d >= 26) k = e < 3 ? 3 : e < 5 ? 1 : 4; if (d >= 12 && d < 19 && (i + j) % 6 < 2) k = 3;
      if (u > 21 || v > 21) k = (floor((u > 21 ? j : i) / 2) + (max(u, v) > 23 ? 1 : 0)) % 2 ? 0 : 1; if (max(u, v) === 21) k = 2;
      const x = i * w, y = j * w; rect(c, A[k], x, y, w + .6, w + .6);
      rect(c, 'rgba(255,255,255,.16)', x + ((j & 1) ? 0 : w / 2), y + 2, w / 2, w * .4); rect(c, 'rgba(0,0,0,.2)', x, y + w - 3, w, 3); rect(c, 'rgba(0,0,0,.1)', x + ((j & 1) ? w / 2 : 0), y, 2.5, w);
    }
    grain(c, .4);
  });

  // ---------- 37. beetle label ----------
  add('Lucky Beetle No. 7', 'Golding & Daughters', c => {
    const g = '#e4bd62', k = '#12382c';
    rect(c, k, 0, 0, 1000, 1000);
    c.strokeStyle = g; c.lineWidth = 10; c.strokeRect(40, 40, 920, 920); c.lineWidth = 3; c.strokeRect(62, 62, 876, 876);
    c.save(); c.beginPath(); c.arc(500, 480, 325, 0, TAU); c.clip(); rect(c, '#f3e4bb', 0, 0, 1000, 1000);
    for (let i = 0; i < 36; i++) { const a = i / 36 * TAU, b = a + TAU / 72; poly(c, '#d9542f', [500, 480, 500 + 400 * cos(a), 480 + 400 * sin(a), 500 + 400 * cos(b), 480 + 400 * sin(b)]); }
    disc(c, '#f3e4bb', 500, 480, 215); c.restore();
    c.lineWidth = 12; c.beginPath(); c.arc(500, 480, 325, 0, TAU); c.stroke(); 
    for (const s of [-1, 1]) {
      c.save(); c.translate(500, 480); c.scale(s, 1);
      line(c, k, 13, 'M70 -70L160 -120L176 -196M88 20L196 14L232 -30M80 84L168 130L170 204'); line(c, k, 8, 'M20 -168Q50 -230 104 -226');
      shape(c, '#1f7a5a', 'M4 -62C70 -66 108 -20 104 52C100 124 50 176 4 184Z'); shape(c, '#6cc08a', 'M22 -44C66 -40 84 -6 80 46C60 10 40 -10 22 -44Z');
      line(c, g, 5, 'M22 20Q50 60 40 130M50 10Q80 60 66 104');
      shape(c, k, 'M0 -66C60 -66 84 -80 74 -112C60 -138 30 -142 0 -142Z'); shape(c, k, 'M0 -138C36 -138 44 -160 30 -178C20 -188 10 -188 0 -188Z');
      disc(c, g, 40, -104, 9); c.restore();
      for (const y of [110, 890]) at(c, 500 + s * 390, y, PI / 4, 1, () => { rect(c, g, -22, -22, 44, 44); rect(c, k, -10, -10, 20, 20); });
    }
    text(c, 'LUCKY BEETLE', 500, 896, 68, g, { f: SERIF, w: 700, a: 'c', s: 7, max: 660 });
    text(c, 'No. 7', 500, 126, 40, g, { f: SERIF, i: 1, a: 'c' });
    grain(c, .2);
  });

  // ---------- 38. lamp ----------
  add('Stay a Little Later', 'Roxanne Vale', c => {
    pixels(c, 300, (x, y, o) => {
      const w = .9 + (fbm(x * 8, y * 8, 4) - .47) * .25; o[0] = 62; o[1] = 14; o[2] = 24;
      const up = Math.exp(-pow((x - .5) / (.13 + max(0, .37 - y) * .85), 2)) * ss(.42, .34, y) * (1 - (.37 - y) * 1.6);
      const dn = Math.exp(-pow((x - .5) / (.17 + max(0, y - .55) * .75), 2)) * ss(.5, .6, y) * (1 - (y - .55) * 1.2);
      const l = max(0, up) + max(0, dn) + .28 * Math.exp(-hypot(x - .5, y - .46) * 4); o[0] += 210 * l; o[1] += 108 * l; o[2] += 42 * l; gain(o, w);
      if (y > .84) { gain(o, .55); o[0] += 60 * Math.exp(-pow((x - .5) / .3, 2)); o[1] += 26 * Math.exp(-pow((x - .5) / .3, 2)); }
    });
    rect(c, '#1d070d', 0, 838, 1000, 8);
    shape(c, lin(c, 440, 0, 560, 0, '#7a4a1c', '#e8b765', '#5c2f12'), 'M490 540H510V700C512 760 566 770 566 812C566 836 540 844 500 844C460 844 434 836 434 812C434 770 488 760 490 700Z');
    shape(c, lin(c, 320, 0, 680, 0, '#d9702c', '#ffd98a', '#fff3c4', '#ffd98a', '#d9702c'), 'M400 350H600L684 560H316Z');
    rect(c, 'rgba(120,40,10,.5)', 398, 346, 204, 7); rect(c, 'rgba(120,40,10,.5)', 314, 556, 372, 8);
    grain(c, .38);
  });

  // ---------- 39. regatta ----------
  add('Tacking', 'Port & Starboard', c => {
    rect(c, '#f7f5ef', 0, 0, 1000, 620); rect(c, '#0e2a5c', 0, 620, 1000, 380);
    const S = [['#0e2a5c', '#e63329', '#f2b91d'], ['#e63329', '#0e2a5c', '#8ec5dd'], ['#f2b91d', '#8ec5dd', '#0e2a5c'], ['#8ec5dd', '#f2b91d', '#e63329']];
    const boat = (x, k, q) => at(c, x, 620, 0, k, () => {
      poly(c, S[q][0], [0, -500, 0, -50, -210, -50]); poly(c, S[q][1], [16, -430, 16, -50, 160, -50]); poly(c, S[q][2], [0, -260, 0, -50, -210, -50]);
      poly(c, ['#111d33', '#b9241c', '#111d33', '#c98d10'][q], [-190, -30, 170, -30, 110, 22, -140, 22]);
      c.globalAlpha = .4; poly(c, S[q][0], [0, 230, 0, 30, -210, 30]); poly(c, S[q][1], [16, 200, 16, 30, 160, 30]); c.globalAlpha = 1;
    });
    boat(880, .6, 3); boat(130, .72, 2); boat(705, .86, 1); boat(420, 1.1, 0);
    for (let i = 0; i < 8; i++) rect(c, '#f7f5ef', (i * 377) % 900 - 60, 684 + i * 38, 170 + i * 22, 5);
  });

  // ---------- 40. torn collage ----------
  add('Return Address Unknown', 'Magpie Post', (c, r) => {
    rect(c, '#d9dcd6', 0, 0, 1000, 1000);
    const torn = (col, p, seed) => {
      const q = prng(seed), e = (off, j) => {
        const o = [];
        for (let i = 0; i < p.length; i += 2) {
          const x0 = p[i], y0 = p[i + 1], x1 = p[(i + 2) % p.length], y1 = p[(i + 3) % p.length], L = hypot(x1 - x0, y1 - y0), n = floor(L / 11), nx = (y1 - y0) / L, ny = -(x1 - x0) / L;
          for (let k = 0; k < n; k++) { const d = off + (noise(k * .16 + i * 9 + seed, seed) - .5) * 34 + q(-j, j); o.push(x0 + (x1 - x0) * k / n + nx * d, y0 + (y1 - y0) * k / n + ny * d); }
        }
        return o;
      };
      shadow(c, 'rgba(30,30,40,.4)', 22, 5, 10); poly(c, '#fdfcf8', e(8, 4)); shadow(c); poly(c, col, e(-3, 3));
    };
    torn('#f0c4c8', [90, 70, 700, 40, 740, 520, 60, 560], 3);
    torn('#23505a', [420, 260, 960, 300, 930, 800, 380, 740], 11);
    torn('#e9b93a', [100, 520, 620, 480, 650, 930, 80, 950], 23);
    c.save(); c.beginPath(); c.arc(530, 470, 170, 0, TAU); c.clip();
    rect(c, '#e8e4da', 340, 280, 400, 400); for (let i = 0; i < 40; i++) rect(c, '#1c1c22', 340, 300 + i * 10, 400, 1.5 + 8 * i / 40); c.restore();
    line(c, '#1c1c22', 5, 'M130 830C180 780 200 880 250 830S320 880 370 830S440 880 490 830');
    at(c, 800, 170, .12, 1, () => { shadow(c, 'rgba(30,30,40,.4)', 14, 3, 6); rect(c, '#fdfcf8', -84, -104, 168, 208); shadow(c); rect(c, '#c7352f', -66, -86, 132, 172); disc(c, '#f0c4c8', 0, -14, 44); rect(c, '#fdfcf8', -50, 48, 100, 12); });
    c.lineWidth = 4; c.strokeStyle = 'rgba(28,28,34,.7)'; for (const q of [74, 58]) { c.beginPath(); c.arc(700, 250, q, 0, TAU); c.stroke(); }
    text(c, 'RETURN ADDRESS UNKNOWN', 118, 640, 25, '#1c1c22', { f: MONO, w: 700, max: 260 });
    grain(c, .3);
  });

  window.SAMPLE_ALBUMS = list;
})();
