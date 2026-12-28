import * as THREE from 'three';
import {ING,rng,noise,cv,tex} from './ing.js';
const W=1080,H=1920,BAR=10/3,BT=BAR/4,DUR=24;
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lerp=(a,b,t)=>a+(b-a)*t,E=(t,a,b)=>{const x=cl((t-a)/(b-a));return x*x*(3-2*x)},EO=(t,a,b)=>1-Math.pow(1-cl((t-a)/(b-a)),3);
const io=(t,a,b,c,d)=>E(t,a,b)*(1-E(t,c,d));
const load=s=>new Promise(r=>{const i=new Image();i.onload=()=>r(i);i.src=s});
let I={},R,scene,cam,bot,P={},ings=[],glc,out,X;
// key times
const T={lift:1.55,cap:2.7,open:BAR,heart:3*BAR,base:4*BAR,fin:5*BAR,asm:6*BAR-.35,drop:6*BAR+.25,land:6*BAR+1.45,cta:6*BAR+1.75};
function loft(rows,seg=96,split){const V=[],U=[],I=[];rows.forEach(([y,w,d,n=2])=>{for(let i=0;i<seg;i++){const a=i/seg*Math.PI*2,c=Math.cos(a),s=Math.sin(a);const x=w*Math.sign(c)*Math.abs(c)**(2/n),z=d*Math.sign(s)*Math.abs(s)**(2/n);V.push(x,y,z);U.push((x/3+1)/2,y/12)}});
 const tri=[[],[]];for(let j=0;j<rows.length-1;j++)for(let i=0;i<seg;i++){const a=j*seg+i,b=j*seg+(i+1)%seg,f=(i<seg/2)?0:1;tri[f].push(a,a+seg,b,b,a+seg,b+seg)}
 const cap=(j,up)=>{const k=V.length/3;V.push(0,rows[j][0],0);U.push(.5,rows[j][0]/12);for(let i=0;i<seg;i++){const a=j*seg+i,b=j*seg+(i+1)%seg;up?tri[0].push(a,k,b):tri[0].push(a,b,k)}};cap(0,false);cap(rows.length-1,true);
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(V,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(U,2));g.setIndex([...tri[0],...tri[1]]);if(split){g.addGroup(0,tri[0].length,0);g.addGroup(tri[0].length,tri[1].length,1)}g.computeVertexNormals();return g}
function envScene(){const s=new THREE.Scene();s.background=new THREE.Color('#1a1613');const b=(w,h,d,x,y,z,c,i)=>{const m=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),new THREE.MeshBasicMaterial({color:new THREE.Color(c).multiplyScalar(i)}));m.position.set(x,y,z);m.lookAt(0,0,0);s.add(m)};
 b(1.6,12,.1,-8,1,3,'#e8f0ff',9);b(.9,12,.1,8,1,4,'#ffe2b8',9);b(.35,12,.1,3.4,1,9,'#ffffff',4);b(7,4,.1,0,10,2,'#fff1dc',7);b(10,6,.1,0,2,-10,'#c98a4a',2);b(8,8,.1,-3,3,11,'#b9b0a6',.55);b(10,3,.1,0,-9,2,'#7a4a24',1.2);return s}
