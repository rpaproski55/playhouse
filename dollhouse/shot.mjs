import {chromium} from 'playwright-core';import fs from 'fs'
const want=process.argv.slice(2),cams=JSON.parse(fs.readFileSync('cams.json'))
const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']})
const p=await b.newPage({viewport:{width:1200,height:760}});p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>{const t=m.text();if(/error|warn/i.test(m.type())&&!/GPU stall/.test(t))console.log(m.type(),t.slice(0,300))})
await p.route('**/*',r=>{const u=r.request().url();const k='cdn.jsdelivr.net/npm/three@0.180.0/';if(u.includes(k))return r.fulfill({path:'node_modules/three/'+u.split(k)[1],contentType:'text/javascript'});if(u.startsWith('http://d/'))return r.fulfill({path:'index.html',contentType:'text/html'});return r.abort()})
await p.addInitScript(()=>{window.requestAnimationFrame=()=>0})
const t0=Date.now();await p.goto('http://d/');await p.waitForFunction('window.__d',null,{timeout:40000});await p.waitForTimeout(400);console.log('boot',Date.now()-t0)
for(const w of want){const t=Date.now()
 const url=await p.evaluate(([w,c])=>{const d=window.__d,T=d.T;d.stop=1
  if(w==='eve')document.getElementById('ev').click();if(w==='in')document.getElementById('in').click()
  if(/^r_/.test(w)){d.setRoom(w.slice(2));document.getElementById('home').click();for(let i=0;i<60;i++)d.step()}
  else if(/^[fp]/.test(w)){const F=w==='p0'?[365,1100,825]:w==='p2'?[620,825,1100]:+w.slice(1)>237?[878.111600/2,960,540]:[873.3/2,960,540];d.setInside(true);d.cut();d.R.shadowMap.needsUpdate=true;d.cam.fov=2*Math.atan(F[2]/2/F[0])*180/Math.PI;d.cam.aspect=F[1]/F[2];d.R.setSize(F[1],F[2]);d.comp.setSize(F[1],F[2]);d.cam.updateProjectionMatrix();const[a,b,u]=c;d.cam.position.set(...a);d.cam.up.set(...u);d.cam.lookAt(a[0]+b[0],a[1]+b[1],a[2]+b[2]);d.cam.updateMatrixWorld()}
  else if(/^v/.test(w)){const v={vl:[-50,40,-45,-5,2,1],vt:[-5,75,-6,-5,0,1],vs:[24,17,-26,2,2,-4],vd:[-2,14,-10,-8,3,11],vk:[2,14,-12,-15,3,-2],vm:[14,9,-7,1,2,2]}[w];d.cam.position.set(...v.slice(0,3));d.C.target.set(...v.slice(3));d.step()}else d.step()
  d.draw();return d.R.domElement.toDataURL('image/jpeg',.9)},[w,cams[w[0]==='p'?w:w.slice(1)]])
 fs.writeFileSync(`s_${w}.jpg`,Buffer.from(url.split(',')[1],'base64'));console.log(w,Date.now()-t)}
await b.close()
