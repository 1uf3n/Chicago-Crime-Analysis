"""Offline SVG charts and geographic choropleth without third-party dependencies."""
import calendar,html,json,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def svg(title,body,w=1000,h=560):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{html.escape(title)}"><rect width="100%" height="100%" fill="#ffffff"/><style>text{{font-family:Arial;fill:#183044;font-size:15px}}</style><text x="30" y="32" style="font-size:23px;font-weight:bold">{html.escape(title)}</text>{body}</svg>'
ARREST_TOP_N=7  # Must match the arrest-share slides in presentation/.
def bars(title,labels,values,fmt=lambda v:f'{v:,.0f}',sort=False,reference=None,reference_label='Citywide'):
    """Horizontal bars. sort=True orders by value (largest first); reference draws a dashed line."""
    labels,values=list(labels),list(values)
    if sort: labels,values=map(list,zip(*sorted(zip(labels,values),key=lambda t:t[1],reverse=True)))
    body=''; maximum=max(values+[reference or 0]) or 1
    for i,(label,value) in enumerate(zip(labels,values)):
        y=65+i*39; width=value/maximum*560
        body+=f'<text x="20" y="{y+19}">{html.escape(str(label))}</text><rect x="300" y="{y}" width="{width}" height="26" fill="#167d9a"/><text x="{310+width}" y="{y+19}">{fmt(value)}</text>'
    if reference is not None:
        x=300+reference/maximum*560; bottom=65+len(labels)*39
        body+=f'<path d="M{x:.1f} 58V{bottom}" stroke="#d36b32" stroke-width="2" stroke-dasharray="6 4"/><text x="{x+6:.1f}" y="{bottom+20}" style="fill:#d36b32;font-size:13px">{html.escape(reference_label)} {fmt(reference)}</text>'
    return svg(title,body,h=max(250,120+len(labels)*39))
def paired_bars(title,labels,first,second,names,fmt):
    """Two bars per label, for crude versus adjusted comparisons."""
    body=''; maximum=max(first+second) or 1; colors=('#9fb7c2','#167d9a')
    for k,(name,col) in enumerate(zip(names,colors)):
        body+=f'<rect x="{300+k*230}" y="48" width="16" height="16" fill="{col}"/><text x="{322+k*230}" y="61" style="font-size:13px">{html.escape(name)}</text>'
    for i,label in enumerate(labels):
        y=80+i*52; body+=f'<text x="20" y="{y+26}">{html.escape(str(label))}</text>'
        for k,(vals,col) in enumerate(zip((first,second),colors)):
            yy=y+k*22; width=vals[i]/maximum*560
            body+=f'<rect x="300" y="{yy}" width="{width}" height="20" fill="{col}"/><text x="{308+width}" y="{yy+15}" style="font-size:13px">{fmt(vals[i])}</text>'
    return svg(title,body,h=120+len(labels)*52)
def diverging(title,rows,note='',label='primary_type'):
    """Paired bars: each category's change in the rise (left panel) and fall (right panel)."""
    scale=max(abs(v) for r in rows for v in (r['rise'],r['fall'])) or 1
    body='<text x="330" y="62" style="font-weight:bold">Rise</text><text x="800" y="62" style="font-weight:bold">Fall</text>'
    for i,r in enumerate(rows):
        y=80+i*40; body+=f'<text x="20" y="{y+19}">{html.escape(r[label].title())}</text>'
        for x0,key,share,col in ((330,'rise','rise_share','#167d9a'),(800,'fall','fall_share','#d36b32')):
            v=r[key]; w=abs(v)/scale*130; x=x0 if v>=0 else x0-w
            pct=f' ({r[share]:.0%})' if r[share] is not None and r[share]>=0 else ''  # share only for same-direction moves
            body+=f'<path d="M{x0} {y-4}V{y+30}" stroke="#9fb2bb"/><rect x="{x}" y="{y}" width="{w}" height="26" fill="{col}"/>'
            body+=f'<text x="{x0+5 if v<0 else x0+w+5}" y="{y+19}" style="font-size:13px">{v:+,}{pct}</text>'
    body+=f'<text x="20" y="{110+len(rows)*40}" style="font-size:13px">{html.escape(note)}</text>'
    return svg(title,body,h=140+len(rows)*40)

