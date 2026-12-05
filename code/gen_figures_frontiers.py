# -*- coding: utf-8 -*-
"""Frontiers-compliant figure set (SVG, pure stdlib).
- No title/caption embedded in image (legends go in the manuscript).
- Font sizes >= 8pt when rendered at double-column width (180 mm).
- Data strokes >= 2pt; colour-blind-safe Okabe-Ito palette; RGB; white background.
- Panel tags (A)-(D) are NOT overlaid (Frontiers adds them at production).
Uses ONLY values already computed from the user's files.
"""
import os
os.makedirs('figures/frontiers', exist_ok=True)

LOCS = ['Japan','China','Indonesia','Uzbekistan','India']
SDI_TXT = {'Japan':'0.88','China':'0.73','Indonesia':'0.67','Uzbekistan':'0.63','India':'0.61'}
# Okabe-Ito colour-blind-safe palette
OI = ['#0072B2','#E69F00','#D55E00','#009E73','#CC79A7','#56B4E9']
RISKCLR = {'FPG':'#0072B2','SBP':'#E69F00','BMI':'#D55E00'}
CLR = {l:OI[i] for i,l in enumerate(LOCS)}
FS = 15  # base font px at viewBox width ~800 => >=8pt at 180mm

EAPC = {
 'Japan':      {'FPG':(-0.9,-1.2,-0.7),'SBP':(-2.3,-2.8,-1.8),'BMI':(-0.5,-0.8,-0.2)},
 'China':      {'FPG':(-1.8,-1.9,-1.6),'SBP':(-0.4,-0.6,-0.2),'BMI':(0.1,-0.1,0.2)},
 'Indonesia':  {'FPG':(0.8,0.7,0.9),'SBP':(0.5,0.3,0.6),'BMI':(3.3,3.1,3.5)},
 'Uzbekistan': {'FPG':(-0.5,-1.0,-0.1),'SBP':(0.2,-0.1,0.6),'BMI':(0.0,-0.5,0.4)},
 'India':      {'FPG':(0.0,-0.1,0.1),'SBP':(-0.8,-1.0,-0.6),'BMI':(4.0,3.6,4.4)},
}
BMISHARE = {'Japan':(18.9,24.1),'China':(13.9,20.5),
            'Indonesia':(9.5,19.4),'Uzbekistan':(33.0,34.4),'India':(6.9,20.1)}
YLD = {'Japan':(32.2,47.1),'China':(19.1,36.0),
       'Indonesia':(17.9,16.4),'Uzbekistan':(24.1,28.4),'India':(30.1,37.9)}
DECOUPLE = {'Japan':(-1.3,-0.1),'China':(-2.5,0.0),
            'Indonesia':(0.5,0.2),'Uzbekistan':(-0.9,0.3),'India':(-1.2,-0.2)}
FONT='Arial, Helvetica, sans-serif'
def esc(s): return s.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
def svg(w,h): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" font-family="{FONT}"><rect x="0" y="0" width="{w}" height="{h}" fill="#ffffff"/>'
def legend(x,y,items):
    s=''
    for i,(lab,col) in enumerate(items):
        xx=x+i*260
        s+=f'<rect x="{xx}" y="{y-13}" width="16" height="16" fill="{col}"/><text x="{xx+24}" y="{y}" font-size="{FS}" fill="#222"> {esc(lab)}</text>'
    return s

