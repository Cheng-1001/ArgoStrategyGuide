"""M07 real Chromium reference-loader fault injection (R01-R10).

Run after src/build.py: python tests/jm_fix_ref_test.py [--repo ROOT] [--baseline-repo CLEAN_V1506]
The browser receives actual repo asset bytes via Playwright routes; selected faults are injected.
No HTTP test-server backlog is changed or used. R11 real S8 network/performance is a separate gate.
"""
import argparse
from collections import Counter
import hashlib
import io
import json
import mimetypes
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import urlsplit, unquote
import zipfile
from PIL import Image
from playwright.sync_api import sync_playwright, Error as PWError

P = argparse.ArgumentParser(description=__doc__)
P.add_argument('--repo', default=str(Path(__file__).resolve().parents[1]))
P.add_argument('--baseline-repo')
ARGS = P.parse_args()
ROOT = Path(ARGS.repo).resolve()
ORIGIN = 'http://127.0.0.1:18707'
REF = re.compile(r'^/tiles/f[123]jm/(?:1/\d+_\d+\.jpg|explored\.png)$')
TILE = '/tiles/f1jm/1/4_4.jpg'
MASK = '/tiles/f2jm/explored.png'
HOLD = '/tiles/f3jm/1/1_1.jpg'
SITE = ((0, 0), (1, -1), (0, 2), (1, 2))
DN = 'Triggers_v15a0001~dn'
T5 = 'Triggers_v15a0005~t5'
MISSING = (0, 0)
WANT = f'{T5}/overworld/day/{MISSING[0]},{MISSING[1]}.png'


def fixture(mp):
    canvas = Image.new('RGB', (1792, 1792))
    for file in sorted((ROOT / 'tiles/f3jm/3').glob('*.jpg')):
        x, y = map(int, file.stem.split('_'))
        with Image.open(file) as im:
            canvas.paste(im, (x*256, y*256))
    result = None
    for f in (DN, T5):
        for x, z in SITE:
            if f == T5 and (x, z) == MISSING:
                continue
            im = canvas.crop((x*512+253, z*512+79, x*512+253+512, z*512+79+512)).convert('RGBA')
            q = mp/f/'overworld/day'/f'{x},{z}.png'
            q.parent.mkdir(parents=True, exist_ok=True)
            im.save(q); os.utime(q, (1790000000,1790000000))
            if f == DN and (x,z)==MISSING:
                result=im.tobytes()
    return result


def snapshot(root):
    return {str(p.relative_to(root)): (hashlib.sha256(p.read_bytes()).hexdigest(), p.stat().st_mtime_ns) for p in root.rglob('*') if p.is_file()}


def image_bytes(fmt, size):
    out=io.BytesIO();Image.new('RGB',size,(30,50,70)).save(out,fmt);return out.getvalue()


