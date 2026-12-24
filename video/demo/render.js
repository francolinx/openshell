// node render.js SCENE SECONDS OUT.mp4 : draws each frame at an exact time, so nothing drops
const {chromium}=require('playwright'),{spawn}=require('child_process');
(async()=>{const[s,d,o]=[process.argv[2],+process.argv[3],process.argv[4]],fps=24,b=await chromium.launch(),p=await b.newPage({viewport:{width:1920,height:1080}});p.on('pageerror',e=>console.error('ERR',e.message));
await p.goto('file://'+__dirname+'/scene.html');await p.evaluate(()=>document.fonts.ready);
const f=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-r',fps,'-i','-','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p',o]);
for(let i=0;i<Math.round(d*fps);i++){const u=await p.evaluate(([s,t,d])=>{draw(s,t,d);return document.getElementById('c').toDataURL('image/jpeg',.93)},[s,i/fps,d]);if(!f.stdin.write(Buffer.from(u.split(',')[1],'base64')))await new Promise(r=>f.stdin.once('drain',r))}
f.stdin.end();f.on('close',async()=>{await b.close()})})()