def lines(title,years,series,note='',fmt=lambda v:f'{v/1000:.1f}k',top=None):
    """Simple multi-line chart; series is a list of (label, colour, {year: value}).
    fmt labels the y axis; top fixes the axis maximum (default: largest value)."""
    maximum=top or max((v for _,_,vals in series for v in vals.values()),default=0) or 1; body=''
    for j in range(5):
        y=460-j*90; body+=f'<text x="10" y="{y}">{fmt(maximum*j/4)}</text><path d="M60 {y}H700" stroke="#dde5e8"/>'
    for i,year in enumerate(years): body+=f'<text x="{60+i*100}" y="490">{year}</text>'
    ends=[]
    for label,col,vals in series:
        pts=[(80+i*100,460-vals.get(year,0)/maximum*360) for i,year in enumerate(years)]
        body+=f'<polyline points="{" ".join(f"{x},{y:.1f}" for x,y in pts)}" fill="none" stroke="{col}" stroke-width="3"/>'
        ends.append([pts[-1][1]+5,label,col,pts[-1][0]+12])
    ends.sort()
    for i in range(1,len(ends)): ends[i][0]=max(ends[i][0],ends[i-1][0]+17)  # keep end labels apart
    for y,label,col,x in ends: body+=f'<text x="{x}" y="{y:.1f}" style="fill:{col};font-size:13px">{html.escape(label)}</text>'
    body+=f'<text x="30" y="530" style="font-size:13px">{html.escape(note)}</text>'
    return svg(title,body)