function bodyTex(){const S=2048,sx=S/6,sy=S/12,px=x=>(x+3)*sx,py=y=>S-y*sy;const bandTop=x=>4.88+.22*Math.max(0,1-Math.abs(x)/1.25);
 const band=x=>{x.beginPath();x.moveTo(0,py(1.3));for(let u=-3;u<=3;u+=.05)x.lineTo(px(u),py(bandTop(u)));x.lineTo(S,py(1.3));x.closePath()};const pl=[px(-1.87),py(4.25),3.74*sx,2.3*sy];
 const mk=front=>({c:cv(S,S,x=>{x.fillStyle='#050506';x.fillRect(0,0,S,S);band(x);x.fillStyle='#0f1013';x.fill();if(front){x.fillStyle='#060608';x.fillRect(pl[0]-46,pl[1]-22,pl[2]+92,pl[3]+44);x.filter='contrast(1.25) brightness(1.25)';x.drawImage(I.plate,...pl)}}),
  r:cv(S,S,x=>{x.fillStyle='rgb(0,18,0)';x.fillRect(0,0,S,S);band(x);x.fillStyle='rgb(0,135,0)';x.fill();if(front){x.fillStyle='rgb(0,80,0)';x.fillRect(pl[0]-46,pl[1]-22,pl[2]+92,pl[3]+44)}}),
  b:cv(S,S,x=>{x.fillStyle='#404040';x.fillRect(0,0,S,S);if(front){const c=cv(I.logo.width,I.logo.height,(q,w,h)=>{q.drawImage(I.logo,0,0);const d=q.getImageData(0,0,w,h);for(let i=0;i<d.data.length;i+=4){d.data[i+3]=d.data[i];d.data[i]=d.data[i+1]=d.data[i+2]=255}q.putImageData(d,0,0)});x.filter='blur(7px)';x.drawImage(c,px(-1.82),py(6.57),3.64*sx,1.62*sy);x.filter='none'}
   x.save();band(x);x.clip();x.fillStyle='#606060';x.fillRect(0,0,S,S);const r=rng(2);for(let y=py(5.2);y<py(1.3);y+=7){x.strokeStyle=`rgba(${r()<.5?'0,0,0':'190,190,190'},${.35+r()*.4})`;x.lineWidth=2+r()*2.5;x.beginPath();for(let u=0;u<=S;u+=32)x.lineTo(u,y+(noise(u*.006,y*.05,1)-.5)*12);x.stroke()}if(front){x.fillStyle='#707070';x.fillRect(pl[0]-46,pl[1]-22,pl[2]+92,pl[3]+44)}x.restore()})});
 return[mk(true),mk(false)].map(t=>new THREE.MeshPhysicalMaterial({map:tex(t.c),roughnessMap:tex(t.r,false),roughness:1,bumpMap:tex(t.b,false),bumpScale:5,envMapIntensity:1,transparent:true}))}
