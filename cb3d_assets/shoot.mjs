// Shared: static server for the project + headless Chrome launcher + canvas grab. Run every .mjs from the project folder.
import puppeteer from 'puppeteer-core';import http from 'http';import fs from 'fs';import path from 'path';
const ROOT=process.cwd(),CFG=JSON.parse(fs.readFileSync(path.join(ROOT,'zack.json'),'utf8'));
const MIME={'.js':'text/javascript','.mjs':'text/javascript','.html':'text/html','.json':'application/json','.png':'image/png','.jpg':'image/jpeg','.bin':'application/octet-stream'};
export const serve=p=>http.createServer((q,r)=>{const u=decodeURIComponent(q.url.split('?')[0]);const f=path.join(ROOT,u.startsWith('/node_modules')?'':'web',u);
 if(!f.startsWith(ROOT)||!fs.existsSync(f)||fs.statSync(f).isDirectory()){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':MIME[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(p);
// GPU=1 uses the real graphics card (a PC with a GPU: much faster). Default = software GL (works in any cloud box).
const GL=process.env.GPU==='1'?['--use-angle=default','--ignore-gpu-blocklist']:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'];
export const launch=async(url,w,h)=>{const b=await puppeteer.launch({executablePath:process.env.CHROME||CFG.chrome,headless:true,protocolTimeout:900000,args:['--no-sandbox','--disable-setuid-sandbox','--disable-dev-shm-usage','--disable-gpu-watchdog',...GL]});
 const p=await b.newPage();p.on('console',m=>{if(!/GPU stall|GL Driver|swiftshader/i.test(m.text()))console.log('>',m.text())});p.on('pageerror',e=>console.log('ERR',e.message));
 await p.setViewport({width:w,height:h});await p.goto(url);await p.waitForFunction('window.ready',{timeout:600000});return[b,p]};
export const grab=async(p,f,q=.92)=>{const d=await p.evaluate(q=>document.querySelector('canvas').toDataURL('image/jpeg',q),q);fs.writeFileSync(f,Buffer.from(d.split(',')[1],'base64'))};
