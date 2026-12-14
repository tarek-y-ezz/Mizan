#!/usr/bin/env python3
"""Builds changes.json for the dashboard: last value and day/week/month/year change per row."""
import json,sys,csv,io,time,datetime as dt,urllib.request
from concurrent.futures import ThreadPoolExecutor
UA={'User-Agent':'EcoFinTabs-updater (+https://github.com/tarek-y-ezz/Mizan)'}
# dashboard symbol -> symbol the data source knows (same when not listed)
ALT={'FOREXCOM:SPXUSD':'SP:SPX','FOREXCOM:NSXUSD':'NASDAQ:NDX','FOREXCOM:DJI':'DJ:DJI','CAPITALCOM:RTY':'TVC:RUT','CAPITALCOM:VIX':'TVC:VIX','CAPITALCOM:DXY':'TVC:DXY',
'FOREXCOM:EU50':'TVC:SX5E','FOREXCOM:GRXEUR':'XETR:DAX','FOREXCOM:UKXGBP':'TVC:UKX','FOREXCOM:FRXEUR':'TVC:CAC40','FOREXCOM:JPXJPY':'TVC:NI225','FOREXCOM:HKXHKD':'TVC:HSI',
'OANDA:XPTUSD':'TVC:PLATINUM','OANDA:XPDUSD':'TVC:PALLADIUM','CAPITALCOM:COPPER':'COMEX:HG1!','CAPITALCOM:ALUMINUM':'COMEX:ALI1!','CAPITALCOM:NICKEL':'LME:NI1!','CAPITALCOM:LEAD':'LME:PB1!','PEPPERSTONE:ZINC':'LME:ZS1!',
'CAPITALCOM:NATURALGAS':'NYMEX:NG1!','CAPITALCOM:GASOLINE':'NYMEX:RB1!','CAPITALCOM:HEATINGOIL':'NYMEX:HO1!','CAPITALCOM:COFFEE':'ICEUS:KC1!','CAPITALCOM:COCOA':'ICEUS:CC1!','CAPITALCOM:COTTON':'ICEUS:CT1!','CAPITALCOM:LIVECATTLE':'CME:LE1!',
'OANDA:USB02YUSD':'CBOT:ZT1!','OANDA:USB05YUSD':'CBOT:ZF1!','OANDA:USB10YUSD':'CBOT:ZN1!','OANDA:USB30YUSD':'CBOT:ZB1!','OANDA:DE10YBEUR':'EUREX:FGBL1!','OANDA:UK10YBGBP':'ICEEUR:G1!'}
DIRECT='''TADAWUL:TASI DFM:DFMGI ADX:FADGI QSE:GNRI MSX:MSX30 MSX:MSX CSEMA:MASI BKP:BKP BKP:MAIN KSE:MAIN BKP:AS KSE:KWAS EGX:EGX30 EGX:EGX70EWI EGX:EGX100EWI AMEX:KSA NASDAQ:UAE NASDAQ:QAT NASDAQ:TUR AMEX:EEM
FX:EURUSD FX:GBPUSD FX:USDJPY FX:USDCHF FX:AUDUSD FX:USDCAD FX:NZDUSD FX_IDC:USDEGP FX_IDC:EUREGP FX_IDC:GBPEGP
FX_IDC:USDSAR FX_IDC:USDAED FX_IDC:USDKWD FX_IDC:USDTRY FX_IDC:USDCNY FX_IDC:USDINR FX_IDC:USDZAR FX_IDC:USDBRL FX_IDC:USDMXN BITSTAMP:BTCUSD BITSTAMP:ETHUSD
OANDA:XAUUSD OANDA:XAGUSD TVC:UKOIL TVC:USOIL OANDA:WHEATUSD OANDA:CORNUSD OANDA:SOYBNUSD OANDA:SUGARUSD'''.split()
FUT='''NYMEX:CL1! ICEEUR:BRN1! NYMEX:NG1! NYMEX:RB1! NYMEX:HO1! NYMEX:CL1! NYMEX:CL2! NYMEX:CL3! NYMEX:CL6! ICEEUR:BRN1! ICEEUR:BRN2! ICEEUR:BRN3! NYMEX:NG1! NYMEX:NG2! NYMEX:NG3! COMEX:GC1! COMEX:SI1! NYMEX:PL1! NYMEX:PA1! COMEX:HG1! COMEX:ALI1! LME:NI1! LME:ZS1! LME:PB1! CBOT:ZW1! CBOT:ZC1! CBOT:ZS1! CBOT:ZL1! CBOT:ZM1! ICEUS:KC1! ICEUS:SB1! ICEUS:CC1! ICEUS:CT1! CME:LE1! CME:HE1! CME_MINI:ES1! CME_MINI:NQ1! CBOT_MINI:YM1! CME_MINI:RTY1! EUREX:FDAX1! EUREX:FESX1! ICEUS:DX1! CME:6E1! CME:6B1! CME:6J1! CME:6A1! CME:6C1! CME:6S1! CME:BTC1! CME:ETH1!'''.split()
FUT=[x for x in FUT if x.endswith('1!')]
CRY='''BINANCE:BNBUSD BINANCE:SOLUSD BITSTAMP:XRPUSD BITSTAMP:ADAUSD BINANCE:DOGEUSD BINANCE:TRXUSDT COINBASE:AVAXUSD COINBASE:LINKUSD COINBASE:DOTUSD BITSTAMP:LTCUSD'''.split()
YLD='''TVC:US10Y TVC:DE10Y TVC:GB10Y TVC:FR10Y TVC:IT10Y TVC:ES10Y TVC:JP10Y TVC:CA10Y TVC:AU10Y TVC:CN10Y TVC:IN10Y TVC:TR10Y TVC:BR10Y TVC:ZA10Y TVC:MX10Y TVC:KR10Y'''.split()
ETF='''AMEX:SPY NASDAQ:QQQ AMEX:DIA AMEX:IWM AMEX:VTI AMEX:SCHD AMEX:EFA AMEX:EEM AMEX:VWO AMEX:FXI AMEX:EWJ AMEX:EWG AMEX:EWU AMEX:EWZ NASDAQ:TLT NASDAQ:IEF NASDAQ:BND AMEX:LQD AMEX:HYG AMEX:GLD AMEX:SLV AMEX:USO AMEX:UNG AMEX:VNQ AMEX:UUP AMEX:BITO NASDAQ:IBIT AMEX:XLK AMEX:XLF AMEX:XLE AMEX:XLV AMEX:XLY AMEX:XLP AMEX:XLI AMEX:XLU AMEX:XLB AMEX:XLRE AMEX:XLC'''.split()
SC={k:k for k in DIRECT+FUT+ETF+CRY+YLD}; SC.update(ALT)
# later contract months are not known as '2!','3!' to the data source, so look up dated contracts and pick the n-th one still trading
CURVE={('NYMEX','CL'):[2,3,6,12,24],('ICEEUR','BRN'):[2,3,6,12,24],('NYMEX','NG'):[2,3,6,12,24]}
MC='FGHJKMNQUVXZ'
MN=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
# metals and farm goods: pick the listed contract closest to 12 and 24 months from today
HZ=[('COMEX','GC'),('COMEX','SI'),('COMEX','HG'),('CBOT','ZW'),('CBOT','ZC'),('CBOT','ZS'),('ICEUS','SB'),('ICEUS','KC')]
def months(n=30):
    d=dt.date.today()
    for i in range(0,n):
        m=d.month-1+i;yield d.year+m//12,m%12
