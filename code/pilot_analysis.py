# -*- coding: utf-8 -*-
"""主线预分析：代谢风险接力 + 带病生存转移 + SDI分层。仅用用户现有文件，标准库实现。"""
import csv, os, json, math, zipfile
import xml.etree.ElementTree as ET
from collections import defaultdict

ROOT = r"D:/学习/亚洲5国CKD"
LOCS = ['Japan','Taiwan','China','Indonesia','Uzbekistan','India']  # 按SDI大致高->低

def fnum(s):
    try: return float(s)
    except: return None

def eapc(years, vals):
    """ln(ASR)=a+b*year 的 EAPC=100*(exp(b)-1)，含95%CI。"""
    pts=[(y,math.log(v)) for y,v in zip(years,vals) if v>0 and y is not None]
    n=len(pts)
    if n<3: return None,None,None
    sx=sum(p[0] for p in pts); sy=sum(p[1] for p in pts)
    mx=sx/n; my=sy/n
    sxx=sum((p[0]-mx)**2 for p in pts)
    sxy=sum((p[0]-mx)*(p[1]-my) for p in pts)
    if sxx==0: return None,None,None
    b=sxy/sxx; a=my-b*mx
    sse=sum((p[1]-(a+b*p[0]))**2 for p in pts)
    se=math.sqrt((sse/(n-2))/sxx) if n>2 else 0
    lo,hi=b-1.96*se,b+1.96*se
    return 100*(math.exp(b)-1), 100*(math.exp(lo)-1), 100*(math.exp(hi)-1)

# ---------- SDI ----------
sdi={}
with zipfile.ZipFile(os.path.join(ROOT,'SDI','亚洲5国SDI.xlsx')) as z:
    ns='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
    shared=[''.join(t.text or '' for t in si.iter(ns+'t')) for si in ET.fromstring(z.read('xl/sharedStrings.xml')).findall(ns+'si')]
    sh=ET.fromstring(z.read('xl/worksheets/sheet1.xml'))
    for row in sh.findall('.//'+ns+'row'):
        d={}
        for c in row.findall(ns+'c'):
            col=''.join(ch for ch in c.attrib['r'] if ch.isalpha()); v=c.find(ns+'v'); val=v.text if v is not None else ''
            if c.attrib.get('t')=='s' and val!='': val=shared[int(val)]
            d[col]=val
        if d.get('A')=='sdi' and d.get('C') and d.get('D'):
            sdi[(d['C'],int(float(d['D'])))]=fnum(d.get('I'))
sdi_tab=[]
for loc in ['Japan','Taiwan','China','Indonesia','Uzbekistan','India']:
    v0=sdi.get((loc,1990)); v1=sdi.get((loc,2023))
    sdi_tab.append({'loc':loc,'sdi1990':v0,'sdi2023':v1,'delta':(v1-v0) if (v0 and v1) else None})

# ---------- 归因风险 ----------
risk=defaultdict(dict)  # (loc,rei,measure) -> {year:val}
with open(os.path.join(ROOT,'归因补充','五国年龄标准化risk.csv'),encoding='utf-8-sig',errors='replace') as fh:
    for r in csv.DictReader(fh):
        if r['age_name']=='Age-standardized' and r['sex_name']=='Both' and r['metric_name']=='Rate':
            risk[(r['location_name'],r['rei_name'],r['measure_name'])][int(r['year'])]=fnum(r['val'])
REIS=['High fasting plasma glucose','High systolic blood pressure','High body-mass index']
REI_CN={'High fasting plasma glucose':'高空腹血糖','High systolic blood pressure':'高收缩压','High body-mass index':'高BMI'}
risk_tab=[]
for loc in LOCS:
    for rei in REIS:
        key=(loc,rei,'DALYs (Disability-Adjusted Life Years)')
        yrs=risk.get(key,{})
        v0=yrs.get(1990); v1=yrs.get(2023)
        e,lo,hi=eapc(sorted(yrs),[yrs[y] for y in sorted(yrs)])
        risk_tab.append({'loc':loc,'rei':REI_CN[rei],'v1990':v0,'v2023':v1,'eapc':e,'lo':lo,'hi':hi})

# 风险构成占比（三者合计中的份额）
relay=[]
for loc in LOCS:
    row={'loc':loc}
    for yr in (1990,2023):
        vals={rei:risk.get((loc,rei,'DALYs (Disability-Adjusted Life Years)'),{}).get(yr) for rei in REIS}
        tot=sum(v for v in vals.values() if v)
        for rei in REIS:
            row[f'{REI_CN[rei]}_{yr}']=(vals[rei]/tot*100) if (vals[rei] and tot) else None
    relay.append(row)

# ---------- 标化 cause（6国分别读取） ----------
STD = {
 'Japan':'主数据-标化/日本全CKD年龄标准化及全年龄cause.csv',
 'Uzbekistan':'主数据-标化/乌兹别克斯坦全CKD年龄标化及全年龄cause.csv',
 'Indonesia':'主数据-标化/印度尼西亚全CKD年龄变化及全年龄cause.csv',
 'India':'主数据-标化/印度全CKD年龄标准化及全年龄cause.csv',
 'China_Taiwan':'主数据-标化/中国及台湾 全CKD-年龄标准化及全年龄-cause.csv',
}
cause=defaultdict(dict)  # (loc,cause,measure) -> {year:val}
for loc,rel in STD.items():
    with open(os.path.join(ROOT,rel),encoding='utf-8-sig',errors='replace') as fh:
        for r in csv.DictReader(fh):
            if r['age_name']=='Age-standardized' and r['sex_name']=='Both' and r['metric_name']=='Rate':
                L = r['location_name']
                cause[(L,r['cause_name'],r['measure_name'])][int(r['year'])]=fnum(r['val'])

