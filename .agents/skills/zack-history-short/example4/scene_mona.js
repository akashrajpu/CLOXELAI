// Mona Lisa short: the reference scene. Copy to <project>/web/scene.js for a new video.
// KEEP: helpers, materials, post (AO, DOF, grade), cloth solver, animation helpers, window.frame().
// REPLACE per video: SETS (rooms), CHARACTERS (which baked people, clothes), CUT (shot starts from voice/words.json), SHOT[] (one fn per shot), window.DUR.
// Physics rules this file follows are in SKILL.md section 6.
import * as THREE from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {GTAOPass} from 'three/addons/postprocessing/GTAOPass.js';
import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {loadChar,tex} from './char.js';import * as T from './tex.js';
const Q=new URLSearchParams(location.search),W=+(Q.get('w')||1080),H=W*16/9;
const V=(x,y,z)=>new THREE.Vector3(x,y,z),M=THREE.MathUtils,PI=Math.PI;
const r=new THREE.WebGLRenderer({antialias:false,preserveDrawingBuffer:true});r.setSize(W,H);document.body.append(r.domElement);
r.shadowMap.enabled=true;r.shadowMap.type=THREE.PCFShadowMap;r.toneMapping=THREE.NoToneMapping;
const S=new THREE.Scene();S.background=new THREE.Color(0x050505);
S.environment=new THREE.PMREMGenerator(r).fromScene(new RoomEnvironment(),.04).texture;
const cam=new THREE.PerspectiveCamera(35,W/H,.05,60);
// ---------- helpers
const std=(o)=>new THREE.MeshStandardMaterial({roughness:.8,...o});
const add=(p,g,m,x=0,y=0,z=0,rx=0,ry=0,rz=0)=>{const a=new THREE.Mesh(g,m);a.position.set(x,y,z);a.rotation.set(rx,ry,rz);a.castShadow=a.receiveShadow=true;p.add(a);return a};
const box=(p,m,w,h,d,x,y,z,ry=0,b=.012)=>add(p,new RoundedBoxGeometry(w,h,d,2,Math.min(b,w/3,h/3,d/3)),m,x,y,z,0,ry);
const cyl=(p,m,a,b,h,x,y,z,n=24)=>add(p,new THREE.CylinderGeometry(a,b,h,n),m,x,y,z);
const plane=(p,m,w,h,x,y,z,rx=0,ry=0)=>{const a=add(p,new THREE.PlaneGeometry(w,h),m,x,y,z,rx,ry);a.castShadow=false;return a};
const lathe=(p,m,pts,x,y,z)=>add(p,new THREE.LatheGeometry(pts.map(a=>new THREE.Vector2(...a)),32),m,x,y,z);
const spot=(p,c,i,x,y,z,tx,ty,tz,ang=.6,pen=.7,sh=1,sz=2048)=>{const l=new THREE.SpotLight(c,i,0,ang,pen,2);l.position.set(x,y,z);l.target.position.set(tx,ty,tz);p.add(l,l.target);if(sh){l.castShadow=true;l.shadow.mapSize.set(sz,sz);l.shadow.bias=-.0003;l.shadow.normalBias=.012;l.shadow.radius=4;l.shadow.camera.near=.1;l.shadow.camera.far=14}return l};
const pt=(p,c,i,x,y,z,sh=0)=>{const l=new THREE.PointLight(c,i,0,2);l.position.set(x,y,z);p.add(l);if(sh){l.castShadow=true;l.shadow.mapSize.set(1024,1024);l.shadow.bias=-.002;l.shadow.normalBias=.02;l.shadow.radius=4;l.shadow.camera.near=.12}return l};
const gold=new THREE.MeshStandardMaterial({color:0xb98a3a,metalness:.75,roughness:.42}),iron=std({color:0x23211f,metalness:.7,roughness:.5}),brass=std({color:0xc79a4a,metalness:.9,roughness:.3});
const ml=await tex('monalisa.jpg');ml.wrapS=ml.wrapT=THREE.ClampToEdgeWrapping;
const woodD=T.wood([92,58,34],4),woodM=T.wood([130,84,48],5),weave=T.weave();
const mWood=std({map:woodD,roughness:.6}),mWood2=std({map:woodM,roughness:.6});
function frameOf(g,w,h,t,d,m){for(const[a,b,x,y]of[[w+2*t,t,0,h/2+t/2],[w+2*t,t,0,-h/2-t/2],[t,h,w/2+t/2,0],[t,h,-w/2-t/2,0]]){box(g,m,a,b,d,x,y,0,0,.01);}const i=t*.28;for(const[a,b,x,y]of[[w+i,i,0,h/2+i/2],[w+i,i,0,-h/2-i/2],[i,h,w/2+i/2,0],[i,h,-w/2-i/2,0]])box(g,m,a,b,d*1.35,x,y,0,0,.006)}
function mona(bare){const g=new THREE.Group();const w=.53,h=.766;const m=new THREE.MeshPhysicalMaterial({map:ml,roughness:.5,clearcoat:.25,clearcoatRoughness:.35,envMapIntensity:.5});
 box(g,mWood,w,h,.018,0,0,-.011);const p=plane(g,m,w,h,0,0,.0005);g.userData.p=p;if(!bare)frameOf(g,w,h,.085,.05,gold);return g}
const SETS={};const mk=n=>{const g=new THREE.Group();g.visible=false;S.add(g);SETS[n]=g;g.L={};return g};
function shell(g,w,d,h,wall,floor,ceil){plane(g,floor,w,d,0,0,0,-PI/2);plane(g,ceil||std({color:0x8a8070}),w,d,0,h,0,PI/2);plane(g,wall,w,h,0,h/2,-d/2);plane(g,wall,w,h,0,h/2,d/2,0,PI);plane(g,wall,d,h,-w/2,h/2,0,0,PI/2);plane(g,wall,d,h,w/2,h/2,0,0,-PI/2)}
function skirting(g,w,d,m,h=.14){box(g,m,w,h,.03,0,h/2,-d/2+.015);box(g,m,.03,h,d,-w/2+.015,h/2,0);box(g,m,.03,h,d,w/2-.015,h/2,0)}
function chair(g,m,x,z,ry){const c=new THREE.Group();c.position.set(x,0,z);c.rotation.y=ry;g.add(c);box(c,m,.42,.035,.4,0,.45,0);for(const[a,b]of[[-.18,-.17],[.18,-.17],[-.18,.17],[.18,.17]])cyl(c,m,.017,.013,.45,a,.225,b,10);for(const a of[-.18,.18])cyl(c,m,.016,.018,.5,a,.7,-.185,10);box(c,m,.38,.09,.018,0,.9,-.185);box(c,m,.38,.05,.018,0,.72,-.185);for(const y of[.2])box(c,m,.36,.02,.02,0,y,.17);return c}
function lamp(g,x,y,z){const l=new THREE.Group();l.position.set(x,y,z);g.add(l);lathe(l,brass,[[0,0],[.065,0],[.07,.012],[.03,.03],[.022,.06],[.05,.09],[.055,.12],[.035,.15],[.03,.165],[0,.165]],0,0,0);const gl=new THREE.MeshPhysicalMaterial({color:0xffe9c8,transparent:true,opacity:.22,roughness:.05,side:2,depthWrite:false});const c=lathe(l,gl,[[.03,.165],[.048,.21],[.045,.25],[.027,.31],[.025,.37]],0,0,0);c.castShadow=c.receiveShadow=false;const f=add(l,new THREE.SphereGeometry(.013,16,16),new THREE.MeshBasicMaterial({color:new THREE.Color(9,4.6,1.4)}),0,.215,0);f.scale.set(.8,2.1,.8);f.castShadow=false;l.flame=f;return l}
// ---------- trunk (front at +z), w along x
function trunk(){const g=new THREE.Group();const w=.98,h=.46,d=.62;const lm=std({map:T.wood([46,62,52],7),roughness:.55});const xm=lm.clone();
 box(g,lm,w,.02,d,0,.02,0);box(g,lm,w,h,.02,0,h/2,-d/2);for(const x of[-w/2,w/2])box(g,lm,.02,h,d,x,h/2,0);
 const X=[];const fr=box(g,xm,w,h,.02,0,h/2,d/2);X.push(fr);const lid=new THREE.Group();lid.position.set(0,h,0);g.add(lid);const lidm=add(lid,new THREE.CylinderGeometry(d/2,d/2,w,28,1,false,0,PI),xm,0,0,0,0,0,PI/2);lidm.scale.x=.42;X.push(lidm);
 const im=iron.clone();for(const x of[-.36,0,.36]){X.push(box(g,im,.045,h,.012,x,h/2,d/2+.013,0,.003));const b=add(lid,new THREE.CylinderGeometry(d/2+.007,d/2+.007,.045,28,1,true,0,PI),im,x,0,0,0,0,PI/2);b.scale.x=.42;X.push(b)}
 X.push(box(g,im,w+.02,.03,.014,0,h-.01,d/2+.012,0,.003));const bm=brass.clone();X.push(box(g,bm,.09,.11,.02,0,h-.04,d/2+.026,0,.01));
 for(const x of[-w/2,w/2])for(const z of[d/2])for(const y of[.04,h-.05])X.push(box(g,bm,.05,.06,.05,x,y,z,0,.008));
 const cloth=std({color:0x7a1f1c,roughness:.95,bumpMap:weave,bumpScale:1});const cg=new THREE.PlaneGeometry(w-.05,d-.05,40,30);const a=cg.attributes.position;for(let i=0;i<a.count;i++)a.setZ(i,.018*Math.sin(a.getX(i)*23+a.getY(i)*9)+.014*Math.sin(a.getY(i)*31-a.getX(i)*12));cg.computeVertexNormals();add(g,cg,cloth,0,.07,0,-PI/2);
 g.X=[...new Set(X.map(x=>x.material))];g.Xo=X;g.lid=lid;return g}
