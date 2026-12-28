// Rough motion check: 270x480, no AO, every <step> s:  node animatic.mjs [step=0.25]  -> out/an_000.jpg ...  (NOT the final; never send as the video)
import {serve,launch,grab} from './shoot.mjs';const st=+(process.argv[2]||.25);const port=8800+Math.floor(Math.random()*500),s=serve(port);
const[b,p]=await launch(`http://localhost:${port}/scene.html?w=270&ao=0`,270,480);const D=await p.evaluate('window.DUR');let i=0;
for(let t=0;t<D;t+=st){await p.evaluate(t=>frame(t),t);await grab(p,`out/an_${String(i++).padStart(3,'0')}.jpg`,.85)}
await b.close();s.close();console.log('frames',i);
