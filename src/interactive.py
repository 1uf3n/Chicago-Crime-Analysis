"""Interactive, self-contained dashboard: data embedded as JSON, drawn by vanilla JavaScript.

No external scripts, fonts or network requests, so the page works offline like the rest
of the project. Panels: community map, crude vs adjusted arrest share, category trend
explorer and weekday x hour heatmap. Static charts are appended below for reference.
"""
import html, json

def dashboard_data(a, names):
    """Collect the aggregates the page needs from analysis results."""
    rows = a.get('area_adjusted') or [
        dict(r, crude_arrest_rate=r['arrest_rate'], adjusted_arrest_rate=None)
        for r in a['areas'] if r['community_area'] is not None]
    communities = [{'area': r['community_area'], 'name': names.get(r['community_area'], r.get('community_name') or str(r['community_area'])),
                    'incidents': r['incidents'], 'arrests': r['arrests'],
                    'crude': r['crude_arrest_rate'], 'adjusted': r['adjusted_arrest_rate']} for r in rows]
    categories = {}
    for r in a['category_year']:
        categories.setdefault(r['primary_type'], {})[r['year']] = [r['incidents'], r['arrests']]
    years = sorted({r['year'] for r in a['category_year']})
    citywide = sum(r['arrests'] for r in a['areas']) / sum(r['incidents'] for r in a['areas'])
    return {'window': a['window'], 'citywide': citywide, 'communities': communities,
            'categories': categories, 'years': years,
            'time': [[r['weekday'], r['hour'], r['incidents']] for r in a['time']]}

def embed_json(obj):
    """JSON safe to place inside a <script> element."""
    return json.dumps(obj, separators=(',', ':')).replace('</', '<\\/')

