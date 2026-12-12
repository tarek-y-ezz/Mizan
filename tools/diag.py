import urllib.request,time,json
UA={'User-Agent':'EcoFinTabs-updater (+https://github.com/tarek-y-ezz/Mizan)'}
def post(m,tk):
    d=json.dumps({"symbols":{"tickers":tk},"columns":["close","change","change_abs","Perf.W","Perf.1M","Perf.Y","name"]}).encode()
    t=time.time()
    try:
        r=urllib.request.urlopen(urllib.request.Request(f'https://scanner.tradingview.com/{m}/scan',d,{**UA,'Content-Type':'application/json'}),timeout=20)
        print('SCAN',m,r.status,round(time.time()-t,1),r.read()[:1500])
    except Exception as e: print('SCAN ERR',m,repr(e)[:120])
T=['FOREXCOM:SPXUSD','FOREXCOM:NSXUSD','FOREXCOM:DJI','CAPITALCOM:DXY','CAPITALCOM:COPPER','CAPITALCOM:VIX','CAPITALCOM:RTY','INDEX:BDI','OANDA:USB10YUSD','OANDA:DE10YBEUR','FRED:DGS10','FOREXCOM:GRXEUR','OANDA:WHEATUSD','CAPITALCOM:COFFEE','EGX:EGX70EWI','TVC:DXY','TVC:VIX','SP:SPX']
for m in ['indices','index','futures','bond','economics2','cfd','global','coin','options','stocks']: post(m,T)
for u in []:
    t=time.time()
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40);print('FRED',r.status,round(time.time()-t,1),r.read(120))
    except Exception as e: print('FRED ERR',round(time.time()-t,1),repr(e)[:100])
