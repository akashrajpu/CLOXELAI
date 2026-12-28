// Final render, one mp4 per shot:  node render.mjs <port> <shot list e.g. 0,2,4> [width=1080] [fps=30]
// Run two at once on 2 cores (even + odd shots). Re-run after a crash: finished shots are skipped, a half shot restarts.
import {serve,launch} from './shoot.mjs';import {spawn} from 'child_process';import fs from 'fs';
const port=+process.argv[2],list=process.argv[3].split(',').map(Number),W=+(process.argv[4]||1080),FPS=+(process.argv[5]||30);const s=serve(port);
const[b,p]=await launch(`http://localhost:${port}/scene.html?w=${W}`,W,Math.round(W*16/9));const CUT=await p.evaluate('CUT');fs.mkdirSync('seg',{recursive:true});
for(const k of list){const o=`seg/s${String(k).padStart(2,'0')}.mp4`;if(fs.existsSync(o))continue;const f0=Math.round(CUT[k]*FPS),f1=Math.round(CUT[k+1]*FPS);
 const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate',String(FPS),'-c:v','mjpeg','-i','-','-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-preset','medium','-crf','16','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-video_track_timescale','15360',o+'.tmp.mp4']);
 for(let f=f0;f<f1;f++){const d=await p.evaluate(t=>{frame(t);return document.querySelector('canvas').toDataURL('image/jpeg',.95)},Math.max(f/FPS,CUT[k]));if(!ff.stdin.write(Buffer.from(d.split(',')[1],'base64')))await new Promise(r=>ff.stdin.once('drain',r));if((f-f0)%30==0)console.log('shot',k,f-f0,'/',f1-f0,new Date().toISOString().slice(11,19))}
 ff.stdin.end();const c=await new Promise(r=>ff.on('close',r));if(c===0)fs.renameSync(o+'.tmp.mp4',o);console.log('done',k,c)}
await b.close();s.close();console.log('ALL');
