/* v2 · Tava (coș) — nucleul mic, inline. Tot ce e greu (fereastra Tava, checkout, notificări) stă în tava.js, încărcat leneș
   (la prima interacțiune sau la 5 s după load, în idle) ca să nu atingă prima zonă (LCP). Fără server: datele stau în localStorage. */
(function(){
'use strict';
var CFG=window.SNAQ_CFG||{items:[]};
var $=function(s,r){return (r||document).querySelector(s)};
var $$=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))};
var rmq=window.matchMedia?window.matchMedia('(prefers-reduced-motion: reduce)'):{matches:false};
var byId={}; CFG.items.forEach(function(it){byId[it.id]=it});
var KEY='snaq.tava.v1', LAST='snaq.last.v1';

/* ---------- stocare (try/catch: merge și fără localStorage) ---------- */
var mem={};
function rd(k){try{var v=window.localStorage.getItem(k);return v?JSON.parse(v):null}catch(e){return mem[k]||null}}
function wr(k,v){try{window.localStorage.setItem(k,JSON.stringify(v))}catch(e){mem[k]=v}}
function del(k){try{window.localStorage.removeItem(k)}catch(e){}delete mem[k]}

var cart={};
function loadCart(){
  cart={}; var s=rd(KEY); if(!s||typeof s!=='object') return;
  Object.keys(s).forEach(function(id){var q=parseInt(s[id],10); if(byId[id]&&q>0) cart[id]=Math.min(q,99)});
}
function saveCart(){ if(Object.keys(cart).length) wr(KEY,cart); else del(KEY) }
loadCart();

/* ---------- formatare ---------- */
function fmt(n){n=Math.round(n*100)/100; return n%1===0?String(n):n.toFixed(2).replace('.',',')}
function count(){return Object.keys(cart).reduce(function(a,id){return a+cart[id]},0)}
function total(){return Object.keys(cart).reduce(function(a,id){return a+cart[id]*byId[id].price},0)}
function lines(){ /* în ordinea meniului */
  return CFG.items.filter(function(it){return cart[it.id]}).map(function(it){return {id:it.id,name:it.name,cat:it.cat,price:it.price,qty:cart[it.id],line:it.price*cart[it.id],thumb:it.thumb||''}});
}
function plural(n){return n===1?'1 produs':n+' produse'}

var subs=[];
function emit(info){ subs.forEach(function(f){try{f(info||{})}catch(e){console.warn(e)}}) }

/* ---------- elemente ---------- */
var bar=$('#tbar'), barBtn=$('.tbar__open',bar), barN=$('[data-bar-n]',bar), barT=$('[data-bar-t]',bar), barIco=$('.tbar__ico',bar);
var dock=$('#dock'), live=$('#tava-live'), hero=$('#hero'), cta=$('[data-add-active]');
var PL='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M12 5v14M5 12h14"/></svg>', MI='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M5 12h14"/></svg>';
$$('.madd').forEach(function(w){ /* stepperul se construiește aici (nu în HTML): -1,5 KB x 41 produse mai puțin în pagină */
  var n=w.getAttribute('data-n').replace(/&/g,'&amp;'), d=document.createElement('div'); d.className='stp'; d.setAttribute('role','group'); d.setAttribute('aria-label','Cantitate, '+n); d.hidden=true;
  d.innerHTML='<button type="button" data-d="-1" aria-label="Scoate unul: '+n+'">'+MI+'</button><output aria-live="polite">1</output><button type="button" data-d="1" aria-label="Adaugă încă unul: '+n+'">'+PL+'</button>';
  w.appendChild(d);
});
var disp={n:count(),t:total()};
var tw=null, flights=[], lastAnn=0;

function renderBar(n,t,exact){
  barN.textContent=n===1?'1 produs':n+' produse';
  barT.textContent=exact?fmt(t):String(Math.round(t));
}
function showBar(on){
  var was=bar.classList.contains('is-shown');
  bar.classList.toggle('is-shown',on);
  bar.setAttribute('aria-hidden',on?'false':'true');
  if(on) bar.removeAttribute('inert'); else bar.setAttribute('inert','');
  document.documentElement.classList.toggle('has-tava',on);
  return was!==on;
}
function announce(msg){ if(!live) return; live.textContent=''; setTimeout(function(){live.textContent=msg},30) }

