import copy,json,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from review_gate import fingerprint,verify_review
CONDITION="github.event_name != 'pull_request' && github.ref == 'refs/heads/main'"
def workflow_errors(config):
    errors=[];jobs=config.get('jobs',{})
    if set(config.get('on',{}))!=set(['pull_request','push','workflow_dispatch']):errors.append('Unexpected or privileged workflow trigger')
    if set(jobs)!=set(['acceptance','review','deploy']):return ['Expected fresh acceptance/review/deploy jobs']
    if set(jobs['deploy'].get('needs',[]))!=set(['acceptance','review']):errors.append('Deployment can bypass acceptance or review')
    if jobs['review'].get('needs')!='acceptance':errors.append('Review is not bound to accepted source')
    if jobs['review'].get('if')!=CONDITION or jobs['deploy'].get('if')!=CONDITION:errors.append('Review/deploy must run only for main, never PRs')
    if config.get('permissions')!={'contents':'read'}:errors.append('Default permissions are not read-only')
    for name,job in jobs.items():
        if job.get('continue-on-error'):errors.append('Job failure bypass')
        for step in job.get('steps',[]):
            if step.get('continue-on-error'):errors.append('Step failure bypass')
            if 'uses' in step:
                import re
                if not re.fullmatch(r'[^@]+@[a-f0-9]{40}',step['uses']):errors.append('Action is not SHA-pinned')
            if 'run' in step and '${{ github.event.' in step['run']:errors.append('Untrusted event interpolation in shell')
    steps=jobs['acceptance']['steps'];runs=[step.get('run','') for step in steps]
    if 'pnpm install --frozen-lockfile --ignore-scripts' not in runs:errors.append('Locked install missing')
    if 'python3 scripts/release_gate.py' not in runs:errors.append('Fresh automated runner missing')
    if 'python3 scripts/review_gate.py' not in [step.get('run') for step in jobs['review']['steps']]:errors.append('Independent review validator missing')
    if 'if' in jobs['acceptance']:errors.append('Acceptance must not be conditional')
    for job,command in [('acceptance','python3 scripts/release_gate.py'),('review','python3 scripts/review_gate.py')]:
        validators=[step for step in jobs[job].get('steps',[]) if step.get('run')==command]
        if len(validators)!=1 or 'if' in validators[0]:errors.append('Required validator must run after successful prerequisites')
    uploads=[step for step in steps if step.get('uses','').split('@')[0]=='actions/upload-pages-artifact']
    if len(uploads)!=1 or uploads[0].get('if')!=CONDITION or uploads[0].get('with',{}).get('path')!='dist':errors.append('Verified Pages upload must be main-only')
    if jobs['deploy'].get('permissions')!={'pages':'write','id-token':'write'}:errors.append('Incorrect deploy permissions')
    return errors
