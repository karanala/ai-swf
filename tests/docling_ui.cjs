// Exercise the browser's actual Docling-file intake and approval against disposable Git.
const fs=require('node:fs'),os=require('node:os'),path=require('node:path'),cp=require('node:child_process'),assert=require('node:assert/strict');
const base=path.resolve(__dirname,'..');
const js=fs.readFileSync(path.join(base,'prototype/index.html'),'utf8').match(/<script>([\s\S]*?)<\/script>/)[1].split('window.matchMedia(')[0];
const fields={pop:{close(){}},flowReason:{value:'Synthetic reviewed evidence'},flowVal:{checked:false},
 allNeeds:{checked:true},projectError:{},importStatus:{},projectName:{value:'Structured fixture'},
 projectType:{value:'Item definition'},projectText:{value:'',dataset:{},isConnected:true},flowItem:{value:'ignored'}};
const document={documentElement:{dataset:{ollama:'local',git:'local'}},getElementById:id=>fields[id],addEventListener(){}};
const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'tn-docling-'));
const driver=`import json,runpy,sys,pathlib
m=runpy.run_path('prototype/local.py')
v=m['Vault'](m['secret'],pathlib.Path(sys.argv[1])/'artifacts.git')
def mock(b):
    if b['mode']=='extract':
        return dict(model='fixture',digest='test',rows={x['id']:['The pump shall stop.'] if 'shall' in x['text'] else [] for x in b['sources']})
    return dict(model='fixture',text='The pump shall stop.')
q=json.load(sys.stdin)
if q['action']=='workflow':
    runner=m['Recovery'](v,'',mock,lambda t:None)
    result=runner.command(q)
    if runner.worker:
        runner.worker.join()
        assert 'held' not in runner.status['state'].lower(), runner.status
else:
    result=v.service(q)
print(json.dumps(result))`;
async function request(route,opts){
 assert.equal(route,'/artifacts');
 const result=JSON.parse(cp.execFileSync(process.env.TN_PYTHON||'python3',['-I','-B','-c',driver,tmp],{cwd:base,input:opts.body,encoding:'utf8'}));
 return {ok:true,json:async()=>result}
}
const texts=['Description','[SWS_Dcm_00100] ⌈The pump shall stop.⌋','[SWS_Dcm_00200] ⌈The pump shall stop.⌋'].map((text,i)=>({self_ref:'#/texts/'+i,text,label:'text',children:[]}));
const raw=JSON.stringify({schema_name:'DoclingDocument',name:'Fixture',texts,body:{children:texts.map(t=>({$ref:t.self_ref}))}});
const file={name:'fixture.json',size:Buffer.byteLength(raw),arrayBuffer:async()=>new TextEncoder().encode(raw).buffer};
new Function('fields','document','fetch','assert','crypto','file',js+`
return (async()=>{
 render=()=>{};notify=m=>{throw Error(m)};navigate=view=>{s.view=view};
 await readProject(file);
 assert(fields.projectText.readOnly);
 assert(fields.projectText.structuredPreview);
 assert.match(fields.importStatus.textContent,/2 definition candidates/);
 await createProject();
 assert(s.gitHead);const id=s.project.id;
 await flowAction('start');
 await loadProject(id);
 const f=pipeline();
 assert.equal(f.doc.done,f.doc.batches.length);
 assert.equal(f.doc.rows[0].length,0);
 assert.equal(documentRows(f).items.length,2);
 assert.equal(sourcePart(f,1).evidence.definition.id,'SWS_Dcm_00100');
 assert(docTable(f).includes('SWS_Dcm_00200'));
 assert(docExport(f).structuredSource.inputSha256);
 await flowAction('approve');
 await loadProject(id);
 assert.equal(nextStage(),1);
 assert.equal(pipeline().approved[0].register[0].originalId,'SWS_Dcm_00100');
 assert.equal(pipeline().approved[0].register[1].originalId,'SWS_Dcm_00200');
 assert(stageBasis(pipeline(),1));
 console.log('Passed structured JSON intake, source evidence, original IDs and approval via local Git.');
})()
`)(fields,document,request,assert,require('crypto'),file).catch(e=>{console.error(e.stack);process.exitCode=1}).finally(()=>fs.rmSync(tmp,{recursive:true,force:true}));