class Session:
    def __init__(self, browser, root=ROOT):
        self.root=root; self.ctx=browser.new_context(accept_downloads=True, viewport={'width':1280,'height':900})
        self.pg=self.ctx.new_page();self.errors=[];self.counts=Counter();self.requests=[];self.held=[];self.policy=lambda path,n: 'ok';self.capture=False
        self.pg.on('pageerror',lambda e:self.errors.append(str(e)))
        self.ctx.route('**/*', self.route)
        self.ctx.add_init_script("(()=>{const c=window.__m07Src={},d=Object.getOwnPropertyDescriptor(HTMLImageElement.prototype,'src');Object.defineProperty(HTMLImageElement.prototype,'src',{configurable:true,get(){return d.get.call(this)},set(v){const k=new URL(String(v),location.href).pathname;c[k]=(c[k]||0)+1;d.set.call(this,v)}})})()")
        self.pg.goto(ORIGIN+'/index.html#report',wait_until='load',timeout=60000)
        self.pg.locator('#jmFixDir').wait_for(state='attached',timeout=30000)
        self.pg.evaluate("localStorage.removeItem('jmFixJobs')")
        self.capture=True

    def fulfill(self, route, p):
        path=(self.root/p.lstrip('/')).resolve()
        if not path.is_relative_to(self.root) or not path.is_file():
            route.fulfill(status=404,body='missing');return
        route.fulfill(status=200,path=str(path),content_type=mimetypes.guess_type(path.name)[0] or 'application/octet-stream')

    def route(self, route):
        u=urlsplit(route.request.url)
        if f'{u.scheme}://{u.netloc}'!=ORIGIN:
            route.abort();return
        p=unquote(u.path)
        if self.capture and REF.fullmatch(p) and 'v=' in u.query:
            self.counts[p]+=1;self.requests.append((p,u.query));mode=self.policy(p,self.counts[p])
            if mode=='hold':self.held.append((route,p));return
            if mode=='abort':route.abort('internetdisconnected');return
            if mode=='404':route.fulfill(status=404,body='injected missing');return
            if mode=='corrupt':route.fulfill(status=200,body=b'not an image',content_type='image/jpeg');return
            if mode=='wrong':
                fmt='PNG' if p.endswith('.png') else 'JPEG';route.fulfill(status=200,body=image_bytes(fmt,(7,11)),content_type='image/png' if fmt=='PNG' else 'image/jpeg');return
        self.fulfill(route,p)

    def release(self, abort=False):
        held,self.held=self.held,[]
        for route,p in held:
            try:
                if abort:route.abort()
                else:self.fulfill(route,p)
            except PWError:
                if not abort:raise

    def close(self):
        self.release(abort=True);self.ctx.close()

    def state(self):
        return self.pg.evaluate('()=>({...window.__jmFixState})')

    def terminal(self, timeout=90000):
        self.pg.wait_for_function("window.__jmFixState.tok>0 && !['work','zip'].includes(window.__jmFixState.phase)",timeout=timeout)
        return self.state()

    def start(self, mp):
        self.pg.locator('#jmFixDir').set_input_files(str(mp))

    def fail(self):
        st=self.terminal(); assert st['phase']=='error',st
        assert self.pg.locator('[data-jmrefretry]').count()==1
        assert not self.pg.locator('#jmFixDir').is_disabled()
        assert self.pg.locator('#jmFixDl [data-jmfix],#jmFixDl [data-jmaudit]').count()==0
        assert self.pg.evaluate('window.__jmFix===null')
        assert self.pg.evaluate("JSON.parse(localStorage.getItem('jmFixJobs')||'[]').length") == 0
        assert '讀不到網站的地圖資料' in self.pg.locator('#jmFixOut').inner_text()
        assert not self.errors,self.errors
        return st

    def download(self, dest):
        st=self.terminal(); assert st['phase']=='ready',st
        j=self.pg.evaluate('window.__jmFix');assert j['result']=='zips' and j['names']==[WANT],j
        assert j['audit']['available'] is True,j
        dest.mkdir(parents=True,exist_ok=True);zs=[];files={}
        for i in range(self.pg.locator('#jmFixDl [data-jmfix]').count()):
            with self.pg.expect_download(timeout=120000) as d:
                self.pg.locator(f'#jmFixDl [data-jmfix="{i}"]').click()
            p=dest/d.value.suggested_filename;d.value.save_as(p);zs.append(p)
            with zipfile.ZipFile(p) as z:
                for n in z.namelist():
                    assert n not in files and n==WANT,n;files[n]=z.read(n)
        with self.pg.expect_download(timeout=120000) as d:self.pg.locator('[data-jmaudit]').click()
        report=dest/d.value.suggested_filename;d.value.save_as(report)
        assert self.state()['phase']=='ready' and not self.errors,self.errors
        return files,report,zs


def verify(mp, files, report, zs, dest):
    cmd=[sys.executable,str(ROOT/'tools/jm_verify_output.py'),'--report',str(report),'--before',str(mp)]
    def run(extra):
        p=subprocess.run(cmd+extra+[str(z) for z in zs],capture_output=True,encoding='utf-8',timeout=180)
        assert p.returncode==0,(p.stdout,p.stderr);r=json.loads(p.stdout);assert r['status']=='CONTENT_PASS' and r['product_pass'] is False,r
        return r
    r=run([]);ap=dest/'applied';shutil.copytree(mp,ap,copy_function=shutil.copy2)
    for name,data in files.items():
        q=ap/name;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(data)
    a=run(['--applied',str(ap)]);assert a['applied_copy_checked'] is True
    return {'files':r['files'],'applied':a['status']}


def out(name, detail):print('ok',name,json.dumps(detail,ensure_ascii=False),flush=True)