# Figure 1 — EAPC grouped bars with 95% CI
def fig1():
    w,h=900,540; L,R,T,B=78,24,74,92; pw=w-L-R; ph=h-T-B
    ymin,ymax=-3.0,4.6; span=ymax-ymin
    def Y(v): return T+ph-(v-ymin)/span*ph
    s=svg(w,h)
    s+=legend(L,34,[('High fasting plasma glucose','#0072B2'),('High systolic blood pressure','#E69F00'),('High BMI','#D55E00')])
    for v in [-3,-2,-1,0,1,2,3,4]:
        yy=Y(v); s+=f'<line x1="{L}" y1="{yy:.1f}" x2="{L+pw}" y2="{yy:.1f}" stroke="{"#666" if v==0 else "#e6e6e6"}" stroke-width="{2 if v==0 else 1.2}"/>'
        s+=f'<text x="{L-10}" y="{yy+5:.1f}" font-size="{FS}" fill="#444" text-anchor="end">{v}</text>'
    s+=f'<text x="20" y="{T+ph/2:.1f}" font-size="{FS+1}" fill="#222" transform="rotate(-90 20 {T+ph/2:.1f})" text-anchor="middle">EAPC (%/year), 95% CI</text>'
    gw=pw/len(LOCS); bw=36; gap=8
    for i,loc in enumerate(LOCS):
        cx=L+gw*(i+0.5); start=cx-(bw*3+gap*2)/2
        for j,rk in enumerate(['FPG','SBP','BMI']):
            val,lo,hi=EAPC[loc][rk]; x=start+j*(bw+gap); col=RISKCLR[rk]
            y0=Y(0); yv=Y(val); top=min(y0,yv); hh=abs(yv-y0)
            s+=f'<rect x="{x:.1f}" y="{top:.1f}" width="{bw}" height="{hh:.1f}" fill="{col}" stroke="#fff" stroke-width="1"/>'
            s+=f'<line x1="{x+bw/2:.1f}" y1="{Y(hi):.1f}" x2="{x+bw/2:.1f}" y2="{Y(lo):.1f}" stroke="#222" stroke-width="2"/>'
            s+=f'<line x1="{x+bw/2-6:.1f}" y1="{Y(hi):.1f}" x2="{x+bw/2+6:.1f}" y2="{Y(hi):.1f}" stroke="#222" stroke-width="2"/>'
            s+=f'<line x1="{x+bw/2-6:.1f}" y1="{Y(lo):.1f}" x2="{x+bw/2+6:.1f}" y2="{Y(lo):.1f}" stroke="#222" stroke-width="2"/>'
            # Place label beyond the error-bar cap; white halo keeps digits
            # legible where a whisker passes nearby. Data values unchanged.
            ycap=Y(hi) if val>=0 else Y(lo)
            ly=(ycap-9) if val>=0 else (ycap+18)
            ly=max(T+9,min(T+ph+3,ly))
            s+=f'<text x="{x+bw/2:.1f}" y="{ly:.1f}" font-size="{FS-1}" fill="#111" text-anchor="middle" paint-order="stroke" stroke="#ffffff" stroke-width="4.5" stroke-linejoin="round">{val:+.1f}</text>'
        s+=f'<text x="{cx:.1f}" y="{T+ph+24:.1f}" font-size="{FS}" fill="#222" text-anchor="middle">{loc}</text>'
        s+=f'<text x="{cx:.1f}" y="{T+ph+46:.1f}" font-size="{FS-2}" fill="#666" text-anchor="middle">SDI {SDI_TXT[loc]}</text>'
    return s+'</svg>'

