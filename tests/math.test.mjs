import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import test from 'node:test';
import katex from 'katex';
const source=readFileSync(new URL('../src/components/InlineMath.astro',import.meta.url),'utf8');
const options={throwOnError:false,trust:false};
test('the actual inline-math component explicitly disables trusted HTML',()=>{
  assert.match(source,/katex\.renderToString\(part\.slice\(1, -1\), \{ throwOnError: false, trust: false \}\)/);
});
test('math renderer rejects executable and data URL attributes',()=>{
  for(const payload of ['\\href{javascript:alert(1)}{x}','\\href{data:text/html,evil}{x}','\\includegraphics{https://example.com/private.png}','\\htmlId{unsafe}{x}','\\htmlClass{unsafe}{x}']){
    const html=katex.renderToString(payload,options);assert.doesNotMatch(html,/<(?:script|iframe|img)\b/i);assert.doesNotMatch(html,/(?:href|src)\s*=\s*["'](?:javascript|data):/i);assert.doesNotMatch(html,/\bid="unsafe"|\bclass="unsafe"/);
  }
});
test('malformed math and HTML-like text cannot inject elements',()=>{
  for(const payload of ['<img src=x onerror=alert(1)>','</span><script>alert(1)</script>','\\unknowncommand{','\\frac{']){
    const html=katex.renderToString(payload,options);assert.doesNotMatch(html,/<(?:script|img|iframe)\b/i);assert.ok(html.includes('katex'));
  }
});
test('valid mathematical expressions still render accessible math',()=>{
  const html=katex.renderToString('F_1=\\frac{2PR}{P+R}',options);assert.match(html,/<math\b/);assert.match(html,/katex-html/);assert.doesNotMatch(html,/katex-error/);
});
