# -*- coding: utf-8 -*-
"""Generate 3 additional Frontiers-compliant figures from advanced_result.json.
Figure 5: Joinpoint segments for high-BMI-attributable DALY EAPC (timing of relay).
Figure 6: SDI frontier with effective difference (excess burden).
Figure 7: Das Gupta decomposition of CKD deaths (1990->2023) stacked bars.
"""
import json, os
os.makedirs('figures/frontiers', exist_ok=True)
DATA=json.load(open('advanced_result.json',encoding='utf-8'))
FONT='Arial, Helvetica, sans-serif'; FS=15
OI=['#0072B2','#E69F00','#D55E00','#009E73','#CC79A7','#56B4E9']
def svg(w,h): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" font-family="{FONT}"><rect width="{w}" height="{h}" fill="#fff"/>'
def esc(s): return str(s).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')

LOCS=['Japan','China','Indonesia','Uzbekistan','India']
CN={'Japan':'Japan','China':'China','Indonesia':'Indonesia','Uzbekistan':'Uzbekistan','India':'India'}

# ---- Figure 5: Joinpoint high-BMI APC heat-strip ----
def fig5():
    w,h=900,470; L,R,T,B=170,40,70,60
    s=svg(w,h)
    s+=f'<text x="{L}" y="34" font-size="{FS}" fill="#222">APC of high-BMI-attributable DALY rate (%/year), by segment</text>'
    rows=LOCS
    rh=(h-T-B)/len(rows)
    # Single source of truth for the 5-bin diverging scale. Both the segment
    # rectangles and the legend are generated from SCALE, so their colour
    # values are guaranteed identical (no drift, no opacity).
    # (upper_bound_exclusive, fill, text_colour, legend_label)
    SCALE=[
        (0, '#2166AC', '#ffffff', 'decline  (<0)'),
        (2, '#7FBCD2', '#222222', 'slight  (0\u20132)'),
        (4, '#FEE08B', '#222222', 'moderate  (2\u20134)'),
        (6, '#E08214', '#222222', 'rapid  (4\u20136)'),
        (1e9,'#B2182B', '#ffffff', 'very rapid  (\u22656)'),
    ]
    def bin_of(v):
        for i,(ub,_,_,_) in enumerate(SCALE):
            if v<ub: return i
        return len(SCALE)-1
    def col(v): return SCALE[bin_of(v)][1]
    def txtcol(v): return SCALE[bin_of(v)][2]
    for i,loc in enumerate(rows):
        yc=T+rh*i+rh/2
        s+=f'<text x="{L-12}" y="{yc+5:.1f}" font-size="{FS}" fill="#222" text-anchor="end">{CN[loc]}</text>'
        d=DATA['joinpoint'][loc]['High body-mass index']
        if 'error' in d: continue
        segs=d['segments']
        # timeline axis 1990-2023 mapped to x range
        x0,x1=L+150,w-R
        def XX(yr): return x0+(yr-1990)/33*(x1-x0)
        for seg in segs:
            xa,xx=XX(seg['from']),XX(seg['to'])
            s+=f'<rect x="{xa:.1f}" y="{yc-rh*0.32:.1f}" width="{xx-xa:.1f}" height="{rh*0.64:.1f}" fill="{col(seg["APC"])}" stroke="#fff" stroke-width="1"/>'
            if xx-xa>46:
                s+=f'<text x="{(xa+xx)/2:.1f}" y="{yc+5:.1f}" font-size="{FS-2}" fill="{txtcol(seg["APC"])}" text-anchor="middle">{seg["APC"]:+.1f}</text>'
        for yr in [1990,2000,2010,2023]:
            s+=f'<text x="{XX(yr):.1f}" y="{h-20}" font-size="{FS-2}" fill="#666" text-anchor="middle">{yr}</text>'
    # legend: all 5 bins, ordered low->high, colours taken directly from SCALE.
    # Spread across the full canvas width so no bin is clipped at the right edge.
    lx=70; step=158
    for i,(_,fill,_,label) in enumerate(SCALE):
        xx=lx+i*step
        s+=f'<rect x="{xx}" y="46" width="16" height="14" fill="{fill}" stroke="#fff" stroke-width="0.8"/>'
        s+=f'<text x="{xx+22}" y="58" font-size="{FS-3}" fill="#222">{esc(label)}</text>'
    return s+'</svg>'

