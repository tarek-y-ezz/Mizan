import urllib.request,time,json
UA={'User-Agent':'EcoFinTabs-updater (+https://github.com/tarek-y-ezz/Mizan)'}
def post(m,tk):
    d=json.dumps({"symbols":{"tickers":tk},"columns":["close","change","change_abs","Perf.W","Perf.1M","Perf.Y","name"]}).encode()
    t=time.time()
    try:
        r=urllib.request.urlopen(urllib.request.Request(f'https://scanner.tradingview.com/{m}/scan',d,{**UA,'Content-Type':'application/json'}),timeout=20)
        print('SCAN',m,r.status,round(time.time()-t,1),r.read())
    except Exception as e: print('SCAN ERR',m,repr(e)[:120])
T=['NASDAQ:NDX','DJ:DJI','TVC:DJI','TVC:RUT','RUSSELL:RUT','TVC:SX5E','TVC:DAX','XETR:DAX','TVC:UKX','TVC:CAC40','TVC:NI225','TVC:HSI','TVC:CN50','TVC:AU200','ASX:XJO','TVC:SHCOMP','SSE:000016','COMEX:HG1!','COMEX:ALI1!','LME:NI1!','LME:PB1!','LME:ZS1!','COMEX:GC1!','NYMEX:NG1!','NYMEX:RB1!','NYMEX:HO1!','NYMEX:CL1!','NYMEX:BZ1!','ICEUS:KC1!','ICEUS:CC1!','ICEUS:CT1!','ICEUS:SB1!','CME:LE1!','CBOT:ZW1!','CBOT:ZC1!','CBOT:ZS1!','CBOT:ZT1!','CBOT:ZF1!','CBOT:ZN1!','CBOT:ZB1!','EUREX:FGBL1!','ICEEUR:G1!','TVC:BDI','INDEX:BDI','SGX:FEF1!','TVC:US10Y','TVC:DE10Y','TVC:GB10Y','TVC:JP10Y','TVC:US02Y','TVC:US05Y','TVC:US30Y','TVC:USOIL','TVC:UKOIL','TVC:GOLD','TVC:SILVER','TVC:PLATINUM','TVC:PALLADIUM','TVC:COPPER','OANDA:XAGUSD','OANDA:XPTUSD','OANDA:XPDUSD','OANDA:SUGARUSD','OANDA:CORNUSD','OANDA:SOYBNUSD','OANDA:NATGASUSD','TVC:EGX30','NASDAQ:UAE','NASDAQ:QAT','NASDAQ:TUR','AMEX:EEM','EGX:EGX100EWI','FX_IDC:USDSAR','FX_IDC:USDKWD','FX_IDC:USDAED','FX:GBPUSD','FX:USDJPY','FX:USDCHF','FX:AUDUSD','FX:USDCAD','FX:NZDUSD','FX_IDC:EUREGP','FX_IDC:GBPEGP','FX_IDC:USDTRY','FX_IDC:USDCNY','FX_IDC:USDINR','FX_IDC:USDZAR','FX_IDC:USDBRL','FX_IDC:USDMXN','BITSTAMP:ETHUSD','OANDA:XPDUSD']
for m in ['global','futures','cfd']: post(m,T)
for u in []:
    t=time.time()
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40);print('FRED',r.status,round(time.time()-t,1),r.read(120))
    except Exception as e: print('FRED ERR',round(time.time()-t,1),repr(e)[:100])
