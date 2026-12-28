import * as THREE from 'three';
export function rng(s){return()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
const h3=(x,y,z)=>{let n=Math.sin(x*127.1+y*311.7+z*74.7)*43758.5453;return n-Math.floor(n)};
const sm=t=>t*t*(3-2*t);
export function noise(x,y,z){const X=Math.floor(x),Y=Math.floor(y),Z=Math.floor(z),u=sm(x-X),v=sm(y-Y),w=sm(z-Z);const l=(a,b,t)=>a+(b-a)*t;
 return l(l(l(h3(X,Y,Z),h3(X+1,Y,Z),u),l(h3(X,Y+1,Z),h3(X+1,Y+1,Z),u),v),l(l(h3(X,Y,Z+1),h3(X+1,Y,Z+1),u),l(h3(X,Y+1,Z+1),h3(X+1,Y+1,Z+1),u),v),w)}
const fbm=(x,y,z)=>noise(x,y,z)*.55+noise(x*2.1,y*2.1,z*2.1)*.3+noise(x*4.3,y*4.3,z*4.3)*.15;
const C=c=>new THREE.Color(c);
const mat=(o)=>new THREE.MeshPhysicalMaterial({roughness:.5,envMapIntensity:1,...o});
export function cv(w,h,f){const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);return c}
export function tex(c,srgb=true){const t=new THREE.CanvasTexture(c);if(srgb)t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t}
// displace + vertex colour
function deform(g,fn){const p=g.attributes.position,col=new Float32Array(p.count*3),v=new THREE.Vector3(),c=new THREE.Color();
 for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i);c.set('#fff');fn(v,c);p.setXYZ(i,v.x,v.y,v.z);col[i*3]=c.r;col[i*3+1]=c.g;col[i*3+2]=c.b}
 g.setAttribute('color',new THREE.BufferAttribute(col,3));g.computeVertexNormals();return g}
const peelBump=()=>{const r=rng(5);const t=tex(cv(1024,512,(x,w,h)=>{x.fillStyle='#999';x.fillRect(0,0,w,h);for(let i=0;i<9000;i++){const X=r()*w,Y=r()*h,R=1.2+r()*2;x.fillStyle=`rgba(0,0,0,${.25+r()*.4})`;x.beginPath();x.arc(X,Y,R,0,7);x.fill()}}),false);return t};
let PB;
// leaf
function leaf(L,W,color,o={}){const nx=o.nx||28,ny=o.ny||60;const g=new THREE.PlaneGeometry(1,1,nx,ny);const vein=o.vein??1;
 deform(g,(v,c)=>{const u=v.x*2,t=v.y+.5;let w=Math.pow(Math.sin(Math.PI*Math.pow(t,o.pw||.7)),.85)*W;if(o.serr)w*=1+o.serr*(((t*(o.teeth||14))%1)-.5);
  const au=Math.abs(u);const vv=Math.abs((((t-au*.22)*(o.nv||9))%1+1)%1-.5)*2;const ve=Math.max(Math.exp(-Math.pow((1-vv)*7,2))*.8,Math.exp(-Math.pow(au*14,2)));
  c.set(color).multiplyScalar(.75+.5*noise(u*3+7,t*8,L*3)).lerp(C(o.veinC||'#b9d078'),ve*.4*vein);
  v.set(u*w*.5,t*L,-(o.bend??.35)*L*t*t+au*au*W*(o.cup??.25)-ve*.012*vein*L+(o.wave||0)*Math.sin(t*22)*au*W*.3)});
 return new THREE.Mesh(g,mat({vertexColors:true,side:2,roughness:o.rough??.45,sheen:.2}))}
