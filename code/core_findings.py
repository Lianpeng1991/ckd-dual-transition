# -*- coding: utf-8 -*-
"""提取核心数据发现：跨国趋势、归因构成、风险因素、年龄梯度。纯标准库。"""
import csv, glob, os
from collections import defaultdict

ROOT = r"D:/学习/亚洲5国CKD"

def fnum(s):
    try: return float(s)
    except: return None

# ========== 1. SDI ==========
import zipfile, xml.etree.ElementTree as ET
sdi = {}
with zipfile.ZipFile(os.path.join(ROOT,'SDI','亚洲5国SDI.xlsx')) as z:
    shared=[]
    root=ET.fromstring(z.read('xl/sharedStrings.xml'))
    ns='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
    for si in root.findall(ns+'si'):
        shared.append(''.join(t.text or '' for t in si.iter(ns+'t')))
    sh=ET.fromstring(z.read('xl/worksheets/sheet1.xml'))
    for row in sh.findall('.//'+ns+'row'):
        d={}
        for c in row.findall(ns+'c'):
            ref=c.attrib['r']; col=''.join(ch for ch in ref if ch.isalpha())
            v=c.find(ns+'v'); val=v.text if v is not None else ''
            if c.attrib.get('t')=='s' and val!='':
                val=shared[int(val)]
            d[col]=val
        if d.get('A')=='sdi':
            loc=d.get('C'); yr=d.get('D'); mv=fnum(d.get('I'))
            if loc and yr and mv is not None:
                sdi[(loc,int(float(yr)))]=mv
print("========== SDI 概览 ==========")
locs=sorted(set(k[0] for k in sdi))
print("SD国家(地区):", locs)
for loc in locs:
    y0=1990; y1=2023
    v0=sdi.get((loc,y0)); v1=sdi.get((loc,y1))
    print(f"  {loc:14s} 1990={v0:.3f}  2023={v1:.3f}  Δ={v1-v0:+.3f}" if v0 and v1 else f"  {loc}: 缺年份 {v0} {v1}")

# ========== 2. 标化文件：各国CKD总负担与各归因 Rate (Both sexes, Age-standardized, Rate) ==========
def load_standard(path):
    recs=[]
    with open(path,'r',encoding='utf-8-sig',errors='replace') as fh:
        for row in csv.DictReader(fh):
            if row['sex_name']=='Both' and row['age_id']=='22':  # age_id 22? 需确认; 用age_name
                pass
    # 重新按age_name过滤
    recs=[]
    with open(path,'r',encoding='utf-8-sig',errors='replace') as fh:
        for row in csv.DictReader(fh):
            recs.append(row)
    return recs

std_files = glob.glob(os.path.join(ROOT,'主数据-标化','*.csv'))
print("\n========== 年龄标准化率 (Both sexes, Age-standardized, Rate) 1990 vs 2023 ==========")
print(f"{'国别':12s} {'病因':52s} {'指标':10s} {'1990':>12s} {'2023':>12s} {'变化%':>10s}")
for pf in sorted(std_files):
    with open(pf,'r',encoding='utf-8-sig',errors='replace') as fh:
        rdr=csv.DictReader(fh)
        # key: (cause, measure, year) -> val 只取 Age-standardized & Rate & Both
        data=defaultdict(dict)
        for row in rdr:
            if row['age_name']=='Age-standardized' and row['metric_name']=='Rate' and row['sex_name']=='Both':
                key=(row['cause_name'], row['measure_name'])
                data[key][int(row['year'])]=fnum(row['val'])
    country=os.path.basename(pf).split('全')[0].split(' ')[0]
    for (cause,meas),yrs in sorted(data.items()):
        if meas in ('Deaths','DALYs (Disability-Adjusted Life Years)','Prevalence'):
            v0=yrs.get(1990); v1=yrs.get(2023)
            if v0 and v1 and v0>0:
                pct=(v1-v0)/v0*100
                print(f"{country:12s} {cause[:50]:52s} {meas[:10]:10s} {v0:12.4g} {v1:12.4g} {pct:+9.1f}%")
    print("-"*110)

# ========== 3. 归因风险因素 ==========
rf=os.path.join(ROOT,'归因补充','五国年龄标准化risk.csv')
print("\n========== 归因风险 (CKD, Age-standardized, Rate, Both sexes) 1990 vs 2023 ==========")
data=defaultdict(dict)
with open(rf,'r',encoding='utf-8-sig',errors='replace') as fh:
    for row in csv.DictReader(fh):
        if row['age_name']=='Age-standardized' and row['metric_name']=='Rate' and row['sex_name']=='Both':
            key=(row['location_name'],row['rei_name'],row['measure_name'])
            data[key][int(row['year'])]=fnum(row['val'])
print(f"{'国别':12s} {'风险因素':28s} {'指标':10s} {'1990':>11s} {'2023':>11s} {'变化%':>9s}")
for (loc,rei,meas),yrs in sorted(data.items()):
    v0=yrs.get(1990); v1=yrs.get(2023)
    if v0 and v1 and meas in ('Deaths','DALYs (Disability-Adjusted Life Years)'):
        pct=(v1-v0)/v0*100 if v0 else 0
        mn=meas.split(' ')[0]
        print(f"{loc:12s} {rei[:26]:28s} {mn:10s} {v0:11.4g} {v1:11.4g} {pct:+8.1f}%")

# ========== 4. 年龄梯度：CKD总死亡 Rate, Both sexes, 1990 & 2023 ==========
print("\n========== 年龄梯度 (CKD总死亡 Rate per 100k, Both sexes) ==========")
age_files=[os.path.join(ROOT,'主数据-年龄分组',x) for x in ['中国及台湾CKD-年龄组-cause.csv','印度和乌兹别克斯坦CKD年龄分组cause.csv','日本和印度尼西亚CKD年龄组cause.csv']]
for pf in age_files:
    data=defaultdict(dict)
    with open(pf,'r',encoding='utf-8-sig',errors='replace') as fh:
        for row in csv.DictReader(fh):
            if (row['cause_name']=='Chronic kidney disease' and row['measure_name']=='Deaths'
                and row['metric_name']=='Rate' and row['sex_name']=='Both'):
                key=(row['location_name'],row['year'])
                data[key][row['age_name']]=fnum(row['val'])
    print(f"\n-- {os.path.basename(pf)} --")
    ages=['25-29 years','40-44 years','55-59 years','70-74 years','85-89 years','95+ years']
    hdr="年龄组".ljust(12)+"".join(f"{a[:6]:>14s}" for a in ages)
    print(hdr)
    for loc in sorted(set(k[0] for k in data)):
        for yr in ('1990','2023'):
            line=loc[:11].ljust(12)
            for a in ages:
                v=data.get((loc,int(yr)),{}).get(a)
                line+=f"{(v if v is not None else 0):14.3g}"
            print(line+f"  ({yr})")
