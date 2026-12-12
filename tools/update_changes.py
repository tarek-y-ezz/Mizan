#!/usr/bin/env python3
"""Builds changes.json: last value and day/week/month/year change for every row of the dashboard."""
import json,sys,csv,io,time,datetime as dt,urllib.request,urllib.error
from concurrent.futures import ThreadPoolExecutor
UA={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36','Accept':'application/json,text/csv,*/*'}
# TradingView symbol -> ('y', Yahoo symbol) | ('f', FRED series, kind)
Y=lambda s:('y',s)
F=lambda s,k='pct':('f',s,k)
M={
'FOREXCOM:SPXUSD':Y('^GSPC'),'FOREXCOM:NSXUSD':Y('^NDX'),'FOREXCOM:DJI':Y('^DJI'),'CAPITALCOM:RTY':Y('^RUT'),'CAPITALCOM:VIX':Y('^VIX'),
'FOREXCOM:EU50':Y('^STOXX50E'),'FOREXCOM:GRXEUR':Y('^GDAXI'),'FOREXCOM:UKXGBP':Y('^FTSE'),'FOREXCOM:FRXEUR':Y('^FCHI'),'FOREXCOM:JPXJPY':Y('^N225'),'FOREXCOM:HKXHKD':Y('^HSI'),'CAPITALCOM:CN50':Y('XIN9.FGI'),'FOREXCOM:AUXAUD':Y('^AXJO'),
'EGX:EGX30':Y('^CASE30'),'EGX:EGX70EWI':Y('^EGX70EWI'),'EGX:EGX100EWI':Y('^EGX100EWI'),'AMEX:KSA':Y('KSA'),'NASDAQ:UAE':Y('UAE'),'NASDAQ:QAT':Y('QAT'),'NASDAQ:TUR':Y('TUR'),'AMEX:EEM':Y('EEM'),
'CAPITALCOM:DXY':Y('DX-Y.NYB'),'FX:EURUSD':Y('EURUSD=X'),'FX:GBPUSD':Y('GBPUSD=X'),'FX:USDJPY':Y('USDJPY=X'),'FX:USDCHF':Y('USDCHF=X'),'FX:AUDUSD':Y('AUDUSD=X'),'FX:USDCAD':Y('USDCAD=X'),'FX:NZDUSD':Y('NZDUSD=X'),
'FX_IDC:USDEGP':Y('USDEGP=X'),'FX_IDC:EUREGP':Y('EUREGP=X'),'FX_IDC:GBPEGP':Y('GBPEGP=X'),
'FX_IDC:USDSAR':Y('USDSAR=X'),'FX_IDC:USDAED':Y('USDAED=X'),'FX_IDC:USDKWD':Y('USDKWD=X'),'FX_IDC:USDTRY':Y('USDTRY=X'),'FX_IDC:USDCNY':Y('USDCNY=X'),'FX_IDC:USDINR':Y('USDINR=X'),'FX_IDC:USDZAR':Y('USDZAR=X'),'FX_IDC:USDBRL':Y('USDBRL=X'),'FX_IDC:USDMXN':Y('USDMXN=X'),
'BITSTAMP:BTCUSD':Y('BTC-USD'),'BITSTAMP:ETHUSD':Y('ETH-USD'),
'OANDA:XAUUSD':Y('GC=F'),'OANDA:XAGUSD':Y('SI=F'),'OANDA:XPTUSD':Y('PL=F'),'OANDA:XPDUSD':Y('PA=F'),'CAPITALCOM:COPPER':Y('HG=F'),'CAPITALCOM:ALUMINUM':Y('ALI=F'),'FRED:PIORECRUSDM':F('PIORECRUSDM'),
'TVC:UKOIL':Y('BZ=F'),'TVC:USOIL':Y('CL=F'),'CAPITALCOM:NATURALGAS':Y('NG=F'),'CAPITALCOM:GASOLINE':Y('RB=F'),'CAPITALCOM:HEATINGOIL':Y('HO=F'),
'OANDA:WHEATUSD':Y('ZW=F'),'OANDA:CORNUSD':Y('ZC=F'),'OANDA:SOYBNUSD':Y('ZS=F'),'OANDA:SUGARUSD':Y('SB=F'),'CAPITALCOM:COFFEE':Y('KC=F'),'CAPITALCOM:COCOA':Y('CC=F'),'CAPITALCOM:COTTON':Y('CT=F'),'CAPITALCOM:LIVECATTLE':Y('LE=F'),
'OANDA:USB02YUSD':Y('ZT=F'),'OANDA:USB05YUSD':Y('ZF=F'),'OANDA:USB10YUSD':Y('ZN=F'),'OANDA:USB30YUSD':Y('ZB=F'),
}
for s in ['PNGASEUUSDM','PNGASJPUSDM','PCOALAUUSDM','PPOILUSDM','PSUNOUSDM','PRICENPQUSDM','WPU0652013A','WPU101']: M['FRED:'+s]=F(s)
for s in ['DGS1MO','DGS3MO','DGS6MO','DGS1','DGS2','DGS3','DGS5','DGS7','DGS10','DGS20','DGS30','DFF','SOFR','MORTGAGE30US','T10Y2Y','DFII10','T10YIE','BAMLC0A0CM','BAMLH0A0HYM2',
          'IRLTLT01DEM156N','IRLTLT01FRM156N','IRLTLT01ITM156N','IRLTLT01GBM156N','IRLTLT01JPM156N','IRLTLT01CAM156N','IRLTLT01AUM156N']: M['FRED:'+s]=F(s,'pts')
def get(url,tries=3):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=25) as r: return r.read().decode('utf-8','replace')
        except Exception as e:
            err=e; time.sleep(1.5*(i+1))
    raise err
def yahoo(sym):
    q=sym.replace('^','%5E').replace('=','%3D')
    last=None
    for host in ('query1','query2'):
        try:
            j=json.loads(get(f'https://{host}.finance.yahoo.com/v8/finance/chart/{q}?range=2y&interval=1d',2))
            r=j['chart']['result'][0];ts=r['timestamp'];cl=r['indicators']['quote'][0]['close']
            off=r['meta'].get('gmtoffset',0)
            bars=[(dt.datetime.utcfromtimestamp(t+off).date(),c) for t,c in zip(ts,cl) if c is not None]
            if len(bars)<2: raise ValueError('few bars')
            px=r['meta'].get('regularMarketPrice') or bars[-1][1]
            return bars,px
        except Exception as e: last=e
    raise last
def fred(sid):
    t=get(f'https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}')
    bars=[]
    for row in list(csv.reader(io.StringIO(t)))[1:]:
        try: bars.append((dt.date.fromisoformat(row[0]),float(row[1])))
        except Exception: pass
    if len(bars)<2: raise ValueError('few obs')
    return bars[-800:],bars[-1][1]
def back(d,days=0,months=0):
    y,m=d.year,d.month-months
    while m<1: m+=12;y-=1
    day=min(d.day,28 if m==2 else 30 if m in(4,6,9,11) else 31)
    return dt.date(y,m,day)-dt.timedelta(days=days)
def ref(bars,target,tol):
    c=[b for b in bars if b[0]<=target]
    if not c: return None
    b=c[-1]
    return b[1] if (target-b[0]).days<=tol and b[0]<bars[-1][0] else None
def calc(bars,px,kind):
    ld=bars[-1][0]
    # 1D: the bar before the latest one, only when the series is daily
    r1=bars[-2][1] if (ld-bars[-2][0]).days<=5 else None
    refs=[r1,ref(bars,back(ld,days=7),6),ref(bars,back(ld,months=1),6),ref(bars,back(ld,months=12),6)]
    ch=[None if r is None else round(px-r,6) for r in refs]
    pc=[None if (r is None or r==0 or kind=='pts') else round((px-r)/abs(r)*100,4) for r in refs]
    return {'p':round(px,6),'d':ld.isoformat(),'c':ch,'q':pc,'k':kind}
def work(item):
    tv,src=item
    try:
        if src[0]=='y': bars,px=yahoo(src[1]);kind='pct'
        else: bars,px=fred(src[1]);kind=src[2]
        return tv,calc(bars,px,kind),None
    except Exception as e: return tv,None,f'{type(e).__name__}: {e}'
def main(out):
    rows={};bad={}
    with ThreadPoolExecutor(6) as ex:
        for tv,r,e in ex.map(work,M.items()):
            if r: rows[tv]=r
            else: bad[tv]=e
    res={'updated':dt.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ'),'rows':rows,'missing':sorted(bad)}
    json.dump(res,open(out,'w'),separators=(',',':'))
    print('ok',len(rows),'missing',len(bad))
    for k,v in bad.items(): print('  -',k,v)
    if len(rows)<20: sys.exit(1)
if __name__=='__main__': main(sys.argv[1] if len(sys.argv)>1 else 'changes.json')
