(() => {
const root=document.getElementById("devWorkspace");
root.innerHTML=`
<h2>Developer Workspace</h2>
<p>GitHub files, editor and AI tools. Use your studio access token. GitHub credentials stay on the server.</p>
<label>Studio access token <input id="wsToken" type="password" autocomplete="off"></label>
<label>OpenRouter API key <input id="wsApiKey" type="password" autocomplete="off" placeholder="Paste your OpenRouter key"></label>
<div class="actions"><button id="wsSaveKey">Save API key on server</button><button id="wsKeyStatus" class="secondary">Check key status</button></div>
<div class="actions"><button id="wsConnect">Load repositories</button></div>
<label>Repository <select id="wsRepo"><option value="">Select repository</option></select></label>
<label>Branch <input id="wsBranch" value="main"></label>
<button id="wsTree">Load files</button>
<label>File <select id="wsFiles"><option value="">Select file</option></select></label>
<button id="wsOpen">Open file</button>
<p id="wsStatus" role="status">Ready.</p>
<div id="wsTabs" class="actions"></div>
<div id="wsMonaco" style="height:420px;display:none;border:1px solid #526082"></div>
<textarea id="wsEditor" spellcheck="false" placeholder="Open a file to edit"></textarea>
<div class="actions"><button id="wsCommit">Commit current file</button></div>
<label>AI model <select id="wsModel"><option value="">Server default</option></select></label>
<button id="wsLoadModels">Load models</button>
<label>Ask AI about this file <textarea id="wsQuestion" style="min-height:75px" placeholder="Your coding question"></textarea></label>
<div class="actions"><button id="wsChat">Ask AI</button><button id="wsFix">Suggest fix</button><button id="wsApply" disabled>Apply suggested fix</button></div>
<pre id="wsAnswer" style="white-space:pre-wrap;overflow-wrap:anywhere"></pre>`;
const el=id=>document.getElementById("ws"+id);
const tabs=new Map();let active="",editor=null,proposal=null,busy=false;
const status=s=>el("Status").textContent=s;
const token=()=>el("Token").value;
async function api(path,body){
 if(!token())throw Error("Enter studio access token");
 const r=await fetch(path,{method:body?"POST":"GET",headers:{Authorization:"Bearer "+token(),...(body?{"Content-Type":"application/json"}:{})},body:body?JSON.stringify(body):undefined,redirect:"error",credentials:"same-origin"});
 const d=await r.json();if(!r.ok)throw Error(typeof d.detail==="string"?d.detail:"Request failed ("+r.status+")");return d;
}
function action(id,fn){el(id).onclick=async()=>{if(busy)return;busy=true;try{await fn();}catch(e){status(e.message);}finally{busy=false;}};}
function current(){return tabs.get(active);}
function value(){return editor?editor.getValue():el("Editor").value;}
function setValue(v){if(editor)editor.setValue(v);else el("Editor").value=v;}
function save(){if(current())current().content=value();}
function render(){el("Tabs").replaceChildren();for(const [k,f] of tabs){const b=document.createElement("button");b.className=k===active?"":"secondary";b.textContent=f.path+(f.content!==f.original?" *":"");b.onclick=()=>{if(busy)return;save();active=k;setValue(current().content);language(current().path);proposal=null;el("Apply").disabled=true;render();};el("Tabs").append(b);}}
function language(path){if(editor&&window.monaco){const ext=path.split(".").pop();monaco.editor.setModelLanguage(editor.getModel(),({js:"javascript",ts:"typescript",py:"python",html:"html",css:"css",json:"json",md:"markdown",yml:"yaml",yaml:"yaml",tsx:"typescript",jsx:"javascript"})[ext]||"plaintext");}}
function resetTabs(){tabs.clear();active="";setValue("");render();proposal=null;el("Apply").disabled=true;}
function fill(select,items){select.replaceChildren();for(const [v,t] of items){const o=document.createElement("option");o.value=v;o.textContent=t;select.append(o);}}
action("Connect",async()=>{if([...tabs.values()].some(f=>f.content!==f.original)&&!confirm("Discard open edits?"))return;const d=await api("/workspace/repos");resetTabs();fill(el("Repo"),[["","Select repository"],...d.map(x=>[x.name,x.name])]);el("Repo").onchange=()=>{const o=d.find(x=>x.name===el("Repo").value);if(o)el("Branch").value=o.branch;};if(d.length){el("Repo").value=d[0].name;el("Branch").value=d[0].branch;}status("Repositories loaded.");});
action("Tree",async()=>{const q=new URLSearchParams({repo:el("Repo").value,branch:el("Branch").value});const d=await api("/workspace/tree?"+q);fill(el("Files"),[["","Select file"],...d.files.map(p=>[p,p])]);status(d.truncated?"File list truncated by GitHub.":"Files loaded.");});
action("Open",async()=>{const repo=el("Repo").value,branch=el("Branch").value,path=el("Files").value;if(!repo||!branch||!path)throw Error("Select repository, branch and file.");save();const k=JSON.stringify([repo,branch,path]);if(!tabs.has(k)){const d=await api("/workspace/file?"+new URLSearchParams({repo,branch,path}));tabs.set(k,{repo,branch,path,sha:d.sha,content:d.content,original:d.content});}active=k;setValue(current().content);language(path);proposal=null;el("Apply").disabled=true;render();status("File opened.");});
action("Commit",async()=>{const f=current();if(!f)throw Error("Open a file first.");save();if(f.content===f.original)throw Error("No changes.");if(!confirm("Commit "+f.path+" to "+f.repo+" / "+f.branch+"?"))return;const d=await api("/workspace/commit",{repo:f.repo,branch:f.branch,path:f.path,sha:f.sha,content:f.content,message:"Update "+f.path+" via iFixAi Studio"});f.sha=d.sha;f.original=f.content;render();status("Committed: "+d.commit);});
action("SaveKey",async()=>{const key=el("ApiKey").value.trim();if(!key)throw Error("Paste your OpenRouter API key first.");await api("/ai/configure",{api_key:key});el("ApiKey").value="";status("API key saved in server memory. It is not stored in the browser or GitHub.");});
action("KeyStatus",async()=>{const d=await api("/ai/status");status(d.configured?"OpenRouter API key is configured on this running server.":"OpenRouter API key is not configured.");});
action("LoadModels",async()=>{const d=await api("/ai/models");fill(el("Model"),[["","Server default"],...d.models.map(m=>[m,m])]);status("Models loaded.");});
async function ai(task,code){if(!confirm("Send this code to the configured AI provider?"))throw Error("Cancelled.");return await api("/ai/review",{task,code,model:el("Model").value||null});}
action("Chat",async()=>{if(!current())throw Error("Open a file first.");save();const q=el("Question").value.trim();if(!q)throw Error("Enter a question.");const d=await ai("chat",("Question: "+q+"\n\nCode:\n"+current().content).slice(0,16000));el("Answer").textContent=d.report;status("AI response ready.");});
action("Fix",async()=>{if(!current())throw Error("Open a file first.");save();if(current().content.length>16000)throw Error("AI limit is 16000 characters.");const d=await ai("fixcode",current().content);proposal={key:active,original:current().content,code:d.report};el("Answer").textContent=d.report;el("Apply").disabled=false;status("Review the suggested code before applying.");});
action("Apply",async()=>{save();if(!proposal||proposal.key!==active||proposal.original!==current()?.content)throw Error("File changed; request a new fix.");if(!confirm("Replace editor content with AI suggestion?"))return;setValue(proposal.code);save();proposal=null;el("Apply").disabled=true;render();status("Applied locally. Review and test before committing.");});
el("Editor").addEventListener("input",()=>{save();render();});
const loader=document.createElement("script");loader.src="https://cdn.jsdelivr.net/npm/monaco-editor@0.52.2/min/vs/loader.js";
loader.onload=()=>{try{require.config({paths:{vs:"https://cdn.jsdelivr.net/npm/monaco-editor@0.52.2/min/vs"}});require(["vs/editor/editor.main"],()=>{const v=el("Editor").value;el("Monaco").style.display="block";el("Editor").style.display="none";editor=monaco.editor.create(el("Monaco"),{value:v,theme:"vs-dark",automaticLayout:true,language:"plaintext",minimap:{enabled:false}});editor.onDidChangeModelContent(()=>{save();render();});if(current())language(current().path);},()=>status("Monaco unavailable; basic editor remains available."));}catch(e){status("Basic editor available.");}};
loader.onerror=()=>status("Monaco unavailable; basic editor remains available.");document.head.append(loader);
})();
