# 收尾清冊檢查：python3 -I check_close_v2.py <收尾清冊.md> <來源表.md> <對照.json> <附錄A v3.md> <ui_keys.json>
import re,sys,json,collections
A,S,J,V3,K=[open(f,encoding='utf-8').read() for f in sys.argv[1:6]]
c=lambda l:[x.strip() for x in re.split(r'(?<!\\)\|',l.strip())[1:-1]]; er=[]
def need(x,m):
    if not x: er.append(m)
v=V3[V3.index('## A1.'):V3.index('## D6 屬性')]; old=[c(l)[0].strip('`') for l in v.split('\n') if l.startswith('| `')]
T=[c(l) for l in A.split('\n') if re.match(r'^\| \d+ \| `',l)]; P=[c(l) for l in S.split('\n') if re.match(r'^\| \d+ \| `',l)]
j=json.loads(J); ks=[k['key'] for k in json.loads(K)]
CAT={'已標記','已涵蓋但名稱不同','部分涵蓋','別名或重複描述','非獨立 DOM 元件','已由既有識別契約處理','屬其他工作線','原始元件已刪除或改寫','目前不納入標記','尚無法確認'}
need(len(old)==343,'v3 列數 %d'%len(old)); need([t[1].strip('`') for t in T]==old,'舊 key 或順序和 v3 不同'); need(all(len(t)==10 for t in T),'欄數不對')
need([int(t[0]) for t in T]==list(range(1,344)),'列號'); need(all(t[4] in CAT for t in T),'有列沒有處理結果或分類不明')
need(all(t[7] for t in T),'有列沒有核對結果')
need([p[1].strip('`') for p in P]==ks and len(set(ks))==174,'正式 key 不是 174 個或和 ui_keys.json 不同'); need(all(p[6]=='符合' for p in P),'有 key 實測不符')
R={int(t[0]):t for t in T}
for t in T:
    for k in re.findall(r'`([^`]+)`',t[5]): need(k in ks,'列 %s 寫了不存在的 key %s'%(t[0],k))
    if t[4] in('已標記','已涵蓋但名稱不同','部分涵蓋'): need(t[5],'列 %s 沒寫正式 key'%t[0])
    if t[4]=='已標記': need(t[1] in t[5],'列 %s 標成已標記但 key 不同'%t[0])
    if t[4]=='目前不納入標記': need(re.search(r'\bN\d+：',t[6]) and not t[5],'列 %s 沒有不納入理由'%t[0])
for p in P:
    n=[int(x) for x in re.findall(r'#(\d+) `',p[4])]; need(n or p[5].startswith('新增'),'key %s 沒有來源'%p[1])
    for i in n: need(p[1] in R[i][5],'key %s 的來源列 %d 沒有寫回這個 key'%(p[1],i))
need([(r['i'],r['key'],r['category']) for r in j['rows']]==[(int(t[0]),t[1].strip('`'),t[4]) for t in T],'JSON 和清冊不同'); need([k['key'] for k in j['keys']]==ks,'JSON 的 key 不同')
for a,b in(('jmfix.layout.steps','jmfix.left-note'),('jmfix.wrap','jmfix.view.wrap'),('jmfix.kept','jmfix.kept'),('jmfix.reset','jmfix.reset')): need(any(t[1]=='`%s`'%a and '`%s`'%b in t[5] for t in T),'更正 %s'%a)
for r in j['rows']:   # M01-R1：只有樣板證據、寫法通用的列，清冊要寫出來
    t=R.get(r['i'])
    if not t: continue
    need(bool(r['vague'])==('寫法通用' in t[7]),'列 %d 的通用寫法標示和 JSON 不同'%r['i']); need(r['template_only']==('面板內容樣板' in t[7]),'列 %d 的樣板證據標示和 JSON 不同'%r['i'])
print(dict(collections.Counter(t[4] for t in T)))
if er: print('FAIL',len(er)); [print(' -',e) for e in er[:12]]; sys.exit(1)
print('收尾清冊檢查通過：343 列、174 個 key')
