// The hero's moving backdrop.
// glow (WebGL): a few large, soft pools of lava red breathing over black bean; one trails the cursor. Low frequency
//   only, so it reads smooth and calm; a touch of dither stops banding.
(() => {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const NOISE = `float h(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}
float fbm(vec2 p){float v=0.,a=.5;for(int i=0;i<5;i++){v+=a*n(p);p*=2.03;a*=.5;}return v;}`;
  const GLOW = `precision highp float;
uniform vec2 R; uniform float T; uniform vec2 M;
${NOISE}
float pool(vec2 p,vec2 c,vec2 r){vec2 d=(p-c)/r;return exp(-dot(d,d));}
void main(){
  vec2 uv=gl_FragCoord.xy/R, a=vec2(R.x/R.y,1.), p=uv*a;
  p+=(vec2(n(p*1.2+T*.04),n(p*1.2+7.3-T*.03))-.5)*.22; // a slow, soft warp keeps the edges organic
  float l=.85*pool(p,vec2(a.x*(.5+.1*sin(T*.07)),1.05+.05*sin(T*.11)),vec2(.7,.45))
    +.75*pool(p,vec2(a.x*(.2+.07*sin(T*.06+1.)),.66+.07*cos(T*.09)),vec2(.38,.42))
    +.75*pool(p,vec2(a.x*(.82+.06*cos(T*.05)),.7+.06*sin(T*.08+2.)),vec2(.42,.46))
    +.45*pool(p,M*a,vec2(.3,.3));
  l*=.2+.8*smoothstep(.05,.8,uv.y); // darker toward the sculptures
  vec3 col=mix(vec3(.031,.098,.063),vec3(.33,.02,.02),smoothstep(0.,.45,l));
  col=mix(col,vec3(.894,.133,.09),smoothstep(.4,1.05,l));
  col=mix(col,vec3(1.,.42,.25),smoothstep(1.3,2.,l)*.35);
  col+=(h(gl_FragCoord.xy+fract(T))-.5)*(2./255.);
  gl_FragColor=vec4(col,1.);
}`;
  function layer(id, src, scale) {
    const cv = document.getElementById(id), gl = cv.getContext('webgl', { premultipliedAlpha: true });
    if (!gl) return null;
    const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); return o; };
    const pr = gl.createProgram();
    gl.attachShader(pr, sh(gl.VERTEX_SHADER, 'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}'));
    gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, src));
    gl.linkProgram(pr); gl.useProgram(pr);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    const u = k => gl.getUniformLocation(pr, k);
    const size = () => { cv.width = Math.round(cv.clientWidth * scale); cv.height = Math.round(cv.clientHeight * scale); gl.viewport(0, 0, cv.width, cv.height); };
    addEventListener('resize', size); size();
    return { gl, cv, u };
  }
  const glow = layer('glow', GLOW, .3);

  const m = { x: .5, y: .7 }, tm = { x: .5, y: .7 };
  addEventListener('pointermove', e => { tm.x = e.clientX / innerWidth; tm.y = 1 - e.clientY / innerHeight; });
  (function frame(now) {
    const v = scrollY / innerHeight, T = reduce ? 0 : now / 1000;
    if (glow && v < 1.7) {
      const { gl, cv, u } = glow;
      m.x += (tm.x - m.x) * .03; m.y += (tm.y - m.y) * .03;
      gl.uniform2f(u('R'), cv.width, cv.height); gl.uniform1f(u('T'), T); gl.uniform2f(u('M'), m.x, m.y);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    }
    requestAnimationFrame(frame);
  })(0);
})();
