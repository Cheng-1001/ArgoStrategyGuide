"""B2 review queues and ID suggestions. All suggestions require human approval."""
import json
import re
import unicodedata
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from functools import lru_cache
from itertools import combinations
from math import hypot, isfinite
from registry_inventory import norm, TYPES, write_json


@lru_cache(maxsize=1<<21)
def name_ratio(x,y):
    """Pure function of two names; cached because reports compare the same names often."""
    return SequenceMatcher(None,x,y).ratio()


def similar(a,b):
    """Review heuristic only; never a resolver or confirmation rule."""
    return max((name_ratio(norm(x),norm(y))
                for x in a.get('names',[a['name']]) for y in b.get('names',[b['name']])),default=0)


def valid_stats(stats):
    """Exact raw field/unit equality is checked separately; never translate units."""
    if not isinstance(stats,(dict,list)) or len(stats)<2:return False
    values=list(stats.values()) if isinstance(stats,dict) else stats
    numbers=[]
    for v in values:
        if isinstance(v,bool) or v is None:return False
        if isinstance(v,str):
            m=re.fullmatch(r'([+-]?(?:\d+(?:\.\d+)?|\.\d+))(%|/s)?',v)
            if not m:return False
            v=float(m[1])
        if not isinstance(v,(int,float)) or not isfinite(v):return False
        numbers.append(v)
    return any(v!=0 for v in numbers)


OLD_W7_THRESHOLD='score>=0.82 OR two matching attributes OR multi-stat equality'
NEW_W7_THRESHOLD='score>=0.82 OR exact valid multi-stat equality'


def w7_pair_evidence(a,b):
    """One legacy calculation shared by all three W7 ledger destinations."""
    score=similar(a,b)
    aa,bb=a.get('attributes',{}),b.get('attributes',{})
    common=[k for k in ('level','rarity','stats')
            if aa.get(k) not in (None,{},[]) and aa.get(k)==bb.get(k)]
    stats=aa.get('stats')
    distinct_stats='stats' in common and isinstance(stats,(dict,list)) and len(stats)>=2
    return score,common,(score>=0.82 or len(common)>=2 or distinct_stats)


def placeholder_provenance(row):
    control=row.get('placeholder_control',{})
    if (row.get('id_eligibility')=='excluded_placeholder'
            and control.get('kind')=='placeholder'
            and control.get('source_key')==row['source_key']
            and control.get('source_fingerprint')==row.get('source_fingerprint')
            and all(control.get(k) for k in ('origin','date','decided_by','evidence'))):
        return control
    return None


