"""B2 review queues and ID suggestions. All suggestions require human approval."""
import json
import re
import unicodedata
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from itertools import combinations
from math import hypot
from registry_inventory import norm, TYPES, write_json


def similar(a,b):
    """Review heuristic only; never a resolver or confirmation rule."""
    return max((SequenceMatcher(None,norm(x),norm(y)).ratio()
                for x in a.get('names',[a['name']]) for y in b.get('names',[b['name']])),default=0)


def queues(rows,edges):
    by_key={r['source_key']:r for r in rows}
    by_type=defaultdict(list)
    for r in rows: by_type[r.get('type','it')].append(r)
    edge_index={tuple(sorted((e['a'],e['b']))):e for e in edges}
    w5=[]; w7=[]; w12=[]
    for kind,items in sorted(by_type.items()):
        site=[r for r in items if r.get('source_kind')!='catalog' and r.get('record_class','entity_source')=='entity_source']
        for a,b in combinations(site,2):
            distance=None
            if kind=='np' and a.get('floor')==b.get('floor') and all(isinstance(r.get(k),(int,float)) for r in (a,b) for k in ('x','z')):
                distance=hypot(a['x']-b['x'],a['z']-b['z'])
            score=similar(a,b)
            key=tuple(sorted((a['source_key'],b['source_key'])))
            if edge_index.get(key,{}).get('status')=='rejected': continue
            if score>=0.88 or (distance is not None and distance<=5):
                w5.append(dict(type=kind,a=key[0],b=key[1],name_similarity=round(score,6),
                               npc_distance=distance,conclusion='pending'))
        official=[r for r in items if r.get('source_kind')=='catalog']
        official_keys={r['source_key'] for r in official}
        for a in items:
            if a.get('source_kind')=='catalog': continue
            ak=a['source_key']
            # Existing non-rejected catalogue links are tracked by W12/confirmed.
            if any(e['status'] in ('candidate','confirmed') and
                   ((e['a']==ak and e['b'] in official_keys) or (e['b']==ak and e['a'] in official_keys)) for e in edges):
                continue
            for b in official:
                key=tuple(sorted((ak,b['source_key'])))
                if key in edge_index: continue
                score=similar(a,b)
                aa,bb=a.get('attributes',{}),b.get('attributes',{})
                common=[k for k in ('level','rarity','stats') if aa.get(k) not in (None,{},[]) and aa.get(k)==bb.get(k)]
                stats=aa.get('stats')
                distinct_stats='stats' in common and isinstance(stats,(dict,list)) and len(stats)>=2
                if score>=0.82 or len(common)>=2 or distinct_stats:
                    w7.append(dict(type=kind,a=ak,b=b['source_key'],name_similarity=round(score,6),matching_attributes=common,conclusion='pending'))
    for e in edges:
        if e['status']!='candidate': continue
        score=90 if any(r.startswith('legacy_') for r in e['reasons']) else 60 if 'name_match' in e['reasons'] else 30
        w12.append(dict(e,type=by_key[e['a']].get('type','it'),confidence=score,
                        confidence_basis='legacy cross-reference' if score==90 else 'name only' if score==60 else 'other candidate evidence'))
    w12.sort(key=lambda r:(-r['confidence'],r['a'],r['b']))
    return dict(W5=w5,W7=w7,W12=w12)


def slug(name):
    text=unicodedata.normalize('NFKD',name or '').encode('ascii','ignore').decode().lower()
    body=re.sub('[^a-z0-9]+','_',text).strip('_')
    return body if re.search('[a-z]',body) else None


