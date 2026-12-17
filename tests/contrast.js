// Visible HTML text on composited solid backgrounds. Not a full WCAG audit.
() => {
 const rgb=s=>{const a=s.match(/[\d.]+/g)?.map(Number);return a?.length>=3?[a[0],a[1],a[2],a[3]??1]:[0,0,0,0]};
 const over=(f,b)=>[...f.slice(0,3).map((v,i)=>v*f[3]+b[i]*(1-f[3])),1];
 const luminance=c=>c.slice(0,3).map(v=>v/255).map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4).reduce((s,v,i)=>s+v*[.2126,.7152,.0722][i],0);
 const issues=[];let checked=0;const walker=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);
 for(let node;node=walker.nextNode();){
  const text=node.textContent.trim(),e=node.parentElement;
  if(!text||!e||e.namespaceURI!=='http://www.w3.org/1999/xhtml'||e.closest('script,style,noscript,[aria-hidden="true"]'))continue;
  if(!e.checkVisibility({checkOpacity:true,checkVisibilityCSS:true}))continue;
  const range=document.createRange();range.selectNodeContents(node);if(![...range.getClientRects()].some(r=>r.width&&r.height))continue;
  const ancestry=[];for(let p=e;p;p=p.parentElement)ancestry.unshift(p);
  let bg=[255,255,255,1],opacity=1,complex=false;
  for(const p of ancestry){const s=getComputedStyle(p);opacity*=Number(s.opacity);const layer=rgb(s.backgroundColor);layer[3]*=opacity;bg=over(layer,bg);if(s.backgroundImage!=='none')complex=true;}
  const s=getComputedStyle(e),fg=rgb(s.color);fg[3]*=opacity;const painted=over(fg,bg),a=luminance(painted),b=luminance(bg),ratio=(Math.max(a,b)+.05)/(Math.min(a,b)+.05);
  const large=parseFloat(s.fontSize)>=24||(parseFloat(s.fontSize)>=18.6667&&Number(s.fontWeight)>=700),floor=large?3:4.5;
  checked++;if(complex||ratio+1e-6<floor)issues.push({text:text.slice(0,100),tag:e.tagName,class:e.className,ratio,floor,complex,foreground:s.color,background:bg});
 }
 return {checked,issues};
}