// ---------- BEDROOM 4.4 x 4.0 x 2.7
{const g=mk('bed');T.reseed(11);const wall=std({map:T.wallpaper('#8b8260','#6d6a48',[1.6,1]),roughness:.95}),fl=std({map:T.wood([104,70,44],7,[2,2]),roughness:.62});shell(g,4.4,4,2.7,wall,fl,std({map:T.plaster([170,158,134]),roughness:1}));skirting(g,4.4,4,mWood);
 // window back wall
 const wx=.95,wy=1.5;const sky=new THREE.MeshBasicMaterial({map:T.paris()});g.L.sky=sky;plane(g,sky,1.0,1.35,wx,wy,-1.985).receiveShadow=false;const fm=std({color:0xcfc4ac,roughness:.6});frameOf(Object.assign(new THREE.Group(),{}),1,1,.1,.1,fm);
 const wf=new THREE.Group();wf.position.set(wx,wy,-1.96);g.add(wf);frameOf(wf,1,1.35,.08,.06,fm);box(wf,fm,.04,1.35,.03,0,0,0);for(const y of[-.22,.22])box(wf,fm,1,.03,.025,0,y,0);box(g,fm,1.25,.04,.16,wx,wy-.78,-1.92);
 const cur=std({color:0x8c5a3c,roughness:1,side:2,bumpMap:weave,bumpScale:1});for(const s of[-1,1]){const cg=new THREE.PlaneGeometry(.42,1.75,40,10),a=cg.attributes.position;for(let i=0;i<a.count;i++)a.setZ(i,.035*Math.sin(a.getX(i)*62)*(1.1-.3*a.getY(i)));cg.computeVertexNormals();add(g,cg,cur,wx+s*.68,1.52,-1.86)}cyl(g,iron,.011,.011,1.9,wx,2.41,-1.86).rotation.z=PI/2;
 // iron bed left
 const bd=new THREE.Group();bd.position.set(-1.6,0,-.75);g.add(bd);const mat=std({map:T.plaster([214,204,184],null,.2),roughness:1,bumpMap:weave,bumpScale:.6});box(bd,mat,.95,.2,2.0,0,.48,0,0,.07);const bl=std({color:0x5c6b5a,roughness:1,bumpMap:weave,bumpScale:2});box(bd,bl,1.0,.16,1.35,0,.55,.35,0,.06);box(bd,mat,.7,.14,.4,0,.63,-.75,0,.065);
 for(const z of[-1.04,1.04]){const hh=z<0?1.15:.85;for(const x of[-.48,.48]){cyl(bd,iron,.018,.018,hh,x,hh/2,z,12);add(bd,new THREE.SphereGeometry(.03,16,12),brass,x,hh+.02,z)}cyl(bd,iron,.014,.014,.96,0,hh-.06,z,12).rotation.z=PI/2;cyl(bd,iron,.01,.01,.96,0,hh-.4,z,12).rotation.z=PI/2;for(let i=-3;i<=3;i++)cyl(bd,iron,.008,.008,.34,i*.12,hh-.23,z,8)}
 for(const x of[-.48,.48])box(bd,iron,.03,.05,2.06,x,.36,0);
 // table centre right + lamp + painting
 const tb=new THREE.Group();tb.position.set(.55,0,-1.15);g.add(tb);g.L.table=tb;box(tb,mWood2,1.15,.045,.62,0,.74,0);box(tb,mWood2,1.03,.1,.5,0,.67,0);for(const[a,b]of[[-.5,-.24],[.5,-.24],[-.5,.24],[.5,.24]])box(tb,mWood2,.055,.7,.055,a,.35,b);
 g.L.lamp=lamp(g,.98,.763,-1.0);const ceramic=new THREE.MeshPhysicalMaterial({color:0xd8d0c0,roughness:.25,clearcoat:.6});lathe(g,ceramic,[[0,0],[.035,0],[.042,.08],[.038,.085],[.034,.01],[0,.01]],.12,.763,-.98);
 const gls=new THREE.MeshPhysicalMaterial({color:0x2c4a2c,roughness:.1,clearcoat:1});lathe(g,gls,[[0,0],[.037,0],[.038,.17],[.014,.23],[.014,.29],[0,.29]],.06,.763,-1.2);
 const mp=mona(false);mp.position.set(.55,1.232,-1.3);mp.rotation.x=-.09;g.add(mp);g.L.mona=mp;
 chair(g,mWood,-.35,-.35,PI*.0);g.L.chair=g.children.at(-1);
 // trunk
 const tr=trunk();tr.position.set(1.35,0,.25);tr.rotation.y=-.5;g.add(tr);g.L.trunk=tr;const tm=mona(true);tm.rotation.set(-PI/2,0,PI/2);tm.position.set(0,.13,0);tr.add(tm);g.L.tm=tm;
 // rug
 const rug=plane(g,std({map:T.wallpaper('#6a2a22','#b08a4a',[1,1]),roughness:1}),1.7,1.1,-.1,.006,.25,-PI/2);
 // door right wall, hooks, washstand, stove, calendar, shelf
 const dr=new THREE.Group();dr.position.set(2.18,0,-.95);dr.rotation.y=-PI/2;g.add(dr);const dm=std({map:T.wood([84,66,46],4),roughness:.7});box(dr,dm,.86,2.05,.05,0,1.025,0);for(const y of[.5,1.45])for(const x of[-.2,.2])box(dr,dm,.3,.72,.02,x,y,.03);frameOf(Object.assign(dr,{}),.86,2.05,.0001,.01,dm);for(const x of[-.48,.48])box(dr,mWood,.1,2.14,.08,x,1.07,.01);box(dr,mWood,1.06,.1,.08,0,2.1,.01);add(dr,new THREE.SphereGeometry(.028,20,16),brass,.34,1.02,.07);
 const cal=[1911,1912,1913].map(y=>{const p=plane(g,std({map:T.calendar(y),roughness:.9}),.34,.45,-.17,1.72,-1.985);p.visible=false;return p});cal[0].visible=true;g.L.cal=cal;
 const sh=box(g,mWood,.9,.03,.2,-1.55,1.75,-1.88);for(let i=0;i<9;i++)box(g,std({color:[0x6b2a20,0x2d3c4c,0x5a4a28,0x2a3a2a][i%4]}),.035+.012*(i%3),.2+.02*(i%4),.14,-1.9+i*.055,1.87,-1.88,0,.004);lathe(g,ceramic,[[0,0],[.06,0],[.085,.08],[.05,.17],[.06,.2],[0,.2]],-1.25,1.765,-1.88);
 for(let i=0;i<3;i++){const pp=plane(g,std({map:T.landscape(i)}),.26,.2,-.55+i*-.36,1.45+.06*(i%2),-1.985);frameOf(pp,.26,.2,.02,.02,mWood)}
 // stove
 const st=new THREE.Group();st.position.set(1.85,0,-1.62);
 // left wall coat hooks w/ smock
 box(g,mWood,.04,.1,1.0,-2.17,1.75,1.0);
 const key=spot(g,0xffb468,14,.98,1.15,-.86,-.2,.9,.2,1.25,.9,1);g.L.lampS=key;g.L.lampP=pt(g,0xffa550,2.2,.98,1.05,-1.0,0);
 g.L.win=spot(g,0xbcd2ff,0,wx+1.6,3.2,-4.6,-.2,.2,.4,.34,.35,1);plane(g,new THREE.MeshBasicMaterial({visible:false}),1,1,0,0,0);
 g.L.fill=spot(g,0x7f9cd8,5,-1.2,2.3,1.9,.3,.8,-.8,1.1,1,0);g.L.rim=pt(g,0x88a8ff,.7,1.6,2.0,-1.5);
 g.env=.16}