/* numărul și totalul se derulează (count-up) */
function rollBar(){
  var n=count(), t=total();
  if(tw){tw.kill();tw=null}
  if(!window.gsap||rmq.matches||!showBarWas){disp.n=n;disp.t=t;renderBar(n,t,true);return}
  tw=gsap.to(disp,{n:n,t:t,duration:.24,ease:'power2.out',overwrite:true,
    onUpdate:function(){renderBar(Math.round(disp.n),disp.t,false)},
    onComplete:function(){tw=null;disp.n=n;disp.t=t;renderBar(n,t,true)}});
}
var showBarWas=true;
function bounce(){
  if(rmq.matches||!window.gsap){ if(window.gsap) gsap.fromTo(bar,{opacity:.6},{opacity:1,duration:.2}); return }
  gsap.killTweensOf(barBtn);
  gsap.fromTo(barBtn,{scale:1},{scale:1.035,duration:.08,ease:'power2.out',yoyo:true,repeat:1,onComplete:function(){gsap.set(barBtn,{clearProps:'transform'})}});
}

/* ---------- sincronizare UI ---------- */
function syncMenu(){
  $$('.madd').forEach(function(w){
    var id=w.getAttribute('data-id'), q=cart[id]||0, plus=$('.madd__plus',w), stp=$('.stp',w), o=$('output',w);
    var inCart=q>0, had=w.classList.contains('is-in');
    w.classList.toggle('is-in',inCart);
    plus.hidden=inCart; stp.hidden=!inCart; if(o) o.textContent=q;
    if(inCart!==had){
      var act=document.activeElement;
      if(inCart&&act===plus) $('[data-d="1"]',stp).focus({preventScroll:true});
      else if(!inCart&&stp.contains(act)) plus.focus({preventScroll:true});
    }
  });
}
function syncCta(){
  if(!cta||!hero) return;
  var i=window.SNAQHero?window.SNAQHero.active:0, p=$$('.prod',hero)[i]; if(!p) return;
  var it=byId[p.getAttribute('data-slug')]; if(!it) return;
  $('[data-cta-price]',cta).textContent=fmt(it.price);
}
function syncReorder(){
  var box=$('#reorder'); if(!box) return;
  var l=rd(LAST), show=false;
  if(l&&l.items&&l.items.length&&!count()){
    var parts=l.items.filter(function(x){return byId[x.id]}).map(function(x){return x.qty+' × '+byId[x.id].name});
    if(parts.length){ $('[data-reorder-list]',box).textContent=parts.join(', '); show=true }
  }
  box.hidden=!show;
}
function sync(info){
  var n=count(), on=n>0;
  barBtn.setAttribute('aria-label','Vezi tava: '+plural(n)+', '+fmt(total())+' lei');
  var changed=showBar(on);
  if(dock) dock.classList.toggle('tava-on',on);
  syncMenu(); syncReorder();
  if(!info||!info.fly) rollBar();
}

/* ---------- zborul miniaturii spre bară ---------- */
var logoSrc=($('.top__logo img')||{}).src||'';
function fly(from,id,fresh,done){
  var bt=barIco.getBoundingClientRect();
  if(rmq.matches||!window.gsap||!from||!bt.width){done();return}
  var fr=from.getBoundingClientRect(), it=byId[id]||{};
  var S=56, sx=fr.left+fr.width/2-S/2, sy=fr.top+fr.height/2-S/2, tx=bt.left+bt.width/2-S/2, ty=bt.top+bt.height/2-S/2;
  if(fresh){ /* bara încă urcă: ținta e poziția ei finală */ var gap=parseFloat(getComputedStyle(bar).bottom)||0; ty=window.innerHeight-gap-barBtn.offsetHeight/2-S/2 }
  var im=document.createElement('img'); im.alt=''; im.src=it.thumb||logoSrc; im.className='tfly'; im.width=S; im.height=S;
  document.body.appendChild(im);
  gsap.set(im,{x:sx,y:sy,scale:1,opacity:1});
  var peak=Math.min(sy,ty)-70;
  var tl=gsap.timeline({onComplete:function(){im.remove();flights=flights.filter(function(f){return f!==tl});done()}});
  tl.to(im,{x:tx,duration:.36,ease:'sine.inOut'},0)
    .to(im,{y:peak,duration:.13,ease:'power2.out'},0)
    .to(im,{y:ty,duration:.23,ease:'power2.in'},.13)
    .to(im,{scale:.42,duration:.36,ease:'power1.in'},0)
    .to(im,{opacity:0,duration:.06},.3);
  flights.push(tl);
}
function finishFlights(){ flights.slice().forEach(function(f){f.progress(1)}) }

