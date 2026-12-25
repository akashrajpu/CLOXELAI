import * as THREE from 'three';
const TL=new THREE.TextureLoader();
export function tex(f,srgb=true){return new Promise(r=>TL.load('assets/'+f,t=>{if(srgb)t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;t.wrapS=t.wrapT=THREE.RepeatWrapping;r(t)},undefined,()=>r(null)))}
const V=(x,y,z)=>new THREE.Vector3(x,y,z);
export const edge=s=>{s.fragmentShader=s.fragmentShader.replace('#include <aomap_fragment>','#include <aomap_fragment>\nfloat _e=smoothstep(.02,.4,saturate(dot(normalize(normal),normalize(vViewPosition))));reflectedLight.directSpecular=min(reflectedLight.directSpecular*_e,vec3(.7));reflectedLight.indirectSpecular*=mix(.3,1.,_e);')};
export function skinify(m){m.onBeforeCompile=s=>{edge(s);s.fragmentShader=s.fragmentShader.replace('#include <lights_physical_pars_fragment>',THREE.ShaderChunk.lights_physical_pars_fragment.replace('vec3 irradiance = dotNL * directLight.color;',
 'float _d=dot(geometryNormal,directLight.direction); vec3 _w=vec3(.26,.11,.06); vec3 irradiance = clamp((vec3(_d)+_w)/(1.+_w),0.,1.)*directLight.color;'))};return m}