# Figure 2 — high-BMI share slope/dumbbell
def fig2():
    w,h=940,560; L,R,T,B=185,195,108,64; pw=w-L-R; ph=h-T-B
    x1,x2=L,L+pw; ymin,ymax=0,40
    def Y(v): return T+ph-(v-ymin)/(ymax-ymin)*ph
    s=svg(w,h)
    # ---- Legend rebuilt so every swatch EXACTLY matches the plotted elements.
    # Year is encoded by marker shape; location by colour (CLR = Okabe-Ito).
    s+=f'<circle cx="{L+8}" cy="24" r="7" fill="#ffffff" stroke="#555555" stroke-width="2.5"/>'
    s+=f'<text x="{L+22}" y="29" font-size="{FS-1}" fill="#222">1990 (open circle)</text>'
    s+=f'<circle cx="{L+205}" cy="24" r="7" fill="#555555"/>'
    s+=f'<text x="{L+219}" y="29" font-size="{FS-1}" fill="#222">2023 (filled circle)</text>'
    s+=f'<text x="{w-R}" y="29" font-size="{FS-2}" fill="#666" text-anchor="end">colour denotes location</text>'
    # two rows x three locations, each a mini dumbbell in the exact series colour
    for i,loc in enumerate(LOCS):
        col=CLR[loc]; row,cc=divmod(i,3); xx=L+cc*180; yy=56+row*26
        s+=f'<line x1="{xx}" y1="{yy}" x2="{xx+26}" y2="{yy}" stroke="{col}" stroke-width="3"/>'
        s+=f'<circle cx="{xx}" cy="{yy}" r="5" fill="#ffffff" stroke="{col}" stroke-width="2.5"/>'
        s+=f'<circle cx="{xx+26}" cy="{yy}" r="5" fill="{col}"/>'
        s+=f'<text x="{xx+40}" y="{yy+5}" font-size="{FS-1}" fill="#222">{loc}</text>'
    for v in [0,10,20,30,40]:
        yy=Y(v); s+=f'<line x1="{L}" y1="{yy:.1f}" x2="{x2}" y2="{yy:.1f}" stroke="#e6e6e6" stroke-width="1.2"/>'
        s+=f'<text x="{L-10}" y="{yy+5:.1f}" font-size="{FS}" fill="#444" text-anchor="end">{v}%</text>'
    for xx,lb in [(x1,'1990'),(x2,'2023')]:
        s+=f'<text x="{xx}" y="{T+ph+28}" font-size="{FS}" fill="#222" text-anchor="middle">{lb}</text>'
    rows=sorted(LOCS,key=lambda l:BMISHARE[l][1],reverse=True)
    # draw slopes, markers and left-side country names; collect right label anchors
    anchors=[]
    for loc in rows:
        v0,v1=BMISHARE[loc]; y0=Y(v0); y1=Y(v1); col=CLR[loc]
        # no opacity: the slope keeps the identical colour value as the marker
        s+=f'<line x1="{x1}" y1="{y0:.1f}" x2="{x2}" y2="{y1:.1f}" stroke="{col}" stroke-width="3"/>'
        s+=f'<circle cx="{x1}" cy="{y0:.1f}" r="7" fill="#fff" stroke="{col}" stroke-width="2.5"/>'
        s+=f'<circle cx="{x2}" cy="{y1:.1f}" r="7" fill="{col}"/>'
        # country names sit in their own left column, well clear of the
        # percentage tick labels at x=L-10 (previous overlap bug).
        s+=f'<text x="{L-62}" y="{y0+5:.1f}" font-size="{FS}" fill="#222" text-anchor="end">{loc}</text>'
        anchors.append((y1,col,f'{v0:.1f}&#8594;{v1:.1f} ({v1-v0:+.1f})'))
    # de-collide right-hand labels: enforce a minimum vertical gap, keep order,
    # and connect each label back to its marker with a thin leader line.
    n=len(anchors); gap=FS+4; top=T+8; bot=T+ph-6
    order=sorted(range(n),key=lambda k:anchors[k][0])
    pos=[0.0]*n; cur=top
    for k in order:
        pos[k]=max(anchors[k][0],cur); cur=pos[k]+gap
    over=pos[order[-1]]-bot
    if over>0:
        for k in range(n): pos[k]-=over
    for k,(y1,col,txt) in enumerate(anchors):
        ly=pos[k]
        s+=f'<polyline points="{x2+8:.1f},{y1:.1f} {x2+15:.1f},{ly:.1f} {x2+20:.1f},{ly:.1f}" fill="none" stroke="{col}" stroke-width="1.4"/>'
        s+=f'<text x="{x2+24:.1f}" y="{ly+5:.1f}" font-size="{FS}" fill="#111" paint-order="stroke" stroke="#ffffff" stroke-width="4" stroke-linejoin="round">{txt}</text>'
    return s+'</svg>'

# Figure 3 — YLD share dumbbell
def fig3():
    w,h=860,540; L,R,T,B=130,200,56,64; pw=w-L-R; ph=h-T-B
    xmin,xmax=0,50
    def X(v): return L+(v-xmin)/(xmax-xmin)*pw
    s=svg(w,h)
    # Legend swatches mirror the actual markers: hollow grey circle (1990)
    # and filled green circle (2023), same colours/shapes as in the plot.
    s+=f'<circle cx="{L+8}" cy="26" r="7" fill="#ffffff" stroke="#777777" stroke-width="2.5"/>'
    s+=f'<text x="{L+22}" y="31" font-size="{FS-1}" fill="#222">1990 (open circle)</text>'
    s+=f'<circle cx="{L+205}" cy="26" r="7" fill="#009E73"/>'
    s+=f'<text x="{L+219}" y="31" font-size="{FS-1}" fill="#222">2023 (filled circle)</text>'
    for v in [0,10,20,30,40,50]:
        xx=X(v); s+=f'<line x1="{xx:.1f}" y1="{T}" x2="{xx:.1f}" y2="{T+ph}" stroke="#e6e6e6" stroke-width="1.2"/>'
        s+=f'<text x="{xx:.1f}" y="{T+ph+28}" font-size="{FS}" fill="#444" text-anchor="middle">{v}%</text>'
    rows=sorted(LOCS,key=lambda l:YLD[l][1]-YLD[l][0],reverse=True)
    rh=ph/len(rows)
    for i,loc in enumerate(rows):
        v0,v1=YLD[loc]; yc=T+rh*(i+0.5); col=CLR[loc]
        s+=f'<line x1="{X(v0):.1f}" y1="{yc:.1f}" x2="{X(v1):.1f}" y2="{yc:.1f}" stroke="{col}" stroke-width="3" opacity="0.5"/>'
        s+=f'<circle cx="{X(v0):.1f}" cy="{yc:.1f}" r="7" fill="#fff" stroke="#777" stroke-width="2.5"/>'
        s+=f'<circle cx="{X(v1):.1f}" cy="{yc:.1f}" r="7" fill="#009E73"/>'
        s+=f'<text x="{L-12}" y="{yc+5:.1f}" font-size="{FS}" fill="#222" text-anchor="end">{loc}</text>'
        # Indonesia decreases (v0>v1): the 1990 hollow marker sits to the RIGHT
        # of the 2023 marker, so anchor the label past the rightmost marker.
        xlab=max(X(v0),X(v1))+14
        s+=f'<text x="{xlab:.1f}" y="{yc+5:.1f}" font-size="{FS}" fill="#111" paint-order="stroke" stroke="#ffffff" stroke-width="4" stroke-linejoin="round">{v0:.1f}&#8594;{v1:.1f} ({v1-v0:+.1f})</text>'
    return s+'</svg>'

