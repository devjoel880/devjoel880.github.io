{
const $=(s,r=document)=>r.querySelector(s), $$=(s,r=document)=>[...r.querySelectorAll(s)];
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
const morph=f=>document.startViewTransition&&!calm?document.startViewTransition(f):f();

// theme
const root=document.documentElement;
$('#theme').onclick=()=>{
  const dark=root.dataset.theme?root.dataset.theme==='dark':matchMedia('(prefers-color-scheme:dark)').matches;
  const next=dark?'light':'dark';
  morph(()=>{root.dataset.theme=next});
  try{localStorage.setItem('theme',next)}catch{}
};

// hero trace
const trace=$('.trace');
if(trace){
  const [off,on]=$$('.switch button',trace), steps=$$('.steps li',trace), sums=$$('.sum',trace);
  const show=rules=>{
    off.setAttribute('aria-pressed',!rules);on.setAttribute('aria-pressed',rules);
    trace.classList.toggle('on',rules);
    for(const s of steps){
      const e=$('.ev',s);
      s.classList.toggle('miss',!rules&&!e.dataset.before);
      e.textContent=rules?e.dataset.after:e.dataset.before||'Nothing recorded';
    }
    sums[0].hidden=rules;sums[1].hidden=!rules;
    trace.classList.remove('play');void trace.offsetWidth;trace.classList.add('play');
  };
  off.onclick=()=>show(false);on.onclick=()=>show(true);
}

// project filter
const grid=$('#projects');
for(const b of $$('.filters button'))b.onclick=()=>morph(()=>{
  for(const x of $$('.filters button'))x.setAttribute('aria-pressed',x===b);
  grid.classList.toggle('filtered',!!b.value);
  for(const c of grid.children)c.hidden=!!b.value&&c.dataset.group!==b.value;
});

// posts: copy buttons, image zoom, current section
for(const pre of $$('.prose pre')){
  const box=document.createElement('div'),b=document.createElement('button');
  box.className='code';b.type='button';b.textContent='Copy';
  pre.replaceWith(box);box.append(pre,b);
  b.onclick=async()=>{
    try{await navigator.clipboard.writeText(pre.textContent);b.textContent='Copied'}catch{b.textContent='Copy failed'}
    setTimeout(()=>b.textContent='Copy',1600);
  };
}
const shots=$$('.prose figure img');
if(shots.length){
  const d=document.createElement('dialog'),big=document.createElement('img');
  d.setAttribute('aria-label','Enlarged image');d.tabIndex=-1;
  d.append(big);document.body.append(d);d.onclick=()=>d.close();
  for(const i of shots){
    const b=document.createElement('button');
    b.type='button';b.className='zoom';b.setAttribute('aria-label','Enlarge: '+i.alt);
    i.replaceWith(b);b.append(i);
    b.onclick=()=>{big.src=i.src;big.alt=i.alt;d.showModal()};
  }
}
const toc=$$('.toc a');
if(toc.length){
  const heads=toc.map(a=>document.getElementById(a.hash.slice(1)));
  const mark=()=>{
    let n=-1;heads.forEach((h,i)=>{if(h.getBoundingClientRect().top<160)n=i});
    toc.forEach((a,i)=>i===n?a.setAttribute('aria-current','true'):a.removeAttribute('aria-current'));
  };
  addEventListener('scroll',mark,{passive:true});mark();
}
}