with tempfile.TemporaryDirectory(prefix='jm-m07-browser-') as td, sync_playwright() as p:
    temp=Path(td);mp=temp/'mp';wanted=fixture(mp);original=snapshot(mp)
    browser=p.chromium.launch()
    def session(fn, root=ROOT):
        s=Session(browser,root)
        try:return fn(s)
        finally:s.close();assert snapshot(mp)==original,'input snapshot changed'
    try:
        def clean(s):
            s.start(mp);files,rep,zs=s.download(temp/'clean');assert list(files)==[WANT]
            assert Image.open(io.BytesIO(files[WANT])).convert('RGBA').tobytes()==wanted
            assert len(s.counts)==41 and sum(s.counts.values())==41,s.counts
            out('R01 actual PNG, all references',{'assets':41,'sha256':hashlib.sha256(files[WANT]).hexdigest()})
            out('R10 actual report/ZIP and applied',verify(mp,files,rep,zs,temp/'clean'))
            return files
        baseline=session(clean)
        if ARGS.baseline_repo:
            def compare(s):
                s.start(mp);files,_,_=s.download(temp/'baseline');assert files==baseline;out('R01 v15.0.6 payload equivalence',{'files':len(files),'differences':0})
            session(compare,Path(ARGS.baseline_repo).resolve())
        else:print('PENDING R01 external v15.0.6 full comparison (pass --baseline-repo)',flush=True)
        def transient(s):
            s.policy=lambda path,n:'abort' if path==TILE and n==1 else 'ok';s.start(mp);files,rep,zs=s.download(temp/'transient')
            assert files==baseline and s.counts[TILE]==2 and len(s.counts)==41 and sum(s.counts.values())==42,s.counts
            assert any(path==TILE and 'jmretry=' in query for path,query in s.requests)
            out('R02 retry failed tile only, equivalent ZIP',{'attempts':s.counts[TILE],'requests':42})
        session(transient)
        def persistent_retry(s):
            s.policy=lambda path,n:'404' if path==TILE else 'ok';s.start(mp);st=s.fail();assert s.counts[TILE]==3,s.counts
            out('R03 persistent tile blocks repair',{'attempts':3,'state':st['phase']})
            old=s.pg.evaluate("window.__m07Src['/tiles/f1jm/explored.png']||0"); other=s.counts[MASK]; other_src=s.pg.evaluate("window.__m07Src['/tiles/f2jm/explored.png']||0")
            s.pg.evaluate("()=>{window.__m07OldRetry=document.querySelector('[data-jmrefretry]').onclick}")
            s.policy=lambda path,n:'hold' if path==TILE else 'ok'
            s.pg.locator('[data-jmrefretry]').click();s.pg.wait_for_function("window.__jmFixState.phase==='work'")
            assert s.pg.locator('#jmFixDir').is_disabled()
            assert s.pg.evaluate('window.__JMFIXS.start([])') is False
            assert s.pg.evaluate('window.__m07OldRetry()') is False
            # Force Playwright to dispatch through the disabled file control too (M05 code gate).
            s.pg.evaluate("()=>{const input=document.querySelector('#jmFixDir'),dt=new DataTransfer();dt.items.add(new File(['test'],'test.png'));input.files=dt.files;input.dispatchEvent(new Event('change'))}")
            assert s.state()['refused']>=st['refused']+2
            # Held route is delivered while the rest of the page is active.
            for _ in range(200):
                if s.held:break
                s.pg.wait_for_timeout(20)
            assert s.held,'retry request never arrived';s.release();files,rep,zs=s.download(temp/'retry')
            assert files==baseline and s.state()['tok']==st['tok'] and s.pg.evaluate("window.__m07Src['/tiles/f1jm/explored.png']")==old+1
            assert s.counts[MASK]==other and s.pg.evaluate("window.__m07Src['/tiles/f2jm/explored.png']")==other_src,'complete other floor unexpectedly reloaded'
            out('R07/R09 same-session manual retry, no partial cache or duplicate start',{'tok':s.state()['tok'],'refused':s.state()['refused'],'files':len(files)})
        session(persistent_retry)
        def fault(path,mode,name):
            def run(s):
                s.policy=lambda q,n:mode if q==path else 'ok';s.start(mp);s.fail();assert s.counts[path]==3,s.counts;out(name,{'attempts':3,'error':s.state()['error']})
            session(run)
        fault(MASK,'404','R04 explored.png failure')
        fault(TILE,'corrupt','R05 corrupt JPEG')
        fault(TILE,'wrong','R05 wrong JPEG dimensions')
        fault(MASK,'wrong','R05 wrong mask dimensions')
        def disconnected(s):
            s.policy=lambda path,n:'ok' if sum(s.counts.values())<=8 else 'abort';s.start(mp);s.fail();assert sum(s.counts.values())>8;out('R06 connection loss after initial references',{'requests':sum(s.counts.values())})
        session(disconnected)
        def timeout(s):
            s.policy=lambda path,n:'hold' if path==TILE else 'ok';s.start(mp);s.fail();assert s.counts[TILE]==3,s.counts;assert 'timeout' in s.state()['error'];s.release(abort=True);out('R06 actual Chromium stalled request timeout',{'attempts':3})
        session(timeout)
        def versions(s):
            s.policy=lambda path,n:'hold' if path==HOLD else 'ok'
            s.pg.evaluate("()=>{window.__m07Probe='pending';window.__jmRefAll().then(()=>window.__m07Probe='unexpected success',e=>window.__m07Probe=String(e))}")
            old=s.pg.evaluate('async()=>{const r=await window.__jmRef(1);return r.version}')
            s.pg.evaluate("window.SAO_JM['1'].chunks=(window.SAO_JM['1'].chunks||0)+1")
            for _ in range(200):
                if s.held:break
                s.pg.wait_for_timeout(20)
            assert s.held;s.release();s.pg.wait_for_function("window.__m07Probe!=='pending'");assert 'versions changed' in s.pg.evaluate('window.__m07Probe')
            counts=s.counts.copy();s.policy=lambda path,n:'ok'
            new=s.pg.evaluate('async()=>{const r=await window.__jmRefAll();return r.map(x=>x.version)}');assert new[0]!=old
            assert all(s.counts[k]==n+(1 if '/f1jm/' in k else 0) for k,n in counts.items()),(counts,s.counts)
            out('R08 version transition rejects mixed reference set and invalidates old floor cache',{'old':old,'new':new[0]})
        session(versions)
        print('ALL M07 BROWSER CASES PASSED (R11 external real-data gate still required)',flush=True)
    finally:browser.close()