/* ---------- API ---------- */
function add(id,n,from){
  if(!byId[id]) return;
  finishFlights(); /* întreruptibil: zborul anterior se termină pe loc */
  n=n||1;
  var wasEmpty=count()===0;
  cart[id]=Math.min(99,(cart[id]||0)+n); saveCart();
  var it=byId[id];
  announce('Am adăugat '+it.name+' în tavă. '+plural(count())+', '+fmt(total())+' lei.');
  showBarWas=!wasEmpty;
  sync({fly:true});
  if(wasEmpty){disp.n=count();disp.t=total();renderBar(disp.n,disp.t,true)}
  fly(from,id,wasEmpty,function(){ rollBar(); bounce(); });
  emit({type:'add',id:id});
}
function setQty(id,q){
  if(!byId[id]) return;
  q=Math.max(0,Math.min(99,q|0));
  if(q) cart[id]=q; else delete cart[id];
  saveCart(); showBarWas=true; sync(); emit({type:'qty',id:id});
}
function clear(){cart={};saveCart();sync();emit({type:'clear'})}
function addMany(arr,from){
  finishFlights(); var first=count()===0;
  arr.forEach(function(x){ if(byId[x.id]) cart[x.id]=Math.min(99,(cart[x.id]||0)+(x.qty||1)) });
  saveCart(); showBarWas=!first; sync({fly:true});
  disp.n=count();disp.t=total();renderBar(disp.n,disp.t,true); bounce();
  announce('Am pus în tavă: '+plural(count())+', '+fmt(total())+' lei.'); emit({type:'many'});
}

/* ---------- încărcare leneșă a modulului ---------- */
var modP=null;
function loadModule(){
  if(window.SNAQCheckout) return Promise.resolve(window.SNAQCheckout);
  if(modP) return modP;
  modP=new Promise(function(res,rej){
    var s=document.createElement('script'); s.src='./tava.js'; s.async=true;
    s.onload=function(){window.SNAQCheckout?res(window.SNAQCheckout):rej(new Error('tava.js'))};
    s.onerror=function(){modP=null;rej(new Error('tava.js'))};
    document.head.appendChild(s);
  });
  return modP;
}
function openTava(opener){
  return loadModule().then(function(m){m.open(opener||document.activeElement)}).catch(function(){announce('Nu am putut deschide tava. Verifică conexiunea și încearcă din nou.')});
}
var warmed=false;
function warm(){ if(warmed) return; warmed=true; var f=window.requestIdleCallback||function(c){return setTimeout(c,200)}; f(function(){loadModule().catch(function(){})},{timeout:3000}) }
['pointerdown','keydown','touchstart','scroll'].forEach(function(ev){window.addEventListener(ev,warm,{once:true,passive:true})});
window.addEventListener('load',function(){setTimeout(warm,5000)});

/* ---------- PWA: instalare + service worker ---------- */
var ua=navigator.userAgent||'';
var App={
  standalone:(window.matchMedia&&window.matchMedia('(display-mode: standalone)').matches)||navigator.standalone===true,
  ios:/iPad|iPhone|iPod/.test(ua)||(navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1),
  bip:null, reg:null,
  canInstall:function(){return !App.standalone&&!!App.bip},
  needsIosHint:function(){return !App.standalone&&App.ios},
  install:function(){
    if(!App.bip) return Promise.resolve('none');
    var e=App.bip; App.bip=null; syncApp();
    try{ e.prompt(); return e.userChoice.then(function(c){return c.outcome}) }catch(x){return Promise.resolve('none')}
  }
};
window.addEventListener('beforeinstallprompt',function(e){e.preventDefault();App.bip=e;syncApp();emit({type:'app'})});
window.addEventListener('appinstalled',function(){App.bip=null;App.standalone=true;syncApp();emit({type:'app'})});
var SHARE='<svg class="shareico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 15V4M8.5 7.5L12 4l3.5 3.5"/><path d="M7 11H6a1 1 0 0 0-1 1v7a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1v-7a1 1 0 0 0-1-1h-1"/></svg>';
App.shareIcon=SHARE;
function syncApp(){
  $$('[data-app-row]').forEach(function(r){
    var b=$('[data-app-install]',r), h=$('[data-app-ios]',r);
    var show=App.canInstall()||App.needsIosHint();
    r.hidden=!show;
    if(b) b.hidden=!App.canInstall();
    if(h) h.hidden=!(App.needsIosHint()&&!App.canInstall());
  });
}
if('serviceWorker' in navigator&&/^https?:$/.test(location.protocol)){
  window.addEventListener('load',function(){
    navigator.serviceWorker.register('./sw.js').then(function(r){App.reg=r}).catch(function(e){console.warn('sw',e&&e.message)});
  });
}

