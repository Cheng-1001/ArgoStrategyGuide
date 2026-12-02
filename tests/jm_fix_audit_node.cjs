// W4 v15.0.6: actual product merge / NBT / SHA / ZIP / report code, with isolated DOM, floor and PNG codec adapters.
// The PNGs are real RGBA PNG files; the adapter is deliberately not a Chromium or floor-detection test.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),os=require('node:os'),assert=require('node:assert/strict');
const {webcrypto,createHash}=require('node:crypto'),zlib=require('node:zlib');
const args=process.argv.slice(2),get=k=>{const i=args.indexOf(k);return i<0?null:args[i+1]};
const repo=get('--repo'),sfile=get('--subject')||path.join(__dirname,'subject_audit.js');
const root=get('--out')||fs.mkdtempSync(path.join(os.tmpdir(),'jm-audit-'));
if(get('--out'))fs.mkdirSync(root,{recursive:false});
const source=repo?(()=>{const s=fs.readFileSync(path.join(repo,'src/index.html'),'utf8');function part(a,b){const i=s.indexOf(a),j=s.indexOf(b,i);assert(i>=0&&j>i,a);return s.slice(i,j)}return part('const JM_CRC=','const JM_ST=')+part('function jmFixRecent(fs)','async function jmFixDetect(')+part('const jmFixSrc=','async function jmFixE(')+part('function jmWpParse(u)','window.__JMWP={parse:jmWpParse}')+part('// v15 B (r3 §3','async function jmRunFull(')})():fs.readFileSync(sfile,'utf8');
const VER=repo?/const JMFIX=\{VERSION:"([^"]+)"/.exec(fs.readFileSync(path.join(repo,'src/index.html'),'utf8'))[1]:'15.1.0';   // v15.1.0: the page's own version, so the verifier's producer list is tested
const P=512*512*4;
function crc(b){let c=0xffffffff;for(const v of b){c^=v;for(let j=0;j<8;j++)c=(c>>>1)^((c&1)?0xedb88320:0)}return(c^0xffffffff)>>>0}
function chunk(name,data){const type=Buffer.from(name),b=Buffer.alloc(12+data.length);b.writeUInt32BE(data.length);type.copy(b,4);Buffer.from(data).copy(b,8);b.writeUInt32BE(crc(b.subarray(4,b.length-4)),b.length-4);return b}
function encode(p){assert.equal(p.length,P);const ih=Buffer.alloc(13);ih.writeUInt32BE(512,0);ih.writeUInt32BE(512,4);ih[8]=8;ih[9]=6;const raw=Buffer.alloc((2048+1)*512);for(let y=0;y<512;y++)Buffer.from(p.buffer,p.byteOffset+y*2048,2048).copy(raw,y*2049+1);return Buffer.concat([Buffer.from([137,80,78,71,13,10,26,10]),chunk('IHDR',ih),chunk('IDAT',zlib.deflateSync(raw)),chunk('IEND',Buffer.alloc(0))])}
function decode(bytes){const b=Buffer.from(bytes);let pos=8,id=[];assert.deepEqual([...b.subarray(0,8)],[137,80,78,71,13,10,26,10]);while(pos<b.length){const n=b.readUInt32BE(pos),t=b.toString('ascii',pos+4,pos+8),d=b.subarray(pos+8,pos+8+n);assert.equal(crc(b.subarray(pos+4,pos+8+n)),b.readUInt32BE(pos+8+n));if(t==='IDAT')id.push(d);if(t==='IHDR')assert(d.readUInt32BE(0)===512&&d.readUInt32BE(4)===512&&d[8]===8&&d[9]===6);pos+=n+12}const raw=zlib.inflateSync(Buffer.concat(id)),out=new Uint8ClampedArray(P);assert.equal(raw.length,2049*512);for(let y=0;y<512;y++){assert.equal(raw[y*2049],0);out.set(raw.subarray(y*2049+1,(y+1)*2049),y*2048)}return out}
function rgba(points){const p=new Uint8ClampedArray(P);for(const [index,val] of points)p.set(val,index*4);return p}
class El{
 constructor(){this._html='';this._text='';this.buttons=[];this.firstElementChild={textContent:''};this.disabled=false;this.style={}}
 set innerHTML(v){this._html=String(v);this._text=this._html.replace(/<[^>]*>/g,'');this.buttons=[];for(const m of this._html.matchAll(/<button[^>]*data-(jmc|jmfix|jmaudit)(?:="([^"]+)")?[^>]*>/g)){const b={dataset:{[m[1]]:m[2]||''},disabled:false,onclick:null,click(){return this.onclick?.()}};this.buttons.push(b)}}
 get innerHTML(){return this._html}set textContent(v){this._text=String(v)}get textContent(){return this._text}
 querySelectorAll(s){const key=s.match(/data-(jmc|jmfix|jmaudit)/)?.[1];return this.buttons.filter(b=>key in b.dataset)}
 querySelector(s){const m=s.match(/data-(jmc|jmfix|jmaudit)(?:=([^\]]+))?/);return this.buttons.find(b=>m&&m[1] in b.dataset&&(!m[2]||b.dataset[m[1]]===m[2]))||null}
 setAttribute(){}
}
function Canvas(){const c={width:512,height:512};let px=new Uint8ClampedArray(P);const x={createImageData(w,h){return{data:new Uint8ClampedArray(w*h*4)}},putImageData(im){px=im.data.slice()}};c.getContext=()=>x;c.toBlob=cb=>cb(new Blob([encode(px)],{type:'image/png'}));return c}
function create(){const els=Object.fromEntries(['jmFixDir','jmFixDl','jmFixNote','jmFixOut','jmFixState','jmFixDlMsg'].map(k=>[k,new El()]));const store=new Map(),urls=new Map(),downloads=new Map();let urlId=0;
 const ctx={console,File,Blob,CompressionStream,Response,TextEncoder,TextDecoder,Uint8Array,Uint8ClampedArray,Uint32Array,Int32Array,ArrayBuffer,DataView,crypto:webcrypto,btoa,atob,setTimeout:()=>0,
  URL:{createObjectURL:b=>{const u='mock:'+ ++urlId;urls.set(u,b);return u},revokeObjectURL:u=>urls.delete(u)},
  document:{getElementById:k=>els[k],querySelector:s=>els.jmFixOut.querySelector(s)||els.jmFixDl.querySelector(s),querySelectorAll:s=>[...els.jmFixOut.buttons,...els.jmFixDl.buttons],createElement:t=>t==='canvas'?Canvas():{click(){downloads.set(this.download,urls.get(this.href))},remove(){}},body:{appendChild(){}}},
  localStorage:{getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,v)},el:els,decode,spec:[],downloads,wait:ms=>new Promise(r=>setTimeout(r,ms))};ctx.window=ctx;vm.createContext(ctx);
 const adapters=`const $=id=>el[id],esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
 const JMFIX={VERSION:${JSON.stringify(VER)},TOTAL:256*1048576,PART:2400,MAXN:1500,AGREE:.9},JMFIX_SKIP='0,-1',JMFIX_SD=[[-1,0],[1,0],[0,-1],[0,1]],JMWP_MAX=4*1048576,JMWP_SKIP=new Set(['journeymap_death','journeymap_temp']);
 const mb=b=>(b/1048576).toFixed(1)+' MB';
 function jmFixFolders(){return spec.map(s=>({label:s.label,tiles:new Map(s.tiles),modes:s.modes,wanted:s.floor,shown:new Set(),site:new Set(),sim:new Set(),simBy:new Map(),excl:new Set(),exclInfo:[],part:new Set(),allE:new Set(),E:new Map(),ok:new Map()}))}
 function jmWpFiles(files){return new Map(files.filter(f=>f.name==='WaypointData.dat').map(f=>[f.webkitRelativePath.split('/')[1],f]))}
 const JMFLS=()=>[1,2],jmRef=async()=>({}),jmRefAll=()=>Promise.all(JMFLS().map(f=>jmRef(f)));
 async function jmFixDetect(e){e.floor=e.wanted;e.why=e.floor?'':'test: unknown floor';for(const k of e.tiles.keys())if(e.modes[k]==='full'){const c=k.split('/')[1];e.site.add(c);e.shown.add(c)}}
 const jmFixShow=async()=>{},jmFixE=async()=>{},jmFixKeep=async(e,w)=>({keep:w,cut:[]});
 async function jmFixConn(F){for(const e of F)for(const k of e.tiles.keys())if(e.modes[k]!=='full'){e.part.add(k);if(e.modes[k]==='mask'){const m=new Uint8Array(262144);m[1]=1;e.ok.set(k,m)}}}
 async function jmFixPx(f){return decode(await f.arrayBuffer())}
 `;
 vm.runInContext(adapters+'\n'+source,ctx);return ctx}