def build(a,raw):
    out=ROOT/'reports/figures';out.mkdir(exist_ok=True)
    charts={}; annual=a['annual']; months=a['window']['comparison_months']; period=f'January–{calendar.month_name[months]}'
    charts['annual']=bars(f'Reported incidents, {period} each year',[r['year'] for r in annual],[r['incidents'] for r in annual])
    top=[r['primary_type'] for r in a['categories'][:5]]
    years=[r['year'] for r in annual]; vals={(r['year'],r['primary_type']):r['incidents'] for r in a['category_year']}
    colors=['#167d9a','#d36b32','#556cb5','#4f8665','#9a5085'];maximum=max(vals.get((y,t),0) for y in years for t in top); body=''
    for j in range(5):
        y=460-j*90;v=maximum*j/4;body+=f'<text x="10" y="{y}">{v/1000:.0f}k</text><path d="M60 {y}H700" stroke="#dde5e8"/>'
    for i,year in enumerate(years):body+=f'<text x="{60+i*100}" y="490">{year}</text>'
    for typ,col in zip(top,colors):
        points=' '.join(f'{80+i*100},{460-vals.get((year,typ),0)/maximum*360}' for i,year in enumerate(years))
        body+=f'<polyline points="{points}" fill="none" stroke="{col}" stroke-width="3"/>'
        j=top.index(typ);body+=f'<text x="730" y="{130+j*45}" style="fill:{col};font-size:13px">{typ}</text>'
    charts['category_trends']=svg('Five largest categories, equal-month annual counts',body)
    pct=lambda v:f'{v:.1%}'
    # Citywide share over every record (unknown community codes included).
    citywide=sum(r['arrests'] for r in a['areas'])/sum(r['incidents'] for r in a['areas'])
    n=ARREST_TOP_N; cats=a['categories'][:n]
    charts['category_arrests']=bars(f'Recorded arrest share, {n} largest categories',[r['primary_type'] for r in cats],[r['arrest_rate'] for r in cats],pct,sort=True,reference=citywide)
    charts['season']=bars('Seasonal incidents per calendar day, complete years',[r['season'] for r in a['season']],[r['incidents_per_day'] for r in a['season']])
    bounds=json.loads((raw/'boundaries.json').read_text()); names={int(r['area_num_1']):r['community'].title() for r in bounds}
    areas=[r for r in a['areas'] if r['community_area'] is not None]
    charts['areas']=bars('Largest community totals, entire extraction window',[names.get(r['community_area'],str(r['community_area'])) for r in areas[:10]],[r['incidents'] for r in areas[:10]])
    charts['area_arrests']=bars(f'Recorded arrest share, {n} largest communities',[names.get(r['community_area'],str(r['community_area'])) for r in areas[:n]],[r['arrest_rate'] for r in areas[:n]],pct,sort=True,reference=citywide)
    if 'area_adjusted' in a:
        adj=sorted(a['area_adjusted'][:n],key=lambda r:r['crude_arrest_rate'],reverse=True)
        charts['area_arrests_adjusted']=paired_bars(f'Crude vs crime-mix-adjusted arrest share, {n} largest communities',
            [r['community_name'] for r in adj],[r['crude_arrest_rate'] for r in adj],[r['adjusted_arrest_rate'] for r in adj],
            ('Crude share','Adjusted to citywide crime mix'),pct)
    # Year-by-year shares over the same calendar months (equal exposure per year).
    charts['arrest_trend']=bars(f'Recorded arrest share by year, {period}',
        [r['year'] for r in annual],[r['arrests']/r['incidents'] for r in annual],pct)
    if 'domestic' in a:
        charts['domestic_trend']=bars(f'Share of records flagged domestic, {period}',
            [r['year'] for r in a['domestic']],[r['domestic_rate'] for r in a['domestic']],pct)
    if a.get('arrest_composition'):
        comp=a['arrest_composition'][:8]  # already ordered by arrests
        charts['arrest_composition']=paired_bars('Share of all records vs share of all arrests, by category',
            [r['primary_type'].title() for r in comp],[r['record_share'] for r in comp],[r['arrest_share'] for r in comp],
            ('Share of records','Share of arrests'),pct)
    if a.get('category_arrest_year'):
        trend={}
        for r in a['category_arrest_year']: trend.setdefault(r['primary_type'],{})[r['year']]=r['arrest_rate']
        charts['category_arrest_trend']=lines(f'Recorded arrest share by year, five largest categories, {period}',years,
            [(t.title(),c,trend.get(t,{})) for t,c in zip(top,colors)],
            'Equal months each year. Recent records have had less time for arrest flags to be updated.',
            fmt=lambda v:f'{v:.0%}',top=math.ceil(max(trend[t][y] for t in top for y in trend.get(t,{}))*20)/20)
    peak=max(r['incidents'] for r in a['time']);body=''
    for h in range(24): body+=f'<text x="{115+h*34}" y="65">{h}</text>'
    for d,name in enumerate(['Mon','Tue','Wed','Thu','Fri','Sat','Sun']): body+=f'<text x="30" y="{100+d*51}">{name}</text>'
    for r in a['time']:
        alpha=.1+.9*r['incidents']/peak;x=110+r['hour']*34;y=78+r['weekday']*51
        body+=f'<rect x="{x}" y="{y}" width="32" height="48" fill="#126b91" fill-opacity="{alpha}"><title>{r["incidents"]:,} incidents</title></rect>'
    body+='<text x="30" y="490">Local incident time. Darker = more reported incidents. Midnight may include estimated times.</text>'
    charts['time']=svg('Day of week × hour of day, all records',body)
    counts={r['community_area']:r['incidents'] for r in areas};maximum=max(counts.values());body=''
    def project(p):return (40+(p[0]+87.95)*1500,70+(42.03-p[1])*1050)
    for r in bounds:
        area=int(r['area_num_1']);n=counts.get(area,0);path=''
        geom=r['the_geom'];polys=geom['coordinates'] if geom['type']=='MultiPolygon' else [geom['coordinates']]
        for poly in polys:
            for ring in poly:
                pts=[project(p) for p in ring];path+='M'+' L'.join(f'{x:.2f},{y:.2f}' for x,y in pts)+'Z'
        intensity=n/maximum;color=f'rgb({int(225-205*intensity)},{int(241-135*intensity)},{int(246-100*intensity)})'
        body+=f'<path d="{path}" fill="{color}" stroke="white" stroke-width="1" fill-rule="evenodd"><title>{html.escape(names[area])}: {n:,}</title></path>'
    body+='<text x="680" y="110">Reported incident counts</text><text x="680" y="145">Darker = more incidents</text>'
    body+=f'<text x="680" y="180">Range: {min(counts.values()):,}–{maximum:,}</text><text x="680" y="225">77 community areas</text><text x="680" y="260">Hover for names and counts</text><text x="680" y="310">Counts are not population rates</text>'
    charts['community_map']=svg('Chicago community area crime counts',body,h=650)
    if a.get('area_profile'):
        # Theft- versus battery-heavy profiles among the largest communities.
        prof={}
        for r in a['area_profile']: prof.setdefault(r['community_name'],{})[r['primary_type']]=r['share']
        big=[r['community_name'] for r in areas[:ARREST_TOP_N] if {'THEFT','BATTERY'}<=set(prof.get(r['community_name'],{}))]
        big.sort(key=lambda name:prof[name]['THEFT']-prof[name]['BATTERY'],reverse=True)
        charts['area_profiles']=paired_bars(f'Theft vs battery share of records, {len(big)} largest communities',
            big,[prof[b]['THEFT'] for b in big],[prof[b]['BATTERY'] for b in big],('Theft share','Battery share'),pct)
    if a.get('area_change'):
        w=a['window']
        movers=sorted(a['area_change'],key=lambda r:abs(r['rise'])+abs(r['fall']),reverse=True)[:ARREST_TOP_N]
        charts['area_change']=diverging(
            f"Community contributions: rise {w['base_year']}→{w['peak_year']}, fall {w['peak_year']}→{w['end_year']} ({period})",
            movers,'Change in records. Percentages: share of the change across known communities, for communities moving with it.',
            label='community_name')
    if a.get('category_change'):
        w=a['window']; change=a['category_change']
        movers=sorted(change,key=lambda r:abs(r['rise'])+abs(r['fall']),reverse=True)[:7]
        charts['category_change']=diverging(
            f"Category contributions: rise {w['base_year']}→{w['peak_year']}, fall {w['peak_year']}→{w['end_year']} ({period})",
            movers,'Change in records. Percentages: share of the citywide change, for categories moving with it.')
        # Look inside the two categories that contributed most to the rise.
        relabelled={(r['primary_type'],r['description']):r['first_month_100'] for r in a.get('label_changes',[])}
        for k,driver in enumerate(r['primary_type'] for r in change[:2]):
            sub={}
            for r in a['subtype_year']:
                if r['primary_type']==driver: sub.setdefault(r['description'],{})[r['year']]=r['incidents']
            top3=sorted(sub,key=lambda d:max(sub[d].values()),reverse=True)[:3]
            flagged=[d for d in sub if (driver,d) in relabelled]
            note='New label: '+', '.join(f'{d} (from {relabelled[(driver,d)]//100}-{relabelled[(driver,d)]%100:02})' for d in flagged) if flagged else ''
            charts[f'driver_{k+1}_subtypes']=lines(f'Inside {driver.title()}: largest sub-types, {period}',years,
                [(d.title(),c,sub[d]) for d,c in zip(top3+[d for d in flagged if d not in top3],colors)],note)
    for name,content in charts.items(): (out/f'{name}.svg').write_text(content)
    body=''.join(f'<section>{v}</section>' for v in charts.values())
    page=f'<!doctype html><html lang="en"><meta charset="utf-8"><title>Chicago crime analysis</title><style>body{{max-width:1100px;margin:40px auto;font:18px Arial;background:#eef3f5;color:#183044}}section{{margin:30px 0}}svg{{width:100%}}</style><h1>Chicago crime patterns, 2020–2026</h1><p>Coverage: {a["window"]["start"]} through {a["window"]["end_exclusive"]} (exclusive). Equal-month annual comparison. Other charts use the entire window, except seasonality, which uses complete years.</p>{body}<p>Source: City of Chicago Crimes API ijzp-q8t2 and community boundaries igwz-8jzy. Reported crimes exclude unreported events. Arrest flags are neither convictions nor a measure of clearance. Counts are not adjusted for population or exposure. See methodology and snapshot manifest.</p></html>'
    (ROOT/'reports/dashboard.html').write_text(page)
    (ROOT/'reports/area_names.json').write_text(json.dumps(names,indent=2))