def cands():
    d=dt.date.today();out=[]
    for ex,root in CURVE:
        for i in range(0,32):
            m=d.month-1+i;y=d.year+m//12;out.append(f'{ex}:{root}{MC[m%12]}{y}')
    for ex,root in HZ:
        for y,m in months(): out.append(f'{ex}:{root}{MC[m]}{y}')
    return out
FRED_PCT='PIORECRUSDM PNGASEUUSDM PNGASJPUSDM PCOALAUUSDM PPOILUSDM PSUNOUSDM PRICENPQUSDM WPU0652013A WPU101'.split()
FRED_PTS='''DGS1MO DGS3MO DGS6MO DGS1 DGS2 DGS3 DGS5 DGS7 DGS10 DGS20 DGS30 DFF SOFR MORTGAGE30US T10Y2Y DFII10 T10YIE BAMLC0A0CM BAMLH0A0HYM2
IRLTLT01DEM156N IRLTLT01FRM156N IRLTLT01ITM156N IRLTLT01GBM156N IRLTLT01JPM156N IRLTLT01CAM156N IRLTLT01AUM156N'''.split()
def get(url,data=None,hdr=None,tries=3):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url,data,{**UA,**(hdr or {})}),timeout=45) as r: return r.read().decode('utf-8','replace')
        except Exception as e: err=e; time.sleep(2*(i+1))
    raise err
