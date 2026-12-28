// Full-quality stills at chosen times:  node stills.mjs <width> <t1,t2,...> [tag]   -> out/<tag>_00.jpg ...
import {serve,launch,grab} from './shoot.mjs';const w=+process.argv[2],ts=process.argv[3].split(',').map(Number),tag=process.argv[4]||'s';
const port=8300+Math.floor(Math.random()*500),s=serve(port);const[b,p]=await launch(`http://localhost:${port}/scene.html?w=${w}`,w,Math.round(w*16/9));let i=0;
for(const t of ts){const a=Date.now();await p.evaluate(t=>frame(t),t);await grab(p,`out/${tag}_${String(i++).padStart(2,'0')}.jpg`);console.log(t,Date.now()-a,'ms')}
await b.close();s.close();
