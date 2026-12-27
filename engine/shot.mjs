// node shot.mjs <room folder> home desk in:home eve ...   renders views to <room folder>/s_*.jpg
// f12, f40 ...   renders from the video's real camera positions, listed in <room folder>/cams.json:
//                {fy, w, h, cams: {frame: [position, forward, up]}} in engine units, for undistorted frames
import fs from 'fs';import {open} from './browser.mjs'
const [room,...want]=process.argv.slice(2),C=fs.existsSync(room+'/cams.json')?JSON.parse(fs.readFileSync(room+'/cams.json')):{cams:{}}
const {p,close}=await open(room)
for(const w of want){const url=await p.evaluate(([w,c,K])=>{const d=window.__d,settle=()=>{for(let i=0;i<60;i++)d.step()}
  if(w==='eve'){document.getElementById('ev').click();d.step()}
  else if(/^f\d+$/.test(w)){d.setInside(true);d.cut();d.R.shadowMap.needsUpdate=true;const h=Math.round(960*K.h/K.w);d.cam.fov=2*Math.atan(K.h/2/K.fy)*180/Math.PI;d.cam.aspect=K.w/K.h;d.R.setSize(960,h);d.comp.setSize(960,h);d.cam.updateProjectionMatrix();const[a,l,u]=c;d.cam.position.set(...a);d.cam.up.set(...u);d.cam.lookAt(a[0]+l[0],a[1]+l[1],a[2]+l[2]);d.cam.updateMatrixWorld()}
  else{const[a,r]=w.split(':');d.setRoom(r||a);document.getElementById('home').click();settle();if(r){document.getElementById('in').click();settle()}}
  d.draw();return d.R.domElement.toDataURL('image/jpeg',.9)},[w,C.cams[w.slice(1)],C])
 fs.writeFileSync(`${room}/s_${w.replace(':','_')}.jpg`,Buffer.from(url.split(',')[1],'base64'));console.log(w)}
await close()
