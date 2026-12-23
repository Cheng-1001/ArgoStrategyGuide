"""S15-B2 read-only observations: source keys never establish site identities."""
import json
import hashlib
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

TYPES=('it','mo','np','pl','qu','st')


def canonical_json(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'))


def fingerprint(value):
    return hashlib.sha256(canonical_json(value).encode('utf-8')).hexdigest()


def eqx_categories(root):
    """Read the page's JSON category literal; do not execute frontend code."""
    try:
        html=(root/'src/index.html').read_text(encoding='utf-8')
    except (OSError,UnicodeError) as exc:
        raise ValueError('E9 cannot read frontend EQX contract') from exc
    compact=re.sub(r'\s+','',html)
    merge=[
        'const ITEMS={...S1.ITEMS};',
        'Object.entries(window.SAO23_ITEMS).forEach(([id,r])=>{ITEMS[id]={id,fr:r[0],r:r[1],lv:r[2],cat:r[3],lore:r[4],dmg:r[5],st:r[6],ic:r[7],...(S23.extra[id]||{})}});',
        'Object.entries(S23.unknown).forEach(([id,x])=>{ITEMS[id]={id,fr:null,r:null,lv:null,cat:"unknown",lore:null,dmg:null,st:null,ic:-1,...x}});',
    ]
    if ''.join(re.sub(r'\s+','',s) for s in merge) not in compact:
        raise ValueError('E9 ITEMS merge contract changed; review EQX adapter')
    match=re.search(r'const EQX_CATS=new Set\((\[[^\n]*?\])\)',html)
    if not match or 'if(it.fr||!EQX_CATS.has(it.cat))return' not in re.sub(r'\s+','',html):
        raise ValueError('E9 EQX category/filter contract changed; review adapter')
    try:
        values=json.loads(match[1])
    except ValueError as exc:
        raise ValueError('E9 invalid EQX category JSON literal') from exc
    if not isinstance(values,list) or not values or not all(isinstance(v,str) and v for v in values):
        raise ValueError('E9 invalid EQX categories')
    return frozenset(values)


def effective_items(data):
    """Mirror the verified frontend order, retaining raw source locators elsewhere."""
    items={k:dict(v) for k,v in data.get('SAO',{}).get('ITEMS',{}).items()}
    second=data.get('SAO23',{})
    for key,values in data.get('SAO23_ITEMS',{}).items():
        row=dict(zip(('fr','r','lv','cat','lore','dmg','st','ic'),values))
        row.update(second.get('extra',{}).get(key) or {})
        items[key]=row
    for key,values in second.get('unknown',{}).items():
        items[key]=dict(fr=None,r=None,lv=None,cat='unknown',lore=None,dmg=None,st=None,ic=-1)
        items[key].update(values)
    return items


def norm(value):
    return ' '.join(unicodedata.normalize('NFKC',str(value or '')).replace('’',"'").casefold().split())


def content_key(prefix,row):
    if row.get('oid'):
        return prefix+':oid:'+','.join(sorted({str(x) for x in row['oid']})), 'external'
    if row.get('site'):
        return prefix+':site:'+row['site'], 'external'
    if row.get('ids'):
        # Owner-approved observation locator; values of display names are absent.
        state='absent' if 'en' not in row else 'null' if row['en'] is None else 'text'
        if state=='text' and not isinstance(row['en'],str):
            raise ValueError('E9 invalid en state')
        src=['present',row['src']] if 'src' in row else ['absent']
        return prefix+':observation:'+json.dumps([sorted(row['ids']),src,state],ensure_ascii=False,separators=(',',':')), 'external'
    name=row.get('en') if row.get('en') is not None else row.get('zh')
    if not isinstance(name,str) or not name:
        raise ValueError('E9 missing provisional source name: '+prefix)
    return prefix+':name:'+name, 'name_provisional'


def inventory(data,pins,migrations=None,eqx_cats=None):
    if eqx_cats is None: eqx_cats=eqx_categories(Path(__file__).resolve().parents[1])
    effective=effective_items(data)
    def is_eqx(key):
        return not bool(effective[key].get('fr')) and effective[key].get('cat') in eqx_cats
    rows={}; names=defaultdict(set); explicit=[]
    migrations=migrations if migrations is not None else []
    def add(file,key,name,kind='it',ids=(),aliases=(),record_class='entity_source',**extra):
        if key in rows:
            raise ValueError('E9 duplicate source key: '+key)
        if not isinstance(name,str) or not name:
            raise ValueError('E9 missing source name: '+key)
        row=dict(source_file=file,source_key=key,type=kind,name=name,external_id=list(ids),
                 names=sorted({n for n in [name,*aliases] if isinstance(n,str) and n}),
                 record_class=record_class,key_kind='source_locator',candidates=[],**extra)
        rows[key]=row
        for n in row['names']: names[(kind,norm(n))].add(key)
        return row
    for prefix,glob in [('equip','SAO_EQUIP'),('props','SAO_PROPS')]:
        for v in data.get(glob,[]):
            add(prefix+'.js',f'{prefix}:{v[0]}',v[1],ids=[v[0]],source_kind='catalog',
                name_basis='catalog_fr',collection=glob,icon=dict(atlas=prefix+'.png',cell=v[8 if prefix=='equip' else 7]) if len(v)>(8 if prefix=='equip' else 7) else None,
                attributes=dict(level=v[4],rarity=v[3],stats=v[7 if prefix=='equip' else 6]) if len(v)>7 else {})
    site=data.get('SAO',{})
    for key,v in site.get('ITEMS',{}).items():
        add('data.js','ITEMS:'+key,key,aliases=[v.get('fr')],source_kind='site',name_basis='wiki',
            collection='SAO.ITEMS',eqx=is_eqx(key),
            icon=dict(atlas='items.png',cell=v.get('ic')),attributes=dict(level=v.get('lv'),rarity=v.get('r'),stats=v.get('st')))
        if v.get('fr'): explicit.append(('ITEMS:'+key,'fr',v['fr']))
    for key,v in data.get('SAO23_ITEMS',{}).items():
        add('data23.js','SAO23_ITEMS:'+key,key,aliases=[v[0]],source_kind='site',name_basis='wiki',collection='SAO23_ITEMS',eqx=is_eqx(key))
        if v[0]: explicit.append(('SAO23_ITEMS:'+key,'fr',v[0]))
    for key,v in data.get('SAO_GAMESTATS',{}).get('items',{}).items():
        src='gamestats:'+key
        add('gamestats.js',src,v.get('en') or key,ids=[key],record_class='attribute_observation',
            source_kind='site',name_basis='game_en',collection='SAO_GAMESTATS.items',attributes=dict(level=v.get('lv'),rarity=v.get('r'),stats=v.get('st')))
        explicit.append((src,'oid',key))
    for i,v in enumerate(data.get('SAO_GAMEINFO',{}).get('items',[])):
        src,kk=content_key('gameinfo',v)
        r=add('gameinfo.js',src,v.get('en') or v.get('site'),ids=v.get('oid') or [],record_class='attribute_observation',
              source_kind='site',name_basis='catalog_fr' if '英文名沒看過' in v.get('note','') else 'game_en',collection='SAO_GAMEINFO.items',attributes=dict(level=v.get('lvl'),rarity=v.get('r'),stats=v.get('st')))
        r['key_kind']=kk
        r['content_fingerprint']=fingerprint(v)
        migrations.append(dict(old_key=f'gameinfo:{i}',new_key=src,key_kind=kk))
        explicit.extend((src,'oid',str(k)) for k in v.get('oid') or [])
        if v.get('site'): explicit.append((src,'i',v['site']))
    for i,v in enumerate(data.get('SAO_ZHNAMES',{}).get('items',[])):
        src,kk=content_key('zhnames:items',v); ids=v.get('ids') or []
        r=add('zhnames.js',src,v['zh'],ids=[k for k in ids if k.startswith(('e|','p|'))],aliases=[v.get('en'),v.get('fr')],
              record_class='attribute_observation',source_kind='site',name_basis='game_en' if v.get('en') else 'catalog_fr' if v.get('fr') else 'game_zh',
              preferred_name=v.get('en') or v.get('fr'),collection='SAO_ZHNAMES.items')
        r['key_kind']=kk
        migrations.append(dict(old_key=f'zhnames:items:{i}',new_key=src,key_kind=kk))
        explicit.extend((src,*k.split('|',1)) for k in ids)
    for v in pins.get('pins',[]):
        src='pins:'+v['id']
        add('registry/pins.json',src,v['id'],ids=[v['oid']] if 'oid' in v else [],aliases=v.get('names',[]),
            record_class='attribute_observation',source_kind='site',name_basis='none',collection='registry/pins.json')
        if 'oid' in v: explicit.append((src,'oid',str(v['oid'])))
    floors={'1':dict(M=site.get('M',[]),towns=site.get('TOWNS',[]),spots=site.get('SPOTS',[]),zones=site.get('ZONES',{}),quests=site.get('QUESTS',[]))}
    floors.update(data.get('SAO23',{}).get('floors',{}))
    for f,values in sorted(floors.items()):
        file='data.js' if f=='1' else 'data23.js'
        for m in values.get('M',[]):
            add(file,f'mobs:F{f}:'+m['id'],m['name'],'mo',aliases=m.get('aka') or [],floor=int(f),source_kind='site',
                name_basis='wiki',collection=f'floor{f}.M',codex_number=m.get('num'))
        for section in ('towns','spots','zones'):
            seq=values.get(section,{} if section=='zones' else [])
            entries=seq.items() if isinstance(seq,dict) else ((v['id'],v) for v in seq)
            for k,v in entries:
                add(file,f'places:F{f}:{section}:'+k,v.get('n') or k,'pl',aliases=[v.get('tp'),v.get('old'),v.get('zh')],floor=int(f),
                    x=v.get('x'),z=v.get('z'),source_kind='site',name_basis='wiki',collection=f'floor{f}.{section}')
        for q in values.get('quests',[]):
            key=q.get('id') or q.get('t') or q.get('title')
            if not key: raise ValueError('E9 quest has no source locator')
            add(file,f'quests:F{f}:'+str(key),q.get('title') or q.get('t') or str(key),'qu',floor=int(f),source_kind='site',name_basis='wiki',collection=f'floor{f}.quests')
    from check_refs import missing_npc
    for f,entries in data.get('SAO_NPCS',{}).items():
        for n in entries:
            if missing_npc(data, f, n): continue
            position=[n[2],n[3]] if n[2] is not None and n[3] is not None else ['nopos']
            add('npcs.js',f'npcs:F{f}:'+json.dumps([n[1],*position],ensure_ascii=False,separators=(',',':')),n[1],'np',floor=int(f),
                x=n[2],z=n[3],role=n[0],source_kind='site',name_basis='wiki',collection=f'SAO_NPCS.{f}')
    for f,entries in data.get('SAO_MAINQ',{}).items():
        for q in entries:
            add('mainq.js',f'mainq:F{f}:'+q['t'],q['t'],'qu',floor=int(f),source_kind='site',name_basis='game_en',collection=f'SAO_MAINQ.{f}')
    for v in data.get('SAO_SETS',{}).get('sets',[]):
        add('sets.js','sets:'+v['name'],v['name'],'st',source_kind='site',name_basis='game_zh' if v.get('zh') else 'game_en',collection='SAO_SETS.sets')
    for v in data.get('SAO_SETS',{}).get('potions',[]):
        add('sets.js','potions:'+v['name'],v['name'],source_kind='site',name_basis='game_en',collection='SAO_SETS.potions')
    zh=data.get('SAO_ZHNAMES',{})
    for section,kind in [('mobs','mo'),('mobsByName','mo'),('places','pl'),('npcs','np'),('npcEn','np'),('quests','qu'),('sets','st')]:
        for key,value in zh.get(section,{}).items():
            kk='external' if section=='mobs' else 'name_provisional'
            label=value.get('zh') if isinstance(value,dict) else value
            r=add('zhnames.js',f'zhnames:{section}:'+('number:' if section=='mobs' else 'name:')+key,label or key,kind,
                  aliases=[key],record_class='attribute_observation',source_kind='site',name_basis='wiki',preferred_name=key,collection=f'SAO_ZHNAMES.{section}')
            r['key_kind']=kk
    for glob,file in [('SAO_GAMEICONS','gameicons.js'),('SAO_RECICONS','recicons.js')]:
        for key,value in data.get(glob,{}).items():
            add(file,glob+':'+key,key,record_class='icon_mapping',source_kind='site',name_basis='none',icon=value,collection=glob)
    originals={'ITEMS:'+k:v for k,v in site.get('ITEMS',{}).items()}
    originals.update({prefix+':'+str(v[0]):v for prefix,glob in [('equip','SAO_EQUIP'),('props','SAO_PROPS')] for v in data.get(glob,[])})
    for key,value in originals.items():
        rows[key]['source_fingerprint']=fingerprint(dict(source_key=key,raw_value=value))
    links=defaultdict(lambda:defaultdict(set))
    def link(a,b,reason):
        if a!=b and b in rows and rows[a]['type']==rows[b]['type']:
            links[a][b].add(reason); links[b][a].add(reason)
    for keys in names.values():
        for a in keys:
            for b in keys: link(a,b,'name_match')
    cat=defaultdict(set)
    for k,r in rows.items():
        if r.get('source_kind')=='catalog': cat[norm(r['name'])].add(k)
    for a,kind,value in explicit:
        targets={'e':['equip:'+value],'p':['props:'+value],'i':['ITEMS:'+value,'SAO23_ITEMS:'+value],'oid':['equip:'+value,'props:'+value]}.get(kind,[])
        if kind=='g': targets=names.get(('it',norm(value)),set())
        if kind=='fr': targets=cat.get(norm(value),set())
        for b in targets: link(a,b,'legacy_'+kind)
    for k,r in rows.items():
        r['candidates']=[dict(source_key=b,status='candidate',reasons=sorted(why)) for b,why in sorted(links[k].items())]
    return [rows[k] for k in sorted(rows)]


def apply_review_controls(rows, controls, records=(), edges=()):
    """Validate explicit source keys and full snapshots; never parse notes."""
    from registry_schema import validate
    errors=[]
    for row in rows:
        row.pop('id_eligibility',None)
        row.pop('catalog_absence',None)
        row.pop('placeholder_control',None)
    try:
        validate('review_controls', controls)
    except Exception as exc:
        return [dict(code='E4',reason='review_controls_schema',refs=[str(exc)])]
    index={r['source_key']:r for r in rows}
    resolved={r['source_key']:r for r in records}
    for e in controls['entries']:
        key=e['source_key'];row=index.get(key);reason=None
        if row is None:reason='missing_control_source'
        elif row.get('source_fingerprint')!=e['source_fingerprint']:reason='stale_source_fingerprint'
        elif e['kind']=='placeholder' and (row.get('record_class')!='entity_source' or resolved.get(key,{}).get('status')=='resolved'):reason='ineligible_placeholder'
        elif e['kind']=='catalog_absence':
            scope=e['catalog_scope']['collections']
            catalog=sorted((r for r in rows if r['source_key'].split(':',1)[0] in scope),key=lambda r:r['source_key'])
            expected=[r['source_key'] for r in catalog]
            digest=fingerprint([dict(source_key=r['source_key'],source_fingerprint=r.get('source_fingerprint')) for r in catalog])
            if sorted(e['checked_source_keys'])!=expected or e['catalog_snapshot_hash']!=digest:reason='stale_catalog_snapshot'
            elif any(x['status'] in ('candidate','confirmed') and ((x['a']==key and x['b'] in expected) or (x['b']==key and x['a'] in expected)) for x in edges):reason='positive_catalog_absence_conflict'
        if reason:
            errors.append(dict(code='E4',reason=reason,refs=[key,e['kind'],e['source_fingerprint'],str(row.get('source_fingerprint') if row else None)]))
        elif e['kind']=='catalog_absence':
            row['catalog_absence']=dict(e)
        else:
            row['id_eligibility']='excluded_placeholder' if e['kind']=='placeholder' else 'held_deferred'
            if e['kind']=='placeholder':
                # Provenance travels only after schema/key/fingerprint validation.
                # W7's historical ledger needs this without reviving eligibility.
                row['placeholder_control']={k:e[k] for k in (
                    'kind','source_key','source_fingerprint','date','decided_by',
                    'origin','evidence','reason')}
    return errors


def reference_type(kind):
    return {'item':'it','mob':'mo','npc':'np','place':'pl','town':'pl','zone':'pl','quest':'qu','set':'st'}.get(kind,'it')


def is_quest_npc_reference(row):
    return row.get('reference_kind')=='npc' and row.get('reference_rule') in ('npc_quest','npc_mainq')


def field_type(sig):
    for prefix,kind in [('SAO.M','mo'),('SAO23.floors{}.M','mo'),('SAO_NPCS','np'),('SAO_NPC_CALC','np'),
                        ('SAO_MAINQ','qu'),('SAO.QUESTS','qu'),('SAO23.floors{}.quests','qu'),('SAO_SETS.sets','st'),
                        ('SAO_ZHNAMES.mobs','mo'),('SAO_ZHNAMES.places','pl'),('SAO_ZHNAMES.npc','np'),
                        ('SAO_ZHNAMES.quests','qu'),('SAO_ZHNAMES.sets','st'),('SAO.TOWNS','pl'),('SAO.SPOTS','pl'),
                        ('SAO.ZONES','pl'),('SAO23.floors{}.towns','pl'),('SAO23.floors{}.spots','pl'),('SAO23.floors{}.zones','pl'),
                        ('SAO.ITEMS','it'),('SAO23_ITEMS','it'),('SAO_EQUIP','it'),('SAO_PROPS','it'),('SAO_GAMEINFO','it'),
                        ('SAO_GAMESTATS','it'),('SAO_ZHNAMES.items','it'),('SAO_GAMEICONS','it'),('SAO_RECICONS','it'),
                        ('SAO_RECIPES','it'),('SAO_SETS.potions','it'),('SAO_BUYBACK','it')]:
        if sig.startswith(prefix): return kind
    return None


def expected_collections(data,pins):
    """Independent input ledger: adapters cannot silently forget an input row."""
    result={k:len(data.get(k,[])) for k in ('SAO_EQUIP','SAO_PROPS','SAO23_ITEMS','SAO_GAMEICONS','SAO_RECICONS')}
    for g in ('SAO_GAMEINFO','SAO_GAMESTATS','SAO_ZHNAMES'):
        result[g+'.items']=len(data.get(g,{}).get('items',[]))
    result['SAO.ITEMS']=len(data.get('SAO',{}).get('ITEMS',{}))
    result['registry/pins.json']=len(pins.get('pins',[]))
    floors={'1':dict(M=data.get('SAO',{}).get('M',[]),towns=data.get('SAO',{}).get('TOWNS',[]),
                     spots=data.get('SAO',{}).get('SPOTS',[]),zones=data.get('SAO',{}).get('ZONES',{}),quests=data.get('SAO',{}).get('QUESTS',[]))}
    floors.update(data.get('SAO23',{}).get('floors',{}))
    for f,v in floors.items():
        for section in ('M','towns','spots','zones','quests'): result[f'floor{f}.{section}']=len(v.get(section,[]))
    from check_refs import missing_npc
    for g in ('SAO_NPCS','SAO_MAINQ'):
        for f,v in data.get(g,{}).items():
            result[g+'.'+f]=sum(not missing_npc(data,f,n) for n in v) if g=='SAO_NPCS' else len(v)
    for section in ('sets','potions'): result['SAO_SETS.'+section]=len(data.get('SAO_SETS',{}).get(section,[]))
    for section in ('mobs','mobsByName','places','npcs','npcEn','quests','sets'):
        result['SAO_ZHNAMES.'+section]=len(data.get('SAO_ZHNAMES',{}).get(section,{}))
    return result


def coverage_bundle(loaded,pins,root):
    import check_refs as old
    if loaded['errors']: raise ValueError('E9 loader errors: '+json.dumps(loaded['errors'],ensure_ascii=False))
    migrations=[]; cats=eqx_categories(root)
    rows=inventory(loaded['data'],pins,migrations,eqx_cats=cats)
    actual=Counter(r['collection'] for r in rows)
    expected=expected_collections(loaded['data'],pins)
    if {k:v for k,v in expected.items() if v}!=dict(actual):
        raise ValueError('E9 input row missing from inventory: '+json.dumps(dict(expected=expected,actual=actual),sort_keys=True))
    ck=old.Checker(str(root),loaded); ck.vocab=old.w7_vocab(str(root)); ck.run(loaded['owner'])
    if ck.e9: raise ValueError('E9 uncovered input: '+json.dumps(ck.e9,ensure_ascii=False))
    references=[]; excluded=[]; ledger=[]
    for i,r in enumerate(ck.res.rows):
        if r['status']=='excluded-row':
            excluded.append(dict(input_key=r['key'],source_file=r['file'],type=reference_type(r.get('kind')),record_class='reference',reason=r.get('note') or r.get('how')))
        else:
            references.append(dict(reference_key=f'reference:{i}',source_file=r['file'],input_key=r['key'],type=reference_type(r.get('kind')),name=r.get('name'),
                                   status=r['status'],reference_kind=r.get('kind'),signature=r.get('sig'),
                                   reference_rule=old.COVERAGE.get(r.get('sig')),
                                   legacy_targets=r.get('ents',[]),method=r.get('how'),record_class='reference',
                                   destination='inventory' if r['status']=='resolved' else 'unresolved_reference'))
    for global_name,file in sorted(loaded['owner'].items()):
        leaves=[]
        if file in old.EXTERNAL_FILES:
            excluded.append(dict(input_key=global_name,source_file=file,type=None,record_class='attribute_observation',reason='外部動態資料：G5 使用固定 fixture，不作身份來源'))
            continue
        old.walk(loaded['data'][global_name],global_name,[],file,global_name,leaves)
        for leaf in leaves:
            rule,action=old.cover(leaf.sig)
            if action is None: raise ValueError('E9 unregistered field: '+leaf.sig)
            if action[0]=='scan':
                ledger.append(dict(signature=leaf.sig,source_file=file,record_class='reference',destination='inventory'))
            else:
                _,reason,stage=action
                excluded.append(dict(input_key=global_name+':'+json.dumps(leaf.path,ensure_ascii=False),signature=leaf.sig,source_file=file,type=field_type(leaf.sig),
                                     record_class='attribute_observation',reason=reason+'；'+stage,destination='excluded'))
    by_type={k:dict(source_records=sum(r['type']==k for r in rows),references=sum(r['type']==k for r in references),exclusions=sum(r.get('type')==k for r in excluded)) for k in TYPES}
    scope=[dict(collection=k,input_records=v,source_records=actual[k]) for k,v in sorted(expected.items())]
    scope.extend([dict(collection='SAO_RECIPES.items',reference_inputs=sum(len(v['items']) for v in loaded['data']['SAO_RECIPES'].values())),
                  dict(collection='quest NPC',reference_inputs=sum(is_quest_npc_reference(r) for r in references),
                       note='check_refs kind=npc 且掃描規則 npc_quest／npc_mainq；不比對引用鍵字串'),
                  dict(collection='EQX',source_records=0,derived_records=sum(bool(r.get('eqx')) for r in rows),
                       by_collection=dict(Counter(r['collection'] for r in rows if r.get('eqx'))),
                       note='ITEMS → SAO23_ITEMS＋extra → unknown 合併後無 fr 且 cat 在前端 EQX_CATS；標記原 ITEMS:／SAO23_ITEMS:，不新增實體')])
    duplicates=defaultdict(list)
    for i,row in enumerate(loaded['data'].get('SAO_ZHNAMES',{}).get('items',[])):
        if row.get('ids'):
            duplicates[tuple(sorted(set(row['ids'])))].append(dict(old_key=f'zhnames:items:{i}',source_key=content_key('zhnames:items',row)[0]))
    duplicate_rows=[dict(ids=list(k),records=v,conclusion='pending') for k,v in sorted(duplicates.items()) if len(v)>1]
    return dict(records=rows,key_migrations=sorted(migrations,key=lambda r:r['old_key']),references=references,zhnames_duplicate_registrations=duplicate_rows,
                unresolved_references=[r for r in references if r['destination']=='unresolved_reference'],
                coverage=dict(missing_npc_history=loaded["data"].get("SAO_NPC_MISSING", []), scope=scope,by_type=by_type,field_scan_ledger=ledger,exclusions=excluded,
                              exclusion_reasons=dict(sorted(Counter(r['reason'] for r in excluded).items())),
                              field_values=sum(v['n'] for v in ck.sigs.values()),scanned_field_values=len(ledger),excluded_input_values=len(excluded)))


def write_json(path,data):
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf-8',newline='\n')