export async function loadChar(name,o={}){
 const meta=await(await fetch('assets/'+name+'.json')).json(), buf=await(await fetch('assets/'+name+'.bin')).arrayBuffer();
 const f=(a)=>new Float32Array(buf,a[0],a[1]);
 const root=new THREE.Group(), bones=meta.bones.map(b=>{const n=new THREE.Bone();n.name=b.name;return n}), B={},H={};
 meta.bones.forEach((b,i)=>{const h=V(...b.head);H[b.name]=h;B[b.name]=bones[i];const p=b.parent>=0?V(...meta.bones[b.parent].head):V(0,0,0);bones[i].position.copy(h).sub(p);bones[i].userData.rest=bones[i].position.clone();(b.parent>=0?bones[b.parent]:root).add(bones[i])});
 root.updateMatrixWorld(true); const sk=new THREE.Skeleton(bones); const meshes={};
 for(const p of meta.parts){
  if(p.name==='smock'&&!o.smock)continue;if(p.name==='shirt'&&o.smock)continue; if((o.skip||[]).includes(p.name))continue;
  const g=new THREE.BufferGeometry();
  g.setAttribute('position',new THREE.BufferAttribute(f(p.pos),3));g.setAttribute('normal',new THREE.BufferAttribute(f(p.nrm),3));g.setAttribute('uv',new THREE.BufferAttribute(f(p.uv),2));
  g.setAttribute('skinIndex',new THREE.BufferAttribute(new Uint16Array(buf,p.si[0],p.si[1]),4));g.setAttribute('skinWeight',new THREE.BufferAttribute(f(p.sw),4));g.setIndex(new THREE.BufferAttribute(new Uint32Array(buf,p.idx[0],p.idx[1]),1));
  const mn=Object.keys(p.morphs).filter(k=>MORPHS.includes(k));
  if(mn.length){g.morphTargetsRelative=true;g.morphAttributes.position=mn.map(k=>{const a=new THREE.BufferAttribute(f(p.morphs[k][0]),3);a.name=k;return a});g.morphAttributes.normal=mn.map(k=>new THREE.BufferAttribute(f(p.morphs[k][1]),3))}
  let m;const T=p.tex||{};
  let map=T.mapDiffuse;if(p.kind==='eyes')map=o.eye||'brown_eye.png';
  const mp=map?await tex(map):null,nm=T.mapNormal?await tex(T.mapNormal,false):null,ao=T.mapAO?await tex(T.mapAO,false):null;
  if(p.kind==='skin')m=skinify(new THREE.MeshPhysicalMaterial({map:mp,color:o.skinTint||0xfff0e6,roughness:.56,roughnessMap:null,bumpMap:mp,bumpScale:1.6,specularIntensity:.5}));
  else if(p.kind==='eyes')m=new THREE.MeshPhysicalMaterial({map:mp,roughness:.08,clearcoat:1,clearcoatRoughness:.03,alphaTest:.5,envMapIntensity:1.6});
  else if(p.kind==='teeth')m=new THREE.MeshStandardMaterial({map:mp,roughness:.3});
  else if(p.kind==='smock')m=new THREE.MeshStandardMaterial({color:0xffffff,map:o.smockTex,roughness:.9,side:2,bumpMap:o.cloth,bumpScale:o.smockBump??1});
  else if(['hair','eyebrows','eyelashes'].includes(p.kind)){m=new THREE.MeshStandardMaterial({map:mp,color:(p.kind==='hair'?o.hair:o.brow||o.hair)||0xffffff,roughness:.68,side:2,alphaTest:p.kind==='hair'?.55:p.kind==='eyelashes'?.6:.3,alphaToCoverage:true,envMapIntensity:.22});const tint=new THREE.Color((p.kind==='hair'?o.hair:o.brow||o.hair)||0x2a1c12);m.color.set(0xffffff);m.onBeforeCompile=s=>{edge(s);s.uniforms.uT={value:tint};s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform vec3 uT;').replace('#include <map_fragment>','#include <map_fragment>\ndiffuseColor.rgb=uT*(.5+min(2.2,dot(sampledDiffuseColor.rgb,vec3(.333))*9.));')}}
  else{const key=p.name==='shirt'?'male_casualsuit01':p.name;const c=(o.cloth_col||{})[key];m=new THREE.MeshStandardMaterial({map:mp,normalMap:nm,roughness:.85,color:c||0xffffff,side:p.name==='shirt'?0:2});if(c&&o.gray&&key in o.gray){const k=o.gray[key];m.onBeforeCompile=s=>{edge(s);s.uniforms.uTop={value:new THREE.Color(k.top)};s.uniforms.uBot={value:new THREE.Color(k.bot)};s.uniforms.uY={value:k.y};
    s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying float vRY;').replace('#include <begin_vertex>','#include <begin_vertex>\nvRY=position.y;');
    s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying float vRY;uniform vec3 uTop,uBot;uniform float uY;').replace('#include <map_fragment>','#include <map_fragment>\nfloat _l=dot(sampledDiffuseColor.rgb,vec3(.333));if(_l>.3)_l=.09;vec3 _c=mix(uBot*clamp(_l*9.,.55,1.5),uTop*clamp(_l*14.,.6,1.25),smoothstep(uY-.004,uY+.004,vRY));diffuseColor.rgb=_c;')}}}
  const me=new THREE.SkinnedMesh(g,m);me.name=p.name;me.castShadow=me.receiveShadow=true;me.frustumCulled=false;if(mn.length){me.updateMorphTargets()}me.bind(sk,new THREE.Matrix4());root.add(me);meshes[p.name]=me;
 }
 return new Char(root,B,H,meshes,meta);
}
const MORPHS=['eye-left-closure','eye-right-closure','eye-left-opened-up','eye-right-opened-up','eye-left-slit','eye-right-slit','eyebrows-left-down','eyebrows-right-down','eyebrows-left-inner-up','eyebrows-right-inner-up','eyebrows-left-up','eyebrows-right-up','mouth-compression','mouth-corner-puller','mouth-depression','mouth-open','mouth-elevation','mouth-parling'];
const q1=new THREE.Quaternion(),q2=new THREE.Quaternion(),ID=new THREE.Quaternion();
const basis=(F,P)=>{const X=F.clone().cross(P).normalize();return new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(X,P,F))};
export class Char{
 constructor(root,B,H,meshes,meta){Object.assign(this,{root,B,H,meshes,meta})}
 reset(){for(const k in this.B){const b=this.B[k];b.quaternion.identity();b.position.copy(b.userData.rest)}for(const k in this.meshes){const i=this.meshes[k].morphTargetInfluences;if(i)i.fill(0)}}
 rot(n,x=0,y=0,z=0){this.B[n].quaternion.setFromEuler(new THREE.Euler(x,y,z,'YXZ'))}
 face(o){for(const k in this.meshes){const m=this.meshes[k],d=m.morphTargetDictionary;if(!d)continue;for(const e in o)if(e in d)m.morphTargetInfluences[d[e]]=o[e]}}
 gaze(y,x){for(const s of['L','R'])this.rot('eye.'+s,x,y,0)}
 // world rotation (relative to root) of a bone
 wq(b){const q=new THREE.Quaternion();let n=b;const l=[];while(n&&n!==this.root){l.push(n);n=n.parent}for(let i=l.length-1;i>=0;i--)q.multiply(l[i].quaternion);return q}
 wp(b){const m=new THREE.Matrix4();let n=b;const l=[];while(n&&n!==this.root){l.push(n);n=n.parent}for(let i=l.length-1;i>=0;i--){l[i].updateMatrix();m.multiply(l[i].matrix)}return V(0,0,0).applyMatrix4(m)}
 setW(n,q){const b=this.B[n];b.quaternion.copy(this.wq(b.parent).invert().multiply(q))}
 limb(a,b,c,T,pole){ // two-bone IK in root space
  const A=this.wp(this.B[a]),da=this.H[b].clone().sub(this.H[a]),db=this.H[c].clone().sub(this.H[b]),la=da.length(),lb=db.length();
  const D=T.clone().sub(A);let d=Math.min(D.length(),la+lb-.002);D.normalize();const ca=(la*la+d*d-lb*lb)/(2*la*d),h=la*Math.sqrt(Math.max(0,1-ca*ca));
  const P=pole.clone().sub(D.clone().multiplyScalar(pole.dot(D))).normalize();const E=A.clone().addScaledVector(D,la*ca).addScaledVector(P,h);const W=A.clone().addScaledVector(D,d);
  const pa=this.wq(this.B[a].parent);const r0=da.clone().normalize().applyQuaternion(pa);const qa=new THREE.Quaternion().setFromUnitVectors(r0,E.clone().sub(A).normalize()).multiply(pa);this.setW(a,qa);
  const r1=db.clone().normalize().applyQuaternion(qa);const qb=new THREE.Quaternion().setFromUnitVectors(r1,W.sub(E).normalize()).multiply(qa);this.setW(b,qb);return qb}
 // ---- hand anatomy: rest frame measured from the mesh joints
 hf(s){this._hf??={};if(this._hf[s])return this._hf[s];const H=this.H,w=H['wrist.'+s],i=H['finger2-1.'+s],m=H['finger3-1.'+s],p=H['finger5-1.'+s];const F=m.clone().sub(w).normalize();let P=i.clone().sub(w).cross(p.clone().sub(w)).normalize();if(P.y>0)P.negate();P.addScaledVector(F,-P.dot(F)).normalize();
  return this._hf[s]={F,P,q:basis(F,P)}}
 arm(s,T,pole,o={}){const x=s==='L'?1:-1;const qb=this.limb('upperarm01.'+s,'lowerarm01.'+s,'wrist.'+s,V(...T),V(...(pole||[x*.35,-.35,-1])));
  const R=this.hf(s);const fd=this.H['wrist.'+s].clone().sub(this.H['lowerarm01.'+s]).normalize().applyQuaternion(qb);
  const F=o.F?V(...o.F).normalize():fd.clone().add(V(0,-.12,.04)).normalize();const P0=o.P?V(...o.P):V(-x,0,-.28);const P=P0.addScaledVector(F,-P0.dot(F)).normalize();
  const q=basis(F,P).multiply(R.q.clone().invert()); // target hand orientation
  const rel=q.clone().multiply(qb.clone().invert());if(rel.w<0)rel.set(-rel.x,-rel.y,-rel.z,-rel.w);const tw=2*Math.atan2(rel.x*fd.x+rel.y*fd.y+rel.z*fd.z,rel.w); // pronation is shared by the forearm, not the wrist
  this.setW('lowerarm02.'+s,new THREE.Quaternion().setFromAxisAngle(fd,tw*.62).multiply(qb));this.setW('wrist.'+s,q)}
 leg(s,T,pole,foot){this.limb('upperleg01.'+s,'lowerleg01.'+s,'foot.'+s,V(...T),V(...(pole||[0,0,1])));this.setW('foot.'+s,new THREE.Quaternion().setFromEuler(new THREE.Euler(foot||0,0,0)))}
 // k = overall flexion; o.point keeps the index straight; o.f = per finger override
 fist(s,k,o={}){const R=this.hf(s),H=this.H,per=[0,0,.78,.92,1.06,1.2],J=[0,.72,1,.62];const mid=H['finger3-2.'+s].clone().sub(H['finger3-1.'+s]).normalize();
  for(let f=2;f<=5;f++){let kk=(o.f?.[f]??k)*per[f];if(o.point&&f===2)kk=.06;const dir=H[`finger${f}-3.${s}`].clone().sub(H[`finger${f}-1.${s}`]).normalize();const ax=dir.clone().cross(R.P).normalize();
   for(let j=1;j<=3;j++){const b=this.B[`finger${f}-${j}.${s}`];b.quaternion.setFromAxisAngle(ax,kk*J[j]);if(j===1){const sp=new THREE.Quaternion().slerp(new THREE.Quaternion().setFromUnitVectors(dir,mid),(o.close??.65)+Math.min(.2,k*.2));b.quaternion.multiply(sp)}}}
  const td=H['finger1-3.'+s].clone().sub(H['finger1-2.'+s]).normalize(),idx=H['finger2-1.'+s].clone().sub(H['finger1-1.'+s]).normalize();const tk=o.thumb??Math.min(.75,.22+k*.5);
  const a1=td.clone().cross(idx.clone().multiplyScalar(.8).add(R.P.clone().multiplyScalar(.7))).normalize();this.B['finger1-1.'+s].quaternion.setFromAxisAngle(a1,tk*.45);this.B['finger1-2.'+s].quaternion.setFromAxisAngle(a1,tk*.7);this.B['finger1-3.'+s].quaternion.setFromAxisAngle(a1,tk*.8)}
 hip(y,z=0,x=0){const r=this.B.root;r.position.copy(r.userData.rest).add(V(x,y,z))}
 attach(n,o,x=0,y=0,z=0){this.B[n].add(o);o.position.set(x,y,z);return o}
}
