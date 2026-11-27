/* Local browser walk: real controls, import/export and gallery links; no remote service. */
const {spawn, spawnSync} = require('node:child_process');
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const assert = require('node:assert/strict');
const {pathToFileURL} = require('node:url');
const root = path.resolve(__dirname, '../../..');
const chrome = process.env.CHROME_PATH || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const pythonArg = process.argv.indexOf('--python');
const python = pythonArg >= 0 ? process.argv[pythonArg + 1] : (process.env.PYTHON || 'python3');
const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'eric-official-chrome-'));
const browser = spawn(chrome, ['--headless', '--disable-gpu', '--no-first-run', '--no-default-browser-check', '--remote-debugging-port=0', '--user-data-dir='+profile, 'about:blank'], {stdio:'ignore'});
let socket;
const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));
(async () => {
  const active = path.join(profile,'DevToolsActivePort');
  for(let i=0;i<150 && !fs.existsSync(active);i++) await sleep(100);
  assert(fs.existsSync(active),'Chrome did not expose a local debugging endpoint');
  const port = fs.readFileSync(active,'utf8').split('\n')[0];
  const targets = await (await fetch('http://127.0.0.1:'+port+'/json/list')).json();
  socket = new WebSocket(targets.find(t=>t.type==='page').webSocketDebuggerUrl);
  await new Promise((resolve,reject)=>{socket.addEventListener('open',resolve,{once:true});socket.addEventListener('error',reject,{once:true});});
  let sequence=0;const pending=new Map();
  socket.addEventListener('message',event=>{const data=JSON.parse(event.data);const p=pending.get(data.id);if(p){pending.delete(data.id);data.error?p.reject(data.error):p.resolve(data.result);}});
  const send=(method,params={})=>new Promise((resolve,reject)=>{const id=++sequence;pending.set(id,{resolve,reject});socket.send(JSON.stringify({id,method,params}));});
  const run=async expression=>{const r=await send('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});if(r.exceptionDetails)throw new Error(JSON.stringify(r.exceptionDetails));return r.result.value;};
  const navigate=async file=>{await send('Page.navigate',{url:pathToFileURL(file).href});await sleep(300);for(let i=0;i<50;i++){if(await run('document.readyState')==='complete')return;await sleep(100);}throw new Error('Page did not load');};
  await navigate(path.join(root,'_LAYOUT_STUDIO/index.html'));

  const downloadDir=fs.mkdtempSync(path.join(os.tmpdir(),'eric-layout-export-'));
  await send('Browser.setDownloadBehavior',{behavior:'allow',downloadPath:downloadDir});
  const imported=async payload=>{
    await run(`(()=>{const dt=new DataTransfer();dt.items.add(new File([${JSON.stringify(JSON.stringify(payload))}],'review.layout.json',{type:'application/json'}));const input=document.querySelector('#importFile');input.files=dt.files;input.dispatchEvent(new Event('change'));})()`);
    await sleep(150);
  };
  const walks=[];
  for(const method of ['four_d','three_e','five_c']) for(const form of ['presentation','official_presentation']) {
    const type=method+'_'+form;
    const payload=JSON.parse(fs.readFileSync(path.join(root,'_DESIGN_SYSTEM/layouts',type+'.layout.json'),'utf8'));
    await imported(payload);
    assert.equal(await run(`document.querySelector('#deliverableType').value`),type);
    await run(`(()=>{const row=document.querySelector('#slotList [data-id="workshop-context"]');const input=row.querySelectorAll('input[type="number"]')[0];input.value='23';input.dispatchEvent(new Event('change'));})()`);
    await run(`document.querySelector('#exportBtn').click()`);
    const exported=path.join(downloadDir,type+'.layout.json');
    for(let i=0;i<60&&!fs.existsSync(exported);i++)await sleep(100);
    assert(fs.existsSync(exported),'export missing '+type);
    const saved=JSON.parse(fs.readFileSync(exported,'utf8'));
    assert.equal(saved.slots.find(s=>s.name==='contexto_workshop').x,23);
    await imported(saved);
    await run(`document.querySelector('#previewBtn').click()`);
    const reopened=await run(`JSON.parse(document.querySelector('#previewContent').textContent)`);
    assert.equal(reopened.slots.find(s=>s.name==='contexto_workshop').x,23);
    await run(`document.querySelector('#previewCloseBtn').click()`);
    walks.push(type+': import, edit context X, real export, reimport and preview');
  }
  await navigate(path.join(root,'_GALERIA/index.html'));
  for(const method of ['four_d','three_e','five_c']) for(const form of ['report','presentation','official_report','official_presentation']) {
    const type=method+'_'+form;
    await run(`document.querySelector('button[data-kind="${type}"]').click()`);
    assert(await run(`Array.from(document.querySelectorAll('iframe')).some(f=>f.getAttribute('src').includes(${JSON.stringify(type)}))`));
    assert.equal(await run(`document.querySelector('#alert').hidden`),true);
  }
  const output=path.join(__dirname,'evidence');fs.mkdirSync(output,{recursive:true});
  fs.writeFileSync(path.join(output,'walk.json'),JSON.stringify({status:'PASS',studio:walks,gallery:'twelve report deliverables open with editable links'},null,2)+'\n');
  if(process.argv.includes('--capture')) {
    const cases=[
      ['dores','five_c_presentation',`Array.from(document.querySelectorAll('.sheet.slide')).find(s=>s.querySelector('h2')?.textContent.includes('Participantes descrevem'))`,1296,729],
      ['triangulacao','five_c_presentation',`Array.from(document.querySelectorAll('.sheet.slide')).find(s=>s.querySelector('table')&&s.querySelector('h2')?.textContent.includes('A escuta corrobora'))`,1296,729],
      ['propostas','five_c_presentation',`Array.from(document.querySelectorAll('.sheet.slide')).find(s=>s.querySelector('h2')?.textContent.includes('Os grupos propuseram'))`,1296,729],
      ['relatorio','five_c_report',`document.querySelector('.sheet.document')`,1137,804],
    ];
    const captures=[];
    for(const [name,type,selector,width,height] of cases) {
      const folder=path.join(root,'_GALERIA/saida',type);
      const canonical=JSON.parse(fs.readFileSync(path.join(root,'_SAMPLES_ENTREGAVEIS',type,'input.json'),'utf8'));
      const file=canonical.metadata.artifact_id+'-v'+canonical.metadata.content_version+'.html';
      if(name==='relatorio') {
        // A referência é uma página de PDF; o HTML do relatório é uma leitura contínua.
        // Exibir a página atual, rasterizada na mesma escala da referência, sem redimensioná-la.
        const pngPath=path.join(profile,'report-page.png');
        const pdfPath=path.join(folder,file.replace(/\.html$/,'.pdf'));
        const rendered=spawnSync(python,['-c',"import sys,pypdfium2; doc=pypdfium2.PdfDocument(sys.argv[1]); doc[0].render(scale=1.35).to_pil().save(sys.argv[2])",pdfPath,pngPath],{encoding:'utf8'});
        assert.equal(rendered.status,0,rendered.stderr);
        const viewer=path.join(profile,'report-page.html');
        fs.writeFileSync(viewer,'<!doctype html><style>html,body{margin:0;background:white}img{display:block}</style><img src="report-page.png">');
        await send('Emulation.setDeviceMetricsOverride',{width,height,deviceScaleFactor:1,mobile:false});
        await navigate(viewer);
        const png=await send('Page.captureScreenshot',{format:'png',clip:{x:0,y:0,width,height,scale:1}});
        const target=path.join(__dirname,'captures','fewshot-'+name+'.running.png');
        fs.writeFileSync(target,Buffer.from(png.data,'base64'));
        captures.push({name,width,height,file:target,source:pdfPath,page:1,scale:1.35});
        continue;
      }
      await send('Emulation.setDeviceMetricsOverride',{width:Math.ceil(width/1.0125),height:Math.ceil(height/1.0125),deviceScaleFactor:1.0125,mobile:false});
      await navigate(path.join(folder,file));
      await run(`document.fonts.ready`);
      const rect=await run(`(()=>{const e=${selector};if(!e)throw Error('capture state missing');const r=e.getBoundingClientRect();return {x:r.x+scrollX,y:r.y+scrollY};})()`);
      const png=await send('Page.captureScreenshot',{format:'png',captureBeyondViewport:true,clip:{x:rect.x,y:rect.y,width:(width+(name==='relatorio'?1.01:.01))/1.0125,height:(height+.01)/1.0125,scale:1}});
      const target=path.join(__dirname,'captures','fewshot-'+name+'.running.png');
      fs.writeFileSync(target,Buffer.from(png.data,'base64'));
      captures.push({name,width,height,file:target});
    }
    fs.writeFileSync(path.join(output,'captures.json'),JSON.stringify(captures,null,2)+'\n');
  }
  console.log('PASS: six real context layout edits/exports/imports and twelve gallery types');
})().catch(error=>{console.error(error);process.exitCode=1;}).finally(()=>{if(socket)socket.close();browser.kill();});