def id_candidates(rows,ids,edges):
    suggestions=[]; existing={v['id'] for v in ids}; groups=defaultdict(list)
    for r in rows:
        if r.get('record_class')!='entity_source': continue
        name=r.get('preferred_name') or r['name']
        reason='候選建議，未建立本站身份'
        base=slug(name)
        basis=r.get('name_basis','fixture')
        # A mixed wiki label is not a separately supplied Latin name. A known
        # game-English title may retain a translated annotation such as （續）.
        if re.search(r'[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\U00020000-\U000323af]',name) and (not base or basis not in ('game_en','catalog_fr')):
            basis='game_zh'
        if basis=='catalog_fr' and r.get('type','it')=='it':
            base=None; reason='待第 14 題'
        elif basis in ('none','game_zh'):
            base=None; reason='缺少遊戲英文／官網法文／wiki 名稱'
        elif not base:
            reason='slug 本體缺少英文字母'
        s=dict(source_key=r['source_key'],type=r.get('type','it'),suggested_slug=base,
               suggested_id=(r.get('type','it')+':'+base) if base else None,
               base_slug=base,name_basis=basis,reason=reason,
               record_class='entity_source',numeric_discriminator=None,
               distinction_basis=[],collision_with=[])
        suggestions.append(s)
        if s['suggested_id']: groups[s['suggested_id']].append(s)
    # Reserve natural suggestions first, including other groups' suffix-like
    # names. Input order must not decide who receives a particular number.
    used=existing|set(groups)
    index={r['source_key']:r for r in rows if r.get('record_class')=='entity_source'}
    for key,group in sorted(groups.items()):
        if len(group)==1 and key not in existing: continue
        options={}
        for s in group:
            r=index[s['source_key']]
            values=[r.get(k) for k in ('place','context','role','slot')]
            stars=re.search(r'(★+)\s*$',r.get('preferred_name') or r['name'])
            if stars: values.insert(0,'stars_'+str(len(stars[1])))
            section=r.get('collection','').rsplit('.',1)[-1]
            if section in ('towns','spots','zones'): values.append(section[:-1])
            options[s['source_key']]=list(dict.fromkeys(v for v in (slug(v) for v in values if isinstance(v,str))
                                                        if v and v!=s['base_slug']))
        uses=Counter(v for values in options.values() for v in values)
        for s in sorted(group,key=lambda r:r['source_key']):
            others=[v['source_key'] for v in group if v is not s]
            s['collision_with']=sorted(others+([key] if key in existing else []))
            label=next((v for v in options[s['source_key']] if uses[v]==1 and key+'_'+v not in used),None)
            if label:
                s['suggested_slug']=s['base_slug']+'_'+label
                basis='原始地點／情境／職業／部位或地點種類區別字：'+label
            else:
                number=1
                while key+'_'+str(number) in used: number+=1
                s['suggested_slug']=s['base_slug']+'_'+str(number)
                s['numeric_discriminator']=number
                basis='有意義區別字不足；按來源鍵排序選最小未佔用短數字，不依賴輸入順序'
            s['suggested_id']=s['type']+':'+s['suggested_slug']
            used.add(s['suggested_id'])
            s['distinction_basis']=['不同來源紀錄未經確認，保留不同候選',basis,'只供人工審查，不建立永久身份']
    final=Counter(s['suggested_id'] for s in suggestions if s['suggested_id'])
    for s in suggestions:
        s['collision_remaining']=bool(s['suggested_id'] and (final[s['suggested_id']]>1 or s['suggested_id'] in existing))
    return suggestions


