#!/usr/bin/env python3
"""Run a JS-produced true PNG/NBT/ZIP fixture through an independent Python oracle.
Run from repo: python tests/jm_fix_audit_verify_test.py --repo .
Delivery mode: python jm_fix_audit_verify_test.py --subject subject_audit.js
"""
import zlib
import random
import numpy as np
import argparse, base64, copy, hashlib, io, json, os, shutil, subprocess, sys, tempfile, warnings, zipfile
from pathlib import Path
from PIL import Image

HERE=Path(__file__).resolve().parent
TOOL=HERE/'jm_verify_output.py'
if not TOOL.exists(): TOOL=HERE.parent/'tools'/'jm_verify_output.py'
sys.path.insert(0,str(TOOL.parent))
from jm_verify_output import verify, digest, AuditError, mask, MAX_NBT


def main():
    p=argparse.ArgumentParser();p.add_argument('--repo');p.add_argument('--subject');p.add_argument('--fixture');a=p.parse_args()
    ok=0; failed=0
    def check(cond,name,detail=''):
        nonlocal ok,failed
        print(('ok   ' if cond else 'FAIL ')+name+(' :: '+detail if detail else ''),flush=True)
        if cond:ok+=1
        else:failed+=1
    with tempfile.TemporaryDirectory(prefix='w4-audit-test-') as tmp:
        work=Path(tmp);fixture=Path(a.fixture) if a.fixture else work/'fixture'
        if not a.fixture:
            args=['node',str(HERE/'jm_fix_audit_node.cjs'),'--out',str(fixture)]
            args+=['--repo',a.repo] if a.repo else ['--subject',a.subject or str(HERE/'subject_audit.js')]
            subprocess.run(args,check=True)
        meta=json.loads((fixture/'fixture.json').read_text());report=fixture/meta['report'];base=json.loads(report.read_text()); before=fixture/'before';zips=[fixture/n for n in meta['zips']]
        focus,tie,wp=meta['focus'],meta['tie'],meta['waypoint']
        def all_hashes(root):return {p.relative_to(root).as_posix():(hashlib.sha256(p.read_bytes()).hexdigest(),p.stat().st_mtime_ns) for p in root.rglob('*') if p.is_file()}
        initial=all_hashes(before)
        # Only generated, canonical fixture members are copied here. Verifier itself never extracts.
        applied=work/'applied';shutil.copytree(before,applied)
        for z in zips:
            with zipfile.ZipFile(z) as zz:
                for n in zz.namelist():
                    q=applied/n;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(zz.read(n))
        result=verify(report,before,zips,applied,[focus,'1','0'])
        check(result['status']=='CONTENT_PASS' and result['files']==11 and result['png']==8 and result['waypoint']==3 and result['applied_copy_checked'] and not result['product_pass'],'real PNG/NBT/ZIP and applied-copy positive control',json.dumps({k:result[k] for k in ('files','png','waypoint','applied_copy_checked','product_pass')}))
        v=result['pixel'];check(v['chosen']=='Triggers_D' and v['conflict'] and v['output']==[255,255,0,255] and [x['folder'] for x in v['eligible_newest_first']]==['Triggers_D','Triggers_B','Triggers_A'],'independent pixel query',json.dumps(v,separators=(',',':')))
        r2=verify(report,before,zips,pixel=[tie,'1','0']);check(r2['pixel']['chosen']=='Triggers_B','same-mtime later-folder tie')
        r3=verify(report,before,zips,pixel=[focus,'2','0']);check(r3['pixel']['chosen']=='Triggers_A' and r3['pixel']['output']==[255,0,0,255] and 'Triggers_D' not in [x['folder'] for x in r3['pixel']['eligible_newest_first']],'partial mask excludes newer donor at another pixel')
        def failcase(name,expect,mut_report=None,mut_member=None,mut_zip=None,mut_before=None,mut_applied=None,omit_zip=False,raw_report=None):
            case=work/name;case.mkdir();r=copy.deepcopy(base);snap=before;app=None
            zz=[]
            for orig in zips:
                dst=case/orig.name
                with zipfile.ZipFile(orig) as z0,zipfile.ZipFile(dst,'w',compression=zipfile.ZIP_STORED) as z1:
                    for inf in z0.infolist():
                        n=inf.filename;data=z0.read(inf)
                        if mut_member and n==mut_member[0]:
                            data=mut_member[1](data)
                            if mut_member[2]:next(o for o in r['outputs'] if o['path']==n)['sha256']=digest(data)
                        z1.writestr(n,data)
                    if mut_zip and orig==zips[0]:
                        with warnings.catch_warnings():warnings.simplefilter('ignore');mut_zip(z1,z0)
                zz.append(dst)
            if mut_report:mut_report(r)
            rp=case/'report.json';rp.write_text(raw_report if raw_report is not None else json.dumps(r),encoding='utf-8')
            if mut_before:
                snap=case/'before';shutil.copytree(before,snap);mut_before(snap)
            if mut_applied:
                app=case/'applied';shutil.copytree(applied,app);mut_applied(app)
            try:verify(rp,snap,zz[:-1] if omit_zip else zz,app)
            except (AuditError,ValueError,KeyError,TypeError,zipfile.BadZipFile) as e:check(expect in str(e),name,str(e))
            else:check(False,name,'accepted invalid evidence/output')
        def recolor(x,y,color):
            def m(data):
                im=Image.open(io.BytesIO(data)).convert('RGBA');im.putpixel((x,y),color);out=io.BytesIO();im.save(out,format='PNG');return out.getvalue()
            return m
        failcase('C1_wrong_color_rehashed','pixel mismatch',mut_member=(focus,recolor(1,0,(10,20,30,255)),True))
        failcase('C2_older_source_rehashed','pixel mismatch',mut_member=(focus,recolor(4,0,(255,0,0,255)),True))
        failcase('C2_equal_time_wrong_source','pixel mismatch',mut_member=(tie,recolor(1,0,(255,0,0,255)),True))
        failcase('masked_out_newer_source','pixel mismatch',mut_member=(focus,recolor(2,0,(0,255,255,255)),True))
        failcase('excluded_cross_floor_source','pixel mismatch',mut_member=(focus,recolor(2,0,(255,255,255,255)),True))
        failcase('own_pixel_overwrite','pixel mismatch',mut_member=(focus,recolor(0,0,(255,0,0,255)),True))
        failcase('missing_expected_pixel','pixel mismatch',mut_member=(focus,recolor(2,0,(0,0,0,0)),True))
        failcase('unexpected_added_pixel','pixel mismatch',mut_member=(focus,recolor(6,0,(255,255,255,255)),True))
        failcase('output_sha_mismatch','output SHA-256 mismatch',mut_member=(focus,recolor(1,0,(10,20,30,255)),False))
        def badcounts(r):next(o for o in r['outputs'] if o['path']==focus)['chosen'][0][1]+=1
        failcase('false_provenance_count','source counts mismatch',mut_report=badcounts)
        def miss_source(r):next(t for t in r['tiles'] if t['id']=='1:day/1,1')['sources'].pop(0)
        failcase('omitted_source','source coverage/order mismatch',mut_report=miss_source)
        def badmask(r):next(s for t in r['tiles'] if t['id']=='1:day/1,1' for s in t['sources'] if s['mode']=='mask')['mask']='AAAA'
        failcase('invalid_mask','eligibility mask',mut_report=badmask)
        def badbasis(r):next(s for t in r['tiles'] if t['id']=='1:day/1,1' for s in t['sources'] if s['mode']=='mask')['held']=True
        failcase('inconsistent_qualification_flags','source mode/qualification flags mismatch',mut_report=badbasis)
        def transparent_mask(r):
            donor=next(s for t in r['tiles'] if t['id']=='1:day/1,1' for s in t['sources'] if s['mode']=='mask');v=donor['mask'];m=bytearray(zlib.decompress(base64.b64decode(v[2:])) if v.startswith('z:') else base64.b64decode(v));m[1]|=4;donor['mask']=base64.b64encode(m).decode()
        failcase('mask_marks_transparent','eligibility mask marks transparent pixel',mut_report=transparent_mask)
        def mt(root):q=root/'Triggers_A/overworld/day/1,1.png';s=q.stat();os.utime(q,ns=(s.st_atime_ns,s.st_mtime_ns+5_000_000_000))
        failcase('source_mtime_mismatch','snapshot mtime mismatch',mut_before=mt)
        def src_changed(root):q=root/'Triggers_A/overworld/day/1,1.png';q.write_bytes(recolor(1,0,(4,5,6,255))(q.read_bytes()))
        failcase('source_snapshot_hash_mismatch','snapshot SHA-256 mismatch',mut_before=src_changed)
        failcase('missing_zip','missing or extra ZIP',omit_zip=True)
        failcase('unplanned_zip_entry','unexpected/duplicate ZIP entry',mut_zip=lambda z,_:z.writestr('extra.txt',b'x'))
        failcase('duplicate_zip_entry','unexpected/duplicate ZIP entry',mut_zip=lambda z,o:z.writestr(o.namelist()[0],o.read(o.namelist()[0])))
        failcase('zip_traversal','unsafe path',mut_zip=lambda z,_:z.writestr('../escape.png',b'x'))
        failcase('bad_job_id','ZIP sequence mismatch',mut_report=lambda r:r.update(job='20000101_0000_abcd'))
        def change_nbt(data):
            # Replace only the visible name of one existing point; valid NBT with same string length.
            pattern=b'\x08\x00\x04name\x00\x06source';assert pattern in data
            return data.replace(pattern,b'\x08\x00\x04name\x00\x06change',1)
        failcase('valid_nbt_original_point_changed','waypoint output mismatch',mut_member=(wp,change_nbt,True))
        def group_change(data):
            pattern=b'\x08\x00\x04guid\x00\x06normal';assert pattern in data
            return data.replace(pattern,b'\x08\x00\x04guid\x00\x06xxxxxx',1)
        failcase('valid_nbt_group_changed','waypoint output mismatch',mut_member=(wp,group_change,True))
        failcase('invalid_nbt_rehashed','invalid NBT root',mut_member=(wp,lambda data:b'bad data',True))
        def unplanned(root):q=root/'Triggers_F2/overworld/day/1,1.png';q.write_bytes(b'changed')
        failcase('unplanned_applied_file_changed','unplanned file changed',mut_applied=unplanned)
        def wrong_applied(root):q=root/focus;q.write_bytes(recolor(0,0,(1,2,3,255))(q.read_bytes()))
        failcase('applied_target_mismatch','snapshot SHA-256 mismatch',mut_applied=wrong_applied)
        failcase('omitted_unknown_folder','declared folder coverage',mut_report=lambda r:r.update(unknown=[]))
        def deferred(r):next(s for s in r['unresolved'] if s['floor']==1)['next'].append('Triggers_C')
        failcase('deferred_target_in_output','output in ineligible/deferred folder',mut_report=deferred)
        failcase('duplicate_json_key','JSON key: duplicate',raw_report='{"schema":"x","schema":"y"}')
        failcase('false_qualification','unsupported report schema',mut_report=lambda r:r.update(qualification='independent'))
        # v15.1.0 (GPT merge review): a square that does not match the site's map (excl) is left alone in every layer. The
        # verifier takes the whole square from unresolved[floor].excl (folder + square), not from one image's source rows
        import re as _re; PV='v'+_re.search(r'const JMFIX=\{VERSION:"([^"]+)"',open(Path(__file__).resolve().parents[1]/'src'/'index.html',encoding='utf-8').read()).group(1)   # v15.1.1: the page's own version
        check(base['producer']==PV and PV in ('v15.1.0','v15.1.1') and all(isinstance(s.get('excl'),list) for s in base['unresolved']),'v15.1.0/v15.1.1 report declares excl per floor (producer = the page VERSION)',base['producer'])
        def excl_add(r,folder,coord,fl):next(s for s in r['unresolved'] if s['floor']==fl)['excl'].append(dict(folder=folder,coord=coord,med=40.0,n=64))
        pngs=[o for o in base['outputs'] if o['kind']=='png']
        sq=lambda key:key.split('/',1)[1]
        tile_of={t['id']:t for t in base['tiles']}
        new=next(o for o in pngs if o['before'] is None and o['path'].split('/',1)[0] not in [x['folder'] for x in tile_of[o['tile']]['sources']])
        ntgt,ncoord,nfl=new['path'].split('/',1)[0],sq(new['tile'].split(':',1)[1]),new['floor']
        failcase('excl_square_new_layer_output',"output into a square that does not match the site's map",mut_report=lambda r:excl_add(r,ntgt,ncoord,nfl))
        out_sq={(o['floor'],o['path'].split('/',1)[0],sq(o['tile'].split(':',1)[1])) for o in pngs}
        row=next((t,x) for t in base['tiles'] for x in t['sources'] if (t['floor'],x['folder'],sq(t['key'])) not in out_sq)
        rt,rx=row
        failcase('excl_declared_but_row_flag_false','excl flag differs from the declared squares',mut_report=lambda r:excl_add(r,rx['folder'],sq(rt['key']),rt['floor']))
        def flag_only(r):next(x for t in r['tiles'] if t['id']==rt['id'] for x in t['sources'] if x['folder']==rx['folder'])['excl']=True
        failcase('excl_row_flag_without_declaration','excl flag differs from the declared squares',mut_report=flag_only)
        fl1=base['unresolved'][0]['floor'];f1=base['unresolved'][0]['folders'][0]
        failcase('excl_unknown_folder','unknown excl folder',mut_report=lambda r:excl_add(r,'Triggers_nobody','77,77',fl1))
        def dup(r):excl_add(r,f1,'77,77',fl1);excl_add(r,f1,'77,77',fl1)
        failcase('excl_duplicate_entry','duplicate excl entry',mut_report=dup)
        failcase('excl_bad_square','invalid excl square',mut_report=lambda r:excl_add(r,f1,'day/77,77',fl1))
        cr=copy.deepcopy(base);excl_add(cr,f1,'77,77',fl1);cp=work/'excl-control.json';cp.write_text(json.dumps(cr),encoding='utf-8')
        check(not any(f'/{"77,77"}.png' in o['path'] for o in pngs) and verify(cp,before,zips)['status']=='CONTENT_PASS','excl control: a declared square with no output and no source copy passes')
        # Validate real compression, legacy raw compatibility and bounded decompression against malformed streams.
        donor=next(s for t in base['tiles'] for s in t['sources'] if s['mode']=='mask');v=donor['mask'];raw=zlib.decompress(base64.b64decode(v[2:]))
        check(v.startswith('z:') and len(raw)==32768 and (mask(v)==mask(base64.b64encode(raw).decode())).all(),'deflate roundtrip matches raw bits')
        def legacy(r):
            r.update(schema='jm-fix-audit/1',producer='v15.0.5')
            for t in r['tiles']:
                for s in t['sources']:
                    if s.get('mask','').startswith('z:'):s['mask']=base64.b64encode(zlib.decompress(base64.b64decode(s['mask'][2:]))).decode()
        lr=copy.deepcopy(base);legacy(lr);lp=work/'legacy.json';lp.write_text(json.dumps(lr),encoding='utf-8');check(verify(lp,before,zips)['status']=='CONTENT_PASS','legacy raw report compatibility')
        def setmask(r,v):next(s for t in r['tiles'] for s in t['sources'] if s['mode']=='mask')['mask']=v
        for name,stream in [('truncated',zlib.compress(raw)[:-1]),('trailing',zlib.compress(raw)+b'x'),('expansion',zlib.compress(b'\xff'*32769)),('short',zlib.compress(b'\xff'*32767)),('concatenated',zlib.compress(raw)+zlib.compress(raw))]:
            failcase('compressed_'+name,'eligibility mask',mut_report=lambda r,stream=stream:setmask(r,'z:'+base64.b64encode(stream).decode()))
        failcase('legacy_compressed_rejected','eligibility mask',mut_report=lambda r:r.update(schema='jm-fix-audit/1',producer='v15.0.5'))
        def oversize_nbt(root):
            q=root/'Triggers_A/waypoints/WaypointData.dat';q.write_bytes(b'x'*(MAX_NBT+1))
        failcase('oversize_nbt_source_changed','snapshot SHA-256 mismatch',mut_before=oversize_nbt)
        # The engine excludes invalid/oversize NBT donors. An unchanged excluded source
        # larger than 4 MiB is hash-bound, not parsed and not a spurious batch failure.
        bigsnap=work/'big_snapshot';shutil.copytree(before,bigsnap)
        badp=bigsnap/'Triggers_E/waypoints/WaypointData.dat';mt=badp.stat().st_mtime_ns
        badp.write_bytes(b'x'*(MAX_NBT+1));os.utime(badp,ns=(mt,mt))
        br=copy.deepcopy(base);next(s for w in br['waypoints'] for s in w['sources'] if s['folder']=='Triggers_E')['sha256']=digest(badp.read_bytes())
        bp=work/'oversize-excluded.json';bp.write_text(json.dumps(br),encoding='utf-8')
        check(verify(bp,bigsnap,zips)['status']=='CONTENT_PASS','oversize NBT donor excluded without parsing, matching engine')
        badp.write_bytes(b'y'*(MAX_NBT+1));os.utime(badp,ns=(mt,mt))
        try: verify(bp,bigsnap,zips)
        except AuditError as e:check('snapshot SHA-256 mismatch' in str(e),'oversize excluded source still hash-bound',str(e))
        else:check(False,'oversize excluded source still hash-bound')
        # A genuinely valid >32 MiB report: 80 output tiles, ten independently
        # declared mask sources per tile, real PNG bytes and a real ZIP.
        large=work/'large';large.mkdir();lsnap=large/'before';lsnap.mkdir()
        donor_names=[f'Triggers_D{i:02d}' for i in range(10)];target='Triggers_T';names=donor_names+[target]
        bits=random.Random(101).randbytes(32768);encoded=base64.b64encode(bits).decode()
        active=np.unpackbits(np.frombuffer(bits,dtype=np.uint8),bitorder='little').astype(bool);added=int(active.sum())
        def png_bytes(array):
            out=io.BytesIO();Image.fromarray(array.reshape(512,512,4)).save(out,format='PNG');return out.getvalue()
        rgba=np.zeros((262144,4),dtype=np.uint8);rgba[:]=[100,20,130,255];source_png=png_bytes(rgba)
        rgba[~active]=0;output_png=png_bytes(rgba);source_hash=digest(source_png);output_hash=digest(output_png)
        timestamp=1790000000000
        def save_large(rel,data):
            q=lsnap/rel;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(data);os.utime(q,ns=(timestamp*1000000,timestamp*1000000))
        save_large(f'{target}/overworld/day/-1,0.png',source_png)
        job='20261129_0000_abcd';zipname=f'jm_fix_{job}_1of1.zip';lzip=large/zipname;tiles=[];outputs=[]
        with zipfile.ZipFile(lzip,'w',compression=zipfile.ZIP_STORED) as zz:
            for i in range(80):
                key=f'day/{i},0';tid='1:'+key;sources=[]
                for label in donor_names:
                    save_large(f'{label}/overworld/{key}.png',source_png)
                    sources.append(dict(folder=label,mtime=timestamp,sha256=source_hash,mode='mask',shown=False,site=False,held=False,given=True,mask=encoded))
                tiles.append(dict(id=tid,floor=1,key=key,sources=sources))
                name=f'{target}/overworld/{key}.png';zz.writestr(name,output_png)
                outputs.append(dict(path=name,zip=zipname,floor=1,sha256=output_hash,before=None,kind='png',tile=tid,added=added,conflict=0,chosen=[[donor_names[-1],added]]))
        lr={'schema':'jm-fix-audit/2','producer':'v15.0.6','qualification':'engine-declared','job':job,'folders':[{'floor':1,'names':names}],'unknown':[],'unresolved':[dict(floor=1,folders=names,next=[],big=[],n=80,wp=0,wpf=0,conflict=0)],'tiles':tiles,'waypoints':[],'outputs':outputs}
        lp=large/'large.json';lp.write_text(json.dumps(lr,separators=(',',':')),encoding='utf-8')
        large_result=verify(lp,lsnap,[lzip]);check(lp.stat().st_size>32*1048576 and large_result['status']=='CONTENT_PASS' and large_result['files']==80,'valid >32 MiB report independently verifies all 80 PNG outputs',json.dumps({'bytes':lp.stat().st_size,'mask_rows':800,'files':large_result['files'],'zip_bytes':lzip.stat().st_size,'status':large_result['status']}))
        check(initial==all_hashes(before),'original snapshot bytes and mtimes unchanged')
    print(f'TOTAL {ok}/{ok+failed} PASS; {failed} FAIL',flush=True);return 1 if failed else 0

if __name__=='__main__':sys.exit(main())
