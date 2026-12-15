const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const p=await b.newPage({viewport:{width:1080,height:1080}});
p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>{if(m.type()==='error')console.log('C',m.text())});
for(const v of ['1','2','3','4','5']){await p.goto('http://localhost:8765/p.html?v='+v);await p.waitForFunction('window.DONE',null,{timeout:90000});await p.waitForTimeout(400);await p.screenshot({path:'pp'+v+'.png'});}
await b.close();})();