def augment(report,rows,ids,edges,references=(),coverage=None,duplicates=()):
    touched={e[k] for e in edges for k in ('a','b')}
    index={r['source_key']:r for r in rows}
    for record in report['records']:
        row=index[record['source_key']]
        record.update(type=row.get('type','it'),record_class=row.get('record_class','entity_source'),
                      key_kind=row.get('key_kind','source_locator'),source_only=row['source_key'] not in touched)
        if 'eqx' in row: record['eqx']=row['eqx']
    report['eqx']=dict(count=sum(bool(r.get('eqx')) for r in rows),
                       by_collection=dict(Counter(r['collection'] for r in rows if r.get('eqx'))),
                       source_keys=[r['source_key'] for r in rows if r.get('eqx')],
                       independent_source_records=0)
    report['summary']['by_type']={k:dict(source_records=sum(r.get('type','it')==k for r in rows),
        source_only=sum(r.get('type','it')==k and r['source_key'] not in touched for r in rows),
        relations={state:sum(index[e['a']].get('type','it')==k and e['status']==state for e in edges)
                   for state in ('candidate','confirmed','rejected')}) for k in TYPES}
    report['summary']['units']=dict(source_records='來源紀錄',source_only='沒有任何來源紀錄關聯的紀錄數',relations='無向配對，逐配對計數')
    report.update(queues(rows,edges))
    report['name_provisional']=[dict(source_key=r['source_key'],type=r.get('type','it'),name=r['name']) for r in rows if r.get('key_kind')=='name_provisional']
    report['unresolved_references']=[r for r in references if r.get('destination')=='unresolved_reference']
    report['zhnames_duplicate_registrations']=list(duplicates)
    report['G2']='not_evaluated'
    report['limitations']=['confirmed 獨立證據依據未實作','T14 採用值未產生','merged 別名不自動轉',
        'fixture 不取代全站引用與圖示驗收','en_state／src／ids 改變可能改變 zhnames 鍵；名稱值改變不影響有 ids 的鍵',
        'name_provisional 名稱全文改變即為鍵變更，舊位置鍵到本次來源鍵的對照會反映變更']
    return report


def markdown(title,data):
    """Lossless review rows: one JSON row per line keeps all evidence fields."""
    return '# '+title+'\n\n唯讀報告；pending 不算結案，不宣告 G2 通過。\n\n```json\n'+json.dumps(data,ensure_ascii=False,indent=2,sort_keys=True)+'\n```\n'


def table(headers,rows):
    def cell(x):
        return str(x if x is not None else 'null').replace('|','\\|').replace('\n','<br>')
    return '\n'.join(['| '+' | '.join(headers)+' |','| '+' | '.join('---' for _ in headers)+' |']+
                     ['| '+' | '.join(cell(v) for v in row)+' |' for row in rows])+'\n'


def identity_md(report):
    text='# S15-B2 身份候選與審查清單\n\n唯讀報告；pending 不算結案，G2 未驗收。完整欄位見 registry_identity.json。\n\n'
    text+=table(['種類','來源紀錄','source_only','candidate 配對','confirmed 配對','rejected 配對'],
                [[k,v['source_records'],v['source_only'],*[v['relations'][s] for s in ('candidate','confirmed','rejected')]] for k,v in report['summary']['by_type'].items()])
    text+='\nsource_only 的單位是來源紀錄，關聯的單位是無向配對，不能相加當身份總數。\n\n'
    text+='EQX 衍生裝備：'+str(report['eqx']['count'])+' 筆（'+', '.join(k+'='+str(v) for k,v in sorted(report['eqx']['by_collection'].items()))+'），已包含於 ITEMS:／SAO23_ITEMS: 來源，不重複計數。\n\n'
    for code in ('W5','W7','W12'):
        text+='## '+code+'（'+str(len(report[code]))+' 筆）\n\n'
        text+=table(['種類','來源 A','來源 B','證據／排名','結論'],[[r['type'],r['a'],r['b'],
            json.dumps({k:v for k,v in r.items() if k not in ('a','b','type','conclusion')},ensure_ascii=False,sort_keys=True),
            r.get('conclusion','candidate；待人工確認')] for r in report[code]])+'\n'
    text+='## name_provisional（'+str(len(report['name_provisional']))+' 筆）\n\n'
    text+=table(['種類','來源紀錄鍵','原始名稱'],[[r['type'],r['source_key'],r['name']] for r in report['name_provisional']])+'\n'
    text+='## zhnames 重複登記\n\n'
    text+=table(['ids','來源紀錄鍵','舊鍵','結論'],[[r['ids'],[v['source_key'] for v in r['records']],
        [v['old_key'] for v in r['records']],r['conclusion']] for r in report['zhnames_duplicate_registrations']])+'\n'
    text+='## 未解析引用（'+str(len(report['unresolved_references']))+' 筆）\n\n'
    text+=table(['種類','檔案','原始引用','名稱','結果'],[[r['type'],r['source_file'],r['input_key'],r['name'],r['status']] for r in report['unresolved_references']])+'\n'
    text+='## 限制\n\n'+'\n'.join('- '+s for s in report['limitations'])+'\n'
    return text


