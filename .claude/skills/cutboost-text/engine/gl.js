// CutBoost Text: WebGL2 helpers. mesh() draws text pieces in true perspective, fx() runs a shader over the text.
(() => {
  'use strict';
  const TM = globalThis.TM;
  let cv, gl, programs = {}, buf, vao, uid = 0;
  const VERT_MESH = `#version 300 es
layout(location=0) in vec4 pos; layout(location=1) in vec4 dat; out vec4 v; void main(){ gl_Position = pos; v = dat; }`;
  const FRAG_MESH = `#version 300 es
precision highp float; in vec4 v; out vec4 o; uniform sampler2D tex; uniform vec4 tint;
void main(){ vec4 c = texture(tex, v.xy); c.rgb = mix(c.rgb, tint.rgb * c.a, tint.a); c.rgb = v.w > 1. ? min(c.rgb + (v.w - 1.) * c.a, vec3(c.a)) : c.rgb * v.w; o = c * v.z; }`;
  const VERT_FX = `#version 300 es
uniform vec2 R; out vec2 p; void main(){ vec2 q = vec2((gl_VertexID<<1)&2, gl_VertexID&2); p = vec2(q.x-.5, .5-q.y) * R; gl_Position = vec4(q*2.-1., 0., 1.); }`;
  const HEAD = `#version 300 es
precision highp float; in vec2 p; out vec4 o;
uniform sampler2D tex, blr, glo; uniform vec2 R, B, O; uniform float t, s, time, dir, hw, hh; uniform vec3 ink, acc, acc2;
#define PI 3.14159265
vec4 S(sampler2D m, vec2 q){ vec2 u = (q-O)/B; return (u.x<0.||u.y<0.||u.x>1.||u.y>1.) ? vec4(0) : texture(m,u); }
vec4 T(vec2 q){ return S(tex,q); }
float G(vec2 q){ return S(blr,q).a; }
float W(vec2 q){ return S(glo,q).a; }
float h1(float n){ return fract(sin(n*127.1)*43758.5453); }
float h2(vec2 q){ return fract(sin(dot(q,vec2(127.1,311.7)))*43758.5453); }
float vn(vec2 q){ vec2 i=floor(q), f=fract(q); f=f*f*(3.-2.*f); return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y); }
float fbm(vec2 q){ float a=.5, r=0.; for(int i=0;i<5;i++){ r+=a*vn(q); q=q*2.03+vec2(17.3,9.1); a*=.5; } return r; }
float io(float a,float b,float x){ return smoothstep(a,b,x); }
float ex(float x){ return x>=1.?1.:(1.-exp2(-10.*max(x,0.)))/(1.-exp2(-10.)); }
vec4 paint(vec3 c,float a){ return vec4(c*a,a); }
vec4 over(vec4 a,vec4 b){ return a + b*(1.-a.a); }
`;
  function boot() {
    cv = TM.canvas(16, 16);
    gl = cv.getContext('webgl2', {alpha: true, premultipliedAlpha: true, antialias: true, preserveDrawingBuffer: true});
    if (!gl) throw Error('WebGL2 is not available');
    vao = gl.createVertexArray(); buf = gl.createBuffer();
  }
  function program(key, vs, fs) {
    if (programs[key]) return programs[key];
    const p = gl.createProgram();
    for (const [type, src] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) {
      const sh = gl.createShader(type); gl.shaderSource(sh, src); gl.compileShader(sh);
      if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) throw Error(`shader ${key}: ${gl.getShaderInfoLog(sh)}`);
      gl.attachShader(p, sh);
    }
    gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(p));
    const u = {}; for (let i = 0, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i < n; i++) { const nm = gl.getActiveUniform(p, i).name; u[nm] = gl.getUniformLocation(p, nm); }
    return programs[key] = {p, u};
  }
  function texture(src, owner) {
    const x = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, x);
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, src); gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    const an = gl.getExtension('EXT_texture_filter_anisotropic'); if (an) gl.texParameterf(gl.TEXTURE_2D, an.TEXTURE_MAX_ANISOTROPY_EXT, 8);
    (owner.textures ??= []).push(x); return x;
  }
  // drawn at 2x for clips up to 1080p so the hand-over to the resting text never softens
  function begin(a) {
    if (!gl) boot();
    const k = a.W * a.H <= 2.4e6 && a.W > 700 ? 2 : 1, w = Math.round(a.W * k), h = Math.round(a.H * k);
    if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; }
    gl.viewport(0, 0, w, h); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
    gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.bindVertexArray(vao);
  }
  const show = (c, a) => { c.save(); c.imageSmoothingQuality = 'high'; c.drawImage(cv, -a.W / 2, -a.H / 2, a.W, a.H); c.restore(); };

  /** items: {u, f(lx,ly) -> [x,y,z,shade], a, nx, ny, tint:[hex,amount], img}. z>0 comes towards the camera. */
  TM.mesh = (c, a, items, lens = 1.5) => {
    begin(a); const {p, u} = program('mesh', VERT_MESH, FRAG_MESH); gl.useProgram(p);
    gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.enableVertexAttribArray(0); gl.enableVertexAttribArray(1);
    gl.vertexAttribPointer(0, 4, gl.FLOAT, false, 32, 0); gl.vertexAttribPointer(1, 4, gl.FLOAT, false, 32, 16);
    gl.activeTexture(gl.TEXTURE0); gl.uniform1i(u.tex, 0);
    const D = lens * Math.max(a.W, a.H) * .62;
    const list = items.filter(it => it && (it.a ?? 1) > .003).map(it => ({...it, z: it.z ?? it.f(0, 0)[2]})).sort((x, y) => x.z - y.z);
    for (const it of list) {
      const U = it.u, nx = it.nx || 1, ny = it.ny || 1, al = Math.min(1, it.a ?? 1);
      U.tex ??= texture(U.full(), a);
      const pts = []; let bad = false;
      for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) {
        const fu = i / nx, fv = j / ny, [x, y, z, sh = 1] = it.f(U.ox + fu * U.iw, U.oy + fv * U.ih), k = (D - z) / D;
        if (k < .06) bad = true;
        pts.push([x * 2 / a.W, -y * 2 / a.H, 0, k, fu, fv, al * TM.clamp((k - .06) / .3), sh]);
      }
      if (bad) continue;
      const v = [];
      for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const n = j * (nx + 1) + i; for (const m of [n, n + 1, n + nx + 1, n + 1, n + nx + 2, n + nx + 1]) v.push(...pts[m]); }
      gl.bindTexture(gl.TEXTURE_2D, U.tex);
      const tc = it.tint ? TM.hex(it.tint[0]).map(x => x / 255) : [0, 0, 0]; gl.uniform4f(u.tint, ...tc, it.tint ? it.tint[1] : 0);
      gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(v), gl.STREAM_DRAW); gl.drawArrays(gl.TRIANGLES, 0, v.length / 8);
    }
    show(c, a);
  };

  function sheets(a) {
    if (a.fx) return a.fx;
    const b = a.units('block')[0], src = b.full(), k = Math.min(1, 1400 / src.width);
    let tmp; const soft = r => { const m = tmp = TM.canvas(src.width * k, src.height * k), x = m.getContext('2d'); x.filter = `blur(${Math.max(.5, r * a.s * a.ss * k)}px)`; x.drawImage(b.img(), 0, 0, m.width, m.height); return m; };
    const up = r => { const x = texture(soft(r), a); tmp.width = tmp.height = 0; return x; };
    return a.fx = {tex: texture(src, a), blr: up(.055), glo: up(.24), B: [b.iw, b.ih], O: [b.ox + b.x, b.oy + b.y]};
  }
  /** body: GLSL that sets vec4 c (premultiplied); p is pixels from the centre, y down; t is 0..1 */
  TM.fx = (c, a, id, body, t, time = 0) => {
    begin(a); const {p, u} = program('fx-' + id, VERT_FX, HEAD + `void main(){ vec4 c=vec4(0);\n${body}\no=clamp(c,0.,1.); }`), m = sheets(a);
    gl.useProgram(p);
    ['tex', 'blr', 'glo'].forEach((n, i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, m[n]); if (u[n]) gl.uniform1i(u[n], i); });
    const f = (n, ...v) => u[n] && gl['uniform' + v.length + 'f'](u[n], ...v), rgb = h => TM.hex(h).map(x => x / 255);
    f('R', a.W, a.H); f('B', ...m.B); f('O', ...m.O); f('t', t); f('s', a.s); f('time', time); f('dir', a.dir); f('hw', a.w / 2); f('hh', a.h / 2);
    f('ink', ...rgb(a.ink)); f('acc', ...rgb(a.accent)); f('acc2', ...rgb(a.accent2));
    gl.disable(gl.BLEND); gl.drawArrays(gl.TRIANGLES, 0, 3); show(c, a);
  };
  TM.free = a => { if (gl && a.textures) for (const x of a.textures) gl.deleteTexture(x); a.textures = null; a.fx = null; };
})();
