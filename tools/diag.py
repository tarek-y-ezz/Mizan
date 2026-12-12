import urllib.request,time
UA={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36'}
for u in ['https://query1.finance.yahoo.com/v8/finance/chart/%5EGSPC?range=1mo&interval=1d','https://query2.finance.yahoo.com/v8/finance/chart/GC%3DF?range=1mo&interval=1d','https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS10','https://stooq.com/q/d/l/?s=%5Espx&i=d','https://api.coingecko.com/api/v3/ping','https://www.cnbc.com/']:
    t=time.time()
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=12);b=r.read(200);print(r.status,round(time.time()-t,1),u[:70],b[:60])
    except Exception as e: print('ERR',round(time.time()-t,1),u[:70],repr(e)[:100])
