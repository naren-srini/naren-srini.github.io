"""Audit all generated HTML, local destinations and assets. No network calls."""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote,urljoin,urlsplit
import json,os,re,sys
ORIGIN='https://naren-srini.github.io'
# Explicit public legacy alias, not permission for arbitrary canonical drift.
CANONICAL_ALIASES={'/story/':'/about/'}
class Document(HTMLParser):
    def __init__(self,text):
        super().__init__(convert_charrefs=True)
        self.ids=[];self.references=[];self.title=False;self.title_depth=0;self.description=False;self.canonical=None;self.refresh=None
        self.h1=0;self.main=0;self.main_depth=0
        self.feed(text)
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if attrs.get('id'):self.ids.append(attrs['id'])
        if tag=='main':self.main+=1;self.main_depth+=1
        if tag=='h1' and self.main_depth:self.h1+=1
        if tag=='title':self.title_depth+=1
        if tag=='meta' and attrs.get('name')=='description':self.description=bool(attrs.get('content','').strip())
        if tag=='link' and attrs.get('rel')=='canonical':self.canonical=attrs.get('href')
        if tag=='meta' and attrs.get('http-equiv','').lower()=='refresh':
            match=re.search(r'url\s*=\s*(.+)',attrs.get('content',''),re.I)
            if match:self.refresh=match.group(1).strip(' \"\'')
        for key in ['href','src','poster']:
            if key in attrs:self.references.append((tag,key,attrs[key]))
        if 'srcset' in attrs:
            for item in attrs['srcset'].split(','):
                if item.strip():self.references.append((tag,'srcset',item.strip().split()[0]))
    def handle_endtag(self,tag):
        if tag=='main':self.main_depth=max(0,self.main_depth-1)
        if tag=='title':self.title_depth=max(0,self.title_depth-1)
    def handle_data(self,data):
        if self.title_depth and data.strip():self.title=True
def route_of(file,root):
    relative=file.relative_to(root).as_posix()
    return '/'+relative[:-10] if relative.endswith('index.html') else '/'+relative

def inventory(root):
    root=Path(root).resolve()
    return {route_of(file,root):Document(file.read_text()) for file in sorted(root.rglob('*.html'))}
def audit(root):
    root=Path(root).resolve();documents=inventory(root);problems=[]
    if not documents:return ['No built HTML documents found']
    for route,doc in documents.items():
        duplicates=[key for key,count in Counter(doc.ids).items() if count>1]
        if duplicates:problems.append(f'{route}: duplicate IDs {duplicates}')
        if not doc.refresh:
            if doc.main!=1 or doc.h1!=1:problems.append(f'{route}: expected one main and one main H1; got {doc.main}/{doc.h1}')
            if not doc.title or not doc.description:problems.append(f'{route}: missing title/description')
            if not doc.canonical or urlsplit(doc.canonical).netloc!='naren-srini.github.io' or unquote(urlsplit(doc.canonical).path)!=CANONICAL_ALIASES.get(route,route):
                problems.append(f'{route}: wrong/missing canonical {doc.canonical}')
        references=doc.references+([('meta','refresh',doc.refresh)] if doc.refresh else [])
        for tag,key,raw in references:
            compact=re.sub(r'[\x00-\x20]','',raw)
            if re.match(r'(?i)(javascript|vbscript|data):',compact):
                problems.append(f'{route}: unsafe {tag}/{key} {raw}');continue
            parsed=urlsplit(urljoin(ORIGIN+route,raw))
            if parsed.scheme not in ['http','https','mailto','tel']:
                problems.append(f'{route}: unsupported scheme {raw}');continue
            if parsed.netloc and parsed.netloc!='naren-srini.github.io' or parsed.scheme in ['mailto','tel']:continue
            target=unquote(parsed.path)
            disk=(root/target.lstrip('/')).resolve()
            if not disk.is_relative_to(root):problems.append(f'{route}: out-of-root destination {raw}');continue
            if not disk.is_file() and not (disk/'index.html').is_file():problems.append(f'{route}: missing target {raw}');continue
            if parsed.fragment:
                destination=target if target in documents else target.rstrip('/')+'/'
                seen=set()
                while destination in documents and documents[destination].refresh:
                    if destination in seen:break
                    seen.add(destination)
                    destination=urlsplit(urljoin(ORIGIN+destination,documents[destination].refresh)).path
                if destination not in documents or unquote(parsed.fragment) not in documents[destination].ids:
                    problems.append(f'{route}: missing fragment {raw}')
    return sorted(set(problems))
if __name__=='__main__':
    root=Path(sys.argv[1] if len(sys.argv)>1 else 'dist')
    docs=inventory(root);errors=audit(root)
    output={'html_documents':len(docs),'link_and_asset_occurrences':sum(len(d.references) for d in docs.values()),'errors':errors,
            'routes':list(docs),'limits':['No external HTTP availability or browser behavior claims.']}
    path=Path(os.environ.get('PORTFOLIO_ARTIFACTS','artifacts'))/'site-inventory.json';path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(output,indent=2)+'\n')
    print(json.dumps(output,indent=2));sys.exit(bool(errors))
