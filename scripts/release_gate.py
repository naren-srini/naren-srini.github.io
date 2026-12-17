"""Run the fresh automated gates, with owned preview and durable test records."""
from pathlib import Path
from contextlib import contextmanager
import json,os,signal,socket,subprocess,sys,time,unittest
from urllib.request import urlopen
from review_gate import fingerprint
ROOT=Path(__file__).resolve().parents[1]
ARTIFACTS=Path(os.environ.get('PORTFOLIO_ARTIFACTS',str(ROOT/'artifacts')));ARTIFACTS.mkdir(parents=True,exist_ok=True)
class RecordedResult(unittest.TextTestResult):
    def startTest(self,test):
        super().startTest(test);self.states[test.id()]={'id':test.id(),'status':'running','start':time.monotonic()}
    def addSuccess(self,test):super().addSuccess(test);self.states[test.id()]['status']='passed'
    def addFailure(self,test,err):super().addFailure(test,err);self.states[test.id()]['status']='failed'
    def addError(self,test,err):super().addError(test,err);self.states[test.id()]['status']='error'
    def addSkip(self,test,reason):super().addSkip(test,reason);self.states[test.id()]['status']='skipped';self.states[test.id()]['reason']=reason
    def addSubTest(self,test,subtest,err):
        super().addSubTest(test,subtest,err)
        if err:self.states[test.id()]['status']='failed'
    def stopTest(self,test):
        state=self.states[test.id()];state['seconds']=time.monotonic()-state.pop('start')
        with (ARTIFACTS/'python-results.jsonl').open('a') as file:file.write(json.dumps(state)+'\n')
        super().stopTest(test)
    def __init__(self,*args,**kwargs):super().__init__(*args,**kwargs);self.states={}
def python_tests():
    sys.path.insert(0,str(ROOT/'tests'));suite=unittest.defaultTestLoader.discover(str(ROOT/'tests'),pattern='test_*.py');expected=suite.countTestCases()
    (ARTIFACTS/'python-results.jsonl').write_text('')
    result=unittest.TextTestRunner(verbosity=2,resultclass=RecordedResult).run(suite)
    assert isinstance(result,RecordedResult)
    completed=list(result.states.values());passed=[s for s in completed if s['status']=='passed']
    summary={'discovered':expected,'executed':result.testsRun,'unique_completed':len(completed),'passed':len(passed),
        'failures':len(result.failures),'errors':len(result.errors),'skipped':len(result.skipped),
        'passed_ids':[s['id'] for s in passed],'failed_ids':[s['id'] for s in completed if s['status']!='passed']}
    summary['success']=bool(expected and result.wasSuccessful() and not result.skipped and len(passed)==expected==result.testsRun==len(completed))
    (ARTIFACTS/'python-summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2));return 0 if summary['success'] else 1
@contextmanager
def preview():
    with socket.socket() as socket_:socket_.bind(('127.0.0.1',0));port=socket_.getsockname()[1]
    url=f'http://127.0.0.1:{port}';log=(ARTIFACTS/'preview.log').open('w')
    process=subprocess.Popen([sys.executable,'scripts/serve_build.py','--port',str(port)],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
    try:
        deadline=time.monotonic()+30
        while time.monotonic()<deadline:
            if process.poll() is not None:raise RuntimeError('Owned production preview exited before readiness')
            try:
                with urlopen(url+'/',timeout=1) as response:
                    if response.status==200:break
            except OSError:time.sleep(.1)
        else:raise RuntimeError('Owned production preview did not become ready')
        yield url
    finally:
        if process.poll() is None:
            os.killpg(process.pid,signal.SIGTERM)
            try:process.wait(timeout=10)
            except subprocess.TimeoutExpired:os.killpg(process.pid,signal.SIGKILL);process.wait()
        log.close()
def main():
    global ARTIFACTS
    from datetime import datetime,timezone
    evidence_root=ARTIFACTS
    ARTIFACTS=evidence_root/datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S.%fZ');ARTIFACTS.mkdir(parents=True)
    os.environ['PORTFOLIO_ARTIFACTS']=str(ARTIFACTS)
    os.chdir(ROOT);candidate=fingerprint();commands=[]
    def run(name,argv,env=None):
        print('\nGATE '+name+': '+json.dumps(argv),flush=True);start=time.monotonic()
        completed=subprocess.run(argv,cwd=ROOT,env=env,capture_output=True,text=True,timeout=600)
        (ARTIFACTS/(name+'.log')).write_text(completed.stdout+completed.stderr)
        print(completed.stdout+completed.stderr,flush=True)
        commands.append({'name':name,'command':argv,'exit_code':completed.returncode,'seconds':time.monotonic()-start})
        if completed.returncode:raise RuntimeError(name+' failed; see artifacts/'+name+'.log')
        return completed.stdout
    success=False;failure=None
    try:
        run('lint',['pnpm','lint']);run('sync',['pnpm','sync']);run('types',['pnpm','exec','tsc','--noEmit','-p','tsconfig.json']);run('build',['pnpm','build'])
        node=run('node',['node','--test','--test-reporter=tap',*map(str,sorted((ROOT/'tests').glob('*.test.mjs')))])
        import re
        counts={}
        for key in ['tests','pass','fail','cancelled','skipped','todo']:
            match=re.search(r'^# '+key+r' (\d+)$',node,re.M)
            if match is None:raise RuntimeError('Missing Node reporter count: '+key)
            counts[key]=int(match.group(1))
        if counts['tests']<=0 or counts['tests']!=counts['pass'] or any(counts[key] for key in ['fail','cancelled','skipped','todo']):raise RuntimeError('Node count/skip invariant failed')
        (ARTIFACTS/'node-summary.json').write_text(json.dumps(counts,indent=2)+'\n')
        run('links',[sys.executable,'scripts/validate_site.py'])
        python=os.environ.get('PORTFOLIO_PYTHON',sys.executable)
        with preview() as url:
            env=dict(os.environ,PORTFOLIO_URL=url,PORTFOLIO_EVIDENCE=str(ARTIFACTS/'browser'))
            run('python',[python,'scripts/release_gate.py','--python-tests'],env)
        run('audit',['pnpm','audit','--json','--audit-level','low','--registry=https://registry.npmjs.org'])
        if fingerprint()['sha256']!=candidate['sha256']:raise RuntimeError('Source changed during gate execution; evidence is stale')
        success=True
    except (RuntimeError,subprocess.TimeoutExpired,OSError) as error:failure=str(error);print(failure,file=sys.stderr)
    report={'schema':1,'automated_passed':success,'candidate_sha256':candidate['sha256'],'source_files':candidate['files'],
            'commands':commands,'failure':failure,'independent_review':'Run python3 scripts/review_gate.py separately; automated green is not release approval.',
            'ci_status':'Not claimed by a local run.'}
    (ARTIFACTS/'acceptance-report.json').write_text(json.dumps(report,indent=2)+'\n')
    (evidence_root/'latest.json').write_text(json.dumps({'report':str(ARTIFACTS/'acceptance-report.json'),'run_directory':str(ARTIFACTS),'automated_passed':success},indent=2)+'\n')
    step_summary=os.environ.get('GITHUB_STEP_SUMMARY')
    if step_summary:
        with open(step_summary,'a') as file:file.write('## Fresh Research Gallery gates\n\nAutomated pass: '+str(success)+'\n\nCandidate: `'+candidate['sha256']+'`\n')
    print(json.dumps({key:value for key,value in report.items() if key not in ['source_files','commands']},indent=2));return 0 if success else 1
if __name__=='__main__':sys.exit(python_tests() if sys.argv[1:]==['--python-tests'] else main())