// back wall blocks window sun: make wall non-shadow-casting (planes don't cast) – fine
// ---------- GALLERY
{const g=mk('gal');T.reseed(21);const wall=std({map:T.plaster([122,38,32],[5,3],.35),roughness:.9}),fl=std({map:T.parquet([2.2,6]),roughness:.3,envMapIntensity:1.2});shell(g,6,18,5,wall,fl,std({color:0xcdbfa0}));for(const x of[-2.97,2.97]){box(g,mWood,.05,.9,18,x,.45,0);box(g,gold,.07,.05,18,x,.93,0);box(g,gold,.16,.14,18,x,4.75,0)}
 for(const s of[-1,1])for(let i=0;i<7;i++){const h=i%2?1.35:1.0,w=i%2?1.0:1.5;const f=new THREE.Group();f.position.set(s*2.95,2.15,-7.4+i*2.35);f.rotation.y=-s*PI/2;g.add(f);plane(f,std({map:T.landscape(i+(s>0?3:0)),roughness:.4}),w,h,0,0,.01);frameOf(f,w,h,.13,.09,gold);if(i%2===0){const f2=new THREE.Group();f2.position.set(s*2.95,3.6,-7.4+i*2.35);f2.rotation.y=-s*PI/2;g.add(f2);plane(f2,std({map:T.landscape(i+1)}),.8,.6,0,0,.01);frameOf(f2,.8,.6,.09,.07,gold)}}
 // end doorway glow
 box(g,gold,2.3,.14,.12,0,3.1,-8.93);for(const x of[-1.08,1.08])box(g,gold,.14,3.1,.12,x,1.55,-8.93);plane(g,new THREE.MeshBasicMaterial({map:T.paris(),color:0xd8d8d8}),2.0,3.0,0,1.5,-8.95);
 for(let i=0;i<5;i++){const sk=plane(g,new THREE.MeshBasicMaterial({color:new THREE.Color(1.5,1.6,1.75)}),2.2,2.2,0,4.98,-7+i*3.4,PI/2);}
 const bn=new THREE.Group();bn.position.set(1.5,0,-4.5);g.add(bn);box(bn,std({color:0x5a1418,roughness:.8}),.55,.14,1.6,0,.46,0,0,.06);for(const z of[-.65,.65])for(const x of[-.2,.2])cyl(bn,gold,.03,.02,.4,x,.2,z);
 g.L.key=spot(g,0xeaf2ff,130,1.6,4.8,5.5,0,1,.5,.75,.9,1);g.L.k2=spot(g,0xfff0dc,90,-1.5,4.8,-3,0,0,-1,.95,1,1,1024);g.L.rim=spot(g,0xbcd0ff,90,.4,4.6,-5.5,0,1.2,1,.6,1,0);g.L.fill=pt(g,0xffd8b8,5,-1.8,1.6,5);g.env=.42}
// ---------- EMPTY WALL
{const g=mk('emp');T.reseed(31);const wall=std({map:T.plaster([128,42,34],[1,1],.3),roughness:.9});shell(g,8,7,4.2,wall,std({map:T.parquet([3,3]),roughness:.35}));box(g,mWood,8,.9,.05,0,.45,-3.47);box(g,gold,8,.05,.08,0,.93,-3.46);
 const pale=plane(g,std({color:0x9a4a3c,transparent:true,opacity:.5}),.74,.97,0,1.95,-3.492);for(const[x,y]of[[-.22,2.28],[.22,2.28],[-.22,1.66],[.22,1.66]]){const n=cyl(g,iron,.011,.011,.07,x,y,-3.46,12);n.rotation.x=PI/2;add(g,new THREE.SphereGeometry(.018,14,10),brass,x,y,-3.425)}
 for(const s of[-1,1]){const f=new THREE.Group();f.position.set(s*1.45,2.0,-3.45);g.add(f);plane(f,std({map:T.landscape(s+2),roughness:.4}),.95,1.2,0,0,.01);frameOf(f,.95,1.2,.13,.09,gold)}
 const lb=plane(g,std({map:T.cv(512,128,(c,w,h)=>{c.fillStyle='#c9a75a';c.fillRect(0,0,w,h);c.fillStyle='#22160a';c.textAlign='center';c.font='bold 44px Georgia,serif';c.fillText('LA JOCONDE',256,56);c.font='italic 32px Georgia,serif';c.fillText('Léonard de Vinci',256,100)}),metalness:.3,roughness:.5}),.34,.085,0,1.33,-3.485);
 g.L.s=spot(g,0xfff0d8,60,0,4.1,-.9,0,1.8,-3.5,.5,.75,1);g.L.b=spot(g,0xc8d8ff,55,0,4,3.4,0,1.2,-1,.8,1,0);g.L.f=pt(g,0xffc890,3,-2.5,2.4,-1.5);g.env=.25}