class Gates(unittest.TestCase):
    def approval(self):return {'schema':1,'approved':True,'candidate_sha256':'a'*64,'reviewer':'Synthetic validator calibration fixture','reviewed':['source','editorial','visual','test-quality'],'open_blockers':[]}
    def test_valid_review_shape_passes_validator(self):self.assertEqual(verify_review(self.approval(),'a'*64),[])
    def test_missing_review_is_rejected(self):self.assertTrue(verify_review(None,'a'*64))
    def test_stale_source_review_is_rejected(self):self.assertTrue(verify_review(self.approval(),'b'*64))
    def test_false_or_truthy_nonboolean_approval_is_rejected(self):
        for value in [False,1,'true',None]:
            approval=self.approval();approval['approved']=value;self.assertTrue(verify_review(approval,'a'*64))
    def test_narrow_or_incomplete_review_is_rejected(self):
        approval=self.approval();approval['reviewed']=['source'];self.assertTrue(verify_review(approval,'a'*64))
        approval=self.approval();del approval['open_blockers'];self.assertTrue(verify_review(approval,'a'*64))
    def test_unresolved_blocker_is_rejected(self):
        approval=self.approval();approval['open_blockers']=['Unresolved layout defect'];self.assertTrue(verify_review(approval,'a'*64))
    def test_source_mutation_changes_fingerprint_but_evidence_does_not(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'src').mkdir();file=root/'src/site.astro';file.write_text('Approved source');before=fingerprint(root)
            (root/'artifacts').mkdir();(root/'artifacts/fake-pass.json').write_text('{"passed":true}');self.assertEqual(fingerprint(root)['sha256'],before['sha256'])
            file.write_text('Regressed source');self.assertNotEqual(fingerprint(root)['sha256'],before['sha256'])
    def test_independent_release_inputs_invalidate_approval(self):
        for name in ['astro-paper.config.ts','copy-pagefind.mjs','.github/workflows/portfolio.yml','package.json','pnpm-lock.yaml','pnpm-workspace.yaml','astro.config.ts','tsconfig.json']:
            with self.subTest(input=name),tempfile.TemporaryDirectory() as tmp:
                root=Path(tmp);path=root/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_text('approved bytes')
                before=fingerprint(root);self.assertIn(name,before['files'])
                approval=self.approval();approval['candidate_sha256']=before['sha256']
                self.assertEqual(verify_review(approval,before['sha256']),[])
                path.write_text('mutated bytes');after=fingerprint(root)
                self.assertNotEqual(before['sha256'],after['sha256']);self.assertTrue(verify_review(approval,after['sha256']))
    def test_generated_and_approval_state_do_not_enter_fingerprint(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'package.json').write_text('{}');before=fingerprint(root)
            for name in ['artifacts/pass.json','.release-review.json','.astro/types.d.ts','.astro/content-assets.mjs']:
                path=root/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_text('first');self.assertEqual(fingerprint(root),before)
                path.write_text('second');self.assertEqual(fingerprint(root),before)
    def runner_commands(self,source=None):
        import importlib.util
        from unittest.mock import patch
        from types import SimpleNamespace
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);runner=root/'runner.py';runner.write_text(source or (ROOT/'scripts/release_gate.py').read_text())
            spec=importlib.util.spec_from_file_location('calibrated_release_runner',runner);assert spec and spec.loader
            module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
            commands=[]
            def run(argv,**kwargs):
                commands.append(argv)
                # Exercise the real main runner until standalone types; never build/audit/network.
                return SimpleNamespace(stdout='',stderr='calibration stop at types' if 'tsc' in argv else '',returncode=1 if 'tsc' in argv else 0)
            with patch.object(module,'ROOT',root),patch.object(module,'ARTIFACTS',root/'evidence'),patch.object(module,'fingerprint',return_value={'sha256':'a'*64,'files':{}}),patch.object(module.subprocess,'run',side_effect=run),patch.object(module.os,'chdir'),patch.dict(module.os.environ,{},clear=False):
                self.assertEqual(module.main(),1)
            return commands
    def assert_sync_before_types(self,commands):
        self.assertIn(['pnpm','sync'],commands)
        self.assertLess(commands.index(['pnpm','sync']),commands.index(['pnpm','exec','tsc','--noEmit','-p','tsconfig.json']))
    def test_actual_release_runner_syncs_before_standalone_types(self):
        self.assert_sync_before_types(self.runner_commands())
    def test_runner_sync_guard_rejects_removed_sync(self):
        source=(ROOT/'scripts/release_gate.py').read_text().replace("run('sync',['pnpm','sync']);",'')
        with self.assertRaises(AssertionError):self.assert_sync_before_types(self.runner_commands(source))
    def workflow(self):
        path=ROOT/'.github/workflows/portfolio.yml';self.assertTrue(path.is_file());return json.loads(path.read_text())
    def test_new_workflow_enforces_both_release_dependencies(self):self.assertEqual(workflow_errors(self.workflow()),[])
    def test_workflow_cannot_drop_review_or_acceptance(self):
        for dependency in ['acceptance','review']:
            config=copy.deepcopy(self.workflow());config['jobs']['deploy']['needs'].remove(dependency);self.assertTrue(workflow_errors(config))
    def step(self,config,job,*,name=None,action=None):
        matches=[step for step in config['jobs'][job]['steps'] if (name and step.get('name')==name) or (action and step.get('uses','').split('@')[0]==action)]
        self.assertEqual(len(matches),1);return matches[0]
    def test_workflow_rejects_skipped_acceptance_and_validators(self):
        for target in ['acceptance','gate','review-validator']:
            for condition in ['false','always()','github.event_name == \'pull_request\'']:
                with self.subTest(target=target,condition=condition):
                    config=copy.deepcopy(self.workflow())
                    item=config['jobs']['acceptance'] if target=='acceptance' else self.step(config,'acceptance',name='Run fresh automated gates') if target=='gate' else self.step(config,'review',name='Reject missing, stale or narrow review')
                    item['if']=condition;self.assertTrue(workflow_errors(config))
    def test_workflow_requires_main_only_pages_upload(self):
        for condition in [None,'always()',"github.event_name != 'pull_request'","github.ref == 'refs/heads/main'",'false']:
            with self.subTest(condition=condition):
                config=copy.deepcopy(self.workflow());step=self.step(config,'acceptance',action='actions/upload-pages-artifact')
                if condition is None:step.pop('if')
                else:step['if']=condition
                self.assertTrue(workflow_errors(config))
        config=copy.deepcopy(self.workflow());config['jobs']['acceptance']['steps'].remove(self.step(config,'acceptance',action='actions/upload-pages-artifact'));self.assertTrue(workflow_errors(config))
    def test_workflow_rejects_floating_actions_or_failure_bypass(self):
        config=copy.deepcopy(self.workflow());self.step(config,'acceptance',action='actions/checkout')['uses']='actions/checkout@main';self.assertTrue(workflow_errors(config))
        config=copy.deepcopy(self.workflow());self.step(config,'acceptance',name='Run fresh automated gates')['continue-on-error']=True;self.assertTrue(workflow_errors(config))
    def test_workflow_rejects_privileged_pull_request_target_trigger(self):
        config=copy.deepcopy(self.workflow());config['on']['pull_request_target']={'branches':['main']};self.assertTrue(workflow_errors(config))
    def test_workflow_rejects_deploy_on_pull_requests(self):
        config=copy.deepcopy(self.workflow());config['jobs']['deploy']['if']='always()';self.assertTrue(workflow_errors(config))
