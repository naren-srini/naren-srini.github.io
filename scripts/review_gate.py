"""Source-bound independent review gate. Missing/stale approval blocks publication."""
from pathlib import Path
import hashlib,json,sys
ROOT=Path(__file__).resolve().parents[1]
def fingerprint(root=ROOT):
    root=Path(root);files=[]
    for directory in ['src','public','scripts','tests','docs','.github/workflows','.impeccable/surfaces']:
        files.extend(p for p in (root/directory).rglob('*') if p.is_file() and '__pycache__' not in p.parts and not p.suffix=='.pyc' and not any(part in ['pagefind','_pagefind'] for part in p.relative_to(root).parts))
    files.extend(p for p in root.iterdir() if p.is_file() and (p.name in ['QUALITY.md','README.md','DESIGN.md','PRODUCT.md','CONTENT_PROVENANCE.md','.gitignore','package.json','pnpm-lock.yaml','pnpm-workspace.yaml','tsconfig.json','astro-paper.config.ts','copy-pagefind.mjs'] or p.name.startswith(('astro.config.','eslint.config.'))))
    hashes={p.relative_to(root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(set(files))}
    digest=hashlib.sha256(json.dumps(hashes,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    return {'sha256':digest,'files':hashes}
def verify_review(approval,candidate_hash):
    errors=[]
    if not isinstance(approval,dict):return ['Missing independent review approval object']
    if approval.get('schema')!=1:errors.append('Unknown approval schema')
    if approval.get('approved') is not True:errors.append('Independent reviewer has not approved this candidate')
    if approval.get('candidate_sha256')!=candidate_hash:errors.append('Review is stale or belongs to different source')
    if not isinstance(approval.get('reviewer'),str) or not approval['reviewer'].strip():errors.append('Named independent reviewer required')
    coverage=approval.get('reviewed')
    if not isinstance(coverage,list) or set(coverage)!=set(['source','editorial','visual','test-quality']):errors.append('Whole-candidate source/editorial/visual/test-quality review required')
    if approval.get('open_blockers')!=[]:errors.append('Unresolved blockers or missing blocker declaration')
    return errors
if __name__=='__main__':
    source=fingerprint();path=ROOT/'.release-review.json'
    try:approval=json.loads(path.read_text())
    except (OSError,ValueError):approval=None
    errors=verify_review(approval,source['sha256'])
    print(json.dumps({'candidate_sha256':source['sha256'],'approved':not errors,'errors':errors,
        'limits':['Trusted maintainer supplies the independent approval; reviewer identity is not cryptographically authenticated.','No historical narrow review is accepted as whole-candidate approval.']},indent=2))
    sys.exit(bool(errors))