CSS = """
:root{--bg:#eef3f5;--card:#fff;--ink:#183044;--sub:#566c7a;--line:#dde5e8;--teal:#167d9a;--pale:#9fb7c2;--orange:#d36b32}
*{box-sizing:border-box}
body{max-width:1100px;margin:40px auto;padding:0 16px;font:16px/1.5 Arial,Helvetica,sans-serif;background:var(--bg);color:var(--ink)}
h1{margin:0 0 6px}h2{margin:0 0 4px;font-size:21px}
.lede{color:var(--sub);margin:0 0 24px}
.card{background:var(--card);border-radius:10px;padding:22px 24px;margin:0 0 26px;box-shadow:0 1px 3px rgba(24,48,68,.08)}
.hint{color:var(--sub);font-size:14px;margin:0 0 14px}
.controls{display:flex;flex-wrap:wrap;gap:14px 22px;align-items:center;margin:0 0 16px;font-size:14px}
.controls label{color:var(--sub)}
.seg{display:inline-flex;border:1px solid var(--line);border-radius:7px;overflow:hidden}
.seg button{font:inherit;font-size:14px;border:0;background:#fff;color:var(--ink);padding:6px 12px;cursor:pointer}
.seg button+button{border-left:1px solid var(--line)}
.seg button[aria-pressed=true]{background:var(--teal);color:#fff}
.seg button:focus-visible,select:focus-visible{outline:2px solid var(--orange);outline-offset:1px}
select{font:inherit;font-size:14px;padding:5px 8px;border:1px solid var(--line);border-radius:7px;background:#fff;color:var(--ink);max-width:260px}
.maprow{display:flex;gap:24px;align-items:flex-start;flex-wrap:wrap}
#map{flex:1 1 440px;max-width:560px}#map svg{width:100%;height:auto;display:block}
#map path{stroke:#fff;stroke-width:1;cursor:pointer;transition:fill .25s}
#map path:hover{stroke:var(--ink);stroke-width:1.6}
#map path.sel{stroke:var(--orange);stroke-width:2.6}
.side{flex:1 1 260px;font-size:14px}
.legend-bar{height:12px;border-radius:3px;background:linear-gradient(90deg,rgb(225,241,246),rgb(18,90,125));margin:6px 0 4px}
.legend-ends{display:flex;justify-content:space-between;color:var(--sub);font-size:13px}
.detail{margin-top:18px;border-top:1px solid var(--line);padding-top:12px}
.detail dl{display:grid;grid-template-columns:auto 1fr;gap:4px 14px;margin:6px 0 0}.detail dt{color:var(--sub)}.detail dd{margin:0;font-weight:bold}
.bars .row{display:grid;grid-template-columns:170px 1fr;align-items:center;gap:10px;padding:3px 0;cursor:pointer;border-radius:5px}
.bars .row:hover{background:#f3f7f8}.bars .row.sel .name{color:var(--orange);font-weight:bold}
.bars .name{font-size:14px;text-align:right;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.track{position:relative;padding:2px 0}
.bar{height:15px;border-radius:2px;margin:2px 0;position:relative;transition:width .35s}
.bar.crude{background:var(--pale)}.bar.adjusted{background:var(--teal)}
.bar span{position:absolute;left:100%;top:-2px;font-size:12px;white-space:nowrap;color:var(--ink);z-index:2;margin-left:4px;padding:0 3px;background:var(--card);border-radius:3px}
.ref{position:absolute;top:-3px;bottom:-3px;border-left:2px dashed var(--orange);pointer-events:none;z-index:1}
.keys{display:flex;gap:18px;font-size:13px;color:var(--sub);margin:0 0 8px 180px;flex-wrap:wrap}
.keys i{display:inline-block;width:12px;height:12px;border-radius:2px;margin-right:6px;vertical-align:-1px}
.summary{margin:14px 0 0;font-size:14px;color:var(--sub)}.summary b{color:var(--ink)}
.chart svg{width:100%;height:auto;display:block}
.chart text{font-family:Arial,Helvetica,sans-serif;fill:var(--sub);font-size:13px}
#tip{position:fixed;z-index:10;pointer-events:none;background:var(--ink);color:#fff;font-size:13px;line-height:1.45;padding:8px 11px;border-radius:6px;max-width:280px;box-shadow:0 4px 14px rgba(0,0,0,.18)}
#tip b{color:#fff}#tip .muted{color:#b9c9d2}
.static section{margin:22px 0}.static svg{width:100%;height:auto}
details.static summary{cursor:pointer;font-weight:bold;font-size:18px}
footer{color:var(--sub);font-size:13px;margin:20px 0 40px}
@media (max-width:640px){.bars .row{grid-template-columns:110px 1fr}.keys{margin-left:120px}}
"""

