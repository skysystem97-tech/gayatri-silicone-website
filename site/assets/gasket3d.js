'use strict';

/* The silicone gasket in the size finder, drawn in 3D by one small shader (no library).
   Returns null without hardware WebGL, and the flat drawing already in the page stays.
   Units: the outside radius is 1. draw(k, a, b): k = bore / outside diameter, a and b = tilt in radians. */
function gasket3d(canvas, lost) {
  const gl = canvas.getContext('webgl', { failIfMajorPerformanceCaveat: true, antialias: false });
  if (!gl) return null;

  const frag = `precision highp float;
uniform vec2 size; uniform float k; uniform vec2 tilt;
const float VIEW = 300. / 215., SLAB = .125;            // same framing as the SVG drawn on top

mat3 turn() {
  float ca = cos(tilt.x), sa = sin(tilt.x), cb = cos(tilt.y), sb = sin(tilt.y);
  return mat3(cb, 0., -sb,  sa * sb, ca, sa * cb,  ca * sb, -sa, ca * cb);
}
float smin(float a, float b, float s) { float h = max(s - abs(a - b), 0.) / s; return min(a, b) - h * h * s * .25; }

/* flat flange plus the raised bead on both faces, turned around the z axis */
float gasket(vec3 p) {
  float r = length(p.xy), z = abs(p.z), w = 1. - k;
  vec2 f = abs(vec2(r - (1. + k) * .5, z)) - vec2(w * .5, .046) + .022;
  float flange = length(max(f, 0.)) + min(max(f.x, f.y), 0.) - .022;
  float br = min(w * .19, .062);
  float bead = length(vec2(r - (k + w * .4), max(z - (.108 - br), 0.))) - br;
  return smin(flange, bead, .035);
}
vec3 normalAt(vec3 p) {
  vec2 e = vec2(.0016, -.0016);
  return normalize(e.xyy * gasket(p + e.xyy) + e.yyx * gasket(p + e.yyx) + e.yxy * gasket(p + e.yxy) + e.xxx * gasket(p + e.xxx));
}
/* a studio: one large softbox upper left, a strip on the right, a dim floor */
float studio(vec3 d) {
  float key = smoothstep(.80, .93, dot(d, normalize(vec3(-.45, .72, .55))));
  float strip = smoothstep(.16, .04, abs(d.x - .62)) * smoothstep(-.35, .25, d.y) * step(0., d.z);
  return key * 1.15 + strip * .55 + .12 + .16 * max(d.y, 0.);
}
void main() {
  vec2 uv = (gl_FragCoord.xy / size * 2. - 1.) * VIEW;
  mat3 m = turn();
  vec3 ro = vec3(uv, 3.) * m, rd = vec3(0., 0., -1.) * m;       // v * m = transpose(m) * v, view to object space
  float px = 2. * VIEW / size.x;

  /* soft shadow on the wall behind */
  vec2 q = uv - vec2(.075, -.15); q.y /= cos(tilt.x);
  float ring = abs(length(q) - (1. + k) * .5) - (1. - k) * .5;
  float shade = .30 * smoothstep(.15, -.10, ring);
  vec4 col = vec4(vec3(.02, .10, .17) * shade, shade);

  /* march through the thin slab that holds the part */
  float t0 = (sign(-rd.z) * SLAB - ro.z) / rd.z, t1 = (-sign(-rd.z) * SLAB - ro.z) / rd.z;
  float t = t0, near = 9., tn = t0;
  for (int i = 0; i < 34; i++) {
    float d = gasket(ro + rd * t);
    if (d < near) { near = d; tn = t; }
    if (d < .0008 || t > t1) break;
    t += d * .95;
  }
  float cover = clamp(1. - near / px, 0., 1.);                  // smooth edge without multisampling
  if (cover > 0.) {
    vec3 p = ro + rd * tn, no = normalAt(p), n = m * no;
    /* distance travelled inside, bent like silicone (index 1.41) */
    vec3 rr = refract(rd, no, 1. / 1.41);
    float inside = 0.;
    for (int i = 1; i <= 9; i++) inside += step(gasket(p + rr * (float(i) * .032)), 0.) * .032;

    vec3 L = normalize(vec3(-.45, .72, .55));
    float wrap = dot(n, L) * .5 + .5;
    float fres = .04 + .96 * pow(1. - clamp(n.z, 0., 1.), 4.);
    float gloss = studio(reflect(vec3(0., 0., -1.), n));
    float glow = pow(max(dot(normalize(n.xy + 1e-4), -L.xy), 0.), 2.) * (1. - n.z) * .9;   // light leaving on the far side
    float milk = 1. - exp(-inside * 9.);
    vec3 body = mix(vec3(.36, .60, .72), vec3(.90, .965, .98), wrap * .75 + milk * .25) + glow * vec3(.55, .75, .8);
    float alpha = clamp(.40 + milk * .46 + fres * .5, 0., 1.);
    vec3 lit = body * alpha + gloss * (.22 + fres * .9) * vec3(.97, .99, 1.);
    alpha = clamp(alpha + gloss * .22, 0., 1.);
    vec4 part = vec4(min(lit, vec3(alpha)), alpha);
    col = mix(col, part + col * (1. - part.a), cover);
  }
  gl_FragColor = col;
}`;

  const shader = (type, src) => { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); return s; };
  const prog = gl.createProgram();
  gl.attachShader(prog, shader(gl.VERTEX_SHADER, 'attribute vec2 p; void main() { gl_Position = vec4(p, 0., 1.); }'));
  gl.attachShader(prog, shader(gl.FRAGMENT_SHADER, frag));
  gl.linkProgram(prog);
  if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) return null;
  gl.useProgram(prog);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  const p = gl.getAttribLocation(prog, 'p');
  gl.enableVertexAttribArray(p);
  gl.vertexAttribPointer(p, 2, gl.FLOAT, false, 0, 0);
  const at = n => gl.getUniformLocation(prog, n), uSize = at('size'), uK = at('k'), uTilt = at('tilt');

  let last = [.74, 0, 0];
  const draw = (...now) => {
    last = now;
    gl.uniform2f(uSize, canvas.width, canvas.height);
    gl.uniform1f(uK, now[0]);
    gl.uniform2f(uTilt, now[1], now[2]);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  };
  new ResizeObserver(() => {
    const n = Math.round(canvas.clientWidth * Math.min(devicePixelRatio, 1.5));
    if (!n || n === canvas.width) return;
    canvas.width = canvas.height = n;
    gl.viewport(0, 0, n, n);
    draw(...last);
  }).observe(canvas);
  canvas.addEventListener('webglcontextlost', lost);
  return draw;
}
