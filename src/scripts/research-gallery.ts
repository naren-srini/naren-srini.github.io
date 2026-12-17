// Real graphics are always visible. Animate once on entry, never gate them behind a control.
const reduced = matchMedia('(prefers-reduced-motion: reduce)');
const figures = [...document.querySelectorAll<HTMLElement>('[data-gallery-art]')];
const seen = new WeakSet<HTMLElement>();
const active = new Map<HTMLElement, ReturnType<typeof setTimeout>>();
function settle(figure: HTMLElement) {
 const timer=active.get(figure);if(timer)clearTimeout(timer);
 active.delete(figure);figure.classList.remove('is-animating');
 figure.dataset.motionState=reduced.matches?'reduced':'complete';
}
function start(figure: HTMLElement) {
 if(reduced.matches){settle(figure);return;}
 if(document.hidden||seen.has(figure))return;
 seen.add(figure);figure.dataset.motionState='playing';
 figure.classList.add('is-animating');
 active.set(figure,setTimeout(()=>settle(figure),4200));
}
function visible(figure: HTMLElement){const r=figure.getBoundingClientRect();return r.top<innerHeight&&r.bottom>0;}
function sync(){
 for(const figure of figures){
  if(reduced.matches||document.hidden)settle(figure);
  else if(visible(figure))start(figure);
 }
}
for(const figure of figures)figure.dataset.motionState=reduced.matches?'reduced':'ready';
if(typeof IntersectionObserver!=='undefined'){
 const observer=new IntersectionObserver(entries=>{
  for(const entry of entries)if(entry.isIntersecting)start(entry.target as HTMLElement);
 },{threshold:.18});
 for(const figure of figures)observer.observe(figure);
}
void document.fonts.ready.then(sync);
reduced.addEventListener('change',sync);
document.addEventListener('visibilitychange',sync);
// Selected composition-level arrivals; never hide text or animate every paragraph.
const sections=[...document.querySelectorAll<HTMLElement>('.section-heading,.gallery-research,.gallery-perspective,[data-home-reveal]')];
const arrived=new WeakSet<HTMLElement>();
const arrivals=new Map<HTMLElement,Animation>();
function revealSection(section: HTMLElement){
 if(reduced.matches||arrived.has(section)||document.hidden)return;
 arrived.add(section);section.dataset.revealState='revealing';
 const animation=section.animate([{opacity:.55,transform:'translateY(18px)'},{opacity:1,transform:'translateY(0)'}],{duration:720,easing:'cubic-bezier(.16,1,.3,1)'});
 arrivals.set(section,animation);
 animation.onfinish=()=>{arrivals.delete(section);section.dataset.revealState='complete';};
}
for(const section of sections){
 section.dataset.revealState=reduced.matches?'reduced':visible(section)?'complete':'ready';
 if(visible(section))arrived.add(section);
}
if(typeof IntersectionObserver!=='undefined'){
 const observer=new IntersectionObserver(entries=>{
  for(const entry of entries)if(entry.isIntersecting)revealSection(entry.target as HTMLElement);
 },{threshold:.12});
 for(const section of sections)observer.observe(section);
}
function settleArrivals(){
 for(const [section,animation] of arrivals){animation.cancel();section.dataset.revealState=reduced.matches?'reduced':'complete';}
 arrivals.clear();
 if(reduced.matches)for(const section of sections)section.dataset.revealState='reduced';
}
reduced.addEventListener('change',()=>{if(reduced.matches)settleArrivals();});
document.addEventListener('visibilitychange',()=>{if(document.hidden)settleArrivals();});
// Links into native disclosures expose their actual target, including old bookmarks.
function revealFragment(){
 let id: string;try{id=decodeURIComponent(location.hash.slice(1));}catch{return;}
 const target=id && document.getElementById(id);if(!target)return;
 for(let parent=target.parentElement;parent;parent=parent.parentElement){if(parent instanceof HTMLDetailsElement)parent.open=true;}
}
window.addEventListener('hashchange',revealFragment);revealFragment();
