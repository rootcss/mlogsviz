import json
from html import escape
from pathlib import Path
from typing import Any


def render_html(data: dict[str, Any], sources: list[Path]) -> str:
    payload = json.dumps(data, ensure_ascii=True).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    source_text = escape("\n".join(str(p) for p in sources))

    template = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>mlogviz</title>
<style>
:root{--font-main:"Avenir Next",Avenir,"Segoe UI",ui-sans-serif,-apple-system,BlinkMacSystemFont,sans-serif;--font-mono:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
body{margin:0;font-family:var(--font-main);background:#f6f7f4;color:#162019}
.wrap{max-width:1480px;margin:0 auto;padding:22px}
.title{background:#1f4d3a;color:#eef6f1;padding:16px;border-radius:10px}
.title h1{margin:0;font-size:32px;line-height:1.1}
.subtitle{margin-top:6px;font-size:15px;opacity:.92}
.tabs,.subtabs{display:flex;gap:8px;flex-wrap:wrap;margin:12px 0}
.tabs{gap:12px}
.tab-btn,.subtab-btn{border:1px solid #cad4cd;background:#fff;border-radius:999px;padding:7px 12px;cursor:pointer;font-size:12px;color:#111}
.tab-btn{padding:8px 18px;font-size:13px;font-weight:600;border:1px solid #afc0b5;box-shadow:none;transition:all .12s ease}
.tab-btn:hover{border-color:#7f988a;transform:none}
.tab-btn.active{background:#2d6a4f;color:#fff;border-color:#2d6a4f;box-shadow:0 2px 6px rgba(45,106,79,.14)}
.subtab-btn.active{background:#2d6a4f;color:#fff;border-color:#2d6a4f}
.subtab-btn:disabled{opacity:.45;cursor:not-allowed;background:#f4f6f5;color:#6f7672;border-color:#d7ded8}
.tab-content,.subtab-content{display:none;background:#fff;border:1px solid #d7ded8;border-radius:10px;padding:14px;color:#162019}
.tab-content.active,.subtab-content.active{display:block}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:8px}
.card{border:1px solid #d7ded8;border-radius:8px;padding:8px;background:#fff;color:#162019}
.k{font-size:12px;color:#5b685f}.v{font-size:20px;font-weight:700;color:#162019}
.table-wrap{max-height:560px;overflow:auto;border:1px solid #d7ded8;border-radius:8px;background:#fff}
table{width:100%;border-collapse:collapse;font-size:12px;color:#162019}
th,td{text-align:left;border-bottom:1px solid #e7ece8;padding:7px 8px;vertical-align:top}
th{position:sticky;top:0;background:#f1f5f2}
th.sortable{cursor:pointer;user-select:none}
canvas{width:100%;max-width:100%;border:1px solid #d7ded8;border-radius:8px;background:#fff}
.mono{font-family:var(--font-mono);word-break:break-all}
.source-path{font-size:11px;opacity:.8;margin-top:8px}
.controls{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin:8px 0}
.controls input,.controls button{border:1px solid #cad4cd;border-radius:12px;padding:7px 10px;background:#fff;color:#111;font-size:13px}
.controls select{border:1px solid #cad4cd;border-radius:12px;padding:7px 10px;background:#fff;color:#111;font-size:13px}
.controls button{cursor:pointer}
.empty-note{padding:12px;color:#6b746f;border:1px dashed #d7ded8;border-radius:8px;background:#fafcfb}
.client-block{border:1px solid #d7ded8;border-radius:8px;padding:10px;margin:8px 0;background:#fcfdfc}
.plot-wrap{position:relative}
.plot-legend{display:flex;flex-wrap:wrap;gap:8px;max-height:132px;overflow:auto;margin:8px 0}
.legend-btn{display:inline-flex;align-items:center;gap:6px;border:1px solid #cad4cd;border-radius:999px;background:#fff;padding:4px 10px;cursor:pointer;color:#23352a}
.legend-btn.off{opacity:.45}
.legend-swatch{width:9px;height:9px;border-radius:50%}
.legend-count{font-size:11px;color:#5b685f}
.plot-tip{position:absolute;pointer-events:none;background:#163025;color:#eef6f1;font-size:11px;padding:6px 8px;border-radius:8px;box-shadow:0 2px 6px rgba(0,0,0,.25);display:none;max-width:360px}
.plot-help{font-size:12px;color:#4a5a51;margin-bottom:6px}
.plot-main{display:grid;grid-template-columns:minmax(0,1fr) 340px;gap:12px;align-items:start}
.plot-selection{border:1px solid #d7ded8;border-radius:8px;background:#fff;padding:10px;position:sticky;top:12px}
.plot-selection h4{margin:0 0 8px 0;font-size:14px}
.plot-selection .meta{font-size:12px;color:#49584f;line-height:1.4;margin-bottom:8px}
.plot-selection pre{margin:0;white-space:pre-wrap;overflow-wrap:anywhere;background:#f7faf8;border:1px solid #e7ece8;border-radius:6px;padding:8px;max-height:300px;overflow:auto;font-size:11px;line-height:1.3}
@media (max-width:900px){
  .wrap{padding:12px}
  .tab-btn{font-size:12px;padding:7px 12px}
  .table-wrap{max-height:460px}
  .plot-main{grid-template-columns:1fr}
  .plot-selection{position:static}
}
</style>
</head>
<body>
<div class="wrap">
<div class="title"><h1>mlogviz</h1><div class="subtitle">mongodb server log insights</div><p class="mono source-path">__SOURCES__</p></div>
<div class="tabs">
<button class="tab-btn active" data-tab="overview">Overview</button>
<button class="tab-btn" data-tab="loginfo">Log Info</button>
<button class="tab-btn" data-tab="visuals">Query Plot</button>
<button class="tab-btn" data-tab="experimental">Experimental</button>
</div>
<section id="overview" class="tab-content active">
<div id="overviewCards" class="grid"></div>
<h3>Metadata</h3><div class="table-wrap"><table id="metaTable"></table></div>
</section>
<section id="loginfo" class="tab-content"><h2>Log Info</h2><div id="logInfoSubtabs" class="subtabs"></div><div id="logInfoPanels"></div></section>
<section id="experimental" class="tab-content"><h2>Experimental</h2><div id="experimentalSubtabs" class="subtabs"></div><div id="experimentalPanels"></div></section>
<section id="visuals" class="tab-content">
<div class="controls">
<label>Group By <select id="groupBy"><option value="namespace">namespace</option><option value="operation">operation</option><option value="component">component</option></select></label>
<label><input id="logScale" type="checkbox" checked> log y-scale</label><span id="plotMeta"></span>
<label>Y Focus <select id="yFocus"><option value="100">full</option><option value="99" selected>p99</option><option value="95">p95</option></select></label>
</div>
<div class="plot-help">Plot tips: hover for preview, click a point for full details, click legend chips to hide/show series, use Y Focus for outliers.</div>
<div class="plot-main">
<div class="plot-wrap"><canvas id="scatter" width="1180" height="520"></canvas><div id="plotTip" class="plot-tip"></div></div>
<aside id="plotSelection" class="plot-selection"><h4>Selected Point</h4><div class="meta">Click a point to inspect the full query/log line here.</div></aside>
</div>
<div id="plotLegend" class="plot-legend"></div>
<h3>Timed Events Per Minute</h3><canvas id="throughput" width="1180" height="280"></canvas>
<h3>Top Slow Events</h3><div id="topSlowHolder"></div>
</section>
</div>
<script id="report-data" type="application/json">__PAYLOAD__</script>
<script>
const DATA=JSON.parse(document.getElementById("report-data").textContent);
const SECTION_LABELS={clients:"clients",connections:"connections",connstats:"connstats",cursors:"cursors",distinct:"distinct",queries:"queries",restarts:"restarts",rsinfo:"rsinfo",rsstate:"rsstate",sharding:"sharding",errors:"errors",migrations:"migrations",storagestats:"storagestats",transactions:"transactions",tsort:"tsort"};
const EXPERIMENTAL_LABELS={queryRisk:"query risk",minuteRegressions:"minute regressions",tenantHotspots:"tenant hotspots"};
const EXPERIMENTAL_DATA=DATA.experimental||{queryRisk:{rows:[]},minuteRegressions:{summary:{},rows:[]},tenantHotspots:{summary:{},rows:[]}};
const fmtDate=v=>{if(!v)return"n/a";const d=new Date(v);return Number.isNaN(d.getTime())?v:d.toLocaleString()};
const fmtNum=v=>typeof v==="number"?v.toLocaleString():String(v??"");

function setSimpleTable(el,cols,rows){el.innerHTML="<thead><tr>"+cols.map(c=>`<th>${escapeHtml(c)}</th>`).join("")+"</tr></thead><tbody>"+rows.map(r=>"<tr>"+cols.map(c=>`<td class='mono'>${escapeHtml(r[c]??"")}</td>`).join("")+"</tr>").join("")+"</tbody>"}

function mountControlledTable(container,id,cols,rows){
  container.innerHTML=`<div class="controls"><input id="${id}-filter" placeholder="Filter rows"><button id="${id}-reset" type="button">Reset</button></div><div class="table-wrap"><table id="${id}"></table></div>`;
  const filter=document.getElementById(`${id}-filter`);
  const reset=document.getElementById(`${id}-reset`);
  const table=document.getElementById(id);
  const state={filter:"",sort:cols[0],desc:false};

  function sortableValue(v){
    if(v===null||v===undefined) return {isNum:false,val:""};
    if(typeof v==="number") return {isNum:true,val:v};
    const s=String(v).trim();
    const normalized=s.replace(/,/g,"");
    if(/^-?\\d+(\\.\\d+)?$/.test(normalized)) return {isNum:true,val:Number(normalized)};
    return {isNum:false,val:s.toLowerCase()};
  }

  function render(){
    const q=state.filter.trim().toLowerCase();
    let out=rows.filter(r=>!q||cols.some(c=>String(r[c]??"").toLowerCase().includes(q)));
    out=[...out].sort((a,b)=>{
      const av=sortableValue(a[state.sort]);
      const bv=sortableValue(b[state.sort]);
      let cmp=0;
      if(av.isNum&&bv.isNum) cmp=av.val-bv.val;
      else cmp=String(av.val).localeCompare(String(bv.val));
      return state.desc?-cmp:cmp;
    });
    const arrow=state.desc?" ↓":" ↑";
    table.innerHTML="<thead><tr>"+cols.map(c=>`<th class='sortable' data-col='${escapeHtml(c)}'>${escapeHtml(c)}${state.sort===c?arrow:""}</th>`).join("")+"</tr></thead><tbody>"+out.map(r=>"<tr>"+cols.map(c=>`<td class='mono'>${escapeHtml(r[c]??"")}</td>`).join("")+"</tr>").join("")+"</tbody>";
    table.querySelectorAll("th.sortable").forEach(th=>{
      th.addEventListener("click",()=>{
        const col=th.getAttribute("data-col");
        if(!col) return;
        if(state.sort===col) state.desc=!state.desc;
        else { state.sort=col; state.desc=false; }
        render();
      });
    });
  }

  filter.addEventListener("input",()=>{state.filter=filter.value;render()});
  reset.addEventListener("click",()=>{state.filter="";state.sort=cols[0];state.desc=false;filter.value="";render()});
  render();
}

function hasSectionData(s){
  const li=DATA.logInfo;
  if(s==="clients") return li.clients.length>0;
  if(s==="connections") return li.connections.by_ip.length>0;
  if(s==="connstats") return li.connstats.count>0;
  if(s==="cursors") return li.cursors.count>0;
  if(s==="distinct") return li.distinct.rows.length>0;
  if(s==="queries") return li.queries.length>0;
  if(s==="restarts") return li.restarts.length>0;
  if(s==="rsinfo") return li.rsinfo.setNames.length>0||li.rsinfo.hosts.length>0||li.rsinfo.members.length>0;
  if(s==="rsstate") return li.rsstate.length>0;
  if(s==="sharding") return li.sharding.all.length>0;
  if(s==="errors") return li.sharding.errors.length>0;
  if(s==="migrations") return li.sharding.migrations.length>0;
  if(s==="storagestats") return li.storagestats.length>0;
  if(s==="transactions") return li.transactions.length>0;
  if(s==="tsort") return li.tsort.rows.length>0;
  return false;
}

const cards=[["total lines",fmtNum(DATA.meta.totalLines)],["parsed events",fmtNum(DATA.meta.parsedEvents)],["parse errors",fmtNum(DATA.meta.parseErrors)],["start",fmtDate(DATA.meta.start)],["end",fmtDate(DATA.meta.end)],["timed events",fmtNum(DATA.meta.timedEvents)]];
document.getElementById("overviewCards").innerHTML=cards.map(([k,v])=>`<div class='card'><div class='k'>${escapeHtml(k)}</div><div class='v'>${escapeHtml(v)}</div></div>`).join("");
setSimpleTable(document.getElementById("metaTable"),["field","value"],[
  {field:"date format",value:DATA.meta["date format"]},
  {field:"timezone",value:DATA.meta["timezone"]},
  {field:"length",value:fmtNum(DATA.meta["length"])},
  {field:"binary",value:DATA.meta["binary"]},
  {field:"version",value:DATA.meta["version"]},
  {field:"storage",value:DATA.meta["storage"]}
]);

const sections=DATA.meta.selectedSections||Object.keys(SECTION_LABELS);
const subtabs=document.getElementById("logInfoSubtabs");
const panels=document.getElementById("logInfoPanels");
let firstEnabled=null;
for(const s of sections){
  const enabled=hasSectionData(s);
  if(enabled&&firstEnabled===null) firstEnabled=s;
  const b=document.createElement("button");
  b.className="subtab-btn";
  b.dataset.subtab=s;
  b.textContent=SECTION_LABELS[s]||s;
  b.disabled=!enabled;
  subtabs.appendChild(b);
  const p=document.createElement("div");
  p.id=`panel-${s}`;
  p.className="subtab-content";
  panels.appendChild(p);
}
if(firstEnabled===null && sections.length) firstEnabled=sections[0];

function renderSection(s){
  const p=document.getElementById(`panel-${s}`);
  if(!p||p.dataset.rendered==="1") return;
  const li=DATA.logInfo;

  if(s==="clients"){
    if(!li.clients.length){p.innerHTML="<div class='empty-note'>no client information found.</div>";p.dataset.rendered="1";return;}
    p.innerHTML=li.clients.map(row=>`<div class='client-block'><div><b>Driver:</b> ${escapeHtml(row.Driver)} | <b>Version:</b> ${escapeHtml(row.Version)}${row.App?` | <b>App:</b> ${escapeHtml(row.App)}`:""}</div><div style='margin-top:6px'><b>IPs (${escapeHtml(row.IPCount)}):</b> ${row.IPs.map(ip=>`${escapeHtml(ip.ip)} (${escapeHtml(ip.connections)} conns)`).join(", ")}</div></div>`).join("");
  }
  else if(s==="connections"){
    const summary=li.connections.summary;
    p.innerHTML=`<div class='grid'>${Object.entries(summary).map(([k,v])=>`<div class='card'><div class='k'>${escapeHtml(k)}</div><div class='v'>${escapeHtml(typeof v==='number'?fmtNum(v):v)}</div></div>`).join("")}</div><h3>By IP</h3><div id='con-by-ip'></div>`;
    mountControlledTable(document.getElementById("con-by-ip"),"tbl-con-by-ip",["ip","opened","closed","dur-avg(s)","dur-min(s)","dur-max(s)"],li.connections.by_ip.map(r=>({...r,opened:fmtNum(r.opened),closed:fmtNum(r.closed)})));
  }
  else if(s==="connstats"){
    const c=li.connstats;
    p.innerHTML=`<div class='grid'><div class='card'><div class='k'>samples</div><div class='v'>${escapeHtml(fmtNum(c.count))}</div></div><div class='card'><div class='k'>min (s)</div><div class='v'>${escapeHtml(fmtNum(c.min))}</div></div><div class='card'><div class='k'>max (s)</div><div class='v'>${escapeHtml(fmtNum(c.max))}</div></div><div class='card'><div class='k'>avg (s)</div><div class='v'>${escapeHtml(fmtNum(c.avg))}</div></div><div class='card'><div class='k'>p95 (s)</div><div class='v'>${escapeHtml(fmtNum(c.p95))}</div></div></div>`;
  }
  else if(s==="cursors"){
    if(!li.cursors.rows.length){p.innerHTML="<div class='empty-note'>no cursor information found.</div>";p.dataset.rendered="1";return;}
    mountControlledTable(p,"tbl-cursors",["ts","namespace","operation","duration","message"],li.cursors.rows.map(r=>({...r,ts:fmtDate(r.ts),duration:r.duration??"None"})));
  }
  else if(s==="distinct"){
    p.innerHTML=`<div id='distinct-holder'></div><p class='mono'>distinct couldn't match ${escapeHtml(fmtNum(li.distinct.unmatched))} lines</p>`;
    mountControlledTable(document.getElementById("distinct-holder"),"tbl-distinct",["count","message"],li.distinct.rows.map(r=>({...r,count:fmtNum(r.count)})));
  }
  else if(s==="queries"){
    mountControlledTable(p,"tbl-queries",["namespace","operation","pattern","count","min (ms)","max (ms)","95%-ile (ms)","sum (ms)","mean (ms)","allowDiskUse"],li.queries.map(r=>({...r,count:fmtNum(r.count),"min (ms)":fmtNum(r["min (ms)"]),"max (ms)":fmtNum(r["max (ms)"]),"95%-ile (ms)":fmtNum(r["95%-ile (ms)"]),"sum (ms)":fmtNum(r["sum (ms)"]),"mean (ms)":fmtNum(r["mean (ms)"])})));
  }
  else if(s==="restarts"){
    if(!li.restarts.length){p.innerHTML="<div class='empty-note'>no restarts found.</div>";p.dataset.rendered="1";return;}
    mountControlledTable(p,"tbl-restarts",["ts","message","raw"],li.restarts.map(r=>({...r,ts:fmtDate(r.ts)})));
  }
  else if(s==="rsinfo"){
    if(!hasSectionData(s)){p.innerHTML="<div class='empty-note'>no rs info changes found.</div>";p.dataset.rendered="1";return;}
    p.innerHTML=`<h3>Set Names</h3><div id='rs-set'></div><h3>Hosts</h3><div id='rs-host'></div><h3>Members</h3><div id='rs-member'></div>`;
    mountControlledTable(document.getElementById("rs-set"),"tbl-rs-set",["value"],li.rsinfo.setNames.map(v=>({value:v})));
    mountControlledTable(document.getElementById("rs-host"),"tbl-rs-host",["value"],li.rsinfo.hosts.map(v=>({value:v})));
    mountControlledTable(document.getElementById("rs-member"),"tbl-rs-member",["value"],li.rsinfo.members.map(v=>({value:v})));
  }
  else if(s==="rsstate"){
    if(!li.rsstate.length){p.innerHTML="<div class='empty-note'>no rs state changes found.</div>";p.dataset.rendered="1";return;}
    mountControlledTable(p,"tbl-rsstate",["ts","host","state","message"],li.rsstate.map(r=>({...r,ts:fmtDate(r.ts)})));
  }
  else if(s==="sharding"){
    if(!li.sharding.all.length){p.innerHTML="<div class='empty-note'>no sharding info found.</div>";p.dataset.rendered="1";return;}
    mountControlledTable(p,"tbl-sharding",["ts","severity","component","message"],li.sharding.all.map(r=>({...r,ts:fmtDate(r.ts)})));
  }
  else if(s==="errors"){
    if(!li.sharding.errors.length){p.innerHTML="<div class='empty-note'>no error messages found.</div>";p.dataset.rendered="1";return;}
    mountControlledTable(p,"tbl-errors",["ts","severity","component","message"],li.sharding.errors.map(r=>({...r,ts:fmtDate(r.ts)})));
  }
  else if(s==="migrations"){
    if(!li.sharding.migrations.length){p.innerHTML="<div class='empty-note'>no chunk migrations found.</div>";p.dataset.rendered="1";return;}
    mountControlledTable(p,"tbl-migrations",["ts","severity","component","message"],li.sharding.migrations.map(r=>({...r,ts:fmtDate(r.ts)})));
  }
  else if(s==="storagestats"){
    if(!li.storagestats.length){p.innerHTML="<div class='empty-note'>no storage statistics found.</div>";p.dataset.rendered="1";return;}
    mountControlledTable(p,"tbl-storage",["namespace","operation","bytesRead","bytesWritten","timeReadingMicros","timeWritingMicros"],li.storagestats.map(r=>({...r,bytesRead:r.bytesRead??"None",bytesWritten:r.bytesWritten??"None",timeReadingMicros:r.timeReadingMicros??"None",timeWritingMicros:r.timeWritingMicros??"None"})));
  }
  else if(s==="transactions"){
    if(!li.transactions.length){p.innerHTML="<div class='empty-note'>no transaction data found.</div>";p.dataset.rendered="1";return;}
    mountControlledTable(p,"tbl-transactions",["DATETIME","TXNNUMBER","AUTOCOMMIT","READCONCERN","TIMEACTIVEMICROS","TIMEINACTIVEMICROS","DURATION"],li.transactions.map(r=>({...r,DATETIME:fmtDate(r.DATETIME),TXNNUMBER:r.TXNNUMBER??"None",AUTOCOMMIT:r.AUTOCOMMIT??"None",READCONCERN:r.READCONCERN??"None",TIMEACTIVEMICROS:r.TIMEACTIVEMICROS??"None",TIMEINACTIVEMICROS:r.TIMEINACTIVEMICROS??"None",DURATION:r.DURATION??"None"})));
  }
  else if(s==="tsort"){
    mountControlledTable(p,"tbl-tsort",["ts","duration","namespace","operation","component","message","raw"],li.tsort.rows.map(r=>({...r,ts:fmtDate(r.ts),duration:r.duration??"n/a"})));
  }

  p.dataset.rendered="1";
}

for(const b of document.querySelectorAll(".subtab-btn")){
  b.addEventListener("click",()=>{
    if(b.disabled) return;
    const n=b.dataset.subtab;
    document.querySelectorAll(".subtab-btn").forEach(x=>x.classList.remove("active"));
    document.querySelectorAll(".subtab-content").forEach(x=>x.classList.remove("active"));
    b.classList.add("active");
    const p=document.getElementById(`panel-${n}`);
    p.classList.add("active");
    renderSection(n);
  });
}
if(firstEnabled){
  const firstBtn=[...document.querySelectorAll(".subtab-btn")].find(b=>b.dataset.subtab===firstEnabled);
  const firstPanel=document.getElementById(`panel-${firstEnabled}`);
  if(firstBtn) firstBtn.classList.add("active");
  if(firstPanel){firstPanel.classList.add("active");renderSection(firstEnabled);} 
}

function hasExperimentalData(s){
  if(s==="queryRisk") return (EXPERIMENTAL_DATA.queryRisk?.rows||[]).length>0;
  if(s==="minuteRegressions") return (EXPERIMENTAL_DATA.minuteRegressions?.rows||[]).length>0;
  if(s==="tenantHotspots") return (EXPERIMENTAL_DATA.tenantHotspots?.rows||[]).length>0;
  return false;
}

const experimentalSections=Object.keys(EXPERIMENTAL_LABELS);
const experimentalSubtabs=document.getElementById("experimentalSubtabs");
const experimentalPanels=document.getElementById("experimentalPanels");
let firstExperimental=null;
for(const s of experimentalSections){
  const enabled=hasExperimentalData(s);
  if(enabled&&firstExperimental===null) firstExperimental=s;
  const b=document.createElement("button");
  b.className="subtab-btn";
  b.dataset.experimental=s;
  b.textContent=EXPERIMENTAL_LABELS[s]||s;
  b.disabled=!enabled;
  experimentalSubtabs.appendChild(b);
  const p=document.createElement("div");
  p.id=`experimental-${s}`;
  p.className="subtab-content";
  experimentalPanels.appendChild(p);
}
if(firstExperimental===null && experimentalSections.length) firstExperimental=experimentalSections[0];

function renderExperimentalSection(s){
  const p=document.getElementById(`experimental-${s}`);
  if(!p||p.dataset.rendered==="1") return;

  if(s==="queryRisk"){
    const rows=EXPERIMENTAL_DATA.queryRisk?.rows||[];
    if(!rows.length){p.innerHTML="<div class='empty-note'>no query risk data found.</div>";p.dataset.rendered="1";return;}
    const top=rows.slice(0,12);
    const worst=top[0];
    p.innerHTML=`<div class='grid'><div class='card'><div class='k'>groups ranked</div><div class='v'>${escapeHtml(fmtNum(rows.length))}</div></div><div class='card'><div class='k'>highest risk score</div><div class='v'>${escapeHtml(fmtNum(worst.riskScore))}</div></div><div class='card'><div class='k'>top namespace</div><div class='v' style='font-size:14px'>${escapeHtml(worst.namespace)}</div></div></div><h3>Top Query Risk Groups</h3><canvas id='exp-query-risk-chart' width='1180' height='460'></canvas><p class='mono'>risk score = p95(ms) * count</p>`;
    drawRankedBars(document.getElementById("exp-query-risk-chart"),top.map(r=>({label:`${r.namespace} | ${r.operation}`,value:Number(r.riskScore||0)})),"risk score","#b56576");
  }
  else if(s==="minuteRegressions"){
    const summary=EXPERIMENTAL_DATA.minuteRegressions?.summary||{};
    const rows=EXPERIMENTAL_DATA.minuteRegressions?.rows||[];
    if(!rows.length){p.innerHTML="<div class='empty-note'>no minute regression data found.</div>";p.dataset.rendered="1";return;}
    p.innerHTML=`<div class='grid'>${Object.entries(summary).map(([k,v])=>`<div class='card'><div class='k'>${escapeHtml(k)}</div><div class='v'>${escapeHtml(typeof v==='number'?fmtNum(v):v)}</div></div>`).join("")}</div><h3>Minute Regression Timeline</h3><canvas id='exp-minute-regressions-chart' width='1180' height='420'></canvas><p class='mono'>Green bars: query count, orange line: p95 latency, red dots: spike minutes.</p>`;
    drawMinuteRegression(document.getElementById("exp-minute-regressions-chart"),rows);
  }
  else if(s==="tenantHotspots"){
    const summary=EXPERIMENTAL_DATA.tenantHotspots?.summary||{};
    const rows=EXPERIMENTAL_DATA.tenantHotspots?.rows||[];
    if(!rows.length){p.innerHTML="<div class='empty-note'>no tenant hotspot data found.</div>";p.dataset.rendered="1";return;}
    p.innerHTML=`<div class='grid'>${Object.entries(summary).map(([k,v])=>`<div class='card'><div class='k'>${escapeHtml(k)}</div><div class='v'>${escapeHtml(typeof v==='number'?fmtNum(v):v)}</div></div>`).join("")}</div><h3>Tenant Duration Share</h3><canvas id='exp-tenant-hotspots-chart' width='1180' height='460'></canvas><p class='mono'>Top tenants ranked by duration share (% of total timed query duration).</p>`;
    drawRankedBars(document.getElementById("exp-tenant-hotspots-chart"),rows.slice(0,12).map(r=>({label:String(r.tenant),value:Number(r["durationShare%"]||0)})),"duration share (%)","#355070");
  }

  p.dataset.rendered="1";
}

for(const b of document.querySelectorAll("#experimentalSubtabs .subtab-btn")){
  b.addEventListener("click",()=>{
    if(b.disabled) return;
    const n=b.dataset.experimental;
    document.querySelectorAll("#experimentalSubtabs .subtab-btn").forEach(x=>x.classList.remove("active"));
    document.querySelectorAll("#experimentalPanels .subtab-content").forEach(x=>x.classList.remove("active"));
    b.classList.add("active");
    const p=document.getElementById(`experimental-${n}`);
    p.classList.add("active");
    renderExperimentalSection(n);
  });
}
if(firstExperimental){
  const firstBtn=[...document.querySelectorAll("#experimentalSubtabs .subtab-btn")].find(b=>b.dataset.experimental===firstExperimental);
  const firstPanel=document.getElementById(`experimental-${firstExperimental}`);
  if(firstBtn) firstBtn.classList.add("active");
  if(firstPanel){firstPanel.classList.add("active");renderExperimentalSection(firstExperimental);}
}

for(const b of document.querySelectorAll(".tab-btn")){
  b.addEventListener("click",()=>{
    const n=b.dataset.tab;
    document.querySelectorAll(".tab-btn").forEach(x=>x.classList.remove("active"));
    document.querySelectorAll(".tab-content").forEach(x=>x.classList.remove("active"));
    b.classList.add("active");
    document.getElementById(n).classList.add("active");
  });
}

function colorOf(k){const p=["#2a9d8f","#e76f51","#264653","#f4a261","#1d3557","#457b9d","#a8dadc","#e63946","#588157","#6a4c93"];let h=0;for(let i=0;i<k.length;i++)h=(h*31+k.charCodeAt(i))>>>0;return p[h%p.length]}
const scatterState={allRows:[],rows:[],visible:new Set(),hoverIndex:-1,selectedId:null,pad:{left:64,right:20,top:16,bottom:44},xMin:0,xMax:1,yMin:1,yMax:1,groupBy:"namespace",logScale:true};
const scatterCanvas=document.getElementById("scatter");
const scatterCtx=scatterCanvas.getContext("2d");
const scatterLegend=document.getElementById("plotLegend");
const plotTip=document.getElementById("plotTip");
const plotSelection=document.getElementById("plotSelection");

function percentileOf(values,pct){
  if(!values.length)return 0;
  const arr=[...values].sort((a,b)=>a-b);
  const idx=(Math.max(0,Math.min(100,pct))/100)*(arr.length-1);
  const lo=Math.floor(idx),hi=Math.ceil(idx);
  if(lo===hi)return arr[lo];
  const ratio=idx-lo;
  return arr[lo]*(1-ratio)+arr[hi]*ratio;
}

function formatMs(v){
  const n=Number(v||0);
  if(n>=1000) return `${(n/1000).toFixed(2)}s`;
  return `${n.toLocaleString()}ms`;
}

function escapeHtml(value){
  return String(value??"")
    .replaceAll("&","&amp;")
    .replaceAll("<","&lt;")
    .replaceAll(">","&gt;")
    .replaceAll('"',"&quot;")
    .replaceAll("'","&#39;");
}

function formatDetailText(value){
  const raw=String(value??"").trim();
  if(!raw) return "";
  if(!(raw.startsWith("{")||raw.startsWith("["))) return raw;
  try{
    return JSON.stringify(JSON.parse(raw),null,2);
  }catch{
    return raw;
  }
}

function renderSelectedPoint(row){
  if(!row){
    plotSelection.innerHTML="<h4>Selected Point</h4><div class='meta'>Click a point to inspect the full query/log line here.</div>";
    return;
  }
  const pointKey=escapeHtml(row.k||"unknown");
  const operation=escapeHtml(row.operation||"unknown");
  const namespace=escapeHtml(row.namespace||"unknown");
  const detail=escapeHtml(formatDetailText(row.detail||row.pattern||row.message||""));
  const timeLabel=escapeHtml(fmtDate(row.ts));
  plotSelection.innerHTML=`<h4>Selected Point</h4><div class='meta'><div><b>${pointKey}</b></div><div>${timeLabel}</div><div>${escapeHtml(formatMs(row.y))} | ${operation} | ${namespace}</div></div><pre class="mono">${detail}</pre>`;
}

function buildLegend(rows){
  const counts=new Map();
  for(const r of rows) counts.set(r.k,(counts.get(r.k)||0)+1);
  const ordered=[...counts.entries()].sort((a,b)=>b[1]-a[1]);
  if(!scatterState.visible.size){
    for(const [k] of ordered) scatterState.visible.add(k);
  }else{
    const valid=new Set(ordered.map(([k])=>k));
    for(const k of [...scatterState.visible]) if(!valid.has(k)) scatterState.visible.delete(k);
    if(!scatterState.visible.size) for(const [k] of ordered) scatterState.visible.add(k);
  }
  scatterLegend.innerHTML=ordered.map(([k,count])=>`<button class="legend-btn ${scatterState.visible.has(k)?"":"off"}" data-key="${encodeURIComponent(k)}" type="button"><span class="legend-swatch" style="background:${colorOf(k)}"></span><span>${escapeHtml(k)}</span><span class="legend-count">${escapeHtml(count.toLocaleString())}</span></button>`).join("");
  scatterLegend.querySelectorAll(".legend-btn").forEach(btn=>{
    btn.addEventListener("click",()=>{
      const key=decodeURIComponent(btn.getAttribute("data-key")||"");
      if(!key) return;
      if(scatterState.visible.has(key)&&scatterState.visible.size===1) return;
      if(scatterState.visible.has(key)) scatterState.visible.delete(key);
      else scatterState.visible.add(key);
      drawScatter();
    });
  });
}

function scatterX(t){
  const {pad,xMin,xMax}=scatterState;
  const w=scatterCanvas.width-pad.left-pad.right;
  return pad.left+(xMax===xMin?0.5:((t-xMin)/(xMax-xMin))*w);
}

function scatterY(v){
  const {pad,yMin,yMax,logScale}=scatterState;
  const h=scatterCanvas.height-pad.top-pad.bottom;
  if(logScale){
    const lo=Math.log10(Math.max(yMin,1));
    const hi=Math.log10(Math.max(yMax,1));
    const cur=Math.log10(Math.max(v,1));
    return pad.top+(1-(hi===lo?0:(cur-lo)/(hi-lo)))*h;
  }
  return pad.top+(1-((v-yMin)/Math.max(1,yMax-yMin)))*h;
}

function drawScatterAxes(xTicks,yTicks){
  const {pad}=scatterState;
  const w=scatterCanvas.width-pad.left-pad.right;
  const h=scatterCanvas.height-pad.top-pad.bottom;
  scatterCtx.strokeStyle="#d7ded8";
  scatterCtx.lineWidth=1;
  scatterCtx.strokeRect(pad.left,pad.top,w,h);
  scatterCtx.fillStyle="#49584f";
  scatterCtx.font="11px var(--font-main)";
  scatterCtx.textAlign="right";
  scatterCtx.textBaseline="middle";
  for(const value of yTicks){
    const py=scatterY(value);
    scatterCtx.strokeStyle="#edf1ee";
    scatterCtx.beginPath();
    scatterCtx.moveTo(pad.left,py);
    scatterCtx.lineTo(pad.left+w,py);
    scatterCtx.stroke();
    scatterCtx.fillText(formatMs(Math.round(value)),pad.left-8,py);
  }
  scatterCtx.textAlign="center";
  scatterCtx.textBaseline="top";
  for(const value of xTicks){
    const px=scatterX(value);
    scatterCtx.strokeStyle="#edf1ee";
    scatterCtx.beginPath();
    scatterCtx.moveTo(px,pad.top);
    scatterCtx.lineTo(px,pad.top+h);
    scatterCtx.stroke();
    scatterCtx.fillText(new Date(value).toLocaleTimeString([], {hour:"2-digit",minute:"2-digit"}),px,pad.top+h+7);
  }
}

function drawScatter(){
  const g=document.getElementById("groupBy").value;
  const ls=document.getElementById("logScale").checked;
  const yFocusPct=Number(document.getElementById("yFocus").value||"100");
  const pts=DATA.scatter;
  scatterState.groupBy=g;
  scatterState.logScale=ls;
  scatterCtx.clearRect(0,0,scatterCanvas.width,scatterCanvas.height);
  scatterState.hoverIndex=-1;
  plotTip.style.display="none";
  if(!pts.length){
    scatterCtx.fillStyle="#5b685f";
    scatterCtx.fillText("No timed operations found.",20,40);
    scatterLegend.innerHTML="";
    document.getElementById("plotMeta").textContent="";
    return;
  }
  const allRows=pts.map((p,i)=>({...p,id:Number.isInteger(p.id)?p.id:i,t:new Date(p.ts).getTime(),y:Number(p.duration||0),k:String(p[g]||"unknown")})).filter(p=>Number.isFinite(p.t)&&Number.isFinite(p.y)&&p.y>=0);
  scatterState.allRows=allRows;
  buildLegend(allRows);
  const rows=allRows.filter(r=>scatterState.visible.has(r.k));
  if(!rows.length){
    document.getElementById("plotMeta").textContent="No visible series.";
    return;
  }
  scatterState.rows=rows;
  scatterState.xMin=Math.min(...rows.map(r=>r.t));
  scatterState.xMax=Math.max(...rows.map(r=>r.t));
  const yValues=rows.map(r=>r.y);
  const yCap=Math.max(1,percentileOf(yValues,yFocusPct));
  scatterState.yMin=ls?1:0;
  scatterState.yMax=Math.max(scatterState.yMin+1,Math.min(Math.max(...yValues),yCap));
  const yTicks=ls?[1,10,100,1000,10000,100000].filter(v=>v>=scatterState.yMin&&v<=scatterState.yMax):Array.from({length:6},(_,i)=>scatterState.yMin+((scatterState.yMax-scatterState.yMin)*i/5));
  const xTicks=Array.from({length:7},(_,i)=>scatterState.xMin+((scatterState.xMax-scatterState.xMin)*i/6));
  drawScatterAxes(xTicks,yTicks.length?yTicks:[scatterState.yMin,scatterState.yMax]);
  for(let i=0;i<rows.length;i++){
    const p=rows[i];
    scatterCtx.fillStyle=colorOf(p.k);
    scatterCtx.globalAlpha=.68;
    scatterCtx.beginPath();
    scatterCtx.arc(scatterX(p.t),scatterY(Math.min(p.y,scatterState.yMax)),2.6,0,Math.PI*2);
    scatterCtx.fill();
  }
  scatterCtx.globalAlpha=1;
  const selected=scatterState.selectedId===null?null:rows.find(r=>r.id===scatterState.selectedId);
  if(selected){
    scatterCtx.strokeStyle="#111";
    scatterCtx.lineWidth=1.5;
    scatterCtx.beginPath();
    scatterCtx.arc(scatterX(selected.t),scatterY(Math.min(selected.y,scatterState.yMax)),5.2,0,Math.PI*2);
    scatterCtx.stroke();
  }
  const clipped=rows.filter(r=>r.y>scatterState.yMax).length;
  const focusLabel=yFocusPct===100?"full":`p${yFocusPct}`;
  document.getElementById("plotMeta").textContent=`${rows.length.toLocaleString()} points, ${scatterState.visible.size.toLocaleString()} series, y=${focusLabel}${clipped?`, clipped ${clipped.toLocaleString()}`:""}`;
}

function scatterPointFromEvent(ev){
  const rect=scatterCanvas.getBoundingClientRect();
  const scaleX=scatterCanvas.width/Math.max(rect.width,1);
  const scaleY=scatterCanvas.height/Math.max(rect.height,1);
  const mx=(ev.clientX-rect.left)*scaleX;
  const my=(ev.clientY-rect.top)*scaleY;
  let best=-1;
  let bestD=7;
  for(let i=0;i<scatterState.rows.length;i++){
    const r=scatterState.rows[i];
    const dx=scatterX(r.t)-mx;
    const dy=scatterY(Math.min(r.y,scatterState.yMax))-my;
    const d=Math.sqrt(dx*dx+dy*dy);
    if(d<bestD){best=i;bestD=d;}
  }
  return best;
}

scatterCanvas.addEventListener("mousemove",ev=>{
  if(!scatterState.rows.length) return;
  const idx=scatterPointFromEvent(ev);
  if(idx<0){
    plotTip.style.display="none";
    scatterState.hoverIndex=-1;
    return;
  }
  if(scatterState.hoverIndex!==idx){
    scatterState.hoverIndex=idx;
    drawScatter();
    const r=scatterState.rows[idx];
    scatterCtx.strokeStyle="#111";
    scatterCtx.lineWidth=1.2;
    scatterCtx.beginPath();
    scatterCtx.arc(scatterX(r.t),scatterY(Math.min(r.y,scatterState.yMax)),4.2,0,Math.PI*2);
    scatterCtx.stroke();
  }
  const row=scatterState.rows[idx];
  plotTip.innerHTML=`<div><b>${escapeHtml(row.k)}</b></div><div>${escapeHtml(fmtDate(row.ts))}</div><div>${escapeHtml(formatMs(row.y))} | ${escapeHtml(row.operation||"unknown")} | ${escapeHtml(row.namespace||"unknown")}</div>`;
  plotTip.style.display="block";
  const parentRect=scatterCanvas.parentElement.getBoundingClientRect();
  plotTip.style.left=`${ev.clientX-parentRect.left+12}px`;
  plotTip.style.top=`${ev.clientY-parentRect.top+12}px`;
});

scatterCanvas.addEventListener("mouseleave",()=>{
  if(scatterState.hoverIndex!==-1){
    scatterState.hoverIndex=-1;
    drawScatter();
  }
  plotTip.style.display="none";
});

scatterCanvas.addEventListener("click",ev=>{
  if(!scatterState.rows.length) return;
  const idx=scatterPointFromEvent(ev);
  if(idx<0) return;
  const row=scatterState.rows[idx];
  scatterState.selectedId=row.id;
  renderSelectedPoint(row);
  drawScatter();
});
function drawThroughput(){const c=document.getElementById("throughput"),ctx=c.getContext("2d"),rows=DATA.throughput;ctx.clearRect(0,0,c.width,c.height);if(!rows.length){ctx.fillText("No throughput data.",20,40);return}const pad={left:56,right:12,top:12,bottom:32},w=c.width-pad.left-pad.right,h=c.height-pad.top-pad.bottom,max=Math.max(...rows.map(r=>r.count),1),bw=Math.max(1,w/rows.length);ctx.strokeStyle="#d7ded8";ctx.strokeRect(pad.left,pad.top,w,h);for(let i=0;i<rows.length;i++){const x=pad.left+i*bw,bh=(rows[i].count/max)*h;ctx.fillStyle="#40916c";ctx.fillRect(x,pad.top+h-bh,Math.max(1,bw-1),bh)}}
function drawRankedBars(canvas,rows,valueLabel,color){
  const ctx=canvas.getContext("2d");
  ctx.clearRect(0,0,canvas.width,canvas.height);
  if(!rows.length){ctx.fillStyle="#5b685f";ctx.fillText("No data.",20,30);return;}
  const pad={left:260,right:90,top:16,bottom:20};
  const w=canvas.width-pad.left-pad.right;
  const h=canvas.height-pad.top-pad.bottom;
  const max=Math.max(...rows.map(r=>Number(r.value)||0),1);
  const rowH=Math.max(18,Math.floor(h/rows.length));
  ctx.strokeStyle="#d7ded8";
  ctx.strokeRect(pad.left,pad.top,w,h);
  ctx.font="11px var(--font-main)";
  for(let i=0;i<rows.length;i++){
    const r=rows[i];
    const y=pad.top+i*rowH+2;
    const val=Number(r.value)||0;
    const bw=(val/max)*w;
    ctx.fillStyle=i%2===0?"#f7faf8":"#f1f6f3";
    ctx.fillRect(pad.left,y,w,rowH-4);
    ctx.fillStyle=color;
    ctx.fillRect(pad.left,y,Math.max(1,bw),rowH-4);
    ctx.fillStyle="#23352a";
    ctx.textAlign="right";
    ctx.textBaseline="middle";
    const label=String(r.label||"unknown");
    const maxChars=42;
    ctx.fillText(label.length>maxChars?`${label.slice(0,maxChars-1)}...`:label,pad.left-8,y+(rowH-4)/2);
    ctx.textAlign="left";
    ctx.fillText(`${fmtNum(Math.round(val*100)/100)} ${valueLabel}`,pad.left+Math.min(bw+8,w-74),y+(rowH-4)/2);
  }
}
function drawMinuteRegression(canvas,rows){
  const ctx=canvas.getContext("2d");
  ctx.clearRect(0,0,canvas.width,canvas.height);
  if(!rows.length){ctx.fillStyle="#5b685f";ctx.fillText("No data.",20,30);return;}
  const pts=rows.slice(Math.max(0,rows.length-80));
  const pad={left:54,right:34,top:16,bottom:44};
  const w=canvas.width-pad.left-pad.right;
  const h=canvas.height-pad.top-pad.bottom;
  const maxCount=Math.max(...pts.map(r=>Number(r.count)||0),1);
  const maxP95=Math.max(...pts.map(r=>Number(r["p95 (ms)"])||0),1);
  ctx.strokeStyle="#d7ded8";
  ctx.strokeRect(pad.left,pad.top,w,h);
  const step=Math.max(1,w/Math.max(1,pts.length));
  for(let i=0;i<pts.length;i++){
    const r=pts[i];
    const x=pad.left+i*step;
    const barH=((Number(r.count)||0)/maxCount)*h;
    ctx.fillStyle="#40916c";
    ctx.fillRect(x,pad.top+h-barH,Math.max(1,step-1),barH);
  }
  ctx.strokeStyle="#e76f51";
  ctx.lineWidth=2;
  ctx.beginPath();
  for(let i=0;i<pts.length;i++){
    const r=pts[i];
    const x=pad.left+i*step+Math.max(1,step-1)/2;
    const y=pad.top+h-(((Number(r["p95 (ms)"])||0)/maxP95)*h);
    if(i===0) ctx.moveTo(x,y); else ctx.lineTo(x,y);
  }
  ctx.stroke();
  for(let i=0;i<pts.length;i++){
    const r=pts[i];
    if(!r.isSpike) continue;
    const x=pad.left+i*step+Math.max(1,step-1)/2;
    const y=pad.top+h-(((Number(r["p95 (ms)"])||0)/maxP95)*h);
    ctx.fillStyle="#c1121f";
    ctx.beginPath();
    ctx.arc(x,y,3.3,0,Math.PI*2);
    ctx.fill();
  }
  ctx.fillStyle="#4a5a51";
  ctx.font="11px var(--font-main)";
  ctx.textAlign="left";
  ctx.fillText(`count max ${fmtNum(maxCount)}`,pad.left,pad.top+h+18);
  ctx.fillText(`p95 max ${fmtNum(maxP95)}ms`,pad.left+150,pad.top+h+18);
  const n=Math.min(pts.length,7);
  for(let i=0;i<n;i++){
    const idx=Math.round((i/(n-1||1))*(pts.length-1));
    const x=pad.left+idx*step;
    const label=fmtDate(pts[idx].minute);
    ctx.fillText(label,x,pad.top+h+34);
  }
}
document.getElementById("groupBy").addEventListener("change",drawScatter);
document.getElementById("logScale").addEventListener("change",drawScatter);
document.getElementById("yFocus").addEventListener("change",drawScatter);
drawScatter();
drawThroughput();
mountControlledTable(document.getElementById("topSlowHolder"),"tbl-topslow",["ts","duration","namespace","operation","component","message","raw"],DATA.logInfo.tsort.rows.map(r=>({...r,ts:fmtDate(r.ts),duration:r.duration??"n/a"})));
</script></body></html>
"""

    return template.replace("__PAYLOAD__", payload).replace("__SOURCES__", source_text)