// ---------- OFFICE
{const g=mk('off');T.reseed(41);const wall=std({map:T.wallpaper('#34483c','#8a7a44',[1.6,1]),roughness:.9});shell(g,5,4.6,2.9,wall,std({map:T.parquet([1.6,1.5]),roughness:.4}),std({color:0xb8a888}));skirting(g,5,4.6,mWood,.2);box(g,mWood,5,.06,.05,0,1.0,-2.28);
 for(const[x,y,w,h,i]of[[-1.7,1.85,.8,.6,0],[-.75,2.05,.5,.65,1],[1.75,1.9,.75,.95,2]]){const f=new THREE.Group();f.position.set(x,y,-2.27);g.add(f);plane(f,std({map:T.landscape(i),roughness:.4}),w,h,0,0,.01);frameOf(f,w,h,.07,.06,gold)}
 const dk=new THREE.Group();dk.position.set(0,0,-.95);g.add(dk);box(dk,mWood,1.7,.05,.75,0,.76,0);for(const x of[-.6,.6])box(dk,mWood,.42,.72,.66,x,.37,0);box(dk,std({color:0x2c4a34,roughness:.9}),1.3,.006,.5,0,.789,0);
 const m=mona(false);m.position.set(0,1.258,-1.12);m.rotation.x=-.12;g.add(m);g.L.mona=m;box(g,mWood2,.03,.75,.03,0,1.12,-1.27).rotation.x=.22;
 // candlestick phone
 const ph=new THREE.Group();ph.position.set(-.66,.787,-.75);g.add(ph);lathe(ph,iron,[[0,0],[.07,0],[.07,.02],[.02,.04],[.016,.24],[.03,.26],[0,.28]],0,0,0);const hr=add(ph,new THREE.CylinderGeometry(.034,.016,.06,20),brass,0,.28,.035,PI/2);add(ph,new THREE.CylinderGeometry(.022,.028,.14,20),iron,.055,.18,0);
 const bk=box(g,mWood,1.0,2.2,.3,2.3,1.1,-.6,-PI/2);for(let s=0;s<4;s++)for(let i=0;i<13;i++)box(g,std({color:[0x6b2a20,0x2d3c4c,0x5a4a28,0x2a3a2a,0x3c2438][(i*7+s*3)%5]}),.13,.28+.03*((i*5)%4),.05,2.1,.55+s*.48,-1.02+i*.07,0,.004);
 g.L.lamp=lamp(g,.68,.787,-.8);g.L.key=spot(g,0xffd9a8,34,-1.8,2.6,1.2,0,1.2,-.5,.8,.9,1);g.L.l=pt(g,0xffa858,2.2,.68,1.12,-.8);g.L.rim=spot(g,0x9fc0ff,30,1.9,2.6,-2.0,0,1.3,0,.9,1,0);g.L.fill=pt(g,0xffe0c0,1.6,.8,1.7,2);g.env=.22}
// ---------- CELL
{const g=mk('cel');T.reseed(51);const st=std({map:T.stone([1.2,1]),roughness:.95});st.bumpMap=st.map;st.bumpScale=3;shell(g,2.8,3.4,2.8,st,std({map:T.stone([1,1.2]),color:0x9a948a,roughness:.8}),std({color:0x3a3834}));
 box(g,mWood,1.9,.06,.48,0,.45,-1.42);for(const x of[-.8,.8])box(g,iron,.04,.45,.4,x,.22,-1.42);const wy=2.1;plane(g,new THREE.MeshBasicMaterial({color:new THREE.Color(1.8,2.0,2.4)}),.7,.55,.55,wy,-1.688).receiveShadow=false;for(let i=0;i<5;i++)cyl(g,iron,.016,.016,.6,.55-.28+i*.14,wy,-1.66,12);for(const[a,b,x,y]of[[.9,.1,.55,wy+.32],[.9,.1,.55,wy-.32],[.1,.6,.15,wy],[.1,.6,.95,wy]])box(g,std({map:T.stone(),color:0x8a857c}),a,b,.14,x,y,-1.66);
 lathe(g,std({color:0x6a6460,metalness:.4}),[[0,0],[.11,0],[.14,.26],[.13,.26],[.1,.02],[0,.02]],-1.1,0,-1.2);
 // beam
 const bg=new THREE.CylinderGeometry(.3,.75,3.4,4,1,true);const bm=new THREE.MeshBasicMaterial({color:0xaac4ff,transparent:true,opacity:.03,blending:2,depthWrite:false,side:2});const b=add(g,bg,bm,.28,1.15,-.55);b.castShadow=b.receiveShadow=false;b.rotation.set(-.78,PI/4*0,.22);
 g.L.key=spot(g,0xc4d8ff,60,1.2,3.6,.9,0,.95,-1.2,.42,.6,1);g.L.rim=spot(g,0xa8c8ff,30,.9,2.6,-1.6,-.1,.9,-.9,.8,.9,0);g.L.fill=pt(g,0xffb070,.7,-1.1,1.1,.9);g.env=.12}
// ---------- CHARACTERS
const gy=(top,bot)=>({male_casualsuit01:{top,bot,y:.95}}),cc={male_casualsuit01:0xffffff};
const smH=T.gown('#e6e1d4','#b8ae98','96,84,60'),smC=T.gown('#1b2440','#c89a42','4,5,12'),smP=T.gown('#4a3a30','','12,8,6'),smQ=T.gown('#3c4238','','10,10,8');
const C={};
const hO={hair:0x1c120b,cloth:weave,cloth_col:cc,gray:gy(0xd9ccb0,0x4c3a2a)};
C.hero=await loadChar('hero',{...hO});C.heroS=await loadChar('hero',{...hO,smock:1,smockTex:smH});
const cO=h=>({hair:h,cloth:weave,smock:1,smockTex:smC,cloth_col:cc,gray:gy(0x1b2440,0x141a2c)});
C.c1=await loadChar('cop1',cO(0x2c1e14));C.c2=await loadChar('cop2',cO(0x3c2614));C.deal=await loadChar('dealer',{hair:0x8c8781,eye:'brownlight_eye.png'});
C.x1=await loadChar('cop2',{...cO(0x4a3018),smockTex:smP,gray:gy(0x4a3a30,0x2a221c)});C.x2=await loadChar('dealer',{hair:0x77726c});C.x3=await loadChar('hero',{...hO,smock:1,smockTex:smQ,hair:0x3a2412});
const kepiM=std({color:0x18203a,roughness:.85}),vis=new THREE.MeshPhysicalMaterial({color:0x080808,roughness:.2,clearcoat:1,side:2});
function kepi(c){const g=new THREE.Group();const hd=c.H.head;lathe(g,kepiM,[[.107,-.005],[.108,.03],[.103,.085],[.098,.09],[0,.088]],0,0,0);const b=lathe(g,std({color:0xa8201c}),[[.109,.0],[.110,.022]],0,0,0);const vg=new THREE.RingGeometry(.1,.168,30,4,-PI*.82,PI*.64);const a=vg.attributes.position;for(let i=0;i<a.count;i++){const x=a.getX(i),y=a.getY(i),R=Math.hypot(x,y);a.setXYZ(i,x,-(R-.1)*.55,-y)}vg.computeVertexNormals();add(g,vg,vis);add(g,new THREE.SphereGeometry(.013,14,10),brass,0,.05,.107);
 g.scale.set(.93,1,1.14);const top=c.meta.height;c.attach('head',g,0,top-hd.y-.065,-hd.z+.018);g.rotation.x=-.05;return g}