# ---- Figure 6: SDI frontier ----
def fig6():
    w,h=860,540; L,R,T,B=90,50,60,80
    s=svg(w,h); pw=w-L-R; ph=h-T-B
    pts=DATA['frontier']['points']; hull=DATA['frontier']['hull']
    def X(sdi): return L+(sdi-0.55)/(0.92-0.55)*pw
    def Y(v): return T+ph-(v-0)/(900-0)*ph
    for v in [0,200,400,600,800]:
        yy=Y(v); s+=f'<line x1="{L}" y1="{yy:.1f}" x2="{L+pw}" y2="{yy:.1f}" stroke="#e6e6e6" stroke-width="1.2"/>'
        s+=f'<text x="{L-10}" y="{yy+5:.1f}" font-size="{FS}" fill="#444" text-anchor="end">{v}</text>'
    s+=f'<text x="20" y="{T+ph/2:.0f}" font-size="{FS}" fill="#222" transform="rotate(-90 20 {T+ph/2:.0f})" text-anchor="middle">Age-standardised CKD DALY rate (per 100k)</text>'
    s+=f'<text x="{L+pw/2:.0f}" y="{h-20}" font-size="{FS}" fill="#222" text-anchor="middle">Sociodemographic Index (2023)</text>'
    # frontier line
    hs=sorted(hull)
    if len(hs)>=2:
        path=' '.join(f'{X(x):.1f},{Y(y):.1f}' for x,y,l in hs)
        s+=f'<polyline points="{path}" fill="none" stroke="#009E73" stroke-width="3" stroke-dasharray="8 5"/>'
        s+=f'<text x="{X(hs[-1][0])-10:.1f}" y="{Y(hs[-1][1])-14:.1f}" font-size="{FS-2}" fill="#00695C" text-anchor="end">frontier</text>'
    for i,p in enumerate(pts):
        xx,yy=X(p['sdi']),Y(p['asdr']); col=OI[i%len(OI)]
        s+=f'<circle cx="{xx:.1f}" cy="{yy:.1f}" r="9" fill="{col}" stroke="#fff" stroke-width="2"/>'
        ed=p['effective_diff']
        # white halo makes labels legible where the dashed frontier passes
        # underneath (India/China sit on the frontier line).
        s+=f'<text x="{xx+14:.1f}" y="{yy-8:.1f}" font-size="{FS-1}" fill="#111" paint-order="stroke" stroke="#ffffff" stroke-width="4.5" stroke-linejoin="round">{CN[p["loc"]]}</text>'
        s+=f'<text x="{xx+14:.1f}" y="{yy+10:.1f}" font-size="{FS-3}" fill="{"#8e2b1d" if ed>20 else "#444"}" paint-order="stroke" stroke="#ffffff" stroke-width="4" stroke-linejoin="round">excess {ed:+.0f}</text>'
    return s+'</svg>'

# ---- Figure 7: Das Gupta decomposition (deaths) ----
def fig7():
    w,h=940,540; L,R,T,B=120,30,80,90
    s=svg(w,h); pw=w-L-R; ph=h-T-B
    s+=f'<text x="{L}" y="34" font-size="{FS}" fill="#222">Decomposition of change in CKD deaths, 1990-2023</text>'
    s+=f'<rect x="{L}" y="48" width="16" height="14" fill="#0072B2"/><text x="{L+22}" y="60" font-size="{FS-2}" fill="#222">Population growth</text>'
    s+=f'<rect x="{L+230}" y="48" width="16" height="14" fill="#E69F00"/><text x="{L+252}" y="60" font-size="{FS-2}" fill="#222">Population ageing</text>'
    s+=f'<rect x="{L+450}" y="48" width="16" height="14" fill="#D55E00"/><text x="{L+472}" y="60" font-size="{FS-2}" fill="#222">Epidemiological change</text>'
    locs=[l for l in LOCS]
    vals=[]
    for l in locs:
        d=DATA['dasgupta'][l]['Deaths']
        vals.append((d['pop_growth'],d['pop_ageing'],d['epidemiological']))
    vmin=min(min(v) for v in vals); vmax=max(max(v) for v in vals)
    # add 10% headroom so the longest bars (China) do not touch the canvas edge
    span=(vmax-vmin) or 1; vmin-=span*0.10; vmax+=span*0.10
    def X(v): return L+(v-vmin)/(vmax-vmin)*pw
    zero=X(0)
    s+=f'<line x1="{zero:.1f}" y1="{T}" x2="{zero:.1f}" y2="{T+ph}" stroke="#666" stroke-width="2"/>'
    rh=ph/len(locs)
    for i,l in enumerate(locs):
        yc=T+rh*i+rh/2; pg,pa,ep=vals[i]
        for val,col in [(pg,'#0072B2'),(pa,'#E69F00'),(ep,'#D55E00')]:
            xa,xb=min(zero,X(val)),max(zero,X(val))
            s+=f'<rect x="{xa:.1f}" y="{yc-rh*0.3:.1f}" width="{max(abs(xb-xa),1):.1f}" height="{rh*0.6:.1f}" fill="{col}" stroke="#fff" stroke-width="1"/>'
        s+=f'<text x="{L-12}" y="{yc+5:.1f}" font-size="{FS}" fill="#222" text-anchor="end">{CN[l]}</text>'
    for v in [0,100000,200000]:
        if vmin<=v<=vmax:
            s+=f'<text x="{X(v):.1f}" y="{T+ph+26}" font-size="{FS-2}" fill="#666" text-anchor="middle">{v//1000}k</text>'
    return s+'</svg>'

figs={'figure5_joinpoint.svg':fig5(),'figure6_frontier.svg':fig6(),'figure7_decomposition.svg':fig7()}
for fn,sv in figs.items():
    open('figures/frontiers/'+fn,'w',encoding='utf-8').write(sv)
    print('written',fn,len(sv))