/* ---------- evenimente ---------- */
document.addEventListener('click',function(e){
  var t=e.target; if(!t.closest) return;
  var b;
  if((b=t.closest('.madd__plus'))){ add(b.closest('.madd').getAttribute('data-id'),1,b); return }
  if((b=t.closest('.madd .stp [data-d]'))){ var id=b.closest('.madd').getAttribute('data-id'); setQty(id,(cart[id]||0)+parseInt(b.getAttribute('data-d'),10)); return }
  if((b=t.closest('[data-add-active]'))){
    var i=window.SNAQHero?window.SNAQHero.active:0, p=$$('.prod',hero)[i]; if(!p) return;
    add(p.getAttribute('data-slug'),1,$('.prod__hero',p)||b); return
  }
  if(t.closest('[data-tava-open]')){ openTava(t.closest('[data-tava-open]')); return }
  if((b=t.closest('[data-reorder]'))){ var l=rd(LAST); if(l&&l.items) addMany(l.items,b); return }
  if((b=t.closest('[data-app-install]'))){ App.install(); return }
});
if(hero) hero.addEventListener('hero:change',syncCta);
window.addEventListener('storage',function(e){ if(e.key===KEY||e.key===LAST){loadCart();sync()} });

window.SNAQTava={cfg:CFG,byId:byId,fmt:fmt,plural:plural,count:count,total:total,lines:lines,add:add,setQty:setQty,clear:clear,addMany:addMany,
  qty:function(id){return cart[id]||0},on:function(f){subs.push(f)},announce:announce,app:App,syncApp:syncApp,open:openTava,loadModule:loadModule,
  reduce:function(){return rmq.matches},rd:rd,wr:wr,del:del,LAST:LAST,syncReorder:syncReorder,logo:logoSrc};

/* start */
showBarWas=false;
renderBar(count(),total(),true);
sync(); syncCta(); syncApp();
})();

/* ---------- sectiunea Aplicatia: notificari care sosesc pe telefon + instalare ---------- */
(function(){
  var sec=document.getElementById('aplicatie'); if(!sec) return;
  var stack=sec.querySelector('[data-nstack]'), hint=sec.querySelector('[data-appx-hint]'), btn=sec.querySelector('[data-appx-install]');
  var MSG=[
    ['acum','Ofertă doar azi','O prinzi doar în locație, pe Strada Jiului 5.'],
    ['acum','Comanda ta e gata','Te așteptăm pe Strada Jiului 5.'],
    ['acum','Burgerul lunii a intrat în meniu','Îl afli primul. Deschide să-l vezi.'],
    ['acum','Ofertă nouă la SNAQ','Valabilă în locație. Deschide să vezi ce am pregătit.']
  ];
  var reduce=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function card(m,pos){
    var d=document.createElement('div'); d.className='ntf'; d.setAttribute('data-pos',pos);
    var img=document.createElement('img'); img.src='icons/icon-192.png'; img.alt=''; img.width=34; img.height=34; img.decoding='async';
    var w=document.createElement('div'), h=document.createElement('p'), t=document.createElement('span'), b=document.createElement('p');
    h.className='ntf__h'; var tt=document.createElement('b'); tt.textContent=m[1]; h.appendChild(tt); t.textContent=m[0]; h.appendChild(t); b.className='ntf__b'; b.textContent=m[2];
    h.style.margin='0'; w.appendChild(h); w.appendChild(b); d.appendChild(img); d.appendChild(w); return d;
  }
  var i=0, timer=null, started=false;
  function push(){
    var cards=[].slice.call(stack.children);
    cards.forEach(function(c){ var p=c.getAttribute('data-pos'); var n=p==='0'?'1':'2'; c.setAttribute('data-pos',n); if(n==='2') setTimeout(function(){ if(c.parentNode) c.parentNode.removeChild(c) },700); else { var s=c.querySelector('.ntf__h span'); if(s) s.textContent='5 min'; } });
    var c=card(MSG[i%MSG.length],reduce?'0':'in'); i++; stack.insertBefore(c,stack.firstChild);
    if(!reduce){ void c.offsetWidth; c.setAttribute('data-pos','0'); sec.classList.remove('is-ring'); void sec.offsetWidth; sec.classList.add('is-ring'); }
  }
  function start(){
    if(started) return; started=true; sec.classList.add('is-in');
    if(reduce){ push(); push(); return }
    setTimeout(push,900); setTimeout(push,2300);
    timer=setInterval(function(){ if(!document.hidden&&vis) push() },4200);
  }
  var vis=false;
  if('IntersectionObserver' in window){
    new IntersectionObserver(function(es){ es.forEach(function(e){ vis=e.isIntersecting; if(vis) start() }) },{threshold:.25}).observe(sec);
  } else { vis=true; start() }
  function app(){ return (window.SNAQTava&&window.SNAQTava.app)||null }
  function sync(){ var A=app(); if(A&&A.standalone){ btn.hidden=true; hint.textContent='Aplicația e instalată pe acest telefon.' } }
  btn.addEventListener('click',function(){
    var A=app();
    if(A&&A.canInstall()){ A.install().then(function(o){ if(o==='accepted') hint.textContent='Gata. Găsești SNAQ pe ecranul principal.' }); return }
    if(A&&A.ios){ hint.innerHTML='Apasă '+(A.shareIcon||'')+' <b>Partajează</b>, apoi <b>«Adaugă pe ecranul principal»</b>.'; return }
    hint.textContent='Deschide meniul browserului și alege «Instalează aplicația» sau «Adaugă pe ecranul principal».';
  });
  sync(); window.addEventListener('appinstalled',sync);
  /* ora si data reale pe ecranul de blocare */
  var Z=['duminică','luni','marți','miercuri','joi','vineri','sâmbătă'], L=['ianuarie','februarie','martie','aprilie','mai','iunie','iulie','august','septembrie','octombrie','noiembrie','decembrie'];
  function clock(){ var d=new Date(), t=('0'+d.getHours()).slice(-2)+':'+('0'+d.getMinutes()).slice(-2);
    [].forEach.call(sec.querySelectorAll('[data-ptime],[data-ptime-s]'),function(e){e.textContent=t});
    var e=sec.querySelector('[data-pdate]'); if(e) e.textContent=Z[d.getDay()]+', '+d.getDate()+' '+L[d.getMonth()]; }
  clock(); setInterval(clock,20000);
})();