kepi(C.c1);kepi(C.c2);
const hat=(()=>{const g=new THREE.Group();const m=std({color:0x3a2c22,roughness:.95});lathe(g,m,[[0,.12],[.07,.118],[.092,.09],[.098,0],[.15,-.004],[.152,.004],[.1,.008]],0,0,0);return g})();
for(const k in C){S.add(C[k].root);C[k].root.visible=false}
// smock painting bulge
const mS=mona(true);S.add(mS);mS.visible=false;
// ---- cloth: position-based dynamics (gravity, walk inertia, stretch+shear+bend constraints, board collision, clamp under the arm)
const NX=30,NY=52,CW=.64,CH=1.02,clG=new THREE.PlaneGeometry(CW,CH,NX,NY);const clMt=std({color:0xe4dece,roughness:.96,side:2});const clM=add(mS,clG,clMt);clM.frustumCulled=false;
const clB=add(mS,new THREE.PlaneGeometry(.57,.80,1,1),clMt,0,-.0,-.030);const clT=add(mS,new RoundedBoxGeometry(.57,.012,.05,2,.005),clMt,0,.392,-.008);
const cloth={n:(NX+1)*(NY+1),t:-1,
 init(){const n=this.n;this.x=new Float32Array(n*3);for(let j=0;j<=NY;j++)for(let i=0;i<=NX;i++){const k=(j*(NX+1)+i)*3;this.x[k]=(i/NX-.5)*CW;this.x[k+1]=.398-j/NY*CH;this.x[k+2]=.016+.006*Math.sin(i*.9)+.004*Math.sin(j*.5+i)}this.p=this.x.slice();this.C=[];const id=(i,j)=>j*(NX+1)+i,dx=CW/NX,dy=CH/NY,dg=Math.hypot(dx,dy);for(let j=0;j<=NY;j++)for(let i=0;i<=NX;i++){if(i<NX)this.C.push([id(i,j),id(i+1,j),dx*.97,1]);if(j<NY)this.C.push([id(i,j),id(i,j+1),dy,1]);if(i<NX&&j<NY){this.C.push([id(i,j),id(i+1,j+1),dg,.5],[id(i+1,j),id(i,j+1),dg,.5])}if(i<NX-1)this.C.push([id(i,j),id(i+2,j),2*dx,.12]);if(j<NY-1)this.C.push([id(i,j),id(i,j+2),2*dy,.12])}this.step=0},
 pin(i,j,T){ // clamped by arm/hand at the back; front edge lets go one pleat at a time from 3.55 s
  const u=i/NX;if(j===0)return u>.80||T<3.5+u*1.15;const X=(u-.5)*CW,Y=.398-j/NY*CH;return X>.165&&X<.235&&Y<.40&&Y>-.13},
 sub(T,dt,ph){const{x,p,n}=this;const ay=-9.8-1.6*Math.cos(ph*2),ax=1.1*Math.sin(ph*2+.6),az=.9*Math.sin(ph);const dm=.985;
  for(let j=0;j<=NY;j++)for(let i=0;i<=NX;i++){const k=(j*(NX+1)+i)*3;if(this.pin(i,j,T)){p[k]=x[k];p[k+1]=x[k+1];p[k+2]=x[k+2];continue}const pl=j<2&&i<NX*.7&&T>3.4&&T<5?7*Math.max(0,1-Math.abs(T-(3.6+i/NX*1.15))*4):0;const vx=(x[k]-p[k])*dm,vy=(x[k+1]-p[k+1])*dm,vz=(x[k+2]-p[k+2])*dm;p[k]=x[k];p[k+1]=x[k+1];p[k+2]=x[k+2];x[k]+=vx+ax*dt*dt;x[k+1]+=vy+ay*dt*dt;x[k+2]+=vz+(az+pl*2.2)*dt*dt}
  for(let it=0;it<14;it++){for(const[a,b,L,st]of this.C){const A=a*3,B=b*3,dx=x[B]-x[A],dy=x[B+1]-x[A+1],dz=x[B+2]-x[A+2],d=Math.sqrt(dx*dx+dy*dy+dz*dz)||1e-6;if(st<.2&&d>L)continue;const ia=a%(NX+1),ib=b%(NX+1);const pa=this.pin(ia,(a-ia)/(NX+1),T),pb=this.pin(ib,(b-ib)/(NX+1),T);if(pa&&pb)continue;const c=(d-L)/d*st,wa=pa?0:pb?1:.5,wb=pb?0:pa?1:.5;x[A]+=dx*c*wa;x[A+1]+=dy*c*wa;x[A+2]+=dz*c*wa;x[B]-=dx*c*wb;x[B+1]-=dy*c*wb;x[B+2]-=dz*c*wb}
   for(let i=0;i<n;i++){const k=i*3;if(Math.abs(x[k])<.285&&x[k+1]>-.40&&x[k+1]<.41){if(x[k+2]<.013){x[k+2]=.013;p[k]+=(x[k]-p[k])*.12;p[k+1]+=(x[k+1]-p[k+1])*.12}}else if(x[k+2]<-.03)x[k+2]=-.03;
   const ax=x[k]-.195,az=x[k+2]-.128,q=ax*ax+az*az;if(x[k+1]>-.16&&x[k+1]<.42&&q<.0040){const r=Math.sqrt(q)||1e-5,m=.0633/r;x[k]=.195+ax*m;x[k+2]=.128+az*m}}}},
 to(T,ph){const want=Math.round((T+.8)*240);if(!this.x||want<this.step)this.init();const w=2*PI*.92/1.2;while(this.step<want){const tt=this.step/240-.8;this.sub(tt,1/240,tt*w);this.step++}clG.attributes.position.array.set(this.x);clG.attributes.position.needsUpdate=true;clG.computeVertexNormals()}};
// ---------- post
const rt=new THREE.WebGLRenderTarget(W,H,{type:THREE.HalfFloatType,samples:4});const comp=new EffectComposer(r,rt);comp.setPixelRatio(1);comp.setSize(W,H);
comp.addPass(new RenderPass(S,cam));const ao=new GTAOPass(S,cam,W,H);ao.updateGtaoMaterial({radius:.22,distanceExponent:1.2,thickness:.6,scale:1.15,samples:10});ao.updatePdMaterial({lumaPhi:10,depthPhi:2,normalPhi:3,radius:5,radiusExponent:1.5,rings:2,samples:10});ao.blendIntensity=.9;if(Q.get('ao')!=='0')comp.addPass(ao);
const depth=new THREE.WebGLRenderTarget(W/2,H/2,{type:THREE.HalfFloatType});depth.depthTexture=new THREE.DepthTexture(W/2,H/2,THREE.FloatType);
const fin=new ShaderPass({uniforms:{tDiffuse:{value:null},tD:{value:null},near:{value:.05},far:{value:60},foc:{value:2},ap:{value:1},res:{value:new THREE.Vector2(W,H)},t:{value:0},exp:{value:1},fade:{value:1},warm:{value:0}},vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:`varying vec2 u;uniform sampler2D tDiffuse,tD;uniform float near,far,foc,ap,t,exp,fade,warm;uniform vec2 res;
float z(vec2 p){float d=texture2D(tD,p).x;return near*far/(far-d*(far-near));}
float coc(float d){return clamp(abs(d-foc)/d*ap*14.,0.,11.);}
vec3 aces(vec3 x){mat3 a=mat3(.59719,.076,.0284,.35458,.90834,.13383,.04823,.01566,.83777),b=mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602);vec3 v=a*x;v=(v*(v+.0245786)-.000090537)/(v*(.983729*v+.4329510)+.238081);return clamp(b*v,0.,1.);}
float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
void main(){float d0=z(u),c0=coc(d0);vec3 s=texture2D(tDiffuse,u).rgb;float w=1.;vec3 gl=vec3(0.);float k=res.x/1080.;
 for(int i=1;i<34;i++){float f=float(i),a=f*2.39996,R=sqrt(f/34.);vec2 o=vec2(cos(a),sin(a))*R*11.*k/res;vec2 p=u+o;float d=z(p),c=coc(d);if(d>d0)c=min(c,c0*1.5);float m=smoothstep(R*11.-1.5,R*11.+1.5,max(c,d<d0-.05?c:c0)*step(R*11.-1.5,max(c,c0)));vec3 q=min(texture2D(tDiffuse,p).rgb,vec3(6.));s+=q*m;w+=m;}
 s/=w;for(int i=0;i<14;i++){float f=float(i)+.5,a=f*2.39996,R=sqrt(f/14.)*64.;vec3 q=texture2D(tDiffuse,u+vec2(cos(a),sin(a))*R*k/res).rgb;gl+=min(max(q-.9,0.),3.)*(1.-R/80.);}
 s+=gl/14.*.5;s*=exp*1.25;s=mix(s,s*vec3(1.08,1.,.88),warm);s=aces(s);s=pow(s,vec3(1./2.2));float l=dot(s,vec3(.3,.59,.11));s=mix(vec3(l),s,1.08);s=mix(s,s*s*(3.-2.*s),.28);s+=vec3(-.006,.0,.012)*(1.-l);
 vec2 q=u-.5;s*=1.-dot(q,q)*.75;s+=(h(u*res+fract(t*7.13)*91.)-.5)*.026;gl_FragColor=vec4(s*fade,1.);}`});