function stick(pts,r,color,o={}){const c=new THREE.CatmullRomCurve3(pts.map(p=>new THREE.Vector3(...p)));return new THREE.Mesh(new THREE.TubeGeometry(c,o.seg||24,r,o.rs||8),mat({color,roughness:.75,...o.m}))}
// citrus
function fleshTex(rind,pith,flesh,line,seed,n=10){return tex(cv(1024,1024,(x)=>{const r=rng(seed),c=512;const disc=(R,f)=>{x.fillStyle=f;x.beginPath();x.arc(c,c,R,0,7);x.fill()};
 disc(512,rind);disc(492,pith);
 for(let i=0;i<n;i++){const a=i/n*Math.PI*2,b=(i+1)/n*Math.PI*2,m=(a+b)/2,pd=.035;x.save();x.beginPath();
  const P=(R,A)=>[c+Math.cos(A)*R,c+Math.sin(A)*R];const o=P(46,m);x.moveTo(...o);x.lineTo(...P(425,a+pd));x.quadraticCurveTo(...P(460,a+pd*1.2),...P(452,a+.12));x.arc(c,c,452,a+.12,b-.12);x.quadraticCurveTo(...P(460,b-pd*1.2),...P(425,b-pd));x.closePath();
  const gr=x.createRadialGradient(c,c,40,c,c,455);gr.addColorStop(0,line);gr.addColorStop(.35,flesh);gr.addColorStop(1,flesh);x.fillStyle=gr;x.fill();x.clip();
  for(let k=0;k<120;k++){const A=a+r()*(b-a),R=80+r()*360,l=30+r()*60;x.strokeStyle=r()<.55?`rgba(255,255,235,${.08+r()*.22})`:`rgba(120,20,0,${.04+r()*.1})`;x.lineWidth=5+r()*9;x.lineCap='round';x.beginPath();x.moveTo(...P(R,A));x.lineTo(...P(Math.min(R+l,450),A+(m-A)*-.05));x.stroke()}
  x.restore()}
 disc(26,pith)}))}
function citrusHalf(R,peel,ft,sy=1){const g=new THREE.Group();PB??=peelBump();
 const h=new THREE.Mesh(new THREE.SphereGeometry(R,64,32,0,Math.PI*2,Math.PI/2,Math.PI/2),mat({color:peel,roughness:.38,bumpMap:PB,bumpScale:1.2,clearcoat:.25}));h.scale.y=sy;
 const d=new THREE.Mesh(new THREE.CircleGeometry(R,96),mat({map:ft,bumpMap:ft,bumpScale:1.5,roughness:.22,clearcoat:.7,clearcoatRoughness:.2}));d.rotation.x=-Math.PI/2;d.position.y=.002;g.add(h,d);return g}
function citrusWhole(R,peel,peel2,shape){PB??=peelBump();const g=new THREE.SphereGeometry(R,96,64);deform(g,(v,c)=>{const y=v.y/R;shape&&shape(v,y,R);const n=fbm(v.x*2+3,v.y*2,v.z*2);c.set(peel).lerp(C(peel2),n);v.multiplyScalar(1+(n-.5)*.04)});
 return new THREE.Mesh(g,mat({vertexColors:true,roughness:.36,bumpMap:PB,bumpScale:1.2,clearcoat:.3,clearcoatRoughness:.35}))}
const put=(o,x,y,z,rx=0,ry=0,rz=0,s=1)=>{o.position.set(x,y,z);o.rotation.set(rx,ry,rz);o.scale.multiplyScalar(s);return o};
const G=(...a)=>{const g=new THREE.Group();g.add(...a);return g};

