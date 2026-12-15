const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const p=await b.newPage({viewport:{width:1080,height:1080}});
p.on('console',m=>console.log(m.text()));p.on('pageerror',e=>console.log('ERR',e.message));
for(const v of ['a','b','c','d']){await p.goto('http://localhost:8765/index.html?v='+v);await p.waitForFunction('window.DONE',null,{timeout:60000});await p.waitForTimeout(500);await p.screenshot({path:'out_'+v+'.png'});}
await b.close();})();
