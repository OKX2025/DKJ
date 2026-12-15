import json,subprocess,datetime as d
from zoneinfo import ZoneInfo
Z=ZoneInfo('Asia/Shanghai')
h=json.load(open('historicalOrders.json'))
def post(b):
    o=subprocess.run(['curl','-s','-m','20','-X','POST','https://api.hyperliquid.xyz/info','-H','Content-Type: application/json','-d',json.dumps(b)],capture_output=True,text=True).stdout
    return json.loads(o)
sel=[x for x in h if 'Rejected' in x['status'] and x['statusTimestamp']>d.datetime(2026,12,15,23,15).timestamp()*1000]
sel+= [x for x in h if 'Rejected' in x['status'] and d.datetime(2026,12,14,18,45).timestamp()*1000 < x['statusTimestamp'] < d.datetime(2026,12,14,18,48).timestamp()*1000][:3]
sel+= [x for x in h if x['status']=='filled' and x['order']['side']=='B'][:3]
out=[]
for x in sel:
    o=x['order']; t=o['timestamp']
    c=post({'type':'candleSnapshot','req':{'coin':o['coin'],'interval':'1m','startTime':t-180000,'endTime':t+1000}})
    cands=[k for k in c if k['t']<=t]
    k=cands[-1] if cands else None
    px=float(o['limitPx'])
    rng=(float(k['l']),float(k['h'])) if k else None
    # expected ref if sell 0.99 / buy 1.01
    ref = px/0.99 if o['side']=='A' else px/1.01
    inside = (rng[0]*0.995 <= ref <= rng[1]*1.005) if rng else None
    out.append((d.datetime.fromtimestamp(t/1000,Z).strftime('%m-%d %H:%M:%S'),o['coin'],o['side'],o['limitPx'],'ref~%.6g'%ref,'candle lo/hi %s'%str(rng),inside,x['status']))
for r in out: print(*r)
json.dump(out,open('limit_ratio_check.json','w'),ensure_ascii=False,indent=1)
