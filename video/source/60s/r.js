const{chromium}=require('playwright'),fs=require('fs');(async()=>{const m=process.argv[2];
const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+__dirname+'/v.html');await p.evaluate(async()=>{for(const f of['92px R','600 20px J','800 20px M'])await document.fonts.load(f,'á')});
let ts,name;if(m=='shots'){ts=process.argv.slice(3).map(Number);name=(i)=>`shot_${i}.jpg`}else{const w=+process.argv[3],n=+process.argv[4],T=+process.argv[5];ts=[];const a=Math.floor(T*30*w/n),z=Math.floor(T*30*(w+1)/n);for(let i=a;i<z;i++)ts.push(i/30);name=i=>`out/${String(a+i).padStart(5,'0')}.jpg`}
for(let i=0;i<ts.length;i++){if(m!='shots'&&fs.existsSync(name(i)))continue;await p.evaluate(t=>seek(t),ts[i]);await p.screenshot({path:name(i),type:'jpeg',quality:92})}
await b.close()})()
