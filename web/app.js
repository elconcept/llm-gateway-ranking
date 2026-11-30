"use strict";
const $=id=>document.getElementById(id);
const esc=x=>String(x??"N/D").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const safeRepo=x=>/^[\w.-]+\/[\w.-]+$/.test(x);
const fmt=x=>x==null?"N/D":typeof x==="number"?x.toLocaleString("pl-PL"):esc(x);
let data={projects:[]};
function show(p){
 const d=$("detail"); d.hidden=false;
 const slug=p.repo.replace("/","--");
 const safeUrl="https://github.com/"+p.repo;
 d.innerHTML="<button id='close'>Zamknij</button><h2>"+esc(p.repo)+"</h2><p>"+esc(p.description)+"</p><p><a href='"+safeUrl+"'>GitHub</a> · <a href='reports/"+slug+".json'>JSON</a> · <a href='reports/"+slug+".md'>Raport MD</a></p><p>SHA: "+esc(p.sha)+" · status: "+esc(p.status)+"</p><h3>Oceny</h3>"+Object.entries(p.scores||{}).map(([k,v])=>"<p><b>"+esc(k)+": "+fmt(v.score)+"</b> — "+esc(v.reason)+"</p>").join("")+"<h3>Dowody w kodzie</h3>"+Object.entries(p.code?.evidence||{}).map(([k,v])=>"<p>"+esc(k)+": "+v.map(h=>"<a href='"+safeUrl+"/blob/"+encodeURIComponent(p.sha)+"/"+h.path.split("/").map(encodeURIComponent).join("/")+"#L"+Number(h.line)+"'>"+esc(h.path)+":"+Number(h.line)+"</a>").join(" · ")+"</p>").join("")+"<h3>Analiza semantyczna i metryki</h3><pre>"+esc(JSON.stringify({semantic:p.semantic,maintainers:p.maintainers,pr:p.pr,first_commit:p.first_commit,opinions:p.opinions,errors:p.errors},null,2))+"</pre>";
 $("close").onclick=()=>{d.hidden=true;history.replaceState(null,"",location.pathname)};d.scrollIntoView({behavior:"smooth"});history.replaceState(null,"","#"+encodeURIComponent(p.repo));
}
function render(){
 const q=$("q").value.toLowerCase(), type=$("type").value,status=$("status").value,sort=$("sort").value;
 const value=p=>sort==="maintainers"?p.maintainers?.observed:p[sort];
 const rows=data.projects.filter(p=>safeRepo(p.repo)&&(!type||p.type===type)&&(!status||p.status===status)&&(!q||[p.repo,p.description,p.type].join(" ").toLowerCase().includes(q))).sort((a,b)=>{let x=value(a),y=value(b);if(x==null)return y==null?0:1;if(y==null)return -1;return typeof x==="number"?y-x:sort==="repo"?String(x).localeCompare(y):String(y).localeCompare(x)});
 $("rows").innerHTML=rows.map(p=>"<tr><td><button class='link' data-repo='"+esc(p.repo)+"'>"+esc(p.repo)+"</button><br><small>"+esc((p.description||"").slice(0,100))+"</small></td><td>"+esc(p.type)+"<br><small>"+esc(p.status)+(p.archived?" / archived":"")+"</small></td><td>"+fmt(p.average)+" <small>"+esc(p.coverage??"")+"/9</small></td><td>"+fmt(p.stars)+"</td><td>"+fmt(p.forks)+"</td><td>"+fmt(p.maintainers?.observed)+"</td><td>"+(p.pr?.merge_rate==null?"N/D":Math.round(p.pr.merge_rate*100)+"%")+"</td><td>"+esc(p.last_commit?.slice(0,10))+"</td><td>"+esc(p.semantic?.status)+"</td></tr>").join("");
 document.querySelectorAll("[data-repo]").forEach(b=>b.onclick=()=>show(data.projects.find(p=>p.repo===b.dataset.repo)));
}
fetch("data/catalog.json").then(r=>{if(!r.ok)throw Error(r.status);return r.json()}).then(x=>{data=x;$("stats").innerHTML=[["Projekty",x.projects.length],["Audyt statyczny",x.counts.complete],["Do weryfikacji",x.counts["needs-review"]],["Kolejka",x.counts.queued],["Błędy",x.counts.error+x.counts["runner-missing"]],["Analiza LLM",x.projects.filter(p=>p.semantic?.status==="complete").length]].map(([k,v])=>"<div class='stat'><b>"+fmt(v)+"</b>"+esc(k)+"</div>").join("");$("updated").textContent="Snapshot: "+x.generated_at+" | metodologia "+x.methodology;render();let p=x.projects.find(p=>p.repo===decodeURIComponent(location.hash.slice(1)));if(p&&safeRepo(p.repo))show(p)}).catch(e=>$("updated").textContent="Nie udało się odczytać katalogu: "+e.message);
["q","type","status","sort"].forEach(id=>$(id).addEventListener(id==="q"?"input":"change",render));