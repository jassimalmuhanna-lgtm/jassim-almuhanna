// CutBoost Text: backgrounds, the clip timeline (in → hold → out) and motion blur.
(() => {
  'use strict';
  const TM = globalThis.TM, {clamp, E, seg, mix} = TM;
  TM.defaults = {
    text: 'حوّل *كلمتك* إلى حركة', move: 'rise-words', out: 'same', mark: '', loop: '', dur: 0, speed: 1, W: 1080, H: 1920, fps: 60,
    font: 'plex', look: 'solid', ink: '#F4F4F0', accent: '#C6FF3D', accent2: '#49C6FF', bg: 'stage', x: .5, y: .5, scale: 1, life: 1, blur: 6,
  };
  TM.sizes = {'9:16': [1080, 1920], '16:9': [1920, 1080], '1:1': [1080, 1080], '4:5': [1080, 1350]};

  /* backgrounds are computed in floats and dithered, so dark glows never show bands in a compressed video */
  const memo = new Map();
  function backdrop(bg, W, H, accent) {
    const key = [bg, W, H, accent].join(); if (memo.has(key)) return memo.get(key);
    const cv = TM.canvas(W, H), c = cv.getContext('2d'), im = c.createImageData(W, H), d = im.data, M = Math.max(W, H);
    const A = TM.hex(accent), stage = bg === 'stage', cols = stage ? null : bg.replace(/^gradient:/, '').split(',').map(TM.hex);
    let r = 1; const rand = () => { r = (r * 16807) % 2147483647; return r / 2147483647; };
    const cell = Math.round(Math.min(W, H) / 18), ox = Math.round((W / 2) % cell), oy = Math.round((H / 2) % cell), lw = Math.max(1, Math.round(Math.min(W, H) / 1080));
    for (let y = 0, k = 0; y < H; y++) for (let x = 0; x < W; x++, k += 4) {
      let v;
      if (stage) {
        const dx = (x - W / 2) / M, dy = (y - H / 2) / M, q = Math.min(1, Math.hypot(dx * 1.25, dy) / .62), g = Math.exp(-((dx + .16) ** 2 * 9 + (dy + .2) ** 2 * 11) * 1.6) * .05 + Math.exp(-((dx - .2) ** 2 * 9 + (dy - .3) ** 2 * 11) * 2) * .035;
        const line = ((x - ox) % cell + cell) % cell < lw || ((y - oy) % cell + cell) % cell < lw ? 5.5 * (1 - q) : 0;
        v = [mix(20, 8, q) + A[0] * g + line, mix(22, 9, q) + A[1] * g + line, mix(28, 12, q) + A[2] * g + line];
      } else if (cols.length > 1) { const f = clamp(x / W * .35 + y / H * .65), i = Math.min(cols.length - 2, Math.floor(f * (cols.length - 1))), u = E.io(f * (cols.length - 1) - i); v = [0, 1, 2].map(j => mix(cols[i][j], cols[i + 1][j], u)); }
      else v = cols[0];
      const n = stage || cols.length > 1 ? rand() + rand() - 1 : 0;
      d[k] = v[0] + n + .5; d[k + 1] = v[1] + n + .5; d[k + 2] = v[2] + n + .5; d[k + 3] = 255;
    }
    c.putImageData(im, 0, 0); if (memo.size > 6) memo.delete(memo.keys().next().value); memo.set(key, cv); return cv;
  }
  TM.backdrop = backdrop;
  const named = {ink: '#0E0F13', paper: '#ECECE7', lime: '#C6FF3D', white: '#ffffff', black: '#000000'};

  /** one clip. Returns {dur, draw(ctx, time), free()} */
  TM.clip = options => {
    const o = {...TM.defaults, ...Object.fromEntries(Object.entries(options).filter(([, v]) => v !== undefined && v !== null && v !== ''))};
    if (options.out === '' || options.out === 'none') o.out = 'none';
    o.bg = named[o.bg] || o.bg;
    // on a light background the default white and lime cannot be read: dark ink and blue, unless the colours were chosen
    const flat = /^#/.test(o.bg) ? [o.bg] : /^gradient:/.test(o.bg) ? o.bg.slice(9).split(',') : [];
    if (flat.length && flat.reduce((n, h) => n + TM.luma(h.trim()), 0) / flat.length > .5) { if (!options.ink) o.ink = '#0E0F13'; if (!options.accent) o.accent = '#2B39F0'; }
    const get = id => { const m = TM.byId[id]; if (!m) throw Error(`no move called "${id}"`); return m; };
    let main = get(o.move), mark = o.mark ? get(o.mark) : null, loop = o.loop ? get(o.loop) : null;
    // a mark or loop asked for as the main move gets a quiet entrance of its own
    if (main.kind === 'mark') { mark = main; main = get('rise-words'); }
    if (main.kind === 'loop') { loop = main; main = get('soft-focus'); }
    if (mark && mark.kind !== 'mark') throw Error(`"${mark.id}" is not an emphasis move`);
    if (loop && loop.kind !== 'loop') throw Error(`"${loop.id}" is not a loop`);
    const seamless = !!o.cycle && !!loop, solo = main.kind === 'seq';
    const bgc = o.bg === 'stage' ? '#0E0F13' : /^#/.test(o.bg) ? o.bg.slice(0, 7) : /^gradient:/.test(o.bg) ? o.bg.slice(9).split(',')[0] : '#0E0F13';
    const base = {W: o.W, H: o.H, font: o.font, look: o.look, ink: o.ink, accent: o.accent, accent2: o.accent2, bgc, scale: o.scale, leading: o.leading, maxW: o.maxW, maxH: o.maxH, size: o.size};
    const arts = new Map(), art = (text, more = {}) => { const k = text + JSON.stringify(more); if (!arts.has(k)) arts.set(k, TM.art({...base, ...more, text})); return arts.get(k); };
    const a = art(o.text, mark ? {markInk: false} : {});
    const outMove = o.out === 'none' || seamless || solo ? null : o.out === 'same' ? (mark || loop ? null : main) : get(o.out);
    if (outMove && outMove.kind !== 'in') throw Error(`"${outMove.id}" cannot be an exit; use an entrance move, it plays backwards`);
    let inD = seamless || (loop && loop.own) ? 0 : main.d / o.speed, markD = mark ? mark.d / o.speed : 0;
    let outD = seamless || solo || o.out === 'none' ? 0 : outMove ? Math.min(1.1, outMove.d * .62) / o.speed : .45;
    const plain = TM.plain(o.text), count = plain.split(/\s+/).length;
    const dur = +o.dur || (seamless ? loop.d : solo ? main.fit ? main.fit({plain, count, lines: plain.split('\n').length, o}) / o.speed : main.d / o.speed : inD + markD + Math.max(.9, .5 + count * .16, loop ? loop.d + .3 : 0) + outD);
    // a clip shorter than its moves (subtitles, tight cuts) runs them faster instead of cutting them off
    if (!solo && inD + markD + outD > dur * .86) { const k = dur * .86 / (inD + markD + outD); inD *= k; markD *= k; outD *= k; }
    const env = {o, W: o.W, H: o.H, dur, art, base, transparent: o.bg === 'none', bgc};

    function body(c, time) {
      env.time = time; const q = clamp(time / dur);
      if (solo) return main.fn(c, q, a, env);
      const tOut = outD ? seg(time, dur - outD, dur) : 0, tIn = inD ? clamp(time / inD) : 1;
      if (tOut >= 1) return;
      if (tOut > 0 && outMove) return outMove.fn(c, 1 - tOut, a, env);
      if (tOut > 0) { c.globalAlpha *= 1 - E.io(tOut); c.translate(0, -E.in2(tOut) * a.s * .5); }
      if (tIn <= 0) return;
      if (tIn < 1) return main.fn(c, tIn, a, env);
      if (loop) return loop.fn(c, time - inD, a, {...env, k: seamless ? 1 : E.io((time - inD) / .6)});
      if (mark) return mark.fn(c, clamp((time - inD) / markD), a, {...env, hold: time - inD - markD});
      a.draw(c);
    }
    function layer(c, time) {
      c.save(); c.translate(o.W * o.x, o.H * o.y);
      // the clip never freezes: a slow push runs under every move
      if (o.life && !seamless) { const z = 1 + .03 * o.life * (time / dur - .5); c.scale(z, z); }
      body(c, time); c.restore();
    }
    const f16 = (w, h) => { const cv = TM.canvas(w, h); cv.getContext('2d', {colorType: 'float16', pixelFormat: 'float16'}); return cv; };
    let sum, one;
    return {
      dur, art: a, o,
      draw(c, time, blur = o.blur) {
        c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, o.W, o.H);
        if (o.bg !== 'none') c.drawImage(backdrop(o.bg, o.W, o.H, o.accent), 0, 0);
        const n = Math.max(1, blur | 0);
        if (n === 1) layer(c, time);
        else {
          sum ??= f16(o.W, o.H); one ??= TM.canvas(o.W, o.H);
          const s = sum.getContext('2d'), x = one.getContext('2d'); s.globalCompositeOperation = 'source-over'; s.clearRect(0, 0, o.W, o.H); s.globalCompositeOperation = 'lighter'; s.globalAlpha = 1 / n;
          for (let i = 0; i < n; i++) { x.clearRect(0, 0, o.W, o.H); x.save(); layer(x, clamp(time + ((i + .5) / n - .5) * .5 / o.fps, 0, dur)); x.restore(); s.drawImage(one, 0, 0); }
          c.drawImage(sum, 0, 0);
        }
        if (o.label) label(c, o); c.restore();
      },
      free() { for (const x of arts.values()) { TM.free(x); x.release(); } arts.clear(); for (const x of [sum, one]) if (x) x.width = x.height = 0; sum = one = null; },
    };
  };
  // small caption used by the demo reels: number, Arabic name, id
  function label(c, o) {
    const [num, ar, en] = o.label, u = Math.min(o.W, o.H) / 1080, y = o.H - (o.H > o.W ? 210 : 84) * u;
    c.save(); c.textBaseline = 'alphabetic'; c.textAlign = 'center';
    c.fillStyle = TM.luma(o.bg === 'stage' ? '#000000' : /^#/.test(o.bg) ? o.bg : '#000000') > .5 ? '#0E0F13' : '#F4F4F0';
    c.direction = 'rtl'; c.font = `700 ${44 * u}px "TM Plex"`; c.fillText(ar, o.W / 2, y);
    c.direction = 'ltr'; c.globalAlpha = .62; c.font = `700 ${28 * u}px "TM Plex"`; c.fillText(`${num}  ·  ${en}`, o.W / 2, y + 46 * u); c.restore();
  }
})();