def queues(rows,edges,w7_noise_filter=True):
    by_key={r['source_key']:r for r in rows}
    by_type=defaultdict(list)
    w7_by_type=defaultdict(list)
    for r in rows:
        w7_by_type[r.get('type','it')].append(r)
        if r.get('id_eligibility')=='excluded_placeholder': continue
        by_type[r.get('type','it')].append(r)
    edge_index={tuple(sorted((e['a'],e['b']))):e for e in edges}
    w5=[]; w7=[]; w12=[]; suppressed=[]; excluded=[]
    for kind,audit_items in sorted(w7_by_type.items()):
        items=by_type.get(kind,[])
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
        for a in audit_items:
            if a.get('source_kind')=='catalog': continue
            control=placeholder_provenance(a)
            if a.get('id_eligibility')=='excluded_placeholder' and control is None:continue
            ak=a['source_key']
            # Existing non-rejected catalogue links are tracked by W12/confirmed.
            if any(e['status'] in ('candidate','confirmed') and
                   ((e['a']==ak and e['b'] in official_keys) or (e['b']==ak and e['a'] in official_keys)) for e in edges):
                continue
            for b in official:
                key=tuple(sorted((ak,b['source_key'])))
                if key in edge_index: continue
                absence=a.get('catalog_absence',{})
                if b['source_key'] in absence.get('checked_source_keys',[]):continue
                score,common,old_qualifies=w7_pair_evidence(a,b)
                if control is not None:
                    # Audit only: never enter the new-threshold branch or live queues.
                    if old_qualifies:
                        excluded.append(dict(type=kind,a=ak,b=b['source_key'],source_key=ak,
                            score=score,name_similarity=round(score,6),matching_attributes=common,
                            old_threshold=OLD_W7_THRESHOLD,exclusion_reason='excluded_placeholder',
                            placeholder_control=dict(control),conclusion='not_reviewed'))
                    continue
                new_qualifies=score>=0.82 or ('stats' in common
                    and valid_stats(a.get('attributes',{}).get('stats'))
                    and valid_stats(b.get('attributes',{}).get('stats')))
                if new_qualifies or (not w7_noise_filter and old_qualifies):
                    w7.append(dict(type=kind,a=ak,b=b['source_key'],name_similarity=round(score,6),matching_attributes=common,conclusion='pending'))
                elif old_qualifies:
                    suppressed.append(dict(type=kind,a=ak,b=b['source_key'],score=score,name_similarity=round(score,6),matching_attributes=common,
                        old_threshold=OLD_W7_THRESHOLD,new_threshold=NEW_W7_THRESHOLD,
                        suppression_reason='low_discrimination',conclusion='not_reviewed'))
    for e in edges:
        if e['status']!='candidate': continue
        score=90 if any(r.startswith('legacy_') for r in e['reasons']) else 60 if 'name_match' in e['reasons'] else 30
        w12.append(dict(e,type=by_key[e['a']].get('type','it'),confidence=score,
                        confidence_basis='legacy cross-reference' if score==90 else 'name only' if score==60 else 'other candidate evidence'))
    w12.sort(key=lambda r:(-r['confidence'],r['a'],r['b']))
    excluded.sort(key=lambda r:(r['a'],r['b']))
    placeholder_coverage=[dict(source_key=r['source_key'],historical_pair_count=sum(
        e['source_key']==r['source_key'] for e in excluded),placeholder_control=placeholder_provenance(r))
        for r in sorted(rows,key=lambda r:r['source_key']) if placeholder_provenance(r)]
    def source_counts(seq):
        return dict(sorted(Counter(e['a'] for e in seq).items()))
    accounting={name:dict(pairs=len(seq),source_count=len(source_counts(seq)),by_source=source_counts(seq))
                for name,seq in [('V',w7),('S',suppressed),('E',excluded)]}
    return dict(W5=w5,W7=w7,W12=w12,
                W7_suppressed=sorted(suppressed,key=lambda r:(r['a'],r['b'])),
                W7_suppressed_sources=sorted({r['a'] for r in suppressed}),
                W7_excluded_placeholder=excluded,
                W7_placeholder_coverage=placeholder_coverage,W7_accounting=accounting,
                W7_closed=not bool(w7))



def slug(name):
    text=unicodedata.normalize('NFKD',name or '').encode('ascii','ignore').decode().lower()
    body=re.sub('[^a-z0-9]+','_',text).strip('_')
    return body if re.search('[a-z]',body) else None


def legacy_suggestions(rows,ids,edges):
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


