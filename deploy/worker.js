const BASE = "https://raw.githubusercontent.com/elconcept/llm-gateway-ranking/main/";
const STATIC = {"/":"web/index.html","/index.html":"web/index.html","/app.js":"web/app.js","/style.css":"web/style.css"};
const TYPES = {"web/index.html":"text/html; charset=utf-8","web/app.js":"text/javascript; charset=utf-8","web/style.css":"text/css; charset=utf-8"};
const headers = {"x-content-type-options":"nosniff","referrer-policy":"strict-origin-when-cross-origin","cache-control":"public, max-age=60"};
async function raw(path) {
  return fetch(BASE+path,{cf:{cacheEverything:true,cacheTtlByStatus:{"200-299":60,"404":0,"500-599":0}}});
}
function respond(body,type,status=200,extra={}) {
  return new Response(body,{status,headers:{...headers,"content-type":type,...extra}});
}
async function catalog() {
  const snapshot = await raw("data/catalog.json");
  if(snapshot.ok) {
    const data=await snapshot.json();
    if(data.schema===1&&Array.isArray(data.projects)) return data;
    throw new Error("Invalid snapshot");
  }
  if(snapshot.status!==404) throw new Error("Snapshot source HTTP "+snapshot.status);
  const seed = await raw("catalog/seeds.json");
  if(!seed.ok) throw new Error("Seed source HTTP "+seed.status);
  const items = await seed.json();
  const projects=[...new Map(items.map(p=>[p.repo.toLowerCase(),{...p,status:"queued",origins:[p.origin],average:null,coverage:0}])).values()];
  return {schema:1,methodology:"1.0 (kandydaci przed audytem)",generated_at:"oczekuje na pierwszy snapshot z GitHub Actions",projects,counts:{complete:0,"needs-review":0,error:0,queued:projects.length,"runner-missing":0},publication_status:"awaiting-first-audit",discovery:{missing:[],errors:[]}};
}
export default {async fetch(request) {
  if(!["GET","HEAD"].includes(request.method)) return respond("Method not allowed","text/plain",405,{"allow":"GET, HEAD"});
  const url = new URL(request.url);
  const p=url.pathname;
  try {
    let response;
    if(Object.hasOwn(STATIC,p)) {
      const file=STATIC[p], result=await raw(file);
      if(!result.ok) throw new Error("Static source HTTP "+result.status);
      response=respond(result.body,TYPES[file]);
    } else if(p==="/data/catalog.json") {
      const data=await catalog();
      response=respond(JSON.stringify(data),"application/json; charset=utf-8",200,{"x-catalog-state":data.publication_status||"snapshot"});
    } else if(/^\/reports\/[\w.-]+--[\w.-]+\.(json|md)$/.test(p)) {
      const data=await catalog();
      const slug=p.slice(9).replace(/\.(json|md)$/,"");
      const project=data.projects.find(x=>x.repo.replace("/","--")===slug);
      if(!project) return respond("Not found","text/plain",404);
      if(p.endsWith(".json")) response=respond(JSON.stringify(project,null,2),"application/json; charset=utf-8");
      else {
        const lines=["# "+project.repo,"","Status: "+(project.status||"unknown"),"","SHA: "+(project.sha||"N/D"),"","Ocena: "+(project.average??"N/D"),"","## Oceny"];
        for(const [k,v] of Object.entries(project.scores||{})) lines.push("- "+k+": "+(v.score??"N/D")+" — "+v.reason);
        lines.push("","## Dowody w kodzie");
        for(const [k,hits] of Object.entries(project.code?.evidence||{})) for(const hit of hits) lines.push("- "+k+": https://github.com/"+project.repo+"/blob/"+project.sha+"/"+hit.path.split("/").map(encodeURIComponent).join("/")+"#L"+hit.line);
        lines.push("","Pełne dane: "+url.origin+p.replace(/\.md$/,".json"));
        response=respond(lines.join("\n")+"\n","text/plain; charset=utf-8");
      }
    } else return respond("Not found","text/plain",404);
    return request.method==="HEAD"?new Response(null,{status:response.status,headers:response.headers}):response;
  } catch(e) {return respond("Source unavailable; retry shortly.","text/plain; charset=utf-8",503,{"cache-control":"no-store"});}
}};