JS = r"""
const D=JSON.parse(document.getElementById('data').textContent);
const fmtN=v=>Math.round(v).toLocaleString('en-US');
const fmtP=v=>v==null?'n/a':(v*100).toFixed(1)+'%';
const title=s=>s.toLowerCase().replace(/\b\w/g,c=>c.toUpperCase());
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const SVGNS='http://www.w3.org/2000/svg';
function el(tag,attrs,parent){const e=document.createElementNS(SVGNS,tag);for(const k in attrs)e.setAttribute(k,attrs[k]);if(parent)parent.appendChild(e);return e;}

/* Tooltip */
const tip=document.getElementById('tip');
function showTip(e,h){tip.innerHTML=h;tip.hidden=false;moveTip(e);}
function moveTip(e){const p=14,r=tip.getBoundingClientRect();let x=e.clientX+p,y=e.clientY+p;
  if(x+r.width>innerWidth-8)x=e.clientX-r.width-p;if(y+r.height>innerHeight-8)y=e.clientY-r.height-p;
  tip.style.left=Math.max(4,x)+'px';tip.style.top=Math.max(4,y)+'px';}
function hideTip(){tip.hidden=true;}

/* Segmented buttons */
function seg(id,cb){const g=document.getElementById(id);
  g.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;
    g.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));cb(b.dataset.v);});}

/* Shared state: the selected community links the map and the comparison chart */
const byArea=new Map(D.communities.map(c=>[c.area,c]));
const hasAdj=D.communities.every(c=>c.adjusted!=null);
let selected=null;
function select(area){selected=(selected===area)?null:area;drawMap();drawCompare();}
function communityTip(c){return `<b>${esc(c.name)}</b><br>${fmtN(c.incidents)} records · ${fmtN(c.arrests)} arrests<br>`+
  `Crude arrest share: <b>${fmtP(c.crude)}</b>`+(hasAdj?`<br>Adjusted for crime mix: <b>${fmtP(c.adjusted)}</b>`:'');}

/* 1. Community map */
const shareVals=D.communities.flatMap(c=>[c.crude,c.adjusted]).filter(v=>v!=null);
const shareDomain=[Math.min(...shareVals),Math.max(...shareVals)];  // shared so crude/adjusted look comparable
const metrics={
  incidents:{label:'Reported records',get:c=>c.incidents,fmt:fmtN,domain:()=>{const v=D.communities.map(c=>c.incidents);return[Math.min(...v),Math.max(...v)];}},
  crude:{label:'Crude arrest share',get:c=>c.crude,fmt:fmtP,domain:()=>shareDomain},
  adjusted:{label:'Arrest share adjusted for crime mix',get:c=>c.adjusted,fmt:fmtP,domain:()=>shareDomain}};
let mapMetric='incidents';
function shade(t){const a=[225,241,246],b=[18,90,125];t=Math.max(0,Math.min(1,t));
  return `rgb(${a.map((v,i)=>Math.round(v+(b[i]-v)*t)).join(',')})`;}
function drawMap(){const m=metrics[mapMetric],[lo,hi]=m.domain();
  document.querySelectorAll('#map path[data-area]').forEach(p=>{const area=+p.dataset.area,c=byArea.get(area);
    p.setAttribute('fill',c&&m.get(c)!=null?shade((m.get(c)-lo)/(hi-lo||1)):'#d9e1e4');
    const on=area===selected;p.classList.toggle('sel',on);if(on)p.parentNode.appendChild(p);});
  document.getElementById('legend-title').textContent=m.label;
  document.getElementById('legend-lo').textContent=m.fmt(lo);
  document.getElementById('legend-hi').textContent=m.fmt(hi);
  const d=document.getElementById('detail'),c=byArea.get(selected);
  if(!c){d.innerHTML='<span class="hint">Click a community to pin it here and highlight it in the comparison below.</span>';return;}
  const rank=[...D.communities].sort((x,y)=>m.get(y)-m.get(x)).findIndex(x=>x.area===c.area)+1;
  d.innerHTML=`<b>${esc(c.name)}</b> <span class="hint">(#${rank} of ${D.communities.length} by ${m.label.toLowerCase()})</span><dl>`+
    `<dt>Records</dt><dd>${fmtN(c.incidents)}</dd><dt>Arrests</dt><dd>${fmtN(c.arrests)}</dd>`+
    `<dt>Crude share</dt><dd>${fmtP(c.crude)}</dd>`+(hasAdj?`<dt>Adjusted share</dt><dd>${fmtP(c.adjusted)}</dd>`:'')+'</dl>';}
const mapEl=document.getElementById('map');
mapEl.addEventListener('mousemove',e=>{const p=e.target.closest('path[data-area]');const c=p&&byArea.get(+p.dataset.area);c?showTip(e,communityTip(c)):hideTip();});
mapEl.addEventListener('mouseleave',hideTip);
mapEl.addEventListener('click',e=>{const p=e.target.closest('path[data-area]');if(p)select(+p.dataset.area);});
seg('map-metric',v=>{mapMetric=v;drawMap();});

/* 2. Crude vs adjusted arrest share */
let cmpN='7',cmpMeasure=hasAdj?'both':'crude',cmpSort='value';
function drawCompare(){
  let rows=[...D.communities].sort((a,b)=>b.incidents-a.incidents);
  if(cmpN!=='all')rows=rows.slice(0,+cmpN);
  if(selected!=null&&!rows.some(r=>r.area===selected))rows.push(byArea.get(selected));
  const key=cmpMeasure==='adjusted'?'adjusted':'crude';
  if(cmpSort==='value')rows.sort((a,b)=>b[key]-a[key]);
  const show=cmpMeasure==='both'?['crude','adjusted']:[cmpMeasure];
  const max=Math.max(D.citywide,...rows.flatMap(r=>show.map(k=>r[k])))*1.12;
  const pct=v=>(v/max*100).toFixed(2)+'%';
  document.getElementById('compare').innerHTML=rows.map(r=>
    `<div class="row${r.area===selected?' sel':''}" data-area="${r.area}"><div class="name" title="${esc(r.name)}">${esc(r.name)}</div>`+
    `<div class="track"><div class="ref" style="left:${pct(D.citywide)}"></div>`+
    show.map(k=>`<div class="bar ${k}" style="width:${pct(r[k])}"><span>${fmtP(r[k])}</span></div>`).join('')+'</div></div>').join('');
  document.getElementById('cmp-keys').innerHTML=show.map(k=>`<span><i style="background:var(--${k==='crude'?'pale':'teal'})"></i>${k==='crude'?'Crude share':'Adjusted to citywide crime mix'}</span>`).join('')+
    `<span><i style="background:none;border-left:2px dashed var(--orange);width:2px"></i>Citywide ${fmtP(D.citywide)}</span>`;
  const spread=k=>{const v=rows.map(r=>r[k]);return((Math.max(...v)-Math.min(...v))*100).toFixed(1);};
  document.getElementById('cmp-summary').innerHTML=hasAdj?
    `Spread across the ${rows.length} communities shown: <b>${spread('crude')}</b> points crude, <b>${spread('adjusted')}</b> points after adjusting for crime mix.`:'';}
const cmpEl=document.getElementById('compare');
cmpEl.addEventListener('mousemove',e=>{const r=e.target.closest('.row');r?showTip(e,communityTip(byArea.get(+r.dataset.area))):hideTip();});
cmpEl.addEventListener('mouseleave',hideTip);
cmpEl.addEventListener('click',e=>{const r=e.target.closest('.row');if(r)select(+r.dataset.area);});
seg('cmp-n',v=>{cmpN=v;drawCompare();});
seg('cmp-sort',v=>{cmpSort=v;drawCompare();});
if(hasAdj)seg('cmp-measure',v=>{cmpMeasure=v;drawCompare();});else document.getElementById('cmp-measure-wrap').hidden=true;

/* 3. Category trend explorer */
const total=t=>Object.values(D.categories[t]).reduce((s,v)=>s+v[0],0);
const cats=Object.keys(D.categories).sort((a,b)=>total(b)-total(a));
const selA=document.getElementById('cat-a'),selB=document.getElementById('cat-b');
selA.innerHTML=cats.map(t=>`<option value="${esc(t)}">${esc(title(t))}</option>`).join('');
selB.innerHTML='<option value="">None</option>'+selA.innerHTML;
selB.value=cats[1]||'';
let catMeasure='incidents';
const MIN_FOR_RATE=30;  // too few records for a stable share
function catSeries(t){return D.years.map(y=>{const v=D.categories[t]&&D.categories[t][y];if(!v)return null;
  return catMeasure==='incidents'?v[0]:(v[0]>=MIN_FOR_RATE?v[1]/v[0]:null);});}
function niceMax(v){if(!(v>0))return 1;const p=Math.pow(10,Math.floor(Math.log10(v))),n=v/p;return(n<=1?1:n<=2?2:n<=2.5?2.5:n<=5?5:10)*p;}
function drawCategory(){
  const svg=document.getElementById('cat-svg');svg.innerHTML='';
  const W=900,H=340,L=70,R=30,T=20,B=40,iw=W-L-R,ih=H-T-B;
  const picks=[selA.value,selB.value].filter((t,i,a)=>t&&a.indexOf(t)===i);
  const colors=['#167d9a','#d36b32'],series=picks.map(t=>catSeries(t));
  const top=niceMax(Math.max(0,...series.flat().filter(v=>v!=null))*1.05);
  const fmt=catMeasure==='incidents'?(v=>v>=1000?(+(v/1000).toFixed(1))+'k':fmtN(v)):(v=>(v*100).toFixed(0)+'%');
  const x=i=>L+(D.years.length>1?i*iw/(D.years.length-1):iw/2),y=v=>T+ih-v/top*ih;
  for(let j=0;j<=4;j++){const v=top*j/4;el('path',{d:`M${L} ${y(v)}H${W-R}`,stroke:'#dde5e8'},svg);
    el('text',{x:L-10,y:y(v)+4,'text-anchor':'end'},svg).textContent=fmt(v);}
  D.years.forEach((yr,i)=>{el('text',{x:x(i),y:H-12,'text-anchor':'middle'},svg).textContent=yr;});
  const guide=el('path',{d:'',stroke:'#9fb2bb','stroke-dasharray':'3 3'},svg);
  series.forEach((s,k)=>{let d='';s.forEach((v,i)=>{if(v==null)return;d+=(d&&s[i-1]!=null?'L':'M')+x(i)+' '+y(v);});
    el('path',{d,fill:'none',stroke:colors[k],'stroke-width':3,'stroke-linejoin':'round'},svg);
    s.forEach((v,i)=>{if(v!=null)el('circle',{cx:x(i),cy:y(v),r:4.5,fill:'#fff',stroke:colors[k],'stroke-width':2.5},svg);});});
  D.years.forEach((yr,i)=>{const w=iw/Math.max(1,D.years.length-1);
    const hit=el('rect',{x:x(i)-w/2,y:T,width:w,height:ih,fill:'transparent'},svg);
    hit.addEventListener('mousemove',e=>{guide.setAttribute('d',`M${x(i)} ${T}V${T+ih}`);
      showTip(e,`<b>${yr}</b> <span class="muted">(${D.window.comparison_months<12?'Jan–'+['','Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][D.window.comparison_months]:'full year'})</span>`+
        picks.map((t,k)=>{const v=D.categories[t][yr]||[0,0],prev=D.categories[t][D.years[i-1]];
          const chg=prev&&prev[0]?` <span class="muted">(${v[0]>=prev[0]?'+':''}${((v[0]/prev[0]-1)*100).toFixed(1)}% vs ${D.years[i-1]})</span>`:'';
          return `<br><span style="color:${colors[k]==='#167d9a'?'#7cc6dc':'#f0a77a'}">●</span> ${esc(title(t))}: <b>${fmtN(v[0])}</b> records${chg}<br>&nbsp;&nbsp;&nbsp;arrest share ${v[0]?fmtP(v[1]/v[0]):'n/a'}`;}).join(''));});
    hit.addEventListener('mouseleave',()=>{guide.setAttribute('d','');hideTip();});});
  document.getElementById('cat-keys').innerHTML=picks.map((t,k)=>`<span><i style="background:${colors[k]}"></i>${esc(title(t))}</span>`).join('');
  const first=series[0]?series[0].findIndex(v=>v!=null):-1,last=series[0]?series[0].length-1:-1;
  const s=series[0]||[],a=s[first],b=s[last];
  document.getElementById('cat-summary').innerHTML=(a!=null&&b!=null)?
    (catMeasure==='incidents'?`<b>${esc(title(picks[0]))}</b>: ${fmtN(a)} records in ${D.years[first]} → ${fmtN(b)} in ${D.years[last]} (${b>=a?'+':''}${((b/a-1)*100).toFixed(1)}%).`
    :`<b>${esc(title(picks[0]))}</b>: arrest share ${fmtP(a)} in ${D.years[first]} → ${fmtP(b)} in ${D.years[last]}. Recent records have had less time for arrest flags to be updated.`):
    (catMeasure==='rate'?`Shares are hidden for years with fewer than ${MIN_FOR_RATE} records.`:'');}
selA.addEventListener('change',drawCategory);selB.addEventListener('change',drawCategory);
seg('cat-measure',v=>{catMeasure=v;drawCategory();});

/* 4. Weekday x hour heatmap */
const DAYS=['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday'];
const grid=Array.from({length:7},()=>Array(24).fill(0));D.time.forEach(([d,h,n])=>grid[d][h]=n);
const timeTotal=D.time.reduce((s,r)=>s+r[2],0);
let heatMode='overall';
function drawHeat(){
  const svg=document.getElementById('heat-svg');svg.innerHTML='';
  const L=100,T=30,cw=36,ch=42,gap=2;
  const peak=Math.max(...grid.flat()),dayMax=grid.map(r=>Math.max(...r)),dayTot=grid.map(r=>r.reduce((a,b)=>a+b,0));
  for(let h=0;h<24;h++)el('text',{x:L+h*cw+cw/2,y:T-10,'text-anchor':'middle',id:'hh'+h},svg).textContent=h;
  DAYS.forEach((d,i)=>el('text',{x:L-12,y:T+i*ch+ch/2+5,'text-anchor':'end',id:'hd'+i},svg).textContent=d.slice(0,3));
  grid.forEach((row,d)=>row.forEach((n,h)=>{const t=heatMode==='overall'?n/peak:n/dayMax[d];
    const c=el('rect',{x:L+h*cw,y:T+d*ch,width:cw-gap,height:ch-gap,rx:3,fill:'#126b91','fill-opacity':(.08+.92*t).toFixed(3)},svg);
    c.addEventListener('mousemove',e=>{['hd'+d,'hh'+h].forEach(id=>{const x=document.getElementById(id);x.style.fill='#183044';x.style.fontWeight='bold';});
      c.setAttribute('stroke','#d36b32');c.setAttribute('stroke-width','2');
      showTip(e,`<b>${DAYS[d]}, ${String(h).padStart(2,'0')}:00–${String(h).padStart(2,'0')}:59</b><br>${fmtN(n)} records`+
        `<br><span class="muted">${(n/timeTotal*100).toFixed(2)}% of all records · ${(n/dayTot[d]*100).toFixed(1)}% of ${DAYS[d]}</span>`+
        (h===0?'<br><span class="muted">Midnight may include records with estimated times.</span>':''));});
    c.addEventListener('mouseleave',()=>{['hd'+d,'hh'+h].forEach(id=>{const x=document.getElementById(id);x.style.fill='';x.style.fontWeight='';});
      c.removeAttribute('stroke');hideTip();});}));
  let best=[0,0];grid.forEach((r,d)=>r.forEach((n,h)=>{if(n>grid[best[0]][best[1]])best=[d,h];}));
  let alt=[0,1];grid.forEach((r,d)=>r.forEach((n,h)=>{if(h>0&&n>grid[alt[0]][alt[1]])alt=[d,h];}));
  const busiest=dayTot.indexOf(Math.max(...dayTot)),hh=h=>String(h).padStart(2,'0')+':00';
  document.getElementById('heat-summary').innerHTML=`Busiest hour: <b>${DAYS[best[0]]} ${hh(best[1])}</b> (${fmtN(grid[best[0]][best[1]])} records)`+
    (best[1]===0?`, but midnight includes records with estimated times; excluding it, <b>${DAYS[alt[0]]} ${hh(alt[1])}</b> (${fmtN(grid[alt[0]][alt[1]])})`:'')+
    `. Busiest day: <b>${DAYS[busiest]}</b> (${fmtN(dayTot[busiest])} records).`;}
seg('heat-mode',v=>{heatMode=v;drawHeat();});

drawMap();drawCompare();drawCategory();drawHeat();
"""

