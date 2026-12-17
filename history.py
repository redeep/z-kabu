import csv, getpass, json, os, re, time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

def fetch(path,key,**params):
    while True:
        req=Request('https://api.jquants.com/v2/equities/'+path+'?'+urlencode(params),headers={'x-api-key':key})
        with urlopen(req,timeout=45) as r:
            page=json.load(r)
        yield from page['data']
        if not page.get('pagination_key'):
            return
        params['pagination_key']=page['pagination_key']
        time.sleep(13)

def short(code):
    return code[:-1] if len(code)==5 and code.endswith('0') else code

def main():
    end=datetime.now(timezone(timedelta(hours=9))).date()-timedelta(days=86)
    codes=list(dict.fromkeys(input('銘柄コード（空白区切り）: ').upper().split()))
    if not codes or any(not re.fullmatch('[A-Z0-9]{4}',c) for c in codes):
        raise SystemExit('4桁の英数字を入力してください。')
    key=getpass.getpass('J-Quants API key: ').strip()
    names={short(r['Code']):r['CoName'].replace(',','，') for r in fetch('master',key,date=str(end))}
    out=Path.cwd()/datetime.now().strftime('history-%Y%m%d-%H%M%S.csv')
    rows={}
    for code in codes:
        time.sleep(13)
        for r in fetch('bars/daily',key,**{'code':code,'from':str(end-timedelta(days=720)),'to':str(end)}):
            if short(r['Code'])!=code or not all(r.get(k) for k in ['AdjC','AdjH','AdjL']):
                continue
            rows[code,r['Date']]=[r['Date'],code,r['AdjC'],r['AdjH'],r['AdjL'],names.get(code) or code]
        if not any(c==code for c,d in rows):
            raise SystemExit(code+' の日足を取得できませんでした。')
    with out.open('x',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f)
        writer.writerow('date code close high low name'.split())
        writer.writerows(rows.values())
    print(out)

if __name__=='__main__':
    main()