function build(){
 bot=new THREE.Group();P.sk=new THREE.Group();P.sk.matrixAutoUpdate=false;P.sk.add(bot);scene.add(P.sk);const blk=new THREE.MeshPhysicalMaterial({color:'#050506',roughness:.07,clearcoat:1,clearcoatRoughness:.04});
 // foot
 P.foot=new THREE.Mesh(loft([[0,2.8,1.3,2.6],[.04,2.9,1.38,2.6],[.2,2.99,1.45,2.6],[.45,2.99,1.45,2.6],[.62,2.93,1.4,2.6],[.72,2.82,1.28,2.7],[.76,2.72,1.15,2.8]],128),blk);{const d=new THREE.Mesh(loft([[.762,2.7,1.13,2.8],[.766,2.69,1.12,2.8]],96),new THREE.MeshStandardMaterial({color:'#070605',roughness:.9,envMapIntensity:.25}));P.foot.add(d)}
 // body shell
 const sh=[[7.0,2.76,1.12,3],[7.06,2.7,1.1,2.9],[7.13,2.45,1.08,2.7],[7.22,2.1,1.04,2.5],[7.34,1.72,.99,2.35],[7.5,1.42,.94,2.2],[7.72,1.13,.88,2.1],[7.95,.93,.82,2],[8.15,.82,.78,2],[8.3,.8,.77,2],[8.42,.79,.76,2],[8.46,.74,.72,2]];
 const rows=[[.74,2.68,1.08,3],[.78,2.8,1.17,3],[1.0,2.82,1.18,3],[1.22,2.825,1.185,3]];for(let i=1;i<=10;i++)rows.push([1.22+i*.56,2.825-.006*i,1.185-.004*i,3]);P.body=new THREE.Mesh(loft([...rows,...sh],160,true),bodyTex());
 // cap
 P.cap=new THREE.Group();const cr=[[8.52,.86,.72],[8.55,.92,.78],[8.74,.93,.79],[8.77,.9,.76],[8.78,.86,.73],[8.84,.86,.73],[8.86,.89,.75]];for(let i=1;i<=10;i++){const k=i/10;cr.push([8.86+k*2.12,.89+.2*k**1.15,.75+.13*k,2+.4*k])}cr.push([11.04,1.07,.86,2.4],[11.14,1.0,.8,2.3],[11.25,.8,.64,2.2],[11.33,.5,.4,2],[11.36,.2,.16,2]);
 P.cap.add(new THREE.Mesh(loft(cr,120),blk));
 // sprayer
 P.spr=new THREE.Group();const ch=new THREE.MeshPhysicalMaterial({color:'#dfe2e6',metalness:1,roughness:.13}),dk=new THREE.MeshPhysicalMaterial({color:'#15151a',roughness:.15,clearcoat:1});
 const cy=(r1,r2,h,y,m)=>{const o=new THREE.Mesh(new THREE.CylinderGeometry(r1,r2,h,64),m);o.position.y=y;P.spr.add(o)};cy(.6,.62,.32,8.62,ch);cy(.74,.74,.07,8.46,ch);cy(.38,.38,.12,8.84,dk);cy(.46,.48,.6,9.18,ch);cy(.42,.46,.05,9.5,ch);{const o=new THREE.Mesh(new THREE.CylinderGeometry(.075,.075,.06,24),dk);o.rotation.x=Math.PI/2;o.position.set(0,9.24,.47);P.spr.add(o)}
 cy(.085,.085,5.2,5.8,new THREE.MeshPhysicalMaterial({color:'#cfd3d8',roughness:.2,transparent:true,opacity:.75}));
 // amber core
 const at=tex(cv(1024,1024,(x,w,h)=>{const g=x.createLinearGradient(0,0,0,h);g.addColorStop(0,'#ffb648');g.addColorStop(.12,'#ff9422');g.addColorStop(.6,'#f47a12');g.addColorStop(1,'#a8440a');x.fillStyle=g;x.fillRect(0,0,w,h);const d=x.getImageData(0,0,w,h);for(let j=0;j<h;j++)for(let i=0;i<w;i++){const n=noise(i*.006,j*.0035,2)*.7+noise(i*.013,j*.008,5)*.3;const k=.78+n*.36;const o=(j*w+i)*4;d.data[o]=Math.min(255,d.data[o]*k*1.05);d.data[o+1]*=k*k*1.05;d.data[o+2]*=k*k}x.putImageData(d,0,0);
  for(const[a,b,c]of[[.2,.03,.3],[.36,.012,.35],[.7,.05,.22],[.8,.012,.3]]){const g=x.createLinearGradient((a-b)*w,0,(a+b)*w,0);g.addColorStop(0,'rgba(255,225,150,0)');g.addColorStop(.5,`rgba(255,235,180,${c})`);g.addColorStop(1,'rgba(255,225,150,0)');x.fillStyle=g;x.fillRect(0,0,w,h)}}));
 const cg=loft([[.86,2.3,.9,3],[.92,2.4,.95,3],[1.4,2.42,.96,3],[3,2.42,.96,3],[4.6,2.42,.96,3],[4.92,2.41,.95,3],[4.98,2.34,.9,3]],128);{const u=cg.attributes.uv,p=cg.attributes.position;for(let i=0;i<u.count;i++)u.setXY(i,p.getX(i)/4.84+.5,(p.getY(i)-.86)/4.12)}
 P.core=new THREE.Group();P.core.add(new THREE.Mesh(cg,new THREE.MeshPhysicalMaterial({color:'#000',emissive:'#fff',emissiveMap:at,emissiveIntensity:.95,roughness:.06,clearcoat:1,envMapIntensity:.55})));const top=new THREE.Mesh(loft([[4.985,2.3,.88,3],[4.99,2.28,.86,3]],96),new THREE.MeshBasicMaterial({color:'#ffc45e'}));P.core.add(top);
 bot.add(P.foot,P.body,P.cap,P.spr,P.core);
 const def=[['pineapple','Pineapple',0,-3.75,2.85,1.15],['blackcurrant','Black Currant',0,3.75,2.85,1.1],['grapefruit','Grapefruit',0,-3.75,-.5,1.05],['pinkpepper','Pink Pepper',0,3.75,-.5,1.05],['bergamot','Bergamot',0,-3.75,-3.85,1.05],['lemon','Lemon',0,3.75,-3.85,1.02],
  ['cardamom','Cardamom',1,3.65,2.2,1.25],['cinnamon','Cinnamon',1,-3.65,.1,1.2],['ginger','Ginger',1,3.65,-2.5,1.15],['vetiver','Vetiver',2,-3.55,1.2,1.25],['patchouli','Patchouli',2,3.6,-1.9,1.3]];
 const start=[BAR+.05,T.heart+.35,T.base+.35],step=[BT,BT*.75,BT],end=[T.heart-.38,T.base-.3,T.fin-.25];const cnt=[0,0,0],tot=[6,3,2];
 def.forEach(([k,name,ph,x,y,s],i)=>{const o=new THREE.Group();const g=ING[k]();o.add(g);scene.add(o);const j=cnt[ph]++;ings.push({o,g,name,ph,x,y,s,i,j,t0:start[ph]+j*step[ph],t1:end[ph],ang:j/tot[ph]*Math.PI*2+ph*.9})});
}
// bottle state
const HX=(957-440)*1.0189,PXB=(1742-60)*1.0189; // px anchor (base centre)
const home={x:(HX+6-540)/100,y:(960-PXB)/100};
function state(t){const op=E(t,T.cap,T.cap+.65)*(1-E(t,T.asm,T.asm+.6)),he=E(t,T.heart-.08,T.heart+.6)*(1-E(t,T.asm,T.asm+.6)),ba=E(t,T.base-.05,T.base+.6)*(1-E(t,T.asm,T.asm+.6));
 const up=E(t,T.lift,T.cap)*(1-E(t,T.drop,T.land));const S0=lerp(lerp(.68,.6,he),.565,ba);const s=lerp(1,S0,up);
 const fl=Math.sin(t*1.5)*.06*up;const by=lerp(lerp(-5.35,-6.15,he),-6.1,ba);
 let rot=E(t,T.lift+.12,T.cap+.05)*Math.PI*2+E(t,T.fin+.25,T.fin+2.2)*Math.PI*2+Math.sin((t-T.cap)*.8)*.16*up*E(t,T.cap,T.cap+.5);
 return{op,he,ba,up,s,x:lerp(home.x,0,up),y:lerp(home.y,by,up)+fl,rot}}
