"""列出課程頁上沒有轉成下標、直接看得到底線或大括號的地方，包含 SVG 內的文字與動畫說明。
用法：python underscore.py <課程頁 HTML…>（變數名稱如 INT_MAX 屬於正常結果）"""
import sys, re, json
from html.parser import HTMLParser
class P(HTMLParser):
    SKIP={'code','pre','script','style'}
    def __init__(s): super().__init__(convert_charrefs=True); s.st=[]; s.sec='';s.out=[]
    def handle_starttag(s,t,a):
        a=dict(a)
        if t=='section' and a.get('id'): s.sec=a['id']
        if t in ('br','img','input','meta','link','hr','path','rect','line','circle','use','polygon','polyline','ellipse') : return
        s.st.append(t)
    def handle_startendtag(s,t,a): pass
    def handle_endtag(s,t):
        while s.st:
            if s.st.pop()==t: break
    def handle_data(s,d):
        if s.st and any(x in s.SKIP for x in s.st):
            return
        if re.search(r'(?<![A-Za-z])[A-Za-z]{1,3}_[A-Za-z0-9{(]|[0-9A-Za-z)]\^[0-9A-Za-z({]|log_|_\{',d) and not re.search(r'__',d): s.out.append((s.sec,'svg' if 'svg' in s.st else '文字',d.strip()[:110]))
for f in sys.argv[1:]:
    t=open(f,encoding='utf-8').read(); p=P(); p.feed(t)
    print('==',f.split('/')[-1],len(p.out)); [print('  ',*x) for x in p.out[:40]]
    # 動畫資料裡的說明文字
    n=0
    for m in re.finditer(r'<script type="application/json"[^>]*>(.*?)</script>',t,re.S):
        try: d=json.loads(m.group(1))
        except Exception: continue
        for c in d.get('caps',[]):
            c2=re.sub(r'<code>.*?</code>','',c)
            if re.search(r'[_{^]',re.sub(r'<[^>]+>','',c2)): n+=1; print('   說明',c2[:120])
        for blob in (d.get('svg',''),json.dumps(d.get('steps',''),ensure_ascii=False)):
            for m2 in re.finditer(r'>([^<>]*[_^][^<>]*)<',blob): n+=1; print('   圖字',m2.group(1)[:80])
    print('   動畫中',n)