const cat=(...parts)=>Buffer.concat(parts.map(x=>Buffer.from(x))),nstr=s=>{const b=Buffer.from(s),l=Buffer.alloc(2);l.writeUInt16BE(b.length);return cat(l,b)},tag=(t,n,p)=>cat([t],nstr(n),p),comp=(...kids)=>cat(...kids,[0]);
const int=n=>{const b=Buffer.alloc(4);b.writeInt32BE(n);return b};
const wp=(id,group,x)=>tag(10,id,comp(tag(8,'guid',nstr(id)),tag(8,'groupId',nstr(group)),tag(8,'name',nstr(id)),tag(10,'pos',comp(tag(3,'x',int(x)),tag(3,'y',int(64)),tag(3,'z',int(20)),tag(8,'dimension',nstr('minecraft:overworld'))))));
const wpFile=(points=[],groups=['normal'])=>cat([10,0,0],comp(tag(10,'groups',comp(...groups.map(g=>tag(10,g,comp(tag(8,'guid',nstr(g))))))),...(points.length?[tag(10,'waypoints',comp(...points))]:[])));
const before=path.join(root,'before');fs.mkdirSync(before);const files=[],spec=[];const T=1790000000000;
const A='Triggers_A',B='Triggers_B',C='Triggers_C',D='Triggers_D',E='Triggers_E',F2='Triggers_F2',U='Triggers_UNKNOWN';
const red=[255,0,0,255],blue=[0,0,255,255],green=[0,255,0,255],yellow=[255,255,0,255],cyan=[0,255,255,255],purple=[100,20,130,255],white=[255,255,255,255];
function put(folder,rel,bytes,t){const q=path.join(before,folder,rel);fs.mkdirSync(path.dirname(q),{recursive:true});fs.writeFileSync(q,bytes);fs.utimesSync(q,t/1000,t/1000);const m=Math.trunc(fs.statSync(q).mtimeMs);const f=new File([bytes],path.basename(q),{lastModified:m});Object.defineProperty(f,'webkitRelativePath',{value:'mp/'+folder+'/'+rel});files.push(f);return f}
function folder(label,floor,tiles,points){const list=[],modes={};for(const [key,points,time,mode] of tiles){list.push([key,put(label,'overworld/'+key+'.png',encode(rgba(points)),time)]);modes[key]=mode}
 if(points!==null)put(label,'waypoints/WaypointData.dat',points,T+(label===B?1000:0));spec.push({label,floor,tiles:list,modes})}