export const ING={
 pineapple(){const g=new THREE.Group(),r=rng(3);const N=13,T=9;
  const b=deform(new THREE.SphereGeometry(1,220,170),(v,c)=>{const th=Math.atan2(v.z,v.x)/(Math.PI*2)+.5,y=Math.acos(Math.max(-1,Math.min(1,v.y)))/Math.PI;
   const a=th*N+y*T,q=th*N-y*T;const fa=((a%1)+1)%1-.5,fq=((q%1)+1)%1-.5;const e=Math.max(Math.abs(fa),Math.abs(fq))*2;const cen=Math.exp(-(fa*fa+fq*fq)*70);const fade=Math.sin(Math.PI*y)**.5;
   const bump=(1-Math.pow(e,3))*.085*fade+cen*.05*fade;const id=h3(Math.floor(a),Math.floor(q),1);
   c.set('#c9791a').lerp(C('#e8b13a'),id*.8).lerp(C('#6d7a24'),Math.max(0,.45-y)*1.1).lerp(C('#4a2a0c'),Math.pow(e,5)*.85).lerp(C('#5b3310'),cen*.8);
   v.multiplyScalar(.93+bump);v.y*=1.28;v.x*=1-.08*v.y;v.z*=1-.08*v.y});
  const body=new THREE.Mesh(b,mat({vertexColors:true,roughness:.5,clearcoat:.15}));g.add(put(body,.12,-.28,-.25,0,0,-.12,.72));
  const cr=new THREE.Group();for(let i=0;i<46;i++){const k=i/46,l=leaf(.9-.25*(1-k),.24,k>.6?'#4f8a35':'#3b7430',{nx:6,ny:16,vein:.25,bend:.9*(1-k)+.05,cup:.5,pw:.45});const p=new THREE.Group();p.add(l);l.rotation.x=1.15*(1-k)+.1;l.rotation.y=0;p.rotation.y=i*2.399;p.position.y=k*.14;cr.add(p)}
  g.add(put(cr,.23,.56,-.25,0,0,-.12,.85));
  const st=tex(cv(1024,1024,x=>{const q=rng(8);x.fillStyle='#8a5a18';x.fillRect(0,0,1024,1024);const gr=x.createRadialGradient(512,512,40,512,512,490);gr.addColorStop(0,'#fff3b0');gr.addColorStop(.22,'#ffe678');gr.addColorStop(.28,'#ffd640');gr.addColorStop(.9,'#ffc81e');gr.addColorStop(1,'#e59a12');x.fillStyle=gr;x.beginPath();for(let i=0;i<=360;i++){const a=i/180*Math.PI,R=478+12*Math.sin(a*18);x.lineTo(512+Math.cos(a)*R,512+Math.sin(a)*R)}x.fill();
   for(let i=0;i<1100;i++){const a=q()*6.283,R=120+q()*330,l=20+q()*70;x.strokeStyle=q()<.5?`rgba(255,250,190,${q()*.45})`:`rgba(205,120,0,${q()*.28})`;x.lineWidth=2+q()*5;x.beginPath();x.moveTo(512+Math.cos(a)*R,512+Math.sin(a)*R);x.lineTo(512+Math.cos(a)*(R+l),512+Math.sin(a)*(R+l));x.stroke()}}));
  const m=mat({map:st,bumpMap:st,bumpScale:2,roughness:.3,clearcoat:.5});const rim=mat({color:'#9a6420',roughness:.7});
  g.add(put(new THREE.Mesh(new THREE.CylinderGeometry(.56,.56,.16,64),[rim,m,m]),-.42,-.72,.5,1.35,.0,-.25));return g},
 blackcurrant(){const g=new THREE.Group(),r=rng(11);const m=mat({color:'#17101f',roughness:.16,clearcoat:1,clearcoatRoughness:.12,envMapIntensity:1.6,sheen:1,sheenColor:C('#5a3a8a')});const P=[];
  for(let k=0;k<4000&&P.length<19;k++){const y=.55-r()*1.45,R=.23+r()*.05,w=.62*(1-Math.pow(Math.abs(y+.12)/1.1,2));const a=r()*6.28,d=Math.sqrt(r())*w;const p=[Math.cos(a)*d,y,Math.sin(a)*d*.8,R];if(P.every(q=>Math.hypot(q[0]-p[0],q[1]-p[1],q[2]-p[2])>(q[3]+R)*.86))P.push(p)}
  P.forEach((p,i)=>{const s=new THREE.Mesh(new THREE.SphereGeometry(p[3],32,24),m);const c=new THREE.Group();c.add(s);for(let j=0;j<5;j++){const l=leaf(.12,.05,'#6b4a2a',{nx:3,ny:5,vein:0,bend:-.4});l.position.y=-p[3]*.97;l.rotation.set(Math.PI-.5,0,0);const q=G(l);q.rotation.y=j*1.256;c.add(q)}put(c,p[0],p[1],p[2],-(r()*.9),0,(r()-.5)*1.3);g.add(c)});
  g.add(stick([[0,-.6,0],[.02,.2,0],[.05,.75,0],[.18,1.05,0]],.03,'#7c8f3a'));
  g.add(put(leaf(.95,.95,'#4d8f35',{serr:.18,teeth:11,bend:.25}),.02,.62,.05,.35,0,1.15));g.add(put(leaf(.8,.8,'#3f7f2f',{serr:.18,teeth:10,bend:.3}),.1,.62,-.1,.3,0,-1.05));return g},
 grapefruit(){const f=fleshTex('#f2a63a','#ffe9c4','#f0543c','#ff9a78',21,11);return G(put(citrusWhole(.78,'#f4a62c','#f07f35',(v,y)=>{v.y*=.93}),.3,.25,-.4),put(citrusHalf(.74,'#f2a63a',f,.9),-.32,-.32,.42,1.2,.0,.22))},
 pinkpepper(){const g=new THREE.Group(),r=rng(17),P=[];const mk=['#e0364a','#c9243c','#ee5a62','#b81f3a'].map(c=>c);
  for(let k=0;k<9000&&P.length<34;k++){const a=r()*6.28,d=Math.sqrt(r())*.95,y=(r()-.5)*1.3*(1-d*.55),R=.15+r()*.045;const p=[Math.cos(a)*d,y,Math.sin(a)*d*.6,R];if(P.every(q=>Math.hypot(q[0]-p[0],q[1]-p[1],q[2]-p[2])>(q[3]+R)*.93))P.push(p)}
  P.forEach((p,i)=>{const s=i*3.1;const ge=deform(new THREE.SphereGeometry(p[3],36,26),(v,c)=>{const n=fbm(v.x*11+s,v.y*11,v.z*11);v.multiplyScalar(.93+n*.16);c.set(mk[i%4]).multiplyScalar(.65+n*.75)});g.add(put(new THREE.Mesh(ge,mat({vertexColors:true,roughness:.35,clearcoat:.5,clearcoatRoughness:.3})),p[0],p[1],p[2]));
   if(i%3==0)g.add(stick([[p[0],p[1]+p[3]*.9,p[2]],[p[0]+.05,p[1]+p[3]+.1,p[2]],[p[0]+.12,p[1]+p[3]+.17,p[2]+.03]],.012,'#8a6a3a'))});return g},
 bergamot(){const f=fleshTex('#a9b832','#f5f3cf','#dfe27a','#f4f3bd',31,10);return G(put(citrusWhole(.78,'#8fae2e','#c5c93a',(v,y,R)=>{const k=Math.max(0,y);v.y*=.95+.16*k**4;v.x*=1-.13*k*k;v.z*=1-.13*k*k}),.28,.2,-.35,0,0,-.15),put(leaf(1,.5,'#3f7d2c',{bend:.35}),.42,.92,-.3,.2,0,-1.1),stick([[.38,.9,-.33],[.42,1.02,-.33],[.5,1.12,-.33]],.04,'#5c6b28'),put(citrusHalf(.68,'#a9bb35',f,.9),-.36,-.38,.42,1.2,0,.25))},
 lemon(){const f=fleshTex('#ffd92a','#fff8d2','#ffe04a','#fff3a0',41,9);const sh=(v,y,R)=>{const a=Math.abs(y);v.y=y*R*(1.16+.16*a**6);const k=1-.05*a-.0;v.x*=k;v.z*=k;if(a>.93){v.x*=1.15;v.z*=1.15}};
  return G(put(citrusWhole(.72,'#ffd21c','#ffe34d',sh),.3,.25,-.35,0,0,-.95),put(leaf(1,.48,'#3f8a2e',{bend:.3}),.78,.72,-.4,.2,0,.55),put(leaf(.8,.4,'#357a28',{bend:.4}),.8,.7,-.45,.2,0,-.6),put(citrusHalf(.68,'#ffd92a',f,1),-.36,-.36,.42,1.2,0,.25))},
 cardamom(){const g=new THREE.Group();const pod=(s,open)=>{const ge=deform(new THREE.SphereGeometry(1,80,60),(v,c)=>{const y=v.y,a=Math.atan2(v.z,v.x);const rd=Math.pow(Math.max(0,1-Math.abs(y)**1.7),.62);const rg=Math.cos(a*3)*.09+Math.cos(a*24)*.022;const R=.42*rd*(1+rg);const n=noise(a*6+s,y*3,s);v.set(Math.cos(a)*R,y*.95+(y>.9?.06:0),Math.sin(a)*R);c.set('#8fa84e').lerp(C('#cdd38a'),n*.8+.25*Math.cos(a*24)).lerp(C('#a89255'),Math.max(0,Math.abs(y)-.72)*2.6)});
   const o=G(new THREE.Mesh(ge,mat({vertexColors:true,roughness:.6})));o.add(stick([[0,.93,0],[.02,1.05,0],[.07,1.15,0]],.035,'#a08a55'));
   return o};
  g.add(put(pod(1),-.35,.32,-.1,.1,.3,.55,.86),put(pod(2),.42,.3,-.25,.1,1.2,-.5,.86),put(pod(3),.1,-.55,.0,.2,.2,1.35,.86));
  const sh=deform(new THREE.SphereGeometry(1,60,50,0,Math.PI),(v,c)=>{const y=v.y,a=Math.atan2(v.z,v.x);const R=.44*Math.pow(Math.max(0,1-Math.abs(y)**1.7),.62);v.set(Math.cos(a)*R,y*.95,-Math.sin(a)*R);c.set('#dcd9a0')});
  const o=G(new THREE.Mesh(sh,mat({vertexColors:true,side:2,roughness:.6})));const r=rng(4);for(let i=0;i<15;i++){const s=new THREE.Mesh(deform(new THREE.SphereGeometry(.13,16,12),(v,c)=>{const n=fbm(v.x*18+i,v.y*18,v.z*18);v.multiplyScalar(.8+n*.4);c.set('#2a1a10').multiplyScalar(.6+n)}),mat({vertexColors:true,roughness:.5}));o.add(put(s,(i%3-1)*.17+(r()-.5)*.03,-.52+Math.floor(i/3)*.26,-.08+r()*.08))}
  g.add(put(o,-.12,-.18,.55,-.1,.15,-.7,.8));return g},
 cinnamon(){const g=new THREE.Group();const st=(L,s,R)=>{const P=[];const tm=Math.PI*3.0;const f=(k,sd)=>{const a=k*tm,rr=R*(1-.62*k);return[sd*(R*.92-Math.cos(a)*rr*1),Math.sin(a)*rr*1-0]};const N=60;
   const pts=[];for(let i=N;i>=0;i--)pts.push(f(i/N,1));for(let i=0;i<=N;i++)pts.push(f(i/N,-1));
   // thick ribbon
   const th=.035,V=[],I=[],K=[];const M=pts.length,S=60;const nr=pts.map((p,i)=>{const a=pts[Math.max(0,i-1)],b=pts[Math.min(M-1,i+1)];const dx=b[0]-a[0],dy=b[1]-a[1],l=Math.hypot(dx,dy)||1;return[-dy/l,dx/l]});
   const ring=[];for(let i=0;i<M;i++)ring.push([pts[i][0]+nr[i][0]*th,pts[i][1]+nr[i][1]*th,1]);for(let i=M-1;i>=0;i--)ring.push([pts[i][0]-nr[i][0]*th,pts[i][1]-nr[i][1]*th,0]);const W=ring.length;const c=new THREE.Color();
   for(let j=0;j<=S;j++)for(let i=0;i<W;i++){const y=(j/S-.5)*L;const n=fbm(i*.35+s*9,y*1.6,s),n2=noise(i*1.7,y*.8+s,3);const q=1+(n-.5)*.09;V.push(ring[i][0]*q,y,ring[i][1]*q);c.set('#a4561f').lerp(C('#5f2c0e'),n*.9).lerp(C('#d08a4a'),Math.max(0,n2-.62)*1.6);K.push(c.r,c.g,c.b)}
   for(let j=0;j<S;j++)for(let i=0;i<W;i++){const a=j*W+i,b=j*W+(i+1)%W;I.push(a,b,a+W,b,b+W,a+W)}
   for(const j of[0,S])for(let i=0;i<M-1;i++){const o=j*W;const a=o+i,b=o+i+1,d=o+W-1-i,e=o+W-2-i;I.push(a,b,d,b,e,d)}
   const ge=new THREE.BufferGeometry();ge.setAttribute('position',new THREE.Float32BufferAttribute(V,3));ge.setAttribute('color',new THREE.Float32BufferAttribute(K,3));ge.setIndex(I);ge.computeVertexNormals();return new THREE.Mesh(ge,mat({vertexColors:true,side:2,roughness:.72}))};
  g.add(put(st(2,1,.2),-.32,.0,0,.5,0,.35),put(st(2.05,2,.19),.3,.05,-.15,.5,.2,.2),put(st(1.95,3,.2),.0,-.05,.45,.5,0,-.75));return g},
 ginger(){const B=[[0,0,0,.42],[-.45,-.1,.02,.36],[.42,.08,0,.37],[-.85,.02,.05,.27],[.82,-.05,-.03,.28],[-1,.32,.05,.2],[-.2,.42,.03,.26],[-.16,.74,.03,.18],[.55,.5,-.03,.24],[.72,.82,-.03,.17],[.2,-.42,.05,.23],[.3,-.72,.05,.15],[1.12,-.22,0,.18],[-.6,-.42,.03,.18]];
  const f=(x,y,z)=>{let s=0;for(const b of B)s+=Math.exp(-13*(Math.hypot(x-b[0],y-b[1],(z-b[2])*1.12)-b[3]));return -Math.log(s)/13};
  const N=[96,80,44],h=.029,o=[-1.4,-1.05,-.62],F=new Float32Array(N[0]*N[1]*N[2]),id=(i,j,k)=>i+N[0]*(j+N[1]*k);for(let k=0;k<N[2];k++)for(let j=0;j<N[1];j++)for(let i=0;i<N[0];i++)F[id(i,j,k)]=f(o[0]+i*h,o[1]+j*h,o[2]+k*h);
  const V=[],M=new Map(),I=[];for(let k=0;k<N[2]-1;k++)for(let j=0;j<N[1]-1;j++)for(let i=0;i<N[0]-1;i++){let n=0,p=[0,0,0];for(let e=0;e<8;e++)for(const a of[0,1,2]){if(e>>a&1)continue;const q=e|1<<a;const c=m=>[m&1,m>>1&1,m>>2&1];const A=c(e),Q=c(q);const u=F[id(i+A[0],j+A[1],k+A[2])],w=F[id(i+Q[0],j+Q[1],k+Q[2])];if((u<0)!=(w<0)){const t=u/(u-w);for(let d=0;d<3;d++)p[d]+=A[d]+(Q[d]-A[d])*t;n++}}
   if(n){M.set(id(i,j,k),V.length/3);V.push(o[0]+(i+p[0]/n)*h,o[1]+(j+p[1]/n)*h,o[2]+(k+p[2]/n)*h)}}
  for(let k=1;k<N[2]-1;k++)for(let j=1;j<N[1]-1;j++)for(let i=1;i<N[0]-1;i++){const u=F[id(i,j,k)]<0;const q=(w,a,b,c,d)=>{if(u==w)return;const v=[a,b,c,d].map(z=>M.get(id(...z)));u?I.push(v[0],v[1],v[2],v[0],v[2],v[3]):I.push(v[0],v[2],v[1],v[0],v[3],v[2])};
   q(F[id(i+1,j,k)]<0,[i,j-1,k-1],[i,j,k-1],[i,j,k],[i,j-1,k]);q(F[id(i,j+1,k)]<0,[i-1,j,k-1],[i-1,j,k],[i,j,k],[i,j,k-1]);q(F[id(i,j,k+1)]<0,[i-1,j-1,k],[i,j-1,k],[i,j,k],[i-1,j,k])}
  const ge=new THREE.BufferGeometry();ge.setAttribute('position',new THREE.Float32BufferAttribute(V,3));ge.setIndex(I);
  deform(ge,(v,c)=>{const {x,y,z}=v;const d=Math.hypot(x,y);const rg=Math.pow(.5+.5*Math.sin(d*34+noise(x*4+9,y*4,z*4)*6),8);const m=fbm(x*5+4,y*5,z*5);c.set('#dfb273').lerp(C('#b07c3e'),m*.75).lerp(C('#80552a'),rg*.5);v.multiplyScalar(1+(m-.5)*.05-rg*.012)});
  const m=new THREE.Mesh(ge,mat({vertexColors:true,roughness:.6,side:2}));m.scale.setScalar(.92);
  const cut=tex(cv(512,512,x=>{const g=x.createRadialGradient(256,256,20,256,256,256);g.addColorStop(0,'#f7dc7e');g.addColorStop(.75,'#f0cc62');g.addColorStop(.86,'#d9ab48');g.addColorStop(1,'#c08a45');x.fillStyle=g;x.fillRect(0,0,512,512);const r=rng(9);for(let i=0;i<500;i++){x.fillStyle=`rgba(190,130,30,${r()*.4})`;x.beginPath();x.arc(r()*512,r()*512,1+r()*4,0,7);x.fill()}}));
  const mm=mat({map:cut,roughness:.4,clearcoat:.3});const sk=mat({color:'#b98a4c',roughness:.7});
  const sl=new THREE.Mesh(new THREE.CylinderGeometry(.36,.34,.13,40),[sk,mm,mm]);sl.scale.set(1.15,1,.9);return G(put(m,0,.2,-.1),put(sl,-.42,-.72,.45,1.15,0,.25),put(sl.clone(),.25,-.78,.4,1.3,0,-.3,.9))},
 vetiver(){const g=new THREE.Group(),r=rng(23);const cs=['#c99a5c','#a87840','#e0b878','#8a5c2e','#d4a86a'];const by=cs.map(()=>[]);
  for(let i=0;i<150;i++){const a=r()*6.28,d=Math.sqrt(r())*.17,x=Math.cos(a)*d,z=Math.sin(a)*d;const sp=1.6+r()*1.9,w=()=>(r()-.5)*.26;const pts=[[x*2.3+w()*.6,1.0-r()*.25,z*2+w()*.6],[x*1.4,.62,z*1.4],[x,.28,z],[x*1.5+w()*.3,-.1,z*1.5+w()*.3],[x*sp*1.5+w(),-.5,z*sp*1.3+w()],[x*sp*2+w()*1.8,-.85-r()*.4,z*sp*1.6+w()*1.8]];
   g.add(stick(pts,.011+r()*.014,cs[i%5],{seg:26,rs:5,m:{roughness:.7}}))}
  for(let k=0;k<5;k++){const t=new THREE.Mesh(new THREE.TorusGeometry(.2,.026,10,40),mat({color:'#7a3f1c',roughness:.8}));g.add(put(t,0,.2+k*.045,0,Math.PI/2+.06*(k%2?1:-1),0,0))}
  return G(put(g,0,0,0,0,0,-.35,1.02))},
 patchouli(){const g=new THREE.Group();g.add(stick([[-.05,-1.1,0],[0,-.4,.03],[.02,.2,0],[0,.6,0]],.035,'#6d7f3c'));const L=[[0,.55,0,.35,0,.95],[1.25,.3,.02,.45,0,.95],[-1.25,.3,.02,.45,0,.95],[2,-.15,.05,.4,0,.85],[-2,-.15,.05,.4,0,.85],[.55,.45,-.1,.0,0,.8],[-.6,.45,-.1,.0,0,.8]];
  L.forEach((l,i)=>{const f=leaf(1.05*l[5],.78*l[5],i%2?'#33702c':'#437f33',{serr:.15,teeth:10,bend:.28,cup:.2,nv:8,wave:.12,rough:.55,veinC:'#a8d070'});const p=G(f);f.rotation.x=l[3];put(p,0,l[1],l[2]+.05,0,0,l[0]);g.add(p)});return g}
};