def coverage_md(coverage):
    text='# S15-B2 全種類來源覆蓋清冊\n\n完整逐筆欄位／引用掃描與排除證據見 registry_source_coverage.json；來源紀錄見 registry_sources.json。\n\n'
    text+=table(['種類','來源紀錄（筆）','引用（次）','排除欄位／引用（次）'],[[k,v['source_records'],v['references'],v['exclusions']] for k,v in coverage['by_type'].items()])+'\n'
    untyped=sum(r.get('type') is None for r in coverage['exclusions'])
    text+='其他非六類實體的排除項目：'+str(untyped)+' 次。來源、引用與欄位值的計數單位不同。\n\n'
    text+=table(['集合','輸入紀錄','盤點紀錄','衍生子集','引用輸入','說明／排除理由'],[[r['collection'],r.get('input_records'),r.get('source_records'),r.get('derived_records'),r.get('reference_inputs'),r.get('note',r.get('exclusion_reason',''))] for r in coverage['scope']])+'\n'
    eqx=next(r for r in coverage['scope'] if r['collection']=='EQX')
    text+='EQX 分來源（均已計入原來源紀錄）：'+', '.join(k+'='+str(v) for k,v in sorted(eqx['by_collection'].items()))+'。\n\n'
    text+='## 明確排除的理由與筆數\n\n'
    text+=table(['排除理由','欄位／引用數'],coverage['exclusion_reasons'].items())+'\n'
    text+='四類為 entity_source、attribute_observation、icon_mapping、reference；去處只有盤點、未解析引用、明確排除。\n'
    text+='排除欄位的意義是「不作引用掃描」，不表示刪除或忽略原始資料。新增欄位、集合或遺漏紀錄會觸發 E9。\n'
    return text


def write_reports(root,report,rows,ids,coverage=None):
    out=root/'build'
    write_json(out/'registry_identity.json',report)
    (out/'registry_identity.md').write_text(identity_md(report),encoding='utf-8',newline='\n')
    candidates=id_candidates(rows,ids,report['relations'])
    write_json(out/'registry_id_candidates.json',candidates)
    candidate_md='# 新編號候選\n\n僅 entity_source 產生候選；觀察、圖示對照與引用均排除。只供人工審查，不寫入 ids.json；未確認來源不共用候選 ID。完整碰撞與區別依據見 registry_id_candidates.json。\n\n'
    candidate_md+=table(['種類','來源鍵','建議 slug','碰撞來源','區別依據／原因'],[[r['type'],r['source_key'],r['suggested_slug'],r['collision_with'],r['distinction_basis'] or r['reason']] for r in candidates])
    (out/'registry_id_candidates.md').write_text(candidate_md,encoding='utf-8',newline='\n')
    if coverage is not None:
        (out/'registry_source_coverage.md').write_text(coverage_md(coverage),encoding='utf-8',newline='\n')


def audit_fixture(records,references,expected):
    """Independent fixture contract pins exact source endpoints and icon bytes."""
    index={r['source_key']:r for r in records}; errors=[]
    for key,pin in expected['records'].items():
        if key not in index: errors.append(dict(code='E6',key=key)); continue
        icon=index[key].get('icon')
        if icon!=pin['icon']: errors.append(dict(code='E7',key=key))
    refs={r['reference_key']:r['target'] for r in references}
    for key,target in expected['references'].items():
        if refs.get(key)!=target or target not in index: errors.append(dict(code='E6',key=key))
    return errors
