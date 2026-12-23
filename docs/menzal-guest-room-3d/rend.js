const {chromium}=require('playwright');const {spawn}=require('child_process');const http=require('http');const fs=require('fs');const path=require('path');
const root=process.argv[2],out=process.argv[3],mode=process.argv[4]||'video',dur=parseFloat(process.argv[5]||'60'),times=(process.argv[6]||'').split(',').filter(Boolean).map(Number);
const types={'.js':'text/javascript','.html':'text/html','.png':'image/png','.ttf':'font/ttf','.json':'application/json'};
const srv=http.createServer((q,r)=>{const f=path.join(root,decodeURIComponent(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);r.end();return;}r.writeHead(200,{'Content-Type':types[path.extname(f)]||'application/octet-stream'});r.end(d);});}).listen(0,async()=>{
 const port=srv.address().port;const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await b.newPage({viewport:{width:1080,height:1920}});
 const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text());});
 await p.goto(`http://127.0.0.1:${port}/index.html`);await p.waitForFunction(()=>window.ready);await p.evaluate(()=>window.ready);
 if(fs.existsSync(path.join(root,'vo.json'))){const vo=JSON.parse(fs.readFileSync(path.join(root,'vo.json')));await p.evaluate(v=>window.setVO(v.lines,v.warp,v.end),vo);}
 const shot=async t=>Buffer.from((await p.evaluate(t=>{render(t);return document.getElementById('c').toDataURL('image/jpeg',0.9)},t)).split(',')[1],'base64');
 if(mode==='test'){for(const t of times){fs.writeFileSync(`${out}_${String(t).padStart(5,'0')}.jpg`,await shot(t));}}
 else{const ff=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','19',out]);
  const N=Math.round(dur*30);const t0=Date.now();for(let i=0;i<N;i++){ff.stdin.write(await shot(i/30));if(i%300===0)console.log('frame',i,((Date.now()-t0)/1000).toFixed(0)+'s');}ff.stdin.end();await new Promise(r=>ff.on('close',r));}
 console.log('errors:',errs.slice(0,5));await b.close();srv.close();});