def id_candidates(rows, ids, edges, records=None, errors=()):
    """Completed resolution is supplied explicitly by production, never inferred."""
    if records is None:
        # Compatibility for the pre-B4 isolated slug fixtures only.
        return legacy_suggestions(rows, ids, edges)
    index={r['source_key']:r for r in rows if r.get('record_class')=='entity_source'}
    resolved={r['source_key']:r for r in records}
    active={v['id'] for v in ids if v['status']=='active'}
    edge_index={tuple(sorted((e['a'],e['b']))):e for e in edges}
    adjacency={k:set() for k in index}
    for e in edges:
        a,b=e['a'],e['b']
        if e['status']=='confirmed' and a in index and b in index:
            adjacency[a].add(b);adjacency[b].add(a)
    def is_active(k):
        v=resolved.get(k,{})
        return v.get('status')=='resolved' and v.get('target') in active
    excluded={k for k,r in index.items() if r.get('id_eligibility')=='excluded_placeholder'}
    groups=[];destinations={};seen=set(excluded)
    for k in sorted(excluded):destinations[k]=dict(source_key=k,status='excluded_placeholder',group_key=None,suggested_id=None)
    for start in sorted(index):
        if start in seen:continue
        # Neither an observation nor a resolved source may bridge unresolveds.
        todo=[start];members=set()
        while todo:
            k=todo.pop()
            if k in members:continue
            members.add(k)
            todo.extend(n for n in adjacency[k] if n not in excluded and is_active(n)==is_active(start) and n not in members)
        seen.update(members);keys=sorted(members)
        all_edges=[edge_index.get(tuple(sorted((a,b))),{}) for a,b in combinations(keys,2)]
        reasons=[];targets=sorted({resolved[k]['target'] for k in keys if is_active(k)})
        direct_active=sorted({resolved[n]['target'] for k in keys for n in adjacency[k] if is_active(n)})
        status='existing' if is_active(start) else 'candidate'
        if not is_active(start) and any(e.get('status')!='confirmed' for e in all_edges):reasons.append('incomplete_direct_group')
        if len({index[k].get('type','it') for k in keys})>1:reasons.append('cross_type')
        if len(targets)>1:reasons.append('different_active_targets')
        if any(resolved.get(k,{}).get('status')=='ambiguous' for k in keys):reasons.append('ambiguous')
        if any(resolved.get(k,{}).get('target') and not is_active(k) for k in keys):reasons.append('inactive_or_merged_target')
        if errors:reasons.append('build_blocked')
        if reasons:status='group_review_required'
        elif not is_active(start) and direct_active:status='existing_id_review'
        elif any(index[k].get('id_eligibility')=='held_deferred' for k in keys):status='held_deferred'
        direct_ids=sorted({d for k in keys for n in adjacency[k] for d in edge_index[tuple(sorted((k,n)))].get('decision_ids',[])})
        basis_rank={'game_en':0,'catalog_fr':1,'wiki':2}
        ordered=sorted(keys,key=lambda k:(basis_rank.get(index[k].get('name_basis'),3),k))
        representative=ordered[0];row=index[representative]
        basis=[dict(source_key=k,name=index[k].get('preferred_name') or index[k]['name'],basis=index[k].get('name_basis','fixture')) for k in ordered]
        group=dict(group_key=keys,members=[dict(source_key=k,name=index[k]['name'],status=resolved.get(k,{}).get('status','unresolved'),target=resolved.get(k,{}).get('target'),method=resolved.get(k,{}).get('method'),decision_ids=sorted({d for n in adjacency[k] for d in edge_index[tuple(sorted((k,n)))].get('decision_ids',[])})) for k in keys],status=status,existing_targets=sorted(set(targets+direct_active)),suggested_id=None,decision_ids=direct_ids,blocking_reasons=reasons,collision_with=[],name_basis=basis,representative=representative)
        groups.append(group)
    representatives=[dict(index[g['representative']],source_key=g['representative']) for g in groups if g['status']=='candidate']
    proposals={v['source_key']:v for v in legacy_suggestions(representatives,ids,edges)}
    for g in groups:
        if g['status']=='candidate':
            v=proposals[g['representative']];g.update(suggested_id=v['suggested_id'],suggested_slug=v['suggested_slug'],numeric_discriminator=v['numeric_discriminator'],collision_with=v['collision_with'],reason=v['reason'],distinction_basis=v['distinction_basis'])
        for m in g['members']:
            destinations[m['source_key']]=dict(source_key=m['source_key'],status=g['status'],group_key=g['group_key'],suggested_id=g['suggested_id'],target=m['target'],method=m['method'])
    counts=dict(entity_sources=len(index),groups=len(groups),by_source_status=dict(sorted(Counter(x['status'] for x in destinations.values()).items())),by_group_status=dict(sorted(Counter(g['status'] for g in groups).items())),with_slug=sum(g['suggested_id'] is not None for g in groups),question14=sum(g.get('reason')=='待第 14 題' for g in groups),missing_name=sum(g['status']=='candidate' and g['suggested_id'] is None and g.get('reason')!='待第 14 題' for g in groups),held=sum(g['status']=='held_deferred' for g in groups),numeric_discriminator=sum(g.get('numeric_discriminator') is not None for g in groups))
    return dict(groups=groups,candidates=[g for g in groups if g['status']=='candidate'],existing=[g for g in groups if g['status']=='existing'],held_excluded=[x for x in sorted(destinations.values(),key=lambda x:x['source_key']) if x['status'] in ('held_deferred','excluded_placeholder')],group_review_required=[g for g in groups if g['status']=='group_review_required'],existing_id_review=[g for g in groups if g['status']=='existing_id_review'],source_destinations=sorted(destinations.values(),key=lambda x:x['source_key']),summary=counts)