def scan():
    syms=sorted(set(SC.values())|set(cands()))
    body=json.dumps({'symbols':{'tickers':syms},'columns':['close','change','change_abs','Perf.W','Perf.1M','Perf.Y','expiration']}).encode()
    j=json.loads(get('https://scanner.tradingview.com/global/scan',body,{'Content-Type':'application/json'}))
    got={}
    for it in j['data']:
        c,d1,a1,w,m,y,ex=it['d']
        if c is None: continue
        pc=[d1,w,m,y]
        ch=[a1 if i==0 else (None if p is None else c-c/(1+p/100)) for i,p in enumerate(pc)]
        got[it['s']]={'p':c,'c':ch,'q':pc,'x':ex}
    return got
def back(d,days=0,months=0):
    y,m=d.year,d.month-months
    while m<1: m+=12;y-=1
    return dt.date(y,m,min(d.day,28))-dt.timedelta(days=days)
def ref(bars,target,tol=6):
    c=[b for b in bars if b[0]<=target]
    if not c: return None
    b=c[-1]
    return b[1] if (target-b[0]).days<=tol and b[0]<bars[-1][0] else None
def fred(sid,kind):
    t=get(f'https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}&cosd={(dt.date.today()-dt.timedelta(days=800)).isoformat()}')
    bars=[]
    for row in list(csv.reader(io.StringIO(t)))[1:]:
        try: bars.append((dt.date.fromisoformat(row[0]),float(row[1])))
        except Exception: pass
    if len(bars)<2: raise ValueError('few observations')
    px=bars[-1][1];ld=bars[-1][0]
    r1=bars[-2][1] if (ld-bars[-2][0]).days<=5 else None
    refs=[r1,ref(bars,back(ld,days=7)),ref(bars,back(ld,months=1)),ref(bars,back(ld,months=12))]
    return {'p':px,'d':ld.isoformat(),'k':kind,'c':[None if r is None else px-r for r in refs],
            'q':[None if (r is None or r==0 or kind=='pts') else (px-r)/abs(r)*100 for r in refs]}
