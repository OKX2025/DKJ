import json,datetime as d
from zoneinfo import ZoneInfo
Z=ZoneInfo('Asia/Shanghai')
h=json.load(open('historicalOrders_latest.json'))
for x in h[:5]:
  o=x['order'];print(d.datetime.fromtimestamp(x['statusTimestamp']/1000,Z),x['status'],o['coin'],o['side'],o['sz'],o['limitPx'])
print('total',len(h))
rs=sorted([x for x in h if 'Rejected' in x['status']], key=lambda x:x['statusTimestamp'])
prev=None
for x in rs:
  t=x['statusTimestamp']
  if prev and t-prev[0]>10*60*1000:
    print('gap', d.datetime.fromtimestamp(prev[0]/1000,Z).strftime('%m-%d %H:%M:%S'), '->', d.datetime.fromtimestamp(t/1000,Z).strftime('%m-%d %H:%M:%S'), round((t-prev[0])/60000), 'min', prev[1],'->',x['order']['coin'])
  prev=(t,x['order']['coin'])
