"""Build a synthetic-only pinned image; exercise real local MCP and receipt CLI."""
import hashlib,json,os,subprocess,tempfile
from pathlib import Path
from closecheck import RULES,review
from test_closecheck import journal
ROOT=Path(__file__).resolve().parent
BIN=ROOT/'node_modules/.bin'
def call(cmd, args, home, check=True):
    return subprocess.run([str(BIN/cmd),*map(str,args)],cwd=ROOT,env={'PATH':os.environ['PATH'],'HOME':str(home)},capture_output=True,text=True,check=check,timeout=30)
def dump(p,x): p.write_text(json.dumps(x,indent=2)+'\n')
def cli_json(cmd,args,home): return json.loads(call(cmd,args,home).stdout)
def evidence_ok(bundle, expected, object_id):
    r=bundle['receipt']; plan=r['queryResult']['plan']['textQuery']
    return (r['query']==f'"Rule CL-{expected}"' and r['hitCount']==1
      and plan['terms']==[{'text':f'rule cl-{expected.lower()}','phrase':True}]
      and r['authorization']['decision']=='allow' and
      [h['objectId'] for h in r['authorization']['allowedHits']]==[object_id]
      and [h['objectId'] for h in r['returned']]==[object_id])
def main():
    import argparse
    ap=argparse.ArgumentParser(); ap.add_argument('--out',default='demo-evidence')
    out=Path(ap.parse_args().out).resolve()
    out.mkdir(parents=True,exist_ok=False)
    with tempfile.TemporaryDirectory(prefix='closecheck-',dir=ROOT) as tmp:
        t=Path(tmp); home=t/'home';home.mkdir();empty=t/'empty';empty.mkdir()
        box=t/'box.json'
        call('knolo-box',['init','--config',box,'--skills',ROOT/'rules','--managed-skills',empty,'--root',home,'--agent','closecheck'],home)
        call('knolo-box',['build','--config',box],home)
        report=cli_json('knolo-box',['export','--config',box,'--out',out,'--license','Apache-2.0'],home)
        assert report['ok'] and not report['findings'] and [x['scope'] for x in report['images']]==['skills']
        img=out/'skills.v5'; pin=report['images'][0]
        assert hashlib.sha256(img.read_bytes()).hexdigest()==pin['sha256']
        # Do not save internal host paths in exported report.
        pin.pop('path',None);dump(out/'export-report.json',report)
        boxcfg=json.loads(box.read_text());orig=Path(boxcfg['output'])
        cfg=json.loads((orig/'knolo-mcp-shared.json').read_text())
        cfg.pop('grokHome',None);cfg['auditDir']=str(t/'audit')
        for m in cfg['mounts']:
            m['path']=str(img)
            for k in ('sourceRoots','sourceDigest','builtAt'):m.pop(k,None)
        mount=t/'mount.json';dump(mount,cfg)
        proc=subprocess.Popen([str(BIN/'knolo-mcp'),'--config',str(mount)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,env={'PATH':os.environ['PATH'],'HOME':str(home)})
        def request(i,m,p):
            x={'jsonrpc':'2.0','method':m,'params':p}
            if i is not None:x['id']=i
            proc.stdin.write(json.dumps(x)+'\n');proc.stdin.flush()
            if i is not None:
                r=json.loads(proc.stdout.readline())
                assert r['id']==i and 'error' not in r,r
                return r['result']
        verified={}; objects={}
        try:
            request(1,'initialize',{'protocolVersion':'2024-11-05','capabilities':{},'clientInfo':{'name':'CloseCheck','version':'0.1.0'}})
            request(None,'notifications/initialized',{})
            for i,rule in enumerate(RULES,2):
                res=request(i,'tools/call',{'name':'knolo_search','arguments':{'query':f'"Rule CL-{rule}"'}})['structuredContent']
                assert len(res['hits'])==1 and len(res['receipts'])==1
                hit=res['hits'][0]; rec=res['receipts'][0]
                src=(ROOT/'rules'/f'close-{rule.lower()}'/'SKILL.md').read_text().split(f'# CL-{rule}',1)[1].strip()
                assert hit['match']=='all' and src in hit['excerpt'] and f'source: rules/close-{rule.lower()}/SKILL.md' in hit['excerpt']
                assert hit['stateRoot']==pin['stateRoot'] and hit['imageId']=='skills'
                rp=out/f'{rule.lower()}.receipt.json'
                call('knolo',['receipt','export',rec['receiptId'],'--config',mount,'--out',rp,'--redact'],home)
                v=cli_json('knolo',['receipt','verify',rp,'--pack',img],home)
                c=cli_json('knolo',['receipt','cite',rp,'--pack',img],home)
                assert v['ok'] and v['decision']=='allow' and v['integrity']=='record-and-replay' and v['redactedCaller']
                assert c['bundleSha256']=='sha256-'+hashlib.sha256(rp.read_bytes()).hexdigest()
                b=json.loads(rp.read_text());assert evidence_ok(b,rule,hit['objectId'])
                verified[rule]={'verify':v,'cite':c,'retrieved':hit['excerpt']}
                objects[rule]=hit['objectId']
        finally:
            proc.terminate();proc.wait(timeout=5)
        # An authentic receipt for another rule is insufficient. Check all ordered mismatches.
        wrong=0
        for expected in RULES:
            for actual in RULES:
                if actual!=expected:
                    assert not evidence_ok(json.loads((out/f'{actual.lower()}.receipt.json').read_text()),expected,objects[expected])
                    wrong+=1
        bad=t/'altered.v5';z=bytearray(img.read_bytes());z[-1]^=1;bad.write_bytes(z)
        for op in ('verify','cite'):
            assert call('knolo',['receipt',op,out/'entity.receipt.json','--pack',bad],home,check=False).returncode!=0
        fixtures=[journal('J1'),journal('J2',values=(100,-99)),journal('J3',values=(99,-100)),journal('J4','DUP'),journal('J5','DUP'),journal('J6',day='2026-12-01'),journal('J7',currency='EUR')]
        decisions=review(fixtures,'DEMO-A','USD','2026-11-01','2026-11-30',verified)
        assert [r['status'] for r in decisions]==['ADMIT']+['HOLD']*6
        assert sum(j['net'] for j in decisions)==0 # globally net zero masks J2/J3 failures
        dump(out/'synthetic-fixtures.json',fixtures)
        dump(out/'results.json',{'pin':pin,'verified':verified,'decisions':decisions,'negative_controls':{'cross_rule_mismatches':wrong,'altered_image_rejected':2},'scope':'Synthetic-only internal policy. Receipt proves retrieval integrity, not financial truth.'})
        print(json.dumps({'pin':pin,'rules_verified_and_cited':len(verified),'wrong_rule_rejected':wrong,'tampered_image_rejected':2,'admitted':1,'held':6},indent=2))
if __name__=='__main__':main()
