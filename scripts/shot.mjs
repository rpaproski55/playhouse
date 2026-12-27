import {createRequire} from 'module'; const {chromium}=createRequire('/root/app/')('playwright-core')
const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']})
const p=await b.newPage({viewport:{width:900,height:560}}); p.on('console',m=>console.log('C',m.text().slice(0,200))); p.on('pageerror',e=>console.log('E',e.message))
await p.goto('http://localhost:5190/'); await p.waitForFunction('window.__ready',null,{timeout:50000})
await p.waitForTimeout(6000)
for(const n of ['Living room','Kitchen','Desk']){await p.getByRole('button',{name:n}).click(); await p.waitForTimeout(5000); await p.screenshot({path:`/root/work/sheet/v_${n.split(' ')[0]}.jpg`,type:'jpeg'})}
await p.click('#measure'); await p.mouse.click(380,330); await p.waitForTimeout(800); await p.mouse.click(560,330); await p.waitForTimeout(1500); console.log(await p.textContent('#msg')); await p.fill('#cm','100'); await p.click('#cal button'); console.log(await p.textContent('#msg')); await p.screenshot({path:'/root/work/sheet/v_measure.jpg',type:'jpeg'}); await b.close()