def augment(report,rows,ids,edges,references=(),coverage=None,duplicates=()):
    touched={e[k] for e in edges for k in ('a','b')}
    index={r['source_key']:r for r in rows}
    for record in report['records']:
        row=index[record['source_key']]
        record.update(type=row.get('type','it'),record_class=row.get('record_class','entity_source'),
                      key_kind=row.get('key_kind','source_locator'),source_only=row['source_key'] not in touched)
        if 'eqx' in row: record['eqx']=row['eqx']
        for field in ('id_eligibility','source_fingerprint','content_fingerprint','catalog_absence'):
            if field in row:record[field]=row[field]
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
    for code in ('W5','W7','W7_suppressed','W7_excluded_placeholder','W12'):
        text+='## '+code+'（'+str(len(report[code]))+' 筆）\n\n'
        text+=table(['種類','來源 A','來源 B','證據／排名','結論'],[[r['type'],r['a'],r['b'],
            json.dumps({k:v for k,v in r.items() if k not in ('a','b','type','conclusion')},ensure_ascii=False,sort_keys=True),
            r.get('conclusion','candidate；待人工確認')] for r in report[code]])+'\n'
    text+='## W7 三類帳務與佔位覆蓋（含零配對）\n\n```json\n'+json.dumps(dict(accounting=report['W7_accounting'],placeholder_coverage=report['W7_placeholder_coverage']),ensure_ascii=False,sort_keys=True,indent=2)+'\n```\n\n'
    text+='## 有效人工配對證據\n\n```json\n'+json.dumps(report.get('manual_pair_evidence',[]),ensure_ascii=False,sort_keys=True,indent=2)+'\n```\n\n'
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
    candidates=id_candidates(rows,ids,report['relations'],report['records'],report['errors'])
    write_json(out/'registry_id_candidates.json',candidates)
    candidate_md='# 新編號候選\n\n主清單僅尚無 ID 的候選組；完整 JSON 與下列內容相同，僅供人工審查。\n\n'
    sections=['summary','candidates']+[key for key in candidates if key not in ('summary','candidates')]
    for section in sections:
        candidate_md+='## '+section+'\n\n```json\n'+json.dumps(candidates[section],ensure_ascii=False,sort_keys=True,indent=2)+'\n```\n\n'
    (out/'registry_id_candidates.md').write_text(candidate_md,encoding='utf-8',newline='\n')
    if coverage is not None:
        coverage=dict(coverage,W7_placeholder_coverage=report['W7_placeholder_coverage'])
        write_json(out/'registry_source_coverage.json',coverage)
        text=coverage_md(coverage)+'\n## W7 佔位歷史配對覆蓋\n\n'+table(
            ['來源鍵','歷史配對數','有效排除控制'],[[r['source_key'],r['historical_pair_count'],r['placeholder_control']] for r in report['W7_placeholder_coverage']])
        (out/'registry_source_coverage.md').write_text(text,encoding='utf-8',newline='\n')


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
