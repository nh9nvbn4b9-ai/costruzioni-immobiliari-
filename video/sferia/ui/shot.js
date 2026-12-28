// node ui/shot.js call|dash <outdir> [frames.json]
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');(async()=>{const [,,k,out,js]=process.argv;const v=k=='dash'?{width:1920,height:1080}:{width:1080,height:2304};fs.mkdirSync(out,{recursive:true});const F=js?JSON.parse(fs.readFileSync(js)):[null];
const N=js?3:1,b=await chromium.launch();await Promise.all([...Array(N).keys()].map(async w=>{const p=await b.newPage({viewport:v});await p.goto('file://'+path.resolve(__dirname,k+'.html'));await p.evaluate(()=>document.fonts.ready);
for(let i=w;i<F.length;i+=N){if(F[i])await p.evaluate(a=>draw(...a),F[i]);await p.screenshot({path:`${out}/${String(i+1).padStart(4,'0')}.jpg`,type:'jpeg',quality:95})}}));await b.close()})()