# Figure 4 — prevalence vs mortality EAPC
def fig4():
    w,h=900,540; L,R,T,B=78,24,74,92; pw=w-L-R; ph=h-T-B
    ymin,ymax=-3.0,1.2; span=ymax-ymin
    def Y(v): return T+ph-(v-ymin)/span*ph
    s=svg(w,h)
    s+=legend(L,34,[('Mortality EAPC','#D55E00'),('Prevalence EAPC','#009E73')])
    for v in [-3,-2,-1,0,1]:
        yy=Y(v); s+=f'<line x1="{L}" y1="{yy:.1f}" x2="{L+pw}" y2="{yy:.1f}" stroke="{"#666" if v==0 else "#e6e6e6"}" stroke-width="{2 if v==0 else 1.2}"/>'
        s+=f'<text x="{L-10}" y="{yy+5:.1f}" font-size="{FS}" fill="#444" text-anchor="end">{v}</text>'
    s+=f'<text x="20" y="{T+ph/2:.1f}" font-size="{FS+1}" fill="#222" transform="rotate(-90 20 {T+ph/2:.1f})" text-anchor="middle">EAPC (%/year)</text>'
    gw=pw/len(LOCS); bw=40; gap=12
    for i,loc in enumerate(LOCS):
        cx=L+gw*(i+0.5); d,p=DECOUPLE[loc]
        xd=cx-bw-gap/2; xp=cx+gap/2
        for x,val,col in [(xd,d,'#D55E00'),(xp,p,'#009E73')]:
            y0=Y(0); yv=Y(val); top=min(y0,yv); hh=abs(yv-y0)
            s+=f'<rect x="{x:.1f}" y="{top:.1f}" width="{bw}" height="{hh:.1f}" fill="{col}" stroke="#fff" stroke-width="1"/>'
            ly=Y(val)-8 if val>=0 else Y(val)+18
            s+=f'<text x="{x+bw/2:.1f}" y="{ly:.1f}" font-size="{FS-1}" fill="#222" text-anchor="middle">{val:+.1f}</text>'
        gapval=p-d
        s+=f'<text x="{cx:.1f}" y="{T+ph+24:.1f}" font-size="{FS}" fill="#222" text-anchor="middle">{loc}</text>'
        s+=f'<text x="{cx:.1f}" y="{T+ph+46:.1f}" font-size="{FS-1}" fill="{"#00695C" if gapval>0 else "#8e2b1d"}" text-anchor="middle">gap {gapval:+.1f}</text>'
    return s+'</svg>'

figs={'figure1.svg':fig1(),'figure2.svg':fig2(),'figure3.svg':fig3(),'figure4.svg':fig4()}
for fn,svg in figs.items():
    with open(os.path.join('figures/frontiers',fn),'w',encoding='utf-8') as f: f.write(svg)
    print('written',fn,len(svg))

# simple gallery
cards=''.join(f'<div class="c"><h3>Figure {i+1}</h3><img src="frontiers/{fn}" style="width:100%"></div>' for i,fn in enumerate(figs))
html=f'''<!DOCTYPE html><html><head><meta charset="utf-8"><title>Frontiers figures</title>
<style>body{{font-family:Arial,microsoft yahei,sans-serif;background:#f5f6f8;color:#222;margin:0}}.w{{max-width:900px;margin:0 auto;padding:28px}}.c{{background:#fff;border:1px solid #ddd;border-radius:10px;padding:16px;margin:16px 0}}h3{{margin:6px 0}}</style></head>
<body><div class="w"><h2>投稿专用图表（Frontiers 规范）</h2><p style="font-size:13px;color:#666">图内无标题/图注，字体与线条加粗，色盲安全配色，白底 RGB。图注见英文全稿末尾。</p>{cards}</div></body></html>'''
with open('figures/frontiers/gallery.html','w',encoding='utf-8') as f: f.write(html)
print('gallery written')