MEAS={'Deaths':'死亡','Prevalence':'患病','YLDs (Years Lived with Disability)':'YLD','DALYs (Disability-Adjusted Life Years)':'DALY'}
CKD='Chronic kidney disease'
morb=[]  # 带病生存/脱钩
for loc in LOCS:
    row={'loc':loc}
    for mk,cn in MEAS.items():
        yrs=cause.get((loc,CKD,mk),{})
        v0=yrs.get(1990); v1=yrs.get(2023)
        e,lo,hi=eapc(sorted(yrs),[yrs[y] for y in sorted(yrs)])
        row[f'{cn}_1990']=v0; row[f'{cn}_2023']=v1; row[f'{cn}_eapc']=e
    # YLD/DALY 比
    try:
        row['yldshare_1990']=row['YLD_1990']/row['DALY_1990']*100
        row['yldshare_2023']=row['YLD_2023']/row['DALY_2023']*100
    except: row['yldshare_1990']=row['yldshare_2023']=None
    # 脱钩：患病EAPC - 死亡EAPC
    if row['患病_eapc'] is not None and row['死亡_eapc'] is not None:
        row['decouple']=row['患病_eapc']-row['死亡_eapc']
    else: row['decouple']=None
    morb.append(row)

# ---------- 病因谱（死亡DALY占比，按地区） ----------
SUBS={'Chronic kidney disease due to diabetes mellitus type 2':'T2DM肾病',
      'Chronic kidney disease due to hypertension':'高血压肾病',
      'Chronic kidney disease due to glomerulonephritis':'肾小球肾炎',
      'Chronic kidney disease due to diabetes mellitus type 1':'T1DM肾病',
      'Chronic kidney disease due to other and unspecified causes':'其他/未指明'}
etio=[]
for loc in LOCS:
    for yr in (1990,2023):
        vals={cn:cause.get((loc,ck,'DALYs (Disability-Adjusted Life Years)'),{}).get(yr) for ck,cn in SUBS.items()}
        tot=sum(v for v in vals.values() if v)
        r={'loc':loc,'year':yr}
        for cn,v in vals.items(): r[cn]=v/tot*100 if (v and tot) else None
        etio.append(r)

out={'sdi':sdi_tab,'risk':risk_tab,'relay':relay,'morbid':morb,'etio':etio}
with open('pilot_result.json','w',encoding='utf-8') as f: json.dump(out,f,ensure_ascii=False,indent=1)

def pct(v): return 'NA' if v is None else f'{v:+.1f}%'
def num(v): return 'NA' if v is None else f'{v:.2f}'

print('===== SDI 分层 =====')
for r in sdi_tab: print(f"{r['loc']:12s} 1990={num(r['sdi1990'])} 2023={num(r['sdi2023'])} Δ={num(r['delta'])}")
print('\n===== 归因风险 DALY标化率 EAPC（接力信号）=====')
print(f"{'地区':12s}{'风险':12s}{'1990':>10s}{'2023':>10s}{'EAPC':>10s}{'95%CI':>18s}")
for r in risk_tab:
    print(f"{r['loc']:12s}{r['rei']:12s}{num(r['v1990']):>10s}{num(r['v2023']):>10s}{pct(r['eapc']):>10s}  [{pct(r['lo'])},{pct(r['hi'])}]")
print('\n===== 风险构成占比（三者合计=100%）=====')
for r in relay:
    s1990=' '.join(f'{k[:-5]}={num(r[k])}%' for k in r if k.endswith('1990'))
    s2023=' '.join(f'{k[:-5]}={num(r[k])}%' for k in r if k.endswith('2023'))
    print(f"{r['loc']:12s} 1990: {s1990} | 2023: {s2023}")
print('\n===== 带病生存 / 患病-死亡脱钩 =====')
print(f"{'地区':12s}{'死亡EAPC':>11s}{'患病EAPC':>11s}{'YLD EAPC':>11s}{'DALY EAPC':>11s}{'YLD占DALY 90→23':>18s}{'脱钩差':>9s}")
for r in morb:
    print(f"{r['loc']:12s}{pct(r['死亡_eapc']):>11s}{pct(r['患病_eapc']):>11s}{pct(r['YLD_eapc']):>11s}{pct(r['DALY_eapc']):>11s}  {num(r['yldshare_1990'])}%→{num(r['yldshare_2023'])}%  {pct(r['decouple']):>9s}")
print('\n===== 病因谱 DALY 构成%（1990→2023）=====')
for r in etio:
    print(f"{r['loc']:12s} {r['year']}: " + ' '.join(f'{k}={num(v)}%' for k,v in r.items() if k not in ('loc','year')))
print('\nJSON saved: pilot_result.json')