/* ---------- „Cum se face un smash": widget care ruleaza singur cat e in ecran; apasarea unui pas il arata ---------- */
(function(){
  var sec=document.getElementById('cum'); if(!sec||!sec.classList.contains('cumx')) return;
  var steps=[].slice.call(sec.querySelectorAll('.cumx__step')); if(!steps.length) return;
  var reduce=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var DUR=[2600,2800,2800,4600], cur=0, timer=null, doneT=null, vis=false, holdUntil=0;
  function show(n){
    cur=n; clearTimeout(doneT); sec.classList.remove('is-done');
    sec.setAttribute('data-step',String(n+1)); sec.style.setProperty('--dur',DUR[n]+'ms');
    steps.forEach(function(s,i){ s.classList.toggle('is-on',i===n); var b=s.querySelector('.cumx__btn'); if(b) b.setAttribute('aria-current',i===n?'step':'false') });
    if(n===3) doneT=setTimeout(function(){ sec.classList.add('is-done') },reduce?0:1050);
  }
  function next(){
    clearTimeout(timer); if(!vis||reduce) return;
    var wait=Math.max(DUR[cur],holdUntil-Date.now());
    timer=setTimeout(function(){
      if(cur===3){ sec.classList.add('is-reset'); setTimeout(function(){ show(0); sec.classList.remove('is-reset'); next() },340) }
      else { show(cur+1); next() }
    },wait);
  }
  function play(){ if(reduce) return; sec.classList.add('is-playing'); next() }
  function stop(){ clearTimeout(timer); sec.classList.remove('is-playing') }
  steps.forEach(function(s,i){ var b=s.querySelector('.cumx__btn'); if(b) b.addEventListener('click',function(){ stop(); show(i); holdUntil=Date.now()+7000; if(vis&&!reduce){ timer=setTimeout(function(){ holdUntil=0; play() },7000) } }) });
  if(reduce||!('IntersectionObserver' in window)){ show(3); return }
  show(0);
  new IntersectionObserver(function(es){ es.forEach(function(e){ var v=e.isIntersecting&&e.intersectionRatio>=.35; if(v===vis) return; vis=v; if(vis){ show(0); play() } else stop() }) },{threshold:[0,.35,.6]}).observe(sec.querySelector('.cumx__stage'));
  document.addEventListener('visibilitychange',function(){ if(document.hidden) stop(); else if(vis) play() });
})();