def egx(out):
    cols=['name','description','close','change','Perf.W','Perf.1M','Perf.Y','volume','market_cap_basic']
    body=json.dumps({'filter':[{'left':'type','operation':'equal','right':'stock'}],'columns':cols,'range':[0,600],'sort':{'sortBy':'market_cap_basic','sortOrder':'desc'}}).encode()
    j=json.loads(get('https://scanner.tradingview.com/egypt/scan',body,{'Content-Type':'application/json'}))
    rows=[]
    for it in j['data']:
        d=it['d']
        if d[2] is None: continue
        r=[it['s'],d[0],d[1] or d[0],d[2]]+[None if v is None else round(v,3) for v in d[3:7]]+[None if d[7] is None else int(d[7]),None if d[8] is None else float(f'{d[8]:.6g}')]
        rows.append(r)
    json.dump({'updated':dt.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ'),'rows':rows},open(out,'w'),separators=(',',':'))
    print('egx rows',len(rows))
def cal(out):
    cols=['name','description','earnings_release_next_date','dividends_yield_current','price_earnings_ttm','sector','market_cap_basic','close']
    def one(mk,n):
        body=json.dumps({'filter':[{'left':'type','operation':'equal','right':'stock'}],'columns':cols,'range':[0,n],'sort':{'sortBy':'market_cap_basic','sortOrder':'desc'}}).encode()
        j=json.loads(get(f'https://scanner.tradingview.com/{mk}/scan',body,{'Content-Type':'application/json'}))
        rows=[]
        for it in j['data']:
            d=it['d']
            if d[7] is None: continue
            rows.append([it['s'],d[0],d[1] or d[0],d[2],None if d[3] is None else round(d[3],2),None if d[4] is None else round(d[4],2),d[5],None if d[6] is None else float(f'{d[6]:.6g}'),d[7]])
        return rows
    json.dump({'updated':dt.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ'),'egx':one('egypt',400),'us':one('america',250)},open(out,'w'),separators=(',',':'))
    print('cal ok')
def main(out):
    rows={};miss=[]
    got=scan()
    for tv,s in SC.items():
        if s in got: rows[tv]=dict({a:b for a,b in got[s].items() if a!='x'},k='pts' if tv in YLD else 'pct')
        else: miss.append(tv)
    today=int(dt.date.today().strftime('%Y%m%d'))
    for (ex,root),ns in CURVE.items():
        live=sorted((v['x'],s) for s,v in got.items() if s.startswith(f'{ex}:{root}') and v.get('x') and v['x']>=today and s[len(ex)+1+len(root):][:1] in list(MC))
        for n in ns:
            if len(live)>=n: rows[f'{ex}:{root}{n}!']=dict({a:b for a,b in got[live[n-1][1]].items() if a!='x'},k='pct')
            else: miss.append(f'{ex}:{root}{n}!')
    for ex,root in HZ:
        c=[]
        for s,v in got.items():
            if s.startswith(f'{ex}:{root}') and len(s)==len(f'{ex}:{root}')+5 and s[len(ex)+1+len(root)] in MC and s[-4:].isdigit() and v.get('x') and v['x']>=today:
                y=int(s[-4:]);m=MC.index(s[len(ex)+1+len(root)]);c.append((y*12+m,s))
        t0=dt.date.today();base=t0.year*12+t0.month-1
        for h in (12,24):
            best=min(c,key=lambda z:abs(z[0]-(base+h)),default=None)
            key=f'{ex}:{root}~{h}'
            if best and abs(best[0]-(base+h))<=2:
                rows[key]=dict({a:b for a,b in got[best[1]].items() if a!='x'},k='pct',m=f'{MN[best[0]%12]} {best[0]//12}')
            else: miss.append(key)
    jobs=[(f'FRED:{s}',s,'pct') for s in FRED_PCT]+[(f'FRED:{s}',s,'pts') for s in FRED_PTS]
    def run(j):
        try: return j[0],fred(j[1],j[2]),None
        except Exception as e: return j[0],None,repr(e)[:80]
    with ThreadPoolExecutor(5) as ex:
        for tv,r,e in ex.map(run,jobs):
            if r: rows[tv]=r
            else: miss.append(tv+' '+e)
    def rnd(v): return None if v is None else float(f'{v:.6g}')
    for r in rows.values():
        r['p']=rnd(r['p']);r['c']=[rnd(v) for v in r['c']];r['q']=[None if v is None else round(v,3) for v in r['q']]
    json.dump({'updated':dt.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ'),'rows':rows,'missing':miss},open(out,'w'),separators=(',',':'))
    print('rows',len(rows),'missing',len(miss))
    for m in miss: print('  -',m)
    try: cal(out.replace('changes.json','cal.json'))
    except Exception as e: print('cal failed',repr(e)[:120])
    try: egx(out.replace('changes.json','egx.json'))
    except Exception as e: print('egx failed',repr(e)[:120])
    if len(rows)<60: sys.exit(1)
if __name__=='__main__': main(sys.argv[1] if len(sys.argv)>1 else 'changes.json')