const SRC=(st,ph)=>{const m=ph==0?8.6:ph==1?5.1:.9;return st.y+m*st.s};
const parts=[];{const r=rng(77);for(let i=0;i<120;i++)parts.push({x:r()*W,y:r()*H,v:14+r()*34,r:1.2+r()*3.2,p:r()*7,w:r()*30+10,b:r()});}
const bursts=[];{const r=rng(99);[[T.cap+.1,0],[T.heart,1],[T.base,2],[T.fin+.1,1],[T.asm+.55,0]].forEach(([t,ph])=>{for(let i=0;i<90;i++){const a=r()*6.283,v=120+r()*420;bursts.push({t:t+r()*.12,ph,vx:Math.cos(a)*v*1.15,vy:Math.sin(a)*v*.42-60,r:1+r()*3,l:.8+r()*1.1})}})}
let dot;
function text(s,y,font,col,a,sp=0,x=W/2,sh=1){if(a<=0.004)return;X.save();X.globalAlpha=a;X.font=font;X.letterSpacing=sp+'px';X.textAlign='center';X.textBaseline='alphabetic';X.shadowColor='rgba(0,0,0,.85)';X.shadowBlur=16*sh;X.shadowOffsetY=3;X.fillStyle=col;X.fillText(s,x+sp/2,y);X.shadowBlur=5;X.fillText(s,x+sp/2,y);X.restore()}
const GO='#F0CF8A',WH='#FFFAF5',CG=n=>`700 ${n}px "Cormorant Garamond"`,MO=(w,n)=>`${w} ${n}px Montserrat`;
function shrinkIn(q,t){const a=EO(t,q.t0,q.t0+.75),b=1-E(t,q.t1,q.t1+.32);return[a,b]}
function draw(t){
 const st=state(t);const dark=E(t,T.lift,T.cap-.1)*(1-E(t,T.drop+.1,T.land+.1));
 X.setTransform(1,0,0,1,0,0);X.globalCompositeOperation='source-over';X.globalAlpha=1;X.filter='none';
 const zoom=1+.07*(1-E(t,0,T.lift))+.035*E(t,T.land,DUR)+.03*dark;const zx=HX,zy=1250;const Z=()=>{X.translate(zx,zy);X.scale(zoom,zoom);X.translate(-zx,-zy)};
 const cutA=t<12?1-E(t,T.lift-.2,T.lift+.06):E(t,T.land-.04,T.land+.22);
 X.save();Z();X.drawImage(cutA>=1?I.photo:I.clean,0,0);
 // contact shadow
 if(cutA<1){X.save();const h=st.up;X.globalAlpha=.75*(1-h);X.translate(HX+6,PXB-45);X.scale(1,.17);const g=X.createRadialGradient(0,0,120,0,0,400);g.addColorStop(0,'rgba(0,0,0,.95)');g.addColorStop(1,'rgba(0,0,0,0)');X.fillStyle=g;X.fillRect(-420,-420,840,840);X.restore()}
 const b1=E(dark,0,.45),b2=E(dark,.35,1);if(b1>0){X.globalAlpha=b1;X.drawImage(I.blur1,0,0)}if(b2>0){X.globalAlpha=b2;X.drawImage(I.blur,0,0)}X.restore();
 X.fillStyle=`rgba(14,9,5,${.66*dark})`;X.fillRect(0,0,W,H);
 {const g=X.createRadialGradient(540,1000,350,540,960,1250);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,`rgba(0,0,0,${.3+.5*dark})`);X.fillStyle=g;X.fillRect(0,0,W,H);const q=X.createLinearGradient(0,0,0,620);q.addColorStop(0,`rgba(0,0,0,${.5+.15*dark})`);q.addColorStop(1,'rgba(0,0,0,0)');X.fillStyle=q;X.fillRect(0,0,W,620)}
 // halo
 X.globalCompositeOperation='screen';{const y=960-(st.y+5.5*st.s)*100;const g=X.createRadialGradient(540,y,20,540,y,620);g.addColorStop(0,`rgba(190,120,50,${.34*dark})`);g.addColorStop(1,'rgba(0,0,0,0)');X.fillStyle=g;X.fillRect(0,0,W,H);
  if(st.he>0){const cy=960-(st.y+(2.6)*st.s)*100;const g=X.createRadialGradient(540,cy,30,540,cy,430);g.addColorStop(0,`rgba(255,130,25,${.55*st.he})`);g.addColorStop(1,'rgba(0,0,0,0)');X.fillStyle=g;X.fillRect(0,0,W,H)}}
 X.globalCompositeOperation='source-over';
 // 3D
 const labels=[];
 if(cutA<1){bot.position.set(0,0,0);{const k=1-st.up;P.sk.matrix.set(1,-.034*k,0,st.x, -.022*k,1,0,st.y, 0,0,1,0, 0,0,0,1)}bot.scale.setScalar(st.s);bot.rotation.y=st.rot;const zz=t<12||t>T.drop?zoom:1;
  P.cap.position.y=st.op*2.35+st.he*3.45+st.ba*.95;P.spr.position.y=st.op*.95+st.he*3.45+st.ba*.95;P.body.position.y=st.he*3.45+st.ba*.95;P.core.position.y=st.ba*.95+st.he*.0;P.core.visible=st.he>.002;P.foot.visible=true;
  P.foot.position.y=0;P.body.material.forEach(m=>m.opacity=1);
  const fin=t>T.fin-.1;
  ings.forEach(q=>{let v=false;const o=q.o;const spin=t*.45+q.i;
   if(!fin||t<q.t1+.32&&q.ph==2){const[a,b]=shrinkIn(q,t);const k=a*b;if(k>.001){v=true;const sy=SRC(st,q.ph);const x=lerp(0,q.x,a),y=lerp(sy,q.y,a)+Math.sin(a*Math.PI)*.55+Math.sin(t*1.3+q.i*1.7)*.07*a;o.position.set(x,y,lerp(0,1.2,Math.sin(a*Math.PI))+.3*a);o.scale.setScalar(q.s*lerp(.12,1,a)*b*.97);
     o.rotation.set(Math.sin(t*.9+q.i)*.1+(1-a)*2.2,(1-a)*-5.5+Math.sin(t*.7+q.i*2)*.38,Math.sin(t*.6+q.i)*.08+(1-a)*1.4);
     labels.push([q.name,x,y-q.s*1.16-(q.ph==2?.5:.36),E(t,q.t0+.38,q.t0+.7)*(1-E(t,q.t1-.22,q.t1))])}}
   if(fin){const d=q.j*.05+q.ph*.08;const a=EO(t,T.fin+.1+d,T.fin+1+d),b=1-E(t,T.asm-.05+d*.4,T.asm+.35+d*.4);const k=a*b;if(k>.001){v=true;const an=q.ang+(t-T.fin)*[.95,-.95,.95][q.ph];const rad=[3.75,3.55,3.4][q.ph]*lerp(.1,1,a)*lerp(.4,1,b);const y=[2.5,-1.0,-4.5][q.ph]+Math.sin(an)*.0;
     o.position.set(Math.cos(an)*rad,y+Math.sin(t*1.4+q.i)*.08-Math.sin(an)*.55,Math.sin(an)*rad*.85);o.scale.setScalar([.72,.92,1.02][q.ph]*k);o.rotation.set(.1,Math.sin(t*.7+q.i*2)*.4+(1-a)*4,Math.sin(t+q.i)*.08)}}
   o.visible=v});
  R.render(scene,cam);X.save();if(zz!=1&&st.up<1){const k=lerp(zz,1,st.up);X.translate(zx,zy);X.scale(k,k);X.translate(-zx,-zy)}X.drawImage(glc,0,0);X.restore()}
 if(cutA>0&&cutA<1||(t>12&&cutA>=1)){X.save();X.globalAlpha=cutA;Z();const bx=540+st.x*100,byy=960-st.y*100;X.translate(bx,byy);X.scale(st.s,st.s);X.translate(-(HX+6),-PXB);X.drawImage(I.cut,0,0);X.restore()}
 // light sweep on real bottle
 for(const[a,b]of[[.35,1.35],[T.cta+.1,T.cta+1.3]])if(t>a&&t<b){const k=(t-a)/(b-a);const c=cv(W,H,x=>{const px=lerp(-100,1250,k);const g=x.createLinearGradient(px-130,0,px+130,60);g.addColorStop(0,'rgba(255,240,215,0)');g.addColorStop(.5,'rgba(255,240,215,.34)');g.addColorStop(1,'rgba(255,240,215,0)');x.fillStyle=g;x.fillRect(0,0,W,H);x.globalCompositeOperation='destination-in';x.drawImage(I.cut,0,0)});X.save();Z();X.globalCompositeOperation='screen';X.drawImage(c,0,0);X.restore()}
 // glow over + particles
 X.save();X.globalCompositeOperation='screen';if(st.he>0){const cy=960-(st.y+2.9*st.s)*100;const g=X.createRadialGradient(540,cy,20,540,cy,330);g.addColorStop(0,`rgba(255,120,20,${.2*st.he})`);g.addColorStop(1,'rgba(0,0,0,0)');X.fillStyle=g;X.fillRect(0,0,W,H)}
 X.globalCompositeOperation='lighter';const pd=(x,y,r,a)=>{X.globalAlpha=cl(a);X.drawImage(dot,x-r*4,y-r*4,r*8,r*8)};
 if(dark>0)parts.forEach(p=>{const y=((p.y-p.v*t)%H+H)%H,x=p.x+Math.sin(t*.6+p.p)*p.w;pd(x,y,p.r*(p.b>.92?2.4:1),dark*(p.b>.92?.3:.75)*(.45+.55*Math.sin(t*1.8+p.p*3)))});
 bursts.forEach(b=>{const a=t-b.t;if(a<=0||a>b.l)return;const s=state(b.t);const y0=960-SRC(s,b.ph)*100,d=(1-Math.exp(-a*3))/3*1.9;pd(540+b.vx*d,y0+b.vy*d+70*a*a,b.r,(1-a/b.l)*1)});X.restore();
 // text
 labels.forEach(([n,x,y,a])=>text(n,960-y*100+10,MO(600,33),'#fff',a,.6,540+x*102,.8));
 const h=io(t,.12,.42,2.2,2.6),rise=k=>(1-k)*16;text("What's inside",288+rise(h),MO(600,46),WH,h,1);text('Absolu Aventus?',400+rise(h),CG(116),GO,h,3);
 [['01','OPENING','The first impression after you spray',T.open-.15,T.heart-.35],['02','HEART','Unfolds as it dries down',T.heart+.05,T.base-.3],['03','BASE','What lingers the longest',T.base+.05,T.fin-.25]].forEach(([n,a,b,t0,t1])=>{const k=io(t,t0,t0+.35,t1,t1+.3);text(n,238+rise(k),MO(600,32),GO,k,8);text(a,350+rise(k),CG(110),GO,k,12);text(b,420+rise(k),MO(500,37),WH,k,.8)});
 {const k=io(t,T.fin+.35,T.fin+.75,T.asm-.05,T.asm+.3);text('Absolu Aventus',330+rise(k),CG(116),GO,k,3);text('Opening  ·  Heart  ·  Base',402+rise(k),MO(500,36),WH,k,1.5)}
 {const k=E(t,T.cta,T.cta+.4);text('ZZSCENT',271+rise(k),'700 98px Cinzel','#EDD7A1',k,5);text('Absolu Aventus decant',354+rise(k),MO(500,39),WH,k,2);text('5ml / 10ml',405+rise(k),MO(500,39),WH,k,2)}
 // watermark: faint tiled + drifting mark over product
 X.save();X.globalAlpha=.055;X.fillStyle='#fff';X.font='700 46px Cinzel';X.letterSpacing='8px';X.textAlign='center';X.translate(540,960);X.rotate(-.5);for(let j=-6;j<=6;j++)for(let i=-3;i<=3;i++)X.fillText('ZZSCENT',i*400+(j&1)*200,j*210);X.restore();
 const wy=1190+Math.sin(t*.55)*230,wx=540+Math.sin(t*.38+1)*150;X.save();X.globalAlpha=.34;X.textAlign='center';X.font='700 60px Cinzel';X.letterSpacing='10px';X.shadowColor='rgba(0,0,0,.7)';X.shadowBlur=6;X.fillStyle='#fff';X.fillText('ZZSCENT',wx+5,wy);X.restore();
}
window.init=async()=>{for(const n of['photo','clean','blur','blur1','cut','plate','logo'])I[n]=await load(`a/${n}.png`);await Promise.all(['700 50px "Cormorant Garamond"','500 50px Montserrat','600 50px Montserrat','700 50px Cinzel'].map(f=>document.fonts.load(f)));
 out=document.getElementById('c');X=out.getContext('2d');glc=document.createElement('canvas');R=new THREE.WebGLRenderer({canvas:glc,alpha:true,antialias:true,preserveDrawingBuffer:true});R.setSize(W,H,false);R.toneMapping=THREE.ACESFilmicToneMapping;R.toneMappingExposure=1.05;R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFSoftShadowMap;
 scene=new THREE.Scene();const D=42;cam=new THREE.PerspectiveCamera(2*Math.atan(9.6/D)*180/Math.PI,W/H,10,80);cam.position.set(0,0,D);const pm=new THREE.PMREMGenerator(R);scene.environment=pm.fromScene(envScene(),.01).texture;
 const k=new THREE.DirectionalLight('#fff0dc',2.6);k.position.set(-7,12,14);k.castShadow=true;k.shadow.mapSize.set(2048,2048);Object.assign(k.shadow.camera,{left:-7,right:7,top:9,bottom:-9,near:1,far:45});k.shadow.bias=-.0008;k.shadow.normalBias=.03;scene.add(k);const f=new THREE.DirectionalLight('#ffb060',1.6);f.position.set(8,2,-8);scene.add(f);scene.add(new THREE.HemisphereLight('#fff','#6a4a30',.55));
 dot=cv(64,64,x=>{const g=x.createRadialGradient(32,32,0,32,32,32);g.addColorStop(0,'rgba(255,240,205,1)');g.addColorStop(.2,'rgba(255,205,125,.8)');g.addColorStop(.5,'rgba(255,165,70,.18)');g.addColorStop(1,'rgba(255,150,50,0)');x.fillStyle=g;x.fillRect(0,0,64,64)});
 build();ings.forEach(q=>q.o.traverse(m=>{if(m.isMesh){m.castShadow=m.receiveShadow=true}}));P.cap.traverse(m=>m.castShadow=true)};
window.frame=(t)=>{draw(t);return out.toDataURL('image/jpeg',.97)};
