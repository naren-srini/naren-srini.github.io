"""Validate built local links and fragments without contacting external sites."""
import json
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlparse

root=Path(__file__).resolve().parents[1]
dist=(root/'dist').resolve()
origin='http://portfolio.local'

class Document(HTMLParser):
    def __init__(self,text):
        super().__init__()
        self.ids=set()
        self.links=[]
        self.feed(text)
    def handle_starttag(self,tag,attrs):
        values=dict(attrs)
        if values.get('id'):self.ids.add(values['id'])
        if tag=='a' and values.get('name'):self.ids.add(values['name'])
        if tag=='a' and values.get('href'):self.links.append(values['href'])

def route(file):
    relative=file.relative_to(dist)
    if relative.as_posix()=='index.html':return '/'
    if relative.name=='index.html':return '/'+relative.parent.as_posix()+'/'
    return '/'+relative.as_posix()

documents={route(file):Document(file.read_text()) for file in dist.rglob('*.html')}
assert documents, 'Build the site before checking links.'
broken=[]
checked=set()
for source,document in documents.items():
    for href in document.links:
        parsed=urlparse(urljoin(origin+source,href))
        if parsed.scheme not in ['http','https'] or parsed.netloc!='portfolio.local':continue
        target=unquote(parsed.path)
        fragment=unquote(parsed.fragment)
        checked.add((target,fragment))
        target_file=(dist/target.lstrip('/')).resolve()
        if not target_file.is_relative_to(dist):
            broken.append({'source':source,'href':href,'reason':'Local target escapes dist'})
        elif target not in documents:
            if not target_file.is_file():broken.append({'source':source,'href':href,'reason':'Missing local target'})
        elif fragment and fragment not in documents[target].ids:
            broken.append({'source':source,'href':href,'reason':'Missing fragment'})
result={'html_pages':len(documents),'distinct_local_targets':len(checked),'broken':broken}
print(json.dumps(result,indent=2))
raise SystemExit(bool(broken))