comp.addPass(fin);fin.uniforms.tD.value=depth.depthTexture;
// ---------- animation helpers
const sm=(a,b,t)=>{t=M.clamp((t-a)/(b-a),0,1);return t*t*(3-2*t)},mix=M.lerp,L3=(a,b,k)=>a.map((v,i)=>mix(v,b[i],k));
const n1=(t,s=0)=>Math.sin(t*1.3+s)*.5+Math.sin(t*2.17+s*2.1)*.3+Math.sin(t*.71+s*.7)*.4;
const blink=(t,s=0)=>{const p=((t+s)%3.1);return Math.max(0,1-Math.abs(p-.1)/.085)};
function on(k,x,z,ry){const c=C[k];c.root.visible=true;c.root.position.set(x,0,z);c.root.rotation.y=ry;c.reset();c.root.updateMatrixWorld(true);return c}
function stand(c,t,o={}){const b=Math.sin(t*1.9+(o.s||0))*.006;c.hip(-.012,0,o.sh||0);c.rot('spine03',b*1.5+(o.lean||0),o.tw||0,0);c.rot('spine01',b,o.tw2||0,0);
 c.leg('L',[.1,.075,o.fl||.02]);c.leg('R',[-.11,.075,o.fr||-.03]);const a=o.arms||{};
 if(a.L!==0)c.arm('L',a.L||[.245+.004*Math.sin(t*1.1),.865,.035+.006*Math.sin(t*.9)],a.Lp,a.Lh);if(a.R!==0)c.arm('R',a.R||[-.245,.865,.03+.006*Math.sin(t*.8+1)],a.Rp,a.Rh);const br=.03*Math.sin(t*1.7+(o.s||0));c.fist('L',(o.fL??.42)+br,a.Lf);c.fist('R',(o.fR??.46)-br,a.Rf)}
const FOLD={L:[.115,.955,.215],Lp:[.8,-.5,-.35],Lh:{F:[-.95,-.28,.06],P:[0,-.1,-1]},R:[-.125,.95,.175],Rp:[-.8,-.5,-.35],Rh:{F:[.95,-.22,.05],P:[0,-.1,-1]}};
function head(c,t,x=0,y=0,z=0,s=0){const a=n1(t*.8,s)*.018,b=n1(t*.7,s+3)*.022;c.rot('neck02',x*.4+a*.5,y*.4,z*.5);c.rot('head',x*.6+a,y*.6+b,z*.5)}
function sit(c,t,o={}){c.hip(-.46,0);c.rot('spine05',o.lean||0,0,0);c.rot('spine03',(o.lean||0)*.8+Math.sin(t*1.8)*.008,o.tw||0,0);c.rot('spine01',(o.lean||0)*.5,0,0);c.leg('L',[.13,.075,o.fl||.42],[.15,.2,1]);c.leg('R',[-.14,.075,o.fr||.36],[-.15,.2,1]);c.arm('L',o.L||[.15,.615,.30],o.Lp,o.Lh||{F:[-.12,-.22,1],P:[-.12,-1,-.2]});c.arm('R',o.R||[-.15,.615,.28],o.Rp,o.Rh||{F:[.12,-.22,1],P:[.12,-1,-.2]});c.fist('L',o.f??.3,o.Lf);c.fist('R',o.f??.34,o.Rf)}
function walk(c,ph,o={}){const st=o.st||.36,y0=.075;c.hip(-.03+.018*Math.cos(ph*2),0,.016*Math.sin(ph));const tw=.1*Math.cos(ph);c.rot('spine03',.03+(o.lean||0),tw*.8,0);c.rot('root',0,-tw*.6,0);
 for(const[s,x,p]of[['L',.085,ph],['R',-.085,ph+PI]]){const u=((p/(2*PI))%1+1)%1;let z,y=y0,f=0;if(u<.6){z=mix(st,-st,u/.6);f=u<.1?mix(-.3,0,u/.1):u>.42?mix(0,.6,(u-.42)/.18):0;if(u>.42)y+=mix(0,.07,(u-.42)/.18)}else{const k=(u-.6)/.4;z=mix(-st,st,k*k*(3-2*k));y+=.07*(1-k)+.09*Math.sin(k*PI);f=mix(.6,-.3,k)}c.leg(s,[x,y,z],[x*.5,0,1],f);
  if(!(o.keep||'').includes(s)){const a=s==='L'?1:-1,A=.36*(o.sw??1),th=-A*Math.cos(p-.15),el=.30+.20*Math.max(0,-Math.cos(p-.5)),wl=.16*Math.sin(p-.9);const S=c.wp(c.B['upperarm01.'+s]),la=.27,lb=.245;const E=V(a*.045,-Math.cos(th)*la,Math.sin(th)*la),W=E.clone().add(V(a*.005,-Math.cos(th+el)*lb,Math.sin(th+el)*lb));
   const fa=th+el+wl;c.arm(s,S.clone().add(W).toArray(),[a*.25,-.2,-1],{F:[-a*.05,-Math.cos(fa),Math.sin(fa)],P:[-a,0,-.3]});c.fist(s,.5+.08*Math.sin(p))}}}
const view=(p,tg,fov,foc,ap=1,ex=1,wm=0)=>{cam.position.set(...p);cam.fov=fov;cam.up.set(0,1,0);cam.lookAt(...tg);cam.updateProjectionMatrix();cam.updateMatrixWorld();const f=foc?V(...foc).sub(cam.position).dot(cam.getWorldDirection(V(0,0,0))):V(...tg).distanceTo(cam.position);fin.uniforms.foc.value=f;fin.uniforms.ap.value=ap;fin.uniforms.exp.value=ex;fin.uniforms.warm.value=wm};
const drift=(p,t,k=.012)=>[p[0]+n1(t*.5,1)*k,p[1]+n1(t*.6,4)*k,p[2]];
function set(n){for(const k in SETS)SETS[k].visible=k===n;S.environmentIntensity=SETS[n].env;return SETS[n].L}
const smile={'eyebrows-left-inner-up':.45,'eyebrows-right-inner-up':.45,'mouth-corner-puller':.6,'eye-left-slit':.2,'eye-right-slit':.2},worry={'eyebrows-left-inner-up':1,'eyebrows-right-inner-up':1,'mouth-compression':.5,'eye-left-opened-up':.35,'eye-right-opened-up':.35},stern={'eyebrows-left-down':.9,'eyebrows-right-down':.9,'mouth-compression':.35},sad={'eyebrows-left-inner-up':1,'eyebrows-right-inner-up':1,'mouth-depression':.6};
const fx=(c,e,k,b)=>{const o={};for(const i in e)o[i]=e[i]*k;o['eye-left-closure']=Math.max(o['eye-left-closure']||0,b);o['eye-right-closure']=Math.max(o['eye-right-closure']||0,b);return o};
const face=(c,e,k,b,e2,k2)=>{const o=fx(c,e,k,b);if(e2)for(const i in e2)o[i]=Math.max(o[i]||0,e2[i]*k2);c.face(o)};
function bedroom(mode,t){const L=set('bed');const fl=1+.05*Math.sin(t*11)+.04*Math.sin(t*17.3+1);const N=mode==='night';L.mona.visible=N;L.lamp.flame.visible=N;L.lampS.intensity=N?13*fl:0;L.lampP.intensity=N?1.3*fl:0;L.win.intensity=N?0:420;L.win.color.set(0xffe2b8);L.sky.color.set(N?0x0c1830:0xffffff);L.fill.intensity=N?4:16;L.fill.color.set(N?0x6f90d8:0xffe8d0);L.rim.intensity=N?.8:1.2;SETS.bed.env=N?.1:.36;S.environmentIntensity=SETS.bed.env;
 L.cal.forEach((c,i)=>c.visible=i===0);for(const m of L.trunk.X){if(m.transparent){m.transparent=false;m.needsUpdate=true}m.opacity=1;m.depthWrite=true}L.trunk.Xo.forEach(o=>{o.visible=true;o.castShadow=true});L.tm.visible=false;L.chair.position.set(-.35,0,-.35);L.chair.rotation.y=0;return L}
