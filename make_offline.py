"""Generate a standalone local editor from the bundled demo catalog only."""
from pathlib import Path
import sys,json
from backend import Backend

root=Path(__file__).parent
demo=Backend(':memory:',True)
data=demo.edit({})[1]
data.update(codes={},pin='',fingerprint='',channels=[])
templates={k:json.loads((root/v).read_text(encoding='utf-8')) for k,v in {
 'Command Desk':'Command-Desk.json','Flow':'Flow.json','Everyday':'Everyday.json','Orbit':'Orbit.json','Focus':'Focus.json','Studio Pro':'Studio-Pro.json',
 'Productivity':'Productivity.json','Studio':'Studio-example.json'}.items()}
payload=json.dumps([data,templates,demo.tools({'apps':True})],ensure_ascii=True).replace('<',r'\u003c')
demo.db.close()
s=(root/'studio.html').read_text(encoding='utf-8').replace('<!-- productivity -->',(root/'smart26.html').read_text(encoding='utf-8'))
s=s.replace('<title>Pulse Deck Studio</title>',"""<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; img-src data:; connect-src 'none'; base-uri 'none'; form-action 'none'">
<title>Pulse Deck Offline Editor</title>
<style>#syncLabel,#personal19,#control18,#audio14,#devices,#pair,#openTools,#schedule12,#versions,#tools,#save,#refreshApps,details:has(#obsPass){display:none!important}#backup{background:#cafa7c;color:#121619}</style>""")
s=s.replace('STUDIO 2.6.1','OFFLINE 2.6.1').replace('>Export</button>','>Export dashboard</button>')
s=s.replace("key=location.hash.slice(1)||sessionStorage.editor","key=''").replace("sessionStorage.editor=key;history.replaceState(null,'','/')","")
a=s.index('async function request(body)')
b=s.index('const clamp=',a)
s=s[:a]+'const [initial14,templates14,apps14]='+payload+'\n'+"""async function request(body){
 if(!Object.keys(body).length)return structuredClone(initial14)
 if(body.template)return structuredClone(templates14[body.template])
 if(body.tools&&Object.keys(body.tools).length===0)throw Error()
 if(body.tools?.icons){
 const v=body.tools.icons,entries=JSON.parse(localStorage.deckLibrary22||'[]')
 if(v.op==='add'){
 if(!v.name||entries.length>=48||entries.some(e=>e.name.toLowerCase()===v.name.toLowerCase()))throw Error()
 entries.push(v)
 }
 if(v.op==='remove'){const i=entries.findIndex(e=>e.name===v.name);if(i>=0)entries.splice(i,1)}
 if(v.op!=='list')localStorage.deckLibrary22=JSON.stringify(entries)
 return {entries,local:true}
 }
 if(body.tools?.apps)return apps14
 if(body.preview){
 const d=body.design
 if(!Array.isArray(d.pages)||d.pages.length<2||d.pages.length>8||d.tiles.length!==d.pages.length||body.layouts.length!==d.pages.length||!d.assets||!d.macros)throw Error()
 for(const [i,row] of d.tiles.entries()){
 if(row.length!==9||body.layouts[i].length!==9||row.some(t=>!Array.isArray(t.rect)||!widgetNames.includes(t.kind)))throw Error()
 }
 if(Object.values(d.assets).some(a=>!/^data:image[/](png|jpeg|gif);base64,/.test(a)))throw Error()
 return {}
 }
 throw Error('Requires Windows Studio')
}
"""+s[b:]
s=s.replace('No network adapter. Connect and restart.','Edit locally · Export to keep changes')
s=s.replace('Save to PC','Export').replace('Save to publish','Export to keep changes')
Path(sys.argv[1]).write_text(s,encoding='utf-8')