def _seg(id_, options, label, wrap_id=None):
    buttons = ''.join(f'<button type="button" data-v="{v}" aria-pressed="{str(i == 0).lower()}">{html.escape(t)}</button>'
                      for i, (v, t) in enumerate(options))
    wrap = f' id="{wrap_id}"' if wrap_id else ''
    return f'<span{wrap}><label>{html.escape(label)}</label> <span class="seg" id="{id_}" role="group" aria-label="{html.escape(label)}">{buttons}</span></span>'

def dashboard(a, names, paths, static_charts, map_view=(0, 0, 640, 650)):
    """Return the full dashboard page. paths maps community area number to an SVG path string."""
    data = dashboard_data(a, names)
    w = a['window']
    months = w.get('comparison_months', 12)
    month_names = ['', 'January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
    period = f'January–{month_names[months]}' if months < 12 else 'full years'
    map_paths = ''.join(f'<path data-area="{area}" d="{d}" fill-rule="evenodd"/>' for area, d in sorted(paths.items()))
    vb = ' '.join(str(v) for v in map_view)
    has_adj = bool(a.get('area_adjusted'))
    measure = _seg('cmp-measure', [('both', 'Both'), ('crude', 'Crude'), ('adjusted', 'Adjusted')], 'Show', 'cmp-measure-wrap') if has_adj else '<span id="cmp-measure-wrap"></span>'
    map_opts = [('incidents', 'Records'), ('crude', 'Crude arrest share')] + ([('adjusted', 'Adjusted arrest share')] if has_adj else [])
    statics = ''.join(f'<section>{v}</section>' for v in static_charts.values())
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Chicago crime analysis</title><style>{CSS}</style></head><body>
<h1>Chicago crime patterns, 2020–2026</h1>
<p class="lede">Coverage: {html.escape(w['start'])} through {html.escape(w['end_exclusive'])} (exclusive). Hover over any chart for exact figures; click a community to follow it across panels.</p>

<section class="card"><h2>Community map</h2><p class="hint">Full study window. Counts and shares are not population rates.</p>
<div class="controls">{_seg('map-metric', map_opts, 'Colour by')}</div>
<div class="maprow"><div id="map"><svg viewBox="{vb}" role="img" aria-label="Chicago community areas">{map_paths}</svg></div>
<div class="side"><div id="legend-title" style="font-weight:bold"></div><div class="legend-bar"></div>
<div class="legend-ends"><span id="legend-lo"></span><span id="legend-hi"></span></div>
<p class="hint" style="margin-top:10px">Both arrest-share views use the same colour range, so switching between them shows how much the adjustment moves each community.</p>
<div class="detail" id="detail"></div></div></div></section>

<section class="card"><h2>Recorded arrest share by community</h2>
<p class="hint">Adjusted share: each community's category-specific arrest shares weighted by the citywide crime mix. Arrest flags are not convictions or clearance rates; case age is not controlled.</p>
<div class="controls">{_seg('cmp-n', [('7', '7 largest'), ('15', '15 largest'), ('all', 'All 77')], 'Communities')}{measure}{_seg('cmp-sort', [('value', 'By share'), ('size', 'By records')], 'Sort')}</div>
<div class="keys" id="cmp-keys"></div><div class="bars" id="compare"></div><p class="summary" id="cmp-summary"></p></section>

<section class="card"><h2>Category trends</h2><p class="hint">{html.escape(period)} each year, so every year covers the same months.</p>
<div class="controls"><span><label for="cat-a">Category</label> <select id="cat-a"></select></span>
<span><label for="cat-b">Compare with</label> <select id="cat-b"></select></span>
{_seg('cat-measure', [('incidents', 'Records'), ('rate', 'Arrest share')], 'Measure')}</div>
<div class="keys" id="cat-keys" style="margin-left:0"></div>
<div class="chart"><svg id="cat-svg" viewBox="0 0 900 340" role="img" aria-label="Category trend"></svg></div><p class="summary" id="cat-summary"></p></section>

<section class="card"><h2>When records occur</h2><p class="hint">Day of week × hour of day, local incident time, all records.</p>
<div class="controls">{_seg('heat-mode', [('overall', 'Overall'), ('day', 'Within each day')], 'Shade')}</div>
<div class="chart"><svg id="heat-svg" viewBox="0 0 980 330" role="img" aria-label="Weekday by hour heatmap"></svg></div><p class="summary" id="heat-summary"></p></section>

<details class="static card"><summary>All static charts</summary>{statics}</details>
<footer>Source: City of Chicago Crimes API ijzp-q8t2 and community boundaries igwz-8jzy. Reported crimes exclude unreported events. Arrest flags are neither convictions nor a measure of clearance. Counts are not adjusted for population or exposure. See methodology and snapshot manifest.</footer>
<div id="tip" hidden></div>
<script type="application/json" id="data">{embed_json(data)}</script>
<script>{JS}</script></body></html>"""