const k='day/1,1',tie='day/2,2';
folder(A,1,[[k,[[0,red],[1,red],[2,red],[4,red]],T,'full'],[tie,[[1,red]],T,'full']],wpFile([wp('source','normal',10)]));
folder(B,1,[[k,[[0,blue],[1,blue],[4,blue]],T+1000,'full'],[tie,[[1,blue]],T,'full']],wpFile([wp('target','normal',11)]));
folder(C,1,[[k,[[0,green],[3,purple]],T,'full'],[tie,[[0,green]],T,'full']],wpFile([]));
folder(D,1,[[k,[[1,yellow],[2,cyan],[5,white]],T+2000,'mask']],null);
folder(E,1,[[k,[[2,white],[6,white]],T+3000,'excluded']],Buffer.from('bad NBT'));
folder(F2,2,[[k,[[1,white],[2,white]],T+4000,'full']],null);
folder(U,null,[[k,[[1,white]],T+5000,'full']],null);
function sha(b){return createHash('sha256').update(b).digest('hex')}
function beforeHashes(){return files.map(f=>{const p=path.join(before,f.webkitRelativePath.slice(3));return [p,sha(fs.readFileSync(p)),fs.statSync(p).mtimeMs]})}
(async()=>{
 let count=0;function check(cond,name){assert(cond,name);count++;console.log('ok',name)}
 const initial=beforeHashes(),ctx=create();ctx.spec=spec;ctx.files=files;
 await vm.runInContext('jmFixStart(files)',ctx);
 const J=ctx.__jmFix;
 check(J?.result==='zips'&&J.audit.available&&J.audit.verified===false&&ctx.__jmFixState.phase==='ready','audit prepared, not yet independently verified');
 const dl=ctx.el.jmFixDl.querySelector('[data-jmaudit]');check(dl&&dl.click()===true,'audit download callback');
 for(const b of ctx.el.jmFixDl.querySelectorAll('[data-jmfix]'))await b.click();
 check(ctx.downloads.size===J.zips.length+1&&J.zips.length>=2,'real ZIP writer, multiple ZIPs plus separate audit JSON');
 const reportName=[...ctx.downloads.keys()].find(n=>n.endsWith('_audit.json'));const report=JSON.parse(await ctx.downloads.get(reportName).text());
 const p=report.outputs.find(x=>x.path===C+'/overworld/'+k+'.png');check(p.added===3&&p.conflict===2&&Object.fromEntries(p.chosen)[D]===1&&Object.fromEntries(p.chosen)[A]===1&&Object.fromEntries(p.chosen)[B]===1,'target per-source counts and conflict totals');
 const ts=report.tiles.find(t=>t.key===k&&t.floor===1);check(ts.sources.find(s=>s.folder===D).mode==='mask'&&ts.sources.find(s=>s.folder===E).mode==='excluded'&&!ts.sources.some(s=>s.folder===F2||s.folder===U),'partial/excluded and cross-floor evidence');
 check(report.outputs.find(x=>x.path===C+'/overworld/'+tie+'.png').chosen[0][0]===B,'equal mtime stable tie picks later folder');
 check(report.waypoints.length===1&&report.outputs.filter(o=>o.kind==='waypoint').length===3,'waypoint outputs, including two-source additions');
 check(ts.sources.find(s=>s.folder===D).mask.startsWith('z:'),'real report uses compressed mask');
 const noCompression=create();noCompression.CompressionStream=undefined;const unavailable=await vm.runInContext('jmAuditMask(new Uint8Array(262144).fill(1))',noCompression);
 const badCompression=create();badCompression.CompressionStream=function(){throw Error('simulated codec failure')};const failedCodec=await vm.runInContext('jmAuditMask(new Uint8Array(262144).fill(1))',badCompression);
 check(unavailable===failedCodec&&unavailable.length===43692&&Buffer.from(unavailable,'base64').equals(Buffer.alloc(32768,255)),'unavailable or failed compressor falls back to exact raw mask');
 check(report.unknown.includes(U)&&report.unresolved.find(s=>s.floor===1).wpMissing.includes(D),'unresolved evidence preserved');
 for(const [n,b] of ctx.downloads)fs.writeFileSync(path.join(root,n),Buffer.from(await b.arrayBuffer()));
 fs.writeFileSync(path.join(root,'fixture.json'),JSON.stringify({report:reportName,zips:J.zips,focus:p.path,tie:C+'/overworld/'+tie+'.png',waypoint:A+'/waypoints/WaypointData.dat'}));
 const old=dl.onclick;ctx.spec=[spec[0]];await vm.runInContext('jmFixStart(files)',ctx);check(old()===false,'stale report callback refused');
 const fctx=create();fctx.spec=spec;fctx.files=files;vm.runInContext('jmFixAudit=async()=>{throw Error("test report failed")}',fctx);await vm.runInContext('jmFixStart(files)',fctx);
 check(fctx.__jmFix.result==='zips'&&!fctx.__jmFix.audit.available&&!fctx.__jmFix.audit.verified&&fctx.el.jmFixDl.querySelector('[data-jmaudit]')===null&&fctx.el.jmFixNote.textContent.includes('尚未獨立驗證'),'report failure visibly unverified, repair ZIPs retained');
 check(JSON.stringify(initial)===JSON.stringify(beforeHashes()),'all original input files and mtimes unchanged');
 const large=await vm.runInContext(`(async()=>{
   const m=new Uint8Array(262144);let x=123456789;for(let i=0;i<m.length;i++){x^=x<<13;x^=x>>>17;x^=x<<5;m[i]=x&1}
   const raw=await jmAuditMask(m);if(raw.startsWith("z:"))throw Error("expected incompressible fallback");
   const h={label:"Triggers_X",floor:1,tiles:new Map(),shown:new Set(),site:new Set(),hold:new Set(),excl:new Set(),ok:new Map()},e={label:"Triggers_Y",floor:1,tiles:new Map(),shown:new Set(),site:new Set(),hold:new Set(),excl:new Set(),ok:new Map()};
   const f=new File(["synthetic"],"source.png",{lastModified:1}),items=[],rows=[];
   for(let i=0;i<800;i++){const k="day/"+i+",0",name=e.label+"/overworld/"+k+".png";h.tiles.set(k,f);h.ok.set(k,m);items.push({name,e,trace:{added:1,chosen:[[h.label,1]]},conf:0});rows.push(["1|overworld/"+k+".png","test",null])}
   const b=await jmFixAudit("20261129_0000_abcd",[{zip:"test.zip",items}],{names:[h.label,e.label],parts:[{files:rows}]},new Map([[1,[h,e]]]),new Map(),[],[]);
   const r=JSON.parse(await b.text());return {bytes:b.size,tiles:r.tiles.length,outputs:r.outputs.length,raw:r.tiles.every(t=>t.sources[0].mask===raw)}
 })()`,ctx);check(large.bytes>32*1048576&&large.tiles===800&&large.outputs===800&&large.raw,'over 32 MiB report retained without truncation');console.log('LARGE_REPORT',JSON.stringify(large));
 console.log(`TOTAL ${count}/${count} PASS; subject SHA256 ${sha(source)}; fixture ${root}`);
})().catch(e=>{console.error(e);process.exitCode=1});
