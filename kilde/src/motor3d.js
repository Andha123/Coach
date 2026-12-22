/* Coach 3D: tegner treningsfiguren og utstyret med WebGL2. Ingen avhengigheter. */
(function (root) {
  'use strict';
  var FIG = null, figP = null;
  function gunzip(r) { return new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(); }
  function loadFig(url) {
    return figP || (figP = (typeof url === 'string' ? fetch(url) : Promise.resolve(new Response(url))).then(gunzip).then(function (ab) {
      var hl = new DataView(ab).getUint32(0, true), h = JSON.parse(new TextDecoder().decode(new Uint8Array(ab, 4, hl))), o = 4 + hl, n = h.n;
      function take(T, c) { var a = new T(ab.slice(o, o + c * T.BYTES_PER_ELEMENT)); o += c * T.BYTES_PER_ELEMENT; return a; }
      h.pos = take(Uint16Array, n * 3); h.nor = take(Int8Array, n * 3); h.bi = take(Uint8Array, n * 4); h.bw = take(Uint8Array, n * 4);
      h.mi = take(Uint8Array, n * 2); h.mw = take(Uint8Array, n * 2); h.kind = take(Uint8Array, n); h.gr = take(Uint8Array, n); h.sh = take(Uint8Array, n);
      if (o & 1) o++; h.idx = take(Uint16Array, h.t * 3); return (FIG = h);
    }).catch(function (e) { figP = null; throw e; }));
  }
  /* ---------- matematikk ---------- */
  function mul(a, b) { var o = new Float32Array(16), i, j, k; for (i = 0; i < 4; i++) for (j = 0; j < 4; j++) { var s = 0; for (k = 0; k < 4; k++) s += a[k * 4 + j] * b[i * 4 + k]; o[i * 4 + j] = s; } return o; }
  function sub(a, b) { return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]; }
  function crs(a, b) { return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; }
  function dot(a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
  function nrm(a) { var l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; }
  function look(e, c, up) { var z = nrm(sub(e, c)), x = nrm(crs(up, z)), y = crs(z, x); return new Float32Array([x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0, -dot(x, e), -dot(y, e), -dot(z, e), 1]); }
  function persp(f, as, n, r) { var t = 1 / Math.tan(f / 2); return new Float32Array([t / as, 0, 0, 0, 0, t, 0, 0, 0, 0, (r + n) / (n - r), -1, 0, 0, 2 * r * n / (n - r), 0]); }
  function ortho(w, h, n, f) { return new Float32Array([1 / w, 0, 0, 0, 0, 1 / h, 0, 0, 0, 0, -2 / (f - n), 0, 0, 0, -(f + n) / (f - n), 1]); }
  /* ---------- skyggelegging ---------- */
  var LYS = 'uniform vec3 uEye;uniform vec3 uKey;uniform vec3 uAcc;uniform float uLys;uniform mediump sampler2DShadow uShadow;in vec4 vS;in vec3 vN;in vec3 vP;out vec4 o;' +
    'float skygge(vec3 N){vec3 p=vS.xyz/vS.w*.5+.5;float b=.0016+.003*(1.-max(dot(N,uKey),0.));float s=0.;vec2 t=vec2(1./1536.);for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)s+=texture(uShadow,vec3(p.xy+vec2(i,j)*t*1.6,p.z-b));return s/9.;}' +
    'vec3 lys(vec3 A,vec3 N,float ru,float sp,float ao){vec3 V=normalize(uEye-vP);float sh=skygge(N);float k=dot(N,uKey);float kd=max(k,0.)*sh;vec3 R1=normalize(vec3(uKey.x*-.9,.8,.55));' +
    'vec3 sky=mix(vec3(.17,.165,.175),vec3(.52,.53,.56),N.z*.5+.5);float fr=pow(1.-max(dot(N,V),0.),3.);' +
    'vec3 c=A*(sky*.74*ao+vec3(1.,.965,.92)*1.75*kd+vec3(.72,.80,1.)*.55*max(dot(N,R1),0.));vec3 H=normalize(V+uKey);float e=mix(120.,10.,ru);c+=sp*sh*pow(max(dot(N,H),0.),e)*vec3(1.,.97,.93)*(1.2-ru);' +
    'c+=fr*(.20+.55*max(dot(N,vec3(0.,.55,.65)),0.))*vec3(.80,.86,1.)*ao*uLys;return c;}' +
    'vec3 ton(vec3 c){c=c*(2.51*c+.03)/(c*(2.43*c+.59)+.14);return pow(clamp(c,0.,1.),vec3(1./2.2));}';
  var VSF = '#version 300 es\nprecision highp float;layout(location=0)in vec3 aP;layout(location=1)in vec3 aN;layout(location=2)in vec4 aI;layout(location=3)in vec4 aW;layout(location=4)in vec2 aM;layout(location=5)in vec2 aMw;layout(location=6)in vec3 aX;' +
    'const float uBl=.75;uniform vec3 uLo,uHi;uniform vec4 uQ[NB];uniform vec4 uD[NB];uniform mat4 uVP,uSM;uniform float uAct[NM];uniform vec3 uCol[NM];out vec3 vH;out vec3 vN;out vec3 vP;out vec4 vS;out float vA;out vec3 vX;out vec2 vG;out float vB;' +
    'vec3 stiv(vec3 p,int i){vec4 q=uQ[i],d=uD[i];return p+2.*cross(q.yzw,cross(q.yzw,p)+q.x*p)+2.*(q.x*d.yzw-d.x*q.yzw+cross(q.yzw,d.yzw));}' +
    'void main(){vec3 p=mix(uLo,uHi,aP);ivec4 b=ivec4(aI+.5);vec4 q0=uQ[b.x];vec4 q=q0*aW.x,d=uD[b.x]*aW.x;float s;' +
    's=dot(q0,uQ[b.y])<0.?-aW.y:aW.y;q+=uQ[b.y]*s;d+=uD[b.y]*s;s=dot(q0,uQ[b.z])<0.?-aW.z:aW.z;q+=uQ[b.z]*s;d+=uD[b.z]*s;s=dot(q0,uQ[b.w])<0.?-aW.w:aW.w;q+=uQ[b.w]*s;d+=uD[b.w]*s;' +
    'float l=length(q);q/=l;d/=l;vec3 r=p+2.*cross(q.yzw,cross(q.yzw,p)+q.x*p)+2.*(q.x*d.yzw-d.x*q.yzw+cross(q.yzw,d.yzw));float bl=smoothstep(.985,.86,l)*uBl;if(bl>0.)r=mix(r,stiv(p,b.x)*aW.x+stiv(p,b.y)*aW.y+stiv(p,b.z)*aW.z+stiv(p,b.w)*aW.w,bl);vN=aN+2.*cross(q.yzw,cross(q.yzw,aN)+q.x*aN);vP=r;vS=uSM*vec4(r,1.);gl_Position=uVP*vec4(r,1.);' +
    'int m1=int(aM.x+.5),m2=int(aM.y+.5);float a1=uAct[m1]*aMw.x,a2=uAct[m2]*aMw.y;vA=a1+a2;vH=uCol[m1]*a1+uCol[m2]*a2;float hb=floor(aX.x/8.+.001);vB=hb/31.;vX=vec3(aX.x-hb*8.,aX.yz);vG=aMw;}';
  var FSF = '#version 300 es\nprecision highp float;' + LYS + 'uniform vec3 uBody,uShort,uSko,uSaal;uniform float uPuls,uKart;in float vA;in vec3 vH;in vec3 vX;in vec2 vG;in float vB;' +
    'void main(){vec3 N=normalize(vN);float k=floor(vX.x+.5);float g=vX.y;vec3 A=uBody*(1.-.58*g);float ru=.52,sp=.16;float s=smoothstep(.46,.54,vX.z);A=mix(A,uShort*(1.-.2*g),s);ru=mix(ru,.85,s);' +
    'float m=mix(smoothstep(.10,.55,vA),smoothstep(.30,.44,vA),uKart);vec3 K=vH/max(vA,.001);float bu=smoothstep(.10,.62,vB);vec3 H=K*(1.-.30*g)*mix(1.12,.86,smoothstep(.5,1.,vB));A=mix(A,H,min(m,1.)*mix(.10,.98,bu));m*=mix(.3,1.,bu);if(k>1.5){A=k>2.5?uSaal:uSko;ru=.7;sp=.10;m=0.;}if(k>3.5){A=vec3(.040,.030,.025)*(1.25-1.1*g);ru=.42;sp=.22;}if(k>4.5){A=vec3(.42,.42,.41);ru=.3;sp=.2;}if(k>5.5){A=vec3(.085,.13,.16);}if(k>6.5)A=vec3(.006);' +
    'if(dot(N,normalize(uEye-vP))<-.3)A*=.12;vec3 c=lys(A,N,ru,sp,1.-.35*g);c+=K*m*(.10+.16*uPuls)*(1.-.5*g);o=vec4(ton(c),1.);}';
  var VSU = '#version 300 es\nprecision highp float;layout(location=0)in vec3 aP;layout(location=1)in vec3 aN;layout(location=2)in vec4 m0;layout(location=3)in vec4 m1;layout(location=4)in vec4 m2;layout(location=5)in vec4 aC;layout(location=6)in vec4 aE;' +
    'uniform mat4 uVP,uSM;out vec3 vN;out vec3 vP;out vec4 vS;flat out vec4 vC;void main(){vec3 p=aP;vec3 n=aN;' +
    'if(aE.w>.5&&aE.w<1.5){float r=mix(aE.x,aE.y,p.z);p.xy*=r;}else if(aE.w>1.5){vec3 h=aE.xyz;float b=m0.w;vec3 q=sign(p)*max(h-b,vec3(0.));p=q+n*b;}else{p*=aE.x;}' +
    'if(aE.w>.5&&aE.w<1.5)p.z*=aE.z;vec3 w=vec3(m0.x,m0.y,m0.z)*p.x+m1.xyz*p.y+m2.xyz*p.z;vec3 T=vec3(m1.w,m2.w,aC.w);vec3 r=w+T;vN=m0.xyz*n.x+m1.xyz*n.y+m2.xyz*n.z;vP=r;vS=uSM*vec4(r,1.);vC=vec4(aC.xyz,0.);gl_Position=uVP*vec4(r,1.);}';
  var FSU = '#version 300 es\nprecision highp float;' + LYS + 'flat in vec4 vC;uniform vec3 uFar[9];uniform vec2 uRu[9];void main(){vec3 N=normalize(vN);int i=int(vC.x+.5);vec3 c=lys(uFar[i],N,uRu[i].x,uRu[i].y,1.);o=vec4(ton(c),1.);}';
  var FSS = '#version 300 es\nprecision mediump float;void main(){}';
  var VSG = '#version 300 es\nprecision highp float;layout(location=0)in vec2 aP;uniform mat4 uVP,uSM;uniform vec3 uC;out vec4 vS;out vec2 vG;void main(){vec3 r=vec3(uC.xy+aP*uC.z,0.);vG=aP;vS=uSM*vec4(r,1.);gl_Position=uVP*vec4(r,1.);}';
  var FSG = '#version 300 es\nprecision highp float;uniform mediump sampler2DShadow uShadow;uniform float uGulv;in vec4 vS;in vec2 vG;out vec4 o;void main(){vec3 p=vS.xyz/vS.w*.5+.5;float s=0.;for(int i=-3;i<=3;i++)for(int j=-3;j<=3;j++)s+=texture(uShadow,vec3(p.xy+vec2(i,j)*.0042,p.z-.001));s=1.-s/49.;float f=smoothstep(1.,.35,length(vG));o=vec4(0.,0.,0.,s*uGulv*f);}';
  var MAT = { s: 0, g: 1, g2: 2, p: 3, r: 4, a: 5, t: 6, h: 7 };
  function prog(gl, v, f) {
    function sh(t, s) { var x = gl.createShader(t); gl.shaderSource(x, s); gl.compileShader(x); if (!gl.getShaderParameter(x, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(x) || 'shader'); return x; }
    var p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, v)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, f)); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p) || 'link');
    var u = {}, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); for (var i = 0; i < n; i++) { var a = gl.getActiveUniform(p, i), nm = a.name.replace('[0]', ''); u[nm] = gl.getUniformLocation(p, a.name); } return { p: p, u: u };
  }
  function sphere(n) { var P = [], I = []; for (var i = 0; i <= n; i++) for (var j = 0; j <= 2 * n; j++) { var a = Math.PI * i / n, b = Math.PI * j / n, v = [Math.sin(a) * Math.cos(b), Math.sin(a) * Math.sin(b), Math.cos(a)]; P.push(v[0], v[1], v[2], v[0], v[1], v[2]); if (i < n && j < 2 * n) { var k = i * (2 * n + 1) + j; I.push(k, k + 2 * n + 1, k + 1, k + 1, k + 2 * n + 1, k + 2 * n + 2); } } return [P, I]; }
  function cyl(n) { var P = [], I = [], i, a, x, y; for (i = 0; i <= n; i++) { a = 2 * Math.PI * i / n; x = Math.cos(a); y = Math.sin(a); P.push(x, y, 0, x, y, 0, x, y, 1, x, y, 0); if (i < n) I.push(2 * i, 2 * i + 2, 2 * i + 1, 2 * i + 1, 2 * i + 2, 2 * i + 3); } [0, 1].forEach(function (z) { var c = P.length / 6; P.push(0, 0, z, 0, 0, z ? 1 : -1); for (i = 0; i <= n; i++) { a = 2 * Math.PI * i / n; P.push(Math.cos(a), Math.sin(a), z, 0, 0, z ? 1 : -1); if (i < n) { if (z) I.push(c, c + 1 + i, c + 2 + i); else I.push(c, c + 2 + i, c + 1 + i); } } }); return [P, I]; }
  function rbox() { // kule delt i åtte: hjørnene flyttes ut i boksen
    var P = [], I = [], n = 4, f, i, j; var ax = [[0, 1, 2], [1, 2, 0], [2, 0, 1]];
    for (f = 0; f < 6; f++) { var a = ax[f % 3], s = f < 3 ? 1 : -1, b0 = P.length / 6, M = 2 * n + 2; for (i = 0; i < M; i++) for (j = 0; j < M; j++) { var u = i <= n ? -1 + i / n : (i - n - 1) / n, v = j <= n ? -1 + j / n : (j - n - 1) / n; var tu = Math.tan(u * Math.PI / 4), tv = Math.tan(v * Math.PI / 4), q = [0, 0, 0]; q[a[2]] = s; q[a[0]] = tu; q[a[1]] = tv; q = nrm(q); var sg = [0, 0, 0]; sg[a[2]] = s; sg[a[0]] = i <= n ? -1 : 1; sg[a[1]] = j <= n ? -1 : 1; P.push(sg[0], sg[1], sg[2], q[0], q[1], q[2]); if (i < M - 1 && j < M - 1) { var k = b0 + i * M + j; if (s > 0) I.push(k, k + M, k + 1, k + 1, k + M, k + M + 1); else I.push(k, k + 1, k + M, k + 1, k + M + 1, k + M); } } }
    return [P, I];
  }
  function lin(hex) { var m = /^#?([0-9a-f]{2})([0-9a-f]{2})([0-9a-f]{2})/i.exec(hex); return m ? [1, 2, 3].map(function (i) { return Math.pow(parseInt(m[i], 16) / 255, 2.2); }) : [.9, .4, .1]; }

  function Motor(canvas, opt) {
    opt = opt || {}; var gl = canvas.getContext('webgl2', { alpha: true, antialias: true, premultipliedAlpha: true, powerPreference: 'low-power', preserveDrawingBuffer: !!opt.hold });
    if (!gl) throw new Error('webgl2');
    var S = this; S.gl = gl; S.cv = canvas; S.az = .6; S.el = .12; S.zoom = 1; var h = FIG, NB = h.bones.length, NM = h.muskler.length;
    function D(s) { return s.replace(/NB/g, NB).replace(/NM/g, NM); }
    S.pf = prog(gl, D(VSF), FSF); S.pu = prog(gl, VSU, FSU); S.ps = prog(gl, D(VSF), FSS); S.pt = prog(gl, VSU, FSS); S.pg = prog(gl, VSG, FSG);
    function buf(t, d) { var b = gl.createBuffer(); gl.bindBuffer(t, b); gl.bufferData(t, d, gl.STATIC_DRAW); return b; }
    S.vf = gl.createVertexArray(); gl.bindVertexArray(S.vf);
    function at(i, d, c, t, nz) { buf(gl.ARRAY_BUFFER, d); gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, c, t, nz, 0, 0); }
    at(0, h.pos, 3, gl.UNSIGNED_SHORT, true); at(1, h.nor, 3, gl.BYTE, true); at(2, h.bi, 4, gl.UNSIGNED_BYTE, false); at(3, h.bw, 4, gl.UNSIGNED_BYTE, true); at(4, h.mi, 2, gl.UNSIGNED_BYTE, false); at(5, h.mw, 2, gl.UNSIGNED_BYTE, true);
    var X = new Float32Array(h.n * 3); for (var i = 0; i < h.n; i++) { X[i * 3] = h.kind[i]; X[i * 3 + 1] = h.gr[i] / 255; X[i * 3 + 2] = h.sh[i] / 255; } at(6, X, 3, gl.FLOAT, false); buf(gl.ELEMENT_ARRAY_BUFFER, h.idx);
    S.geo = { c: cyl(40), b: rbox(), k: sphere(18) }; S.inst = {};
    Object.keys(S.geo).forEach(function (g) { var v = gl.createVertexArray(); gl.bindVertexArray(v); buf(gl.ARRAY_BUFFER, new Float32Array(S.geo[g][0])); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 24, 0); gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 3, gl.FLOAT, false, 24, 12); buf(gl.ELEMENT_ARRAY_BUFFER, new Uint16Array(S.geo[g][1])); var ib = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, ib); for (var q = 0; q < 5; q++) { gl.enableVertexAttribArray(2 + q); gl.vertexAttribPointer(2 + q, 4, gl.FLOAT, false, 80, q * 16); gl.vertexAttribDivisor(2 + q, 1); } S.inst[g] = { v: v, b: ib, n: S.geo[g][1].length, a: [], m: 0 }; });
    S.vg = gl.createVertexArray(); gl.bindVertexArray(S.vg); buf(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1])); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); gl.bindVertexArray(null);
    S.sm = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, S.sm); gl.texImage2D(gl.TEXTURE_2D, 0, gl.DEPTH_COMPONENT24, 1536, 1536, 0, gl.DEPTH_COMPONENT, gl.UNSIGNED_INT, null);
    [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE], [gl.TEXTURE_COMPARE_FUNC, gl.LEQUAL]].forEach(function (p) { gl.texParameteri(gl.TEXTURE_2D, p[0], p[1]); });
    S.fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, S.fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, S.sm, 0); gl.drawBuffers([gl.NONE]); gl.readBuffer(gl.NONE); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    S.Q = new Float32Array(NB * 4); S.D = new Float32Array(NB * 4); S.act = new Float32Array(NM); S.col = new Float32Array(NM * 3); S.tema({});
  }
  var P = Motor.prototype;
  P.tema = function (t) {
    var lys = !!t.lys; this.lys = lys ? .35 : 1; this.acc = lin(t.accent || '#ff6a2b'); this.body = lin(t.body || (lys ? '#aeb0b4' : '#8f9299')); this.short = lin(lys ? '#34353b' : '#1d1e22'); this.sko = lin(lys ? '#2b2c31' : '#26272c'); this.saal = lin('#dcd8cf'); this.gulv = lys ? .26 : .62;
    // stål, gummi, gummi2, pute, ramme, aksent, tau, manualhode
    this.far = new Float32Array([].concat(lin('#c8ccd2'), lin('#26272b'), lin('#32343a'), lin('#2b2d33'), lin(lys ? '#7d8087' : '#5b5e66'), this.acc, lin(lys ? '#3b3c41' : '#8c8f96'), lin('#33353b'), [0, 0, 0])); this.ru = new Float32Array([.18, .85, .62, .16, .72, .22, .55, .22, .42, .45, .5, .3, .7, .15, .5, .35, 0, 0]);
  };
  P.sett = function (ex) { // ex = {b,e,m:{gruppe:styrke},az,el}
    this.ex = ex; this.act.fill(0); var mu = FIG.muskler; for (var q = 0; q < mu.length; q++) this.col.set(this.acc, q * 3); for (var k in ex.m || {}) { var i = mu.indexOf(k); if (i > 0) this.act[i] = ex.m[k]; } if (ex.az != null) this.az = ex.az * Math.PI / 180; if (ex.el != null) this.el = ex.el * Math.PI / 180; this.ramme();
  };
  function samp(v, t, out) { // jevn kurve gjennom punktene
    var n = v.length; if (n === 1) { for (var i = 0; i < v[0].length; i++) out[i] = v[0][i]; return out; }
    var x = Math.max(0, Math.min(1, t)) * (n - 1), a = Math.min(n - 2, Math.floor(x)), f = x - a, p1 = v[a], p2 = v[a + 1], p0 = v[a - 1] || p1, p3 = v[a + 2] || p2;
    for (i = 0; i < p1.length; i++) { var m1 = (p2[i] - (a ? p0[i] : 2 * p1[i] - p2[i])) / 2, m2 = ((a + 2 < n ? p3[i] : 2 * p2[i] - p1[i]) - p1[i]) / 2, f2 = f * f, f3 = f2 * f; out[i] = (2 * f3 - 3 * f2 + 1) * p1[i] + (f3 - 2 * f2 + f) * m1 + (-2 * f3 + 3 * f2) * p2[i] + (f3 - f2) * m2; } return out;
  }
  var tmp = new Float64Array(16);
  P.fase = function (t) {
    var ex = this.ex, Q = this.Q, D = this.D, self = this, i;
    for (i = 0; i < ex.b.length; i++) { samp(ex.b[i], t, tmp); var l = Math.hypot(tmp[0], tmp[1], tmp[2], tmp[3]), w = tmp[0] / l, x = tmp[1] / l, y = tmp[2] / l, z = tmp[3] / l, h0 = FIG.ledd[i], c0 = y * h0[2] - z * h0[1] + w * h0[0], c1 = z * h0[0] - x * h0[2] + w * h0[1], c2 = x * h0[1] - y * h0[0] + w * h0[2], a = tmp[4] - h0[0] - 2 * (y * c2 - z * c1), b = tmp[5] - h0[1] - 2 * (z * c0 - x * c2), c = tmp[6] - h0[2] - 2 * (x * c1 - y * c0), j = i * 4; Q[j] = w; Q[j + 1] = x; Q[j + 2] = y; Q[j + 3] = z; D[j] = -.5 * (a * x + b * y + c * z); D[j + 1] = .5 * (w * a + b * z - c * y); D[j + 2] = .5 * (w * b + c * x - a * z); D[j + 3] = .5 * (w * c + a * y - b * x); }
    for (var g in this.inst) this.inst[g].a = [];
    ex.e.forEach(function (e) {
      var v = samp(e[2], t, tmp), m = MAT[e[1]] || 0, A, X, Y, Z;
      if (e[0] === 'c') { var d = [v[3] - v[0], v[4] - v[1], v[5] - v[2]], L = Math.hypot(d[0], d[1], d[2]) || 1e-4; Z = [d[0] / L, d[1] / L, d[2] / L]; X = nrm(crs(Math.abs(Z[2]) < .9 ? [0, 0, 1] : [1, 0, 0], Z)); Y = crs(Z, X); self.inst.c.a.push(X[0], X[1], X[2], 0, Y[0], Y[1], Y[2], v[0], Z[0], Z[1], Z[2], v[1], m, 0, 0, v[2], v[6], v[7], L, 1); }
      else if (e[0] === 'b') { var w = v[6], x = v[7], y = v[8], z = v[9]; X = [1 - 2 * (y * y + z * z), 2 * (x * y + w * z), 2 * (x * z - w * y)]; Y = [2 * (x * y - w * z), 1 - 2 * (x * x + z * z), 2 * (y * z + w * x)]; Z = [2 * (x * z + w * y), 2 * (y * z - w * x), 1 - 2 * (x * x + y * y)]; self.inst.b.a.push(X[0], X[1], X[2], v[10], Y[0], Y[1], Y[2], v[0], Z[0], Z[1], Z[2], v[1], m, 0, 0, v[2], v[3] / 2, v[4] / 2, v[5] / 2, 2); }
      else self.inst.k.a.push(1, 0, 0, 0, 0, 1, 0, v[0], 0, 0, 1, v[1], m, 0, 0, v[2], v[3], 0, 0, 0);
    });
    var gl = this.gl; for (g in this.inst) { var I = this.inst[g]; I.m = I.a.length / 20; if (I.m) { gl.bindBuffer(gl.ARRAY_BUFFER, I.b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(I.a), gl.DYNAMIC_DRAW); } }
  };
  P.punkter = function () { // grove punkter for utsnitt: ledd + utstyr over hele bevegelsen
    var ex = this.ex, R = [], h = FIG, pick = [], i, s, S = this; for (i = 0; i < h.n; i += 37) pick.push(i);
    [0, .25, .5, .75, 1].forEach(function (t) {
      S.fase(t); pick.forEach(function (i) { var p = [0, 1, 2].map(function (k) { return h.lo[k] + (h.hi[k] - h.lo[k]) * h.pos[i * 3 + k] / 65535; }), b = h.bi[i * 4] * 4, q = [S.Q[b], S.Q[b + 1], S.Q[b + 2], S.Q[b + 3]], d = [S.D[b], S.D[b + 1], S.D[b + 2], S.D[b + 3]], u = q.slice(1), e = d.slice(1), c1 = crs(u, p); c1 = [c1[0] + q[0] * p[0], c1[1] + q[0] * p[1], c1[2] + q[0] * p[2]]; c1 = crs(u, c1); var c2 = crs(u, e); R.push([0, 1, 2].map(function (k) { return p[k] + 2 * c1[k] + 2 * (q[0] * e[k] - d[0] * u[k] + c2[k]); })); });
      ex.e.forEach(function (e) { var v = Array.prototype.slice.call(samp(e[2], t, tmp), 0, 11); if (e[0] === 'c') { var r = Math.max(v[6], v[7]); [[0, 1, 2], [3, 4, 5]].forEach(function (a) { [-r, r].forEach(function (o) { R.push([v[a[0]] + o * .7, v[a[1]] + o * .7, v[a[2]]], [v[a[0]], v[a[1]], v[a[2]] + o]); }); }); } else if (e[0] === 'b') { var L = Math.hypot(v[3], v[4], v[5]) / 2; var w = v[6], x = v[7], y = v[8], z = v[9], X = [1 - 2 * (y * y + z * z), 2 * (x * y + w * z), 2 * (x * z - w * y)], Y = [2 * (x * y - w * z), 1 - 2 * (x * x + z * z), 2 * (y * z + w * x)], Z = [2 * (x * z + w * y), 2 * (y * z - w * x), 1 - 2 * (x * x + y * y)]; [-.5, .5].forEach(function (a) { [-.5, .5].forEach(function (b) { [-.5, .5].forEach(function (c) { R.push([0, 1, 2].map(function (k) { return v[k] + X[k] * a * v[3] + Y[k] * b * v[4] + Z[k] * c * v[5]; })); }); }); }); } else [-1, 1].forEach(function (o) { R.push([v[0] + o * v[3], v[1], v[2]], [v[0], v[1] + o * v[3], v[2]], [v[0], v[1], v[2] + o * v[3]]); }); });
    }); return R;
  };
  P.ramme = function () { var R = this.punkter(), lo = [9, 9, 9], hi = [-9, -9, -9]; R.forEach(function (p) { for (var k = 0; k < 3; k++) { lo[k] = Math.min(lo[k], p[k]); hi[k] = Math.max(hi[k], p[k]); } }); this.R = R; this.c = [0, 1, 2].map(function (k) { return (lo[k] + hi[k]) / 2; }); this.rad = Math.max.apply(null, R.map(function (p) { return Math.hypot(p[0] - lo[0] / 2 - hi[0] / 2, p[1] - lo[1] / 2 - hi[1] / 2, p[2] - lo[2] / 2 - hi[2] / 2); })); this.fit = null; };
  P.kamera = function () { // tilpass utsnittet til vinkelen
    var a = this.az, b = this.el, d = [Math.sin(a) * Math.cos(b), -Math.cos(a) * Math.cos(b), Math.sin(b)], as = this.cv.width / this.cv.height, f = .42, T = Math.tan(f / 2), x = nrm(crs([0, 0, 1], d)), y = crs(d, x), c = this.c, D = 1, ox = 0, oy = 0, R = this.R, i, it;
    for (it = 0; it < 4; it++) { var l = 9, r = -9, u = -9, w = 9; D = this.D0 || 6; for (i = 0; i < R.length; i++) { var p = sub(R[i], c), z = D - dot(p, d), px = (dot(p, x) - ox) / z, py = (dot(p, y) - oy) / z; l = Math.min(l, px); r = Math.max(r, px); w = Math.min(w, py); u = Math.max(u, py); } ox += (l + r) / 2 * D; oy += (w + u) / 2 * D; var k = Math.max((r - l) / 2 / (T * as), (u - w) / 2 / T) / .90; this.D0 = D * k; }
    D = this.D0 / this.zoom; var ce = [0, 1, 2].map(function (k) { return c[k] + x[k] * ox + y[k] * oy; }), e = [0, 1, 2].map(function (k) { return ce[k] + d[k] * D; }); this.eye = e; this.VP = mul(persp(f, as, .1, 60), look(e, ce, [0, 0, 1]));
    var ka = a - .75, K = nrm([Math.sin(ka) * .62, -Math.cos(ka) * .62, .85]); this.key = K; var q = this.rad + .15; this.SM = mul(ortho(q, q, .1, 12), look([c[0] + K[0] * 6, c[1] + K[1] * 6, c[2] + K[2] * 6], c, [0, 1, 0.001]));
  };
  P.tegn = function (puls) {
    var S = this, gl = S.gl, h = FIG; S.kamera();
    function fig(p, vp) { gl.useProgram(p.p); gl.uniform3fv(p.u.uLo, h.lo); gl.uniform3fv(p.u.uHi, h.hi); gl.uniform4fv(p.u.uQ, S.Q); gl.uniform4fv(p.u.uD, S.D); gl.uniformMatrix4fv(p.u.uVP, false, vp); if (p.u.uSM) gl.uniformMatrix4fv(p.u.uSM, false, S.SM); if (p.u.uAct) { gl.uniform1fv(p.u.uAct, S.act); gl.uniform3fv(p.u.uCol, S.col); } }
    function lysU(p) { gl.uniform3fv(p.u.uEye, S.eye); gl.uniform3fv(p.u.uKey, S.key); gl.uniform1f(p.u.uLys, S.lys); if (p.u.uAcc) gl.uniform3fv(p.u.uAcc, S.acc); gl.uniform1i(p.u.uShadow, 0); }
    function uts(p, vp) { gl.useProgram(p.p); gl.uniformMatrix4fv(p.u.uVP, false, vp); if (p.u.uSM) gl.uniformMatrix4fv(p.u.uSM, false, S.SM); for (var g in S.inst) { var I = S.inst[g]; if (!I.m) continue; gl.bindVertexArray(I.v); gl.drawElementsInstanced(gl.TRIANGLES, I.n, gl.UNSIGNED_SHORT, 0, I.m); } }
    gl.enable(gl.DEPTH_TEST); gl.disable(gl.BLEND); gl.disable(gl.CULL_FACE);
    gl.bindTexture(gl.TEXTURE_2D, null); gl.bindFramebuffer(gl.FRAMEBUFFER, S.fb); gl.viewport(0, 0, 1536, 1536); gl.clear(gl.DEPTH_BUFFER_BIT); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1.5, 3);
    fig(S.ps, S.SM); gl.bindVertexArray(S.vf); gl.drawElements(gl.TRIANGLES, h.t * 3, gl.UNSIGNED_SHORT, 0); uts(S.pt, S.SM); gl.disable(gl.POLYGON_OFFSET_FILL);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, S.cv.width, S.cv.height); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, S.sm);
    if (S.el > 0) { gl.useProgram(S.pg.p); gl.uniformMatrix4fv(S.pg.u.uVP, false, S.VP); gl.uniformMatrix4fv(S.pg.u.uSM, false, S.SM); gl.uniform3f(S.pg.u.uC, S.c[0], S.c[1], S.rad + .1); gl.uniform1i(S.pg.u.uShadow, 0); gl.uniform1f(S.pg.u.uGulv, S.gulv); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false); gl.bindVertexArray(S.vg); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.depthMask(true); gl.disable(gl.BLEND); }
    fig(S.pf, S.VP); lysU(S.pf); gl.uniform3fv(S.pf.u.uBody, S.body); gl.uniform1f(S.pf.u.uKart, S.kart || 0); gl.uniform3fv(S.pf.u.uShort, S.short); gl.uniform3fv(S.pf.u.uSko, S.sko); gl.uniform3fv(S.pf.u.uSaal, S.saal); gl.uniform1f(S.pf.u.uPuls, puls || 0); gl.bindVertexArray(S.vf); gl.drawElements(gl.TRIANGLES, h.t * 3, gl.UNSIGNED_SHORT, 0);
    gl.useProgram(S.pu.p); lysU(S.pu); gl.uniform3fv(S.pu.u.uFar, S.far); gl.uniform2fv(S.pu.u.uRu, S.ru); uts(S.pu, S.VP); gl.bindVertexArray(null);
  };
  /* Egne farger per muskelgruppe: {gruppe: 'rgb(…)'}. Brukes til kroppskartet. */
  P.farger = function (f) { var mu = FIG.muskler, S = this; S.act.fill(0); Object.keys(f).forEach(function (k) { var i = mu.indexOf(k), m = /(\d+)\D+(\d+)\D+(\d+)/.exec(f[k]); if (i > 0 && m) { S.act[i] = 1; S.col.set([1, 2, 3].map(function (q) { return Math.pow(m[q] / 255, 2.2); }), i * 3); } }); };
  /* Hvilken muskelgruppe ligger under punktet (x, y i -1…1)? */
  P.plukk = function (x, y) { var i = this.finn(x, y, .035); return i >= 0 && FIG.mw[i * 2] > 90 ? FIG.muskler[FIG.mi[i * 2]] : ''; };
  /* Nærmeste punkt på kroppen under fingeren (−1 = traff ikke figuren), og hvor et punkt står på skjermen nå. */
  P.rom = function (i) { var h = FIG, S = this, b = h.bi[i * 4] * 4, p = [0, 1, 2].map(function (k) { return h.lo[k] + (h.hi[k] - h.lo[k]) * h.pos[i * 3 + k] / 65535; }), q0 = S.Q[b], u = [S.Q[b + 1], S.Q[b + 2], S.Q[b + 3]], d0 = S.D[b], e = [S.D[b + 1], S.D[b + 2], S.D[b + 3]], c1 = crs(u, p); c1 = crs(u, [c1[0] + q0 * p[0], c1[1] + q0 * p[1], c1[2] + q0 * p[2]]); var c2 = crs(u, e); return [0, 1, 2].map(function (k) { return p[k] + 2 * c1[k] + 2 * (q0 * e[k] - d0 * u[k] + c2[k]); }); };
  P.skjerm = function (r) { var V = this.VP, w = V[3] * r[0] + V[7] * r[1] + V[11] * r[2] + V[15]; return [(V[0] * r[0] + V[4] * r[1] + V[8] * r[2] + V[12]) / w, (V[1] * r[0] + V[5] * r[1] + V[9] * r[2] + V[13]) / w, w]; };
  P.finn = function (x, y, rad) { var S = this, as = S.cv.width / S.cv.height, best = 99, v = -1, i; for (i = 0; i < FIG.n; i += 2) { var p = S.skjerm(S.rom(i)); if (Math.abs((p[0] - x) * as) < rad && Math.abs(p[1] - y) < rad && p[2] < best - .01) { best = p[2]; v = i; } } return v; };
  /* rytme: rolig ned, kort stopp, kraftig opp, kort stopp */
  function ease(x) { return x * x * x * (x * (6 * x - 15) + 10); }
  /* w: omkoding av fasen så sammensatte øvelser går i jevnt tempo (tre-d/tempo.py) */
  function jevn(x, w) { x = Math.max(0, Math.min(1, x)); if (!w) return x; var i = x * (w.length - 1), k = Math.min(w.length - 2, Math.floor(i)); return w[k] + (w[k + 1] - w[k]) * (i - k); }
  function myk(x) { return x < .18 ? x * x / .2952 : x > .82 ? 1 - (1 - x) * (1 - x) / .2952 : (x - .09) / .82; }
  function rytme(s, ex) { var r = ex.r || [1.5, .25, 1.0, .35], T = r[0] + r[1] + r[2] + r[3], u = s % T; if (ex.o) return Math.min(1, u / (T - r[3])); if (u < r[0]) return jevn((ex.l ? myk : ease)(u / r[0]), ex.w); u -= r[0]; if (u < r[1]) return 1; u -= r[1]; if (u < r[2]) return jevn(1 - (ex.l ? myk : ease)(u / r[2]), ex.w); return 0; }
  function hent(u) { return fetch(u).then(function (r) { if (!r.ok) throw new Error('3d ' + r.status); return gunzip(r); }).then(function (b) { return JSON.parse(new TextDecoder().decode(b)); }); }
  root.Coach3D = { fig: function () { return FIG; }, pakk: gunzip, hent: hent, loadFig: loadFig, Motor: Motor, rytme: rytme };
})(window);