// ---------- shots
const CUT=[0,5.32,11.4,13.9,15.78,17.44,19.64,22.2,24.7,26.5,28.38,33.42,34.95,36.6];
const SHOT=[
 (t)=>{const L=bedroom('night',t);const k=sm(1.1,4.7,t);L.chair.position.set(.42,0,.02);L.chair.rotation.y=PI;const c=on('hero',.42,-.02,PI);sit(c,t,{lean:.1});head(c,t,-.04,.06-.12*sm(3.6,4.8,t),0);face(c,smile,.6,blink(t));
  const p=L3([.55,1.36,-.62],[1.45,1.72,1.85],k);const tg=L3([.55,1.335,-1.3],[-.08,.93,-.78],k*k);view(drift(p,t),tg,mix(34,60,k),L3([.55,1.3,-1.3],[.5,1.2,-.8],k),mix(.5,.3,k),mix(1.15,1.45,k),.15)},
 (t)=>{const L=set('gal');const u=t-5.32;const sp=.92,z=-3.6+u*sp;const c=on('heroS',0,z,0);const ph=u*sp/1.2*2*PI;walk(c,ph,{keep:'L'});const ck=sm(8.9,10.2,t);
  // painting held under left arm, inside smock
  const bob=c.wp(c.B.spine04).y-c.H.spine04.y;c.arm('L',[.322,.965+bob,.005],[1,.15,-.12],{F:[-.16,-1,.16],P:[-1,.12,0]});c.fist('L',.2,{f:{2:.1,3:.12,4:.14,5:.16},close:.35,thumb:.12});head(c,t,.02,.42*Math.sin(u*1.25+.4)*(1-ck)+.1*ck,0);c.gaze(.35*Math.sin(u*2.1),0);face(c,worry,.5+.3*ck,blink(t,.6));
  mS.visible=true;const w=c.wp(c.B.spine04);c.root.updateMatrixWorld(true);cloth.to(t-5.32,ph);mS.scale.setScalar(.85);mS.position.copy(V(.232,.868+bob,.17).applyMatrix4(c.root.matrixWorld));mS.rotation.set(0,PI/2-.04,.0);
  const p=L3([-.6,1.25,z+2.7],[1.75,1.2,z+1.35],ck),tg=L3([0,1.08,z],[.1,1.06,z+.06],ck);view(drift(p,t,.02),tg,mix(44,44,ck),L3([0,1.5,z+.1],[.3,1.0,z+.1],ck),.5,.95)},
 (t)=>{const L=set('emp');const u=t-11.4,k=sm(0,2.5,u);const P=[['x1',-.40,-1.15,1],['x2',.36,-1.45,2],['x3',.95,-.75,3],['c1',-.98,-1.9,4]];for(const[n,x,z,s]of P){const c=on(n,x,z,PI+(-x)*.22);stand(c,t,{s});head(c,t,-.14,.12*Math.sin(t*1.4+s),.03*Math.sin(s*2),s)}
  if(0){const c=C.x2;c.arm('R',[-.08,1.32,.42],[-.6,-.6,0]);c.fist('R',.8);c.B['finger2-1.R'].quaternion.identity();c.B['finger2-2.R'].quaternion.identity();c.B['finger2-3.R'].quaternion.identity()}
  view(drift([mix(-.15,.0,k),mix(1.55,1.72,k),mix(1.9,.75,k)],t,.012),[0,mix(1.5,1.72,k),-3.5],mix(48,40,k),[0,1.9,-3.4],.5,1.1)},
 (t)=>{const L=bedroom('day',t);const u=t-13.9,k=sm(0,2,u);const a=on('hero',-.15,-.35,.72);stand(a,t,{arms:FOLD,fL:.35,fR:.3});head(a,t,-.02,.12,0);face(a,worry,.8,blink(t,1));const b=on('c1',.40,.22,-2.4);stand(b,t,{s:2,arms:{L:[.20+.02*Math.sin(u*3.1),1.07+.035*Math.sin(u*5.2),.30],Lp:[.5,-1,-.4],Lh:{F:[-.18,.12+.18*Math.sin(u*5.2-.6),1],P:[-.55,.8,0]}},fL:.14});head(b,t,.02,.0,0,2);face(b,{...stern,'mouth-open':.22*Math.max(0,Math.sin(u*13))},1,blink(t,2));const c=on('c2',1.02,-.72,-1.5);stand(c,t,{s:4});head(c,t,0,.3*Math.sin(u*1.2),0,4);face(c,stern,.7,blink(t,.4));
  view(drift([mix(-1.5,-1.38,k),1.5,mix(1.6,1.42,k)],t),[.16,1.14,-.12],50,[-.1,1.5,-.3],.35,1)},
 (t)=>{const L=bedroom('day',t);const u=t-15.78,k=u/1.66;const a=on('hero',-.15,-.35,.72);stand(a,t,{arms:FOLD,fL:.35,fR:.3});const g=sm(.45,.62,u)-sm(1.05,1.2,u);head(a,t,.03,.1+.06*g,.02);a.gaze(.5*g,.22*g);face(a,worry,1,blink(t,.35),{'mouth-open':.2*Math.max(0,Math.sin(u*12))*(u<.45||u>1.2?1:0)},1);const b=on('c1',.62,.36,-2.5);stand(b,t,{s:2});head(b,t,0,0,0);
  view(drift([mix(.62,.56,k),1.6,mix(.98,.88,k)],t,.006),[-.13,1.545,-.35],27,[-.1,1.58,-.27],.55,1)},
 (t)=>{const L=bedroom('day',t);const u=t-17.44,k=sm(0,2.2,u);const a=on('hero',-.3,-.1,1.35);const e=sm(.9,1.7,u);stand(a,t,{lean:.03*e});head(a,t,.1*e,-.05-.45*e,0);a.gaze(-.2*e,0);face(a,worry,.8*(1-e),Math.max(blink(t,2),.0),smile,.35*e);
  const go=(n,x0,z0,x1,z1,d,s)=>{const q=M.clamp((u-d)/2.2,0,1),x=mix(x0,x1,q),z=mix(z0,z1,q);const c=on(n,x,z,Math.atan2(x1-x0,z1-z0));walk(c,s+q*Math.hypot(x1-x0,z1-z0)/.933*2*PI,{st:.28});head(c,t,0,0,0,s)};go('c2',1.15,-.75,1.98,-1.12,-.5,0);go('c1',.5,.3,1.45,-.5,-.05,1);
  view(drift([mix(-1.45,-1.3,k),1.62,mix(1.2,1.05,k)],t),[mix(.6,.35,k),1.22,-.55],50,[-.3,1.5,-.1],.4,1)},
 (t)=>{const L=bedroom('day',t);const u=t-19.64,k=sm(0,1.5,u),x=sm(.55,1.35,u);const a=on('hero',.72,-.52,.7);stand(a,t,{});head(a,t,.25,0,0);face(a,smile,.5,blink(t));L.tm.visible=true;
  if(x>0){for(const m of L.trunk.X){if(!m.transparent){m.transparent=true;m.needsUpdate=true}m.opacity=mix(1,.26,x);m.depthWrite=x<.3}L.trunk.Xo.forEach(o=>o.castShadow=false)}L.lampP.intensity=0;
  L.glow??=pt(SETS.bed,0xffc070,0,1.35,.42,.25);L.glow.intensity=.9*x;
  view(drift([mix(.25,.72,k),mix(1.5,1.72,k),mix(2.1,1.75,k)],t,.008),[mix(1.0,1.3,k),mix(.75,.2,k),mix(-.1,.2,k)],mix(54,42,k),[1.35,.2,.25],.4,1)},
 (t)=>{const u=t-22.2,L=bedroom('day',t);if(L.glow)L.glow.intensity=0;const cyc=u*1.2+.12,f=cyc%1,d=Math.max(0,Math.sin(f*PI*2-.3)),nt=1-d;L.win.intensity=460*d;L.win.position.x=.95+mix(3.4,-1.6,f*1.6);L.win.color.set(f<.15||f>.4?0xff9a50:0xffe6c0);L.fill.intensity=mix(2.5,13,d);L.fill.color.set(d>.3?0xffe4c8:0x6f90d8);S.environmentIntensity=mix(.08,.34,d);L.sky.color.setRGB(mix(.03,1,d),mix(.06,.95,d),mix(.16,.9,d));L.lampS.intensity=12*Math.pow(nt,2);L.lampP.intensity=1.4*nt*nt;L.lamp.flame.visible=nt>.6;
  const y=u<.75?0:u<1.5?1:2;L.cal.forEach((c,i)=>c.visible=i===y);const pose=Math.floor(u/.42)%3;L.chair.position.set(.35,0,-.45);L.chair.rotation.y=PI;
  if(pose===0){const c=on('hero',.35,-.49,PI);sit(c,t,{lean:.14});head(c,t,.1,0,0)}else if(pose===1){const c=on('hero',.95,-.55,2.9);stand(c,t,{});head(c,t,0,.2,0)}else{const c=on('hero',.75,-.2,-2.6);stand(c,t,{fl:.1});head(c,t,.1,-.4,0)}
  const k=u/2.5;view([mix(-.95,-.6,k),mix(1.5,1.55,k),mix(1.75,1.1,k)],[mix(.2,.12,k),mix(1.15,1.42,k),-1.3],mix(54,46,k),[.1,1.4,-1.4],.2,1.05)},
 (t)=>{const L=set('off');const u=t-24.7,k=sm(0,1.9,u);const d=on('deal',-.62,-.72,1.9);stand(d,t,{lean:.16,arms:{R:[-.24,1.16+.012*Math.sin(u*3),.36],Rp:[-.6,-1,-.2],Rh:{F:[.12,.10+.05*Math.sin(u*3.4),1],P:[.55,.8,.1]}},fR:.16});head(d,t,.12,.25,0);face(d,{'eyebrows-left-up':1,'eyebrows-right-up':1,'mouth-open':.35*sm(.6,1.1,u),'eye-left-opened-up':.8,'eye-right-opened-up':.8},1,blink(t,1.2));const h=on('hero',.60,-.22,-2.3);stand(h,t,{s:2,arms:FOLD,fL:.35,fR:.3});head(h,t,0,.25,0);face(h,smile,.7,blink(t,2));hat.position.copy(V(0,.98,.3).applyMatrix4(h.root.matrixWorld));hat.rotation.set(1.3,-2.2,0,'YXZ');
  L.key.intensity=34;view(drift([mix(-.2,.0,k),1.5,mix(1.95,1.6,k)],t),[-.03,1.2,-.9],50,[0,1.3,-1.0],.35,1)},
 (t)=>{const L=set('off');const u=t-26.5,k=sm(0,1.8,u);const h=on('hero',.1,.35,0);const j=sm(.35,.6,u);stand(h,t,{lean:-.05*j});head(h,t,-.04*j,-.5*sm(.5,.85,u)+.0,0);h.gaze(-.4*sm(.45,.7,u),0);face(h,smile,.6*(1-j),blink(t,1.4),{...worry,'mouth-open':.35,'eye-left-opened-up':1,'eye-right-opened-up':1},j);
  for(const[n,s,x]of[['c1',-1,-.40],['c2',1,.62]]){const c=on(n,mix(x*1.9,x,sm(0,.45,u)),mix(-.75,-.02,sm(0,.45,u)),-s*.32);stand(c,t,{s:s+2});const hx=s<0?'L':'R';const tgt=V(.1+s*.172,1.440,.262);c.root.updateMatrixWorld(true);const loc=c.root.worldToLocal(tgt.clone());if(j>0){const r0=V(s<0?.255:-.255,.86,.06).lerp(loc,j);const iq=c.root.quaternion.clone().invert(),Fv=V(-s*.35,-.42,1).applyQuaternion(iq),Pv=V(-s*.1,-1,-.35).applyQuaternion(iq);const cu=c.H['wrist.'+hx],k0=1-j;c.arm(hx,r0.toArray(),[s<0?.8:-.8,-.25,-.2],{F:[Fv.x*j,mix(-1,Fv.y,j),Fv.z*j+.02],P:[mix(s<0?-1:1,Pv.x,j),Pv.y*j,Pv.z*j-.1]});c.fist(hx,mix(.4,.62,j),{thumb:.3})}head(c,t,.05,-s*.0,0,s);face(c,stern,1,blink(t,s+2))}
  view(drift([mix(.35,.2,k),1.5,mix(2.75,2.35,k)],t,.01+.02*(sm(.3,.4,u)-sm(.4,.8,u))),[.1,1.38,.1],49,[.1,1.55,.4],.5,1)},
 (t)=>{const L=set('cel');const u=t-28.38,k=sm(0,4.9,u),e=sm(2.4,3.9,u);const c=on('hero',-.05,-1.42,.12);sit(c,t,{lean:mix(.3,.12,e),L:[.075,.655,.385],Lh:{F:[-.62,-.52,.58],P:[-.62,.1,-.75]},R:[-.07,.67,.40],Rh:{F:[.62,-.5,.6],P:[.62,.1,-.75]},Lf:{thumb:.5},Rf:{thumb:.5},fl:.36,fr:.42,f:.7});head(c,t,mix(.42,-.16,e),mix(0,.22,e),0);c.gaze(.1*e,-.12*e);face(c,sad,1-e,Math.max(blink(t,.8),.45*(1-e)),smile,.75*e);
  const p=L3([-.95,1.35,1.35],[.28,1.22,.18],k);view(drift(p,t,.008),L3([.12,.95,-1.3],[-.0,1.1,-1.1],k),mix(56,33,k),[-.02,1.14,-1.1],.45,1.15)},
 (t)=>{const L=bedroom('night',t);const u=t-33.42,k=sm(0,1.5,u);L.chair.position.set(.5,0,-.38);L.chair.rotation.y=PI;const c=on('hero',.5,-.42,PI);sit(c,t,{lean:.05,R:[-.16,.8,.42],L:[.1,.8,.43],f:.5});head(c,t,-.42,.06,.05);c.gaze(0,-.04);face(c,smile,.7+.5*k,blink(t,2.2));L.fill.intensity=2;
  L.lampS.position.set(-.45,1.55,-1.15);L.lampS.intensity*=.62;L.lampS.color.set(0xffcf98);L.lampP.position.set(.98,1.05,-1.0);L.lampP.intensity*=.7;view(drift([mix(.18,.26,k),1.3,mix(-1.42,-1.36,k)],t,.005),[.5,1.2,-.5],34,[.48,1.2,-.4],.6,.85,.1);L.mona.visible=false},
 (t)=>{const L=bedroom('night',t);const u=t-34.95,k=u/1.65;L.mona.visible=true;view(drift([mix(.5,.53,k),mix(1.34,1.38,k),mix(-.52,-.72,k)],t,.004),[.545,mix(1.33,1.385,k),-1.3],mix(40,34,k),[.55,1.35,-1.3],.4,1.2,.2)}
];
window.CUT=CUT;window.DUR=36.6;
const lampHome=[.98,1.15,-.86];
window.frame=(t)=>{for(const k in C)C[k].root.visible=false;hat.visible=false;mS.visible=false;SETS.bed.L.lampS.position.set(...lampHome);SETS.bed.L.lampS.color.set(0xffb468);if(SETS.bed.L.glow)SETS.bed.L.glow.intensity=0;SETS.bed.L.win.position.x=2.55;let i=0;while(i<SHOT.length-1&&t>=CUT[i+1]-1e-6)i++;SHOT[i](t);
 fin.uniforms.t.value=t;fin.uniforms.fade.value=1-sm(36.0,36.55,t);
 r.setRenderTarget(depth);r.shadowMap.autoUpdate=true;r.render(S,cam);r.shadowMap.autoUpdate=false;r.setRenderTarget(null);comp.render();r.shadowMap.autoUpdate=true;return i};
frame(0);window.ready=1;
