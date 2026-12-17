/* v2 · club.js — demo de experiență (UI/UX) pentru întâlnirea cu SNAQ:
   Clubul SNAQ (cartonaș cu ștampile puse de presă), contul (intrare cu telefonul), starea comenzii live,
   „Ca data trecută", Burgerul tău, Ziua ta, Adu un prieten, Anul tău SNAQ.
   TOTUL E SIMULAT pe telefonul omului (localStorage). Nu există server, SMS, conturi sau bucătărie conectată. */
(function(){
'use strict';
var $=function(s,r){return (r||document).querySelector(s)}, $$=function(s,r){return [].slice.call((r||document).querySelectorAll(s))};
var KEY='snaq.club.v1', LASTK='snaq.last.v1', TOTAL=8;
var reduce=!!(window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches);
var mem={};
function rd(k){try{var v=localStorage.getItem(k);return v?JSON.parse(v):null}catch(e){return mem[k]||null}}
function wr(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch(e){mem[k]=v}}
var st=rd(KEY)||{};
['user','custom','live'].forEach(function(k){if(st[k]===undefined) st[k]=null});
if(typeof st.stamps!=='number') st.stamps=0; if(!st.history) st.history=[]; if(!st.bday) st.bday=null; if(!st.since) st.since=null;
function save(){wr(KEY,st)}
function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function T(){return window.SNAQTava}
function M(){return window.SNAQModal}
var ASM=window.SNAQ_ASM||{};
var LOGO=(function(){var i=$('.top__logo img');return i?i.src:'icons/icon-192.png'})();
var LUNI=['ianuarie','februarie','martie','aprilie','mai','iunie','iulie','august','septembrie','octombrie','noiembrie','decembrie'];
var ZILE=['duminica','lunea','marțea','miercurea','joia','vinerea','sâmbăta'];
var NAMES={'double-bacon':'Double Bacon','double-el-chapo':'Double El Chapo','italian-beef-roll':'Italian Beef Roll'};
function nameOf(id){var t=T();return (t&&t.byId&&t.byId[id]&&t.byId[id].name)||NAMES[id]||id}
function thumbOf(id){var t=T(),it=t&&t.byId&&t.byId[id];return it&&it.thumb?it.thumb:null}
function money(n){var t=T();return (t?t.fmt(n):String(n))+' lei'}
function wait(ms){return new Promise(function(r){setTimeout(r,ms)})}
var ICO={
  back:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg>',
  x:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>',
  chev:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 6l6 6-6 6"/></svg>'
};

/* ================================================================ cartonașul + presa (foto reală, cu greutate) */
var ROT=[-8,5,-3,9,-6,4,-10,0];
var PRESS_IMG='img/presa.webp', PRESS_AR=469/560, PLATE_Y=.70, WIN_IMG='../img/double-bacon/hero-1000.webp';
function GS(){return reduce?null:(window.gsap||null)}
(function(){ /* textura de cerneală: margini rupte + pori, aplicată static pe amprentă */
  var s=document.createElementNS('http://www.w3.org/2000/svg','svg'); s.setAttribute('width','0'); s.setAttribute('height','0'); s.setAttribute('aria-hidden','true'); s.style.position='absolute';
  s.innerHTML='<filter id="snaq-ink" x="-8%" y="-8%" width="116%" height="116%"><feTurbulence type="fractalNoise" baseFrequency=".75" numOctaves="2" seed="7" result="n"/>'+
    '<feDisplacementMap in="SourceGraphic" in2="n" scale="2.4" xChannelSelector="R" yChannelSelector="G" result="d"/>'+
    '<feTurbulence type="fractalNoise" baseFrequency="1.6" numOctaves="1" seed="11" result="p"/>'+
    '<feColorMatrix in="p" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  -2.4 0 0 0 2.05" result="pm"/>'+
    '<feComposite in="d" in2="pm" operator="in"/></filter>';
  document.body.appendChild(s);
})();
function cardHtml(n,cls){
  var s='';
  for(var i=0;i<TOTAL;i++){
    var last=i===TOTAL-1;
    s+='<li class="sc__s'+(i<n?' is-on':'')+(last?' sc__s--gift':'')+'" style="--r:'+ROT[i]+'deg">'+
       (last?'<img class="sc__gift" src="../img/double-bacon/thumb-128.webp" alt="" width="64" height="64" decoding="async">':'<span class="sc__num">'+(i+1)+'</span>')+
       '<span class="sc__ink">'+(last?'':'<i class="sc__mk"><b>SNAQ</b><small>Nº '+(i+1)+'</small></i>')+'</span><i class="sc__wet"></i></li>';
  }
  return '<div class="sc'+(cls?' '+cls:'')+'" data-sc><div class="sc__top"><span class="sc__brand">SNAQ</span><span class="sc__k">Cartonașul tău</span>'+
    '<span class="sc__c"><b data-sc-n>'+n+'</b> / '+TOTAL+'</span></div>'+
    '<ol class="sc__grid" aria-label="Ștampile: '+n+' din '+TOTAL+'">'+s+'</ol>'+
    '<p class="sc__foot">La a '+TOTAL+'-a ștampilă, burgerul e din partea noastră.</p>'+
    '<span class="sc__fx" aria-hidden="true"></span><i class="sc__shine" aria-hidden="true"></i>'+
    '<span class="sc__pshadow" aria-hidden="true"></span>'+
    '<span class="sc__press" aria-hidden="true"><img src="'+PRESS_IMG+'" alt="" draggable="false" decoding="async"></span></div>';
}
function setCount(sc,n,roll){
  var e=$('[data-sc-n]',sc); if(e){ e.textContent=n; var g=GS(); if(roll&&g) g.fromTo(e,{yPercent:70,opacity:0},{yPercent:0,opacity:1,duration:.42,ease:'back.out(2.4)'}) }
  var gr=$('.sc__grid',sc); if(gr) gr.setAttribute('aria-label','Ștampile: '+n+' din '+TOTAL);
}
function resetCard(sc,n){ $$('.sc__s',sc).forEach(function(s,i){s.classList.toggle('is-on',i<n); var k=$('.sc__ink',s); if(k){k.style.opacity='';k.style.transform=''}}); setCount(sc,n); sc.classList.remove('is-full'); var w=$('.sc__win',sc); if(w) w.remove() }

/* geometria presei pe slotul ales; h = înălțimea (0 = pe hârtie, 1 = plutește deasupra) */
function P(sc){ return sc._p||(sc._p={h:1.8,idx:-1,g:null,el:$('.sc__press',sc),im:$('.sc__press img',sc),sh:$('.sc__pshadow',sc),bob:null}) }
function aim(sc,idx){
  var p=P(sc), slot=$$('.sc__s',sc)[idx]; if(!slot) return null;
  var sr=sc.getBoundingClientRect(), r=slot.getBoundingClientRect(), s=r.width/(sc._sx||1);
  var W=s*1.56, H=W*PRESS_AR, cx=(r.left-sr.left)/(sc._sx||1)+s/2, cy=(r.top-sr.top)/(sc._sx||1)+s/2;
  p.g={s:s,W:W,H:H,cx:cx,cy:cy}; p.idx=idx;
  p.el.style.width=W+'px'; p.el.style.left=(cx-W/2)+'px'; p.el.style.top=(cy-H*PLATE_Y)+'px';
  p.sh.style.width=p.sh.style.height=(s*1.15)+'px'; p.sh.style.left=(cx-s*.575)+'px'; p.sh.style.top=(cy-s*.575)+'px';
  return p;
}
function drawP(sc){
  var p=P(sc), g=p.g; if(!g) return; var h=Math.max(0,p.h);
  p.el.style.transform='translate3d(0,'+(-h*g.H*.62)+'px,0)';
  p.el.style.opacity=Math.max(0,Math.min(1,(1.75-h)*1.6));
  p.sh.style.transform='scale('+(.55+.45*Math.max(0,1-h*.55))+')';
  p.sh.style.opacity=Math.max(0,Math.min(1,.95-h*.5))*(h>1.6?0:1);
}
/* presa intră deasupra slotului și rămâne în aer, gata */
function hover(sc,idx){
  var g=GS(), p=aim(sc,idx); if(!p) return Promise.resolve();
  if(p.bob){p.bob.kill();p.bob=null}
  if(!g){ p.h=1; drawP(sc); return Promise.resolve() }
  g.killTweensOf(p); g.set(p.im,{rotation:-7,transformOrigin:'50% 70%'}); p.h=1.8; drawP(sc);
  return new Promise(function(res){
    var t=g.timeline({onUpdate:function(){drawP(sc)},onComplete:res});
    t.to(p,{h:1,duration:.62,ease:'power3.out',onUpdate:function(){drawP(sc)}},0).to(p.im,{rotation:0,duration:.9,ease:'elastic.out(1,.5)'},0);
  }).then(function(){ idle(sc) });
}
function idle(sc){ var g=GS(), p=P(sc); if(!g||p.bob) return; p.bob=g.to(p,{h:1.1,duration:1.1,ease:'sine.inOut',yoyo:true,repeat:-1,onUpdate:function(){drawP(sc)}}) }
function stopIdle(p){ if(p.bob){p.bob.kill();p.bob=null} }
/* lovitura: presa cade, cartonașul se strivește, cerneala intră în hârtie */
function slam(sc){
  var g=GS(), p=P(sc), idx=p.idx;
  return new Promise(function(res){
    if(!g){ hit(sc,idx); res(); return }
    stopIdle(p); g.killTweensOf(p);
    g.to(p,{h:0,duration:.085,ease:'power4.in',onUpdate:function(){drawP(sc)},onComplete:function(){
      hit(sc,idx);
      g.fromTo(p.im,{scaleY:.93,scaleX:1.04},{scaleY:1,scaleX:1,duration:.5,ease:'elastic.out(1,.35)',transformOrigin:'50% 92%'});
      g.to(p,{h:0,duration:.22,onComplete:function(){
        g.to(p.im,{rotation:5,duration:.55,ease:'power2.in'});
        g.to(p,{h:1.85,duration:.62,ease:'power2.in',onUpdate:function(){drawP(sc)},onComplete:function(){ g.set(p.im,{rotation:0}); res() }});
      }});
    }});
  });
}
function hit(sc,idx){
  var slots=$$('.sc__s',sc), slot=slots[idx]; if(!slot) return;
  slot.classList.add('is-on'); setCount(sc,idx+1,true);
  var full=idx===TOTAL-1; if(full) sc.classList.add('is-full');
  try{ if(navigator.vibrate) navigator.vibrate(full?[18,60,26]:16) }catch(e){}
  var g=GS(); if(!g) return;
  var ink=$('.sc__ink',slot), wet=$('.sc__wet',slot);
  g.fromTo(ink,{scale:1.22,opacity:0,rotation:ROT[idx]-6},{scale:1,opacity:1,rotation:ROT[idx],duration:.34,ease:'power3.out'});
  g.fromTo(wet,{opacity:.95},{opacity:0,duration:2.2,ease:'power1.in',delay:.15});
  g.fromTo(sc,{y:0,rotation:0},{keyframes:[{y:5,rotation:idx%2?.5:-.5,duration:.06,ease:'power2.out'},{y:-1.5,rotation:0,duration:.18,ease:'power2.out'},{y:0,duration:.35,ease:'elastic.out(1,.4)'}]});
  burst(sc,idx);
  if(full) win(sc);
}
function burst(sc,idx){
  var g=GS(), p=P(sc), gg=p.g, fx=$('.sc__fx',sc); if(!g||!gg||!fx) return;
  var ring=document.createElement('i'); ring.className='sc__wave'; ring.style.cssText='left:'+gg.cx+'px;top:'+gg.cy+'px;width:'+gg.s+'px;height:'+gg.s+'px';
  fx.appendChild(ring); g.fromTo(ring,{xPercent:-50,yPercent:-50,scale:.8,opacity:.55},{scale:2.1,opacity:0,duration:.7,ease:'power2.out',onComplete:function(){ring.remove()}});
  for(var i=0;i<11;i++){
    var d=document.createElement('i'); d.className='sc__drop'+(i%3===0?' sc__drop--y':''); var z=2+Math.random()*3.5;
    d.style.cssText='left:'+gg.cx+'px;top:'+gg.cy+'px;width:'+z+'px;height:'+z+'px'; fx.appendChild(d);
    var a=(i/11)*Math.PI*2+Math.random()*.5, r=gg.s*(.55+Math.random()*.45);
    g.fromTo(d,{xPercent:-50,yPercent:-50,x:Math.cos(a)*gg.s*.3,y:Math.sin(a)*gg.s*.3,opacity:1,scale:1},
      {x:Math.cos(a)*r,y:Math.sin(a)*r,duration:.42+Math.random()*.2,ease:'power3.out'});
    g.to(d,{opacity:0,scale:.5,duration:.9,delay:.5+Math.random()*.4,onComplete:(function(el){return function(){el.remove()}})(d)});
  }
}
/* cartonaș plin: lumină peste hârtie, burgerul iese din cartonaș */
function win(sc){
  var g=GS(); if(!g) return;
  var w=document.createElement('div'); w.className='sc__win';
  w.innerHTML='<i class="sc__rays"></i><img src="'+WIN_IMG+'" alt=""><p><b>Cartonaș plin</b>Burgerul următor e din partea noastră.</p>';
  sc.appendChild(w);
  var rays=$('.sc__rays',w), im=$('img',w), tx=$('p',w), sh=$('.sc__shine',sc);
  g.fromTo(sh,{xPercent:-120,opacity:1},{xPercent:120,duration:1,ease:'power2.inOut',delay:.15});
  g.fromTo(w,{opacity:0},{opacity:1,duration:.4,delay:.35});
  g.fromTo(rays,{scale:.2,rotation:0},{scale:1,rotation:40,duration:1.6,ease:'power3.out',delay:.35});
  g.to(rays,{rotation:'+=360',duration:24,ease:'none',repeat:-1,delay:1.9});
  g.fromTo(im,{y:60,scale:.25,rotation:-14,opacity:0},{y:0,scale:1,rotation:0,opacity:1,duration:1.1,ease:'elastic.out(1,.55)',delay:.45});
  g.fromTo(tx,{y:14,opacity:0},{y:0,opacity:1,duration:.5,ease:'power3.out',delay:.85});
}
function unwin(sc){
  var w=$('.sc__win',sc); if(!w) return Promise.resolve(); var g=GS();
  if(!g){w.remove();return Promise.resolve()}
  return new Promise(function(res){ g.to(w,{opacity:0,scale:.96,duration:.35,ease:'power2.in',onComplete:function(){ g.killTweensOf($('.sc__rays',w)); w.remove(); res() }}) });
}
/* API vechi: o ștampilă completă, automată (contul, ceremonia) */
function stamp(sc,idx){
  if(!GS()){ aim(sc,idx); hit(sc,idx); return Promise.resolve() }
  return hover(sc,idx).then(function(){ var p=P(sc); stopIdle(p); return new Promise(function(r){ GS().to(p,{h:.55,duration:.26,ease:'power2.in',onUpdate:function(){drawP(sc)},onComplete:r}) }) })
    .then(function(){ return slam(sc) });
}

/* ================================================================ secțiunea Clubul SNAQ: ții apăsat, presa coboară */
var club=$('#club'), clubSc=null, showN=0, busy=false, HOLDT=.75, hold=null;
function clubCount(){return st.user?st.stamps:showN}
function setHint(t){ var h=club&&$('[data-club-hint]',club); if(h) h.textContent=t }
function leftTxt(n){ return n>=TOTAL?'':'Mai ai '+(TOTAL-n)+(TOTAL-n===1?' ștampilă':' ștampile')+' până la burgerul din partea noastră.' }
function mountClub(){
  if(!club) return;
  var stage=$('[data-club-stage]',club);
  stage.innerHTML=cardHtml(st.user?st.stamps:0,'sc--lg')+
    '<div class="club__acts"><button type="button" class="btn club__hold" data-club-stamp><i class="club__fill" aria-hidden="true"></i><span>Ține apăsat ca să ștampilezi</span></button>'+
    '<span class="club__hint" role="status" aria-live="polite" data-club-hint></span></div>';
  clubSc=$('[data-sc]',stage); showN=st.user?st.stamps:0;
  var btn=$('[data-club-stamp]',stage), fill=$('.club__fill',btn);
  function down(e){
    if(busy||!clubSc) return; if(e&&e.button>0) return;
    if(!GS()){ demoStamp(); return }
    var n=clubCount(); if(n>=TOTAL){ busy=true; unwin(clubSc).then(function(){ resetCard(clubSc,0); setN(0); busy=false; hover(clubSc,0); setHint('Cartonaș nou. Ține apăsat din nou.') }); return }
    var g=GS(), p=P(clubSc); if(p.idx!==n||p.h>1.5){ aim(clubSc,n); p.h=1 }
    stopIdle(p); g.killTweensOf(p); g.killTweensOf(fill);
    hold={fired:false};
    var h0=p.h;
    hold.t=g.to(p,{h:.12,duration:HOLDT*Math.max(.3,h0),ease:'power2.in',onUpdate:function(){drawP(clubSc)},onComplete:function(){ if(hold) hold.fired=true; fire() }});
    g.to(fill,{scaleX:1,duration:HOLDT,ease:'power1.in'});
    btn.classList.add('is-down');
  }
  function up(){
    btn.classList.remove('is-down');
    if(!hold) return; var hd=hold; hold=null; if(hd.fired){ if(!busy&&clubCount()<TOTAL) hover(clubSc,clubCount()); return }
    var g=GS(), p=P(clubSc); hd.t.kill(); g.killTweensOf(fill); g.to(fill,{scaleX:0,duration:.35,ease:'power2.out'});
    g.to(p,{h:1,duration:.7,ease:'elastic.out(1,.4)',onUpdate:function(){drawP(clubSc)},onComplete:function(){idle(clubSc)}});
    setHint('Ține apăsat până jos. Presa trebuie să apese.');
  }
  function fire(){
    busy=true; var g=GS(), n=clubCount();
    slam(clubSc).then(function(){
      n++; setN(n); g.to(fill,{scaleX:0,duration:.3});
      setHint(leftTxt(n)); busy=false;
      if(n<TOTAL) setTimeout(function(){ if(!busy&&!hold) hover(clubSc,n) },n===TOTAL-1?300:250);
    });
  }
  btn.addEventListener('pointerdown',function(e){ e.preventDefault(); down(e) });
  clubSc.addEventListener('pointerdown',function(e){ if(e.pointerType!=='mouse'&&e.isPrimary===false) return; down(e) });
  ['pointerup','pointercancel','pointerleave'].forEach(function(t){ btn.addEventListener(t,up); clubSc.addEventListener(t,up) });
  btn.addEventListener('keydown',function(e){ if((e.key==='Enter'||e.key===' ')&&!e.repeat){ e.preventDefault(); demoStamp() } });
  btn.addEventListener('contextmenu',function(e){e.preventDefault()});
  var io=('IntersectionObserver' in window)?new IntersectionObserver(function(es){
    es.forEach(function(e){ if(e.isIntersecting&&!club._played){ club._played=true; io.disconnect(); intro() } });
  },{threshold:.5}):null;
  if(io) io.observe(clubSc); else intro();
  window.addEventListener('resize',function(){ var p=clubSc&&clubSc._p; if(p&&p.idx>=0&&!busy){ aim(clubSc,p.idx); drawP(clubSc) } });
  syncClubTiles();
}
function setN(n){ if(st.user){st.stamps=n;save()} else showN=n; var b=club&&$('[data-club-stamp] span',club); if(b) b.textContent=n>=TOTAL?'Începe un cartonaș nou':'Ține apăsat ca să ștampilezi' }
function intro(){
  var n0=clubCount();
  if(st.user||!GS()){ if(GS()&&n0<TOTAL) hover(clubSc,n0); setHint(n0?leftTxt(n0):''); return }
  busy=true;
  stamp(clubSc,0).then(function(){return wait(160)}).then(function(){return stamp(clubSc,1)}).then(function(){
    showN=2; busy=false; hover(clubSc,2); setHint('Rândul tău: ține apăsat ca presa să pună a treia.');
  });
}
function demoStamp(){
  if(busy||!clubSc) return; busy=true;
  var n=clubCount();
  var pre=n>=TOTAL?unwin(clubSc).then(function(){ resetCard(clubSc,0); n=0; setN(0) }):Promise.resolve();
  pre.then(function(){ return stamp(clubSc,n) }).then(function(){
    n++; setN(n); busy=false; setHint(leftTxt(n));
    if(n<TOTAL&&GS()) hover(clubSc,n);
  });
}

function syncClubTiles(){
  if(!club) return;
  var b=$('[data-club-cta]',club); if(b) b.textContent=st.user?'Contul tău':'Intră în club';
}

/* ================================================================ contul (fereastră) */
var acc=document.createElement('div');
acc.className='acc'; acc.id='cont'; acc.hidden=true;
acc.setAttribute('role','dialog'); acc.setAttribute('aria-modal','true'); acc.setAttribute('aria-labelledby','acc-title');
acc.innerHTML='<div class="acc__bg" data-close></div><div class="acc__panel">'+
  '<div class="acc__head"><button class="acc__back" type="button" hidden aria-label="Înapoi">'+ICO.back+'</button><h2 id="acc-title" tabindex="-1" data-autofocus>Clubul SNAQ</h2><button class="x acc__x" type="button" data-close aria-label="Închide">'+ICO.x+'</button></div>'+
  '<div class="acc__body"><div class="acc__stage"></div></div><div class="acc__foot"></div></div>';
document.body.appendChild(acc);
var accTitle=$('#acc-title',acc), accStage=$('.acc__stage',acc), accFoot=$('.acc__foot',acc), accBack=$('.acc__back',acc), accBody=$('.acc__body',acc);
var screen='home', backTo=null, form={name:'',tel:''};
var SCREENS={};
function openAcc(to,opener){
  screen=to||(st.user?'home':'login');
  render(0);
  var m=M(); if(m) m.open(acc,opener||document.activeElement);
  setTimeout(function(){try{accTitle.focus({preventScroll:true})}catch(e){}},30);
}
function go(to,dir){screen=to;render(dir||1)}
function render(dir){
  var sc=SCREENS[screen](); accTitle.textContent=sc.title; accBack.hidden=!sc.back; backTo=sc.back||null;
  accStage.innerHTML=sc.html; accFoot.innerHTML=sc.foot||''; accFoot.hidden=!sc.foot;
  accBody.scrollTop=0;
  if(dir&&!reduce&&accStage.animate) accStage.animate([{transform:'translateX('+(dir>0?24:-24)+'px)',opacity:0},{transform:'none',opacity:1}],{duration:280,easing:'cubic-bezier(.2,.8,.2,1)'});
  if(sc.bind) sc.bind(accStage,accFoot);
}
accBack.onclick=function(){ if(backTo) go(backTo,-1) };
function telOk(v){return /^(\+?40|0)7\d{8}$/.test(String(v).replace(/[\s.-]/g,''))}
function initials(n){return (n||'').trim().charAt(0).toUpperCase()||'S'}

SCREENS.login=function(){
  var pend=st.stamps>0&&!st.user;
  return {title:'Intră în club',back:null,
    html:(pend?'<div class="acc__save">'+cardHtml(st.stamps,'sc--sm')+'<p class="acc__lead"><b>Ai deja '+(st.stamps===1?'o ștampilă':st.stamps+' ștampile')+'.</b> Intră ca să le păstrezi.</p></div>'
               :'<div class="acc__intro">'+cardHtml(0,'sc--sm sc--ghost')+'<p class="acc__lead">O ștampilă la fiecare comandă directă. La a '+TOTAL+'-a, burgerul e din partea noastră.</p></div>')+
      '<form class="acc__form" novalidate data-f>'+
      '<label class="fld"><span class="fld__l">Prenume</span><input class="fld__i" name="name" autocomplete="given-name" value="'+esc(form.name)+'" required></label>'+
      '<label class="fld"><span class="fld__l">Telefon</span><input class="fld__i" name="tel" type="tel" inputmode="tel" autocomplete="tel" placeholder="07xx xxx xxx" value="'+esc(form.tel)+'" required><span class="fld__e" data-e></span></label>'+
      '<p class="acc__fine">Fără parolă: îți trimitem un cod prin SMS.</p></form>',
    foot:'<button type="button" class="btn btn--y acc__go" data-go>Trimite codul</button>',
    bind:function(p,f){
      var fm=$('[data-f]',p);
      function sub(){
        var n=fm.name.value.trim(), t=fm.tel.value.trim(), e=$('[data-e]',p); form.name=n; form.tel=t;
        if(!n){fm.name.setAttribute('aria-invalid','true');fm.name.focus();return}
        fm.name.removeAttribute('aria-invalid');
        if(!telOk(t)){fm.tel.setAttribute('aria-invalid','true');e.textContent='Scrie un număr de mobil, de forma 07xx xxx xxx.';fm.tel.focus();return}
        go('code');
      }
      fm.onsubmit=function(ev){ev.preventDefault();sub()};
      $('[data-go]',f).onclick=sub;
    }};
};
SCREENS.code=function(){
  return {title:'Codul din SMS',back:'login',
    html:'<p class="acc__lead">Am trimis un cod de 4 cifre la <b>'+esc(form.tel)+'</b>.</p>'+
      '<label class="otp"><span class="sr-only">Codul de 4 cifre</span><input class="otp__i" data-otp inputmode="numeric" autocomplete="one-time-code" maxlength="4" pattern="[0-9]*">'+
      '<span class="otp__boxes" aria-hidden="true"><i></i><i></i><i></i><i></i></span></label>'+
      '<p class="acc__demo">Demo: nu pleacă niciun SMS. Scrie orice 4 cifre sau <button type="button" class="linkbtn" data-auto>completează automat</button>.</p>',
    foot:'<button type="button" class="btn btn--y acc__go" data-go disabled>Intră</button>',
    bind:function(p,f){
      var i=$('[data-otp]',p), boxes=$$('.otp__boxes i',p), btn=$('[data-go]',f);
      function paint(){ var v=i.value.replace(/\D/g,'').slice(0,4); i.value=v; boxes.forEach(function(b,k){b.textContent=v[k]||'';b.classList.toggle('is-cur',k===v.length)}); btn.disabled=v.length<4; if(v.length===4) setTimeout(login,260) }
      i.oninput=paint; paint(); setTimeout(function(){try{i.focus({preventScroll:true})}catch(e){}},300);
      $('[data-auto]',p).onclick=function(){ var d='2468', k=0; (function t(){ if(k<4){ i.value+=d[k++]; paint(); setTimeout(t,140) } })() };
      btn.onclick=login;
    }};
};
var logged=false;
function login(){
  if(logged||screen!=='code') return; logged=true;
  st.user={name:form.name||'prietene',tel:form.tel}; if(!st.since) st.since=Date.now(); save();
  syncTop(); syncClubTiles();
  if(club&&clubSc){ resetCard(clubSc,st.stamps) }
  go('home'); logged=false;
  var newSc=$('[data-sc]',accStage);
  if(newSc&&st.stamps>0&&!reduce){ /* bun venit: ștampilele aduse „cad" pe cartonaș */
    resetCard(newSc,0); var n=st.stamps;
    (function seq(k){ if(k<n) stamp(newSc,k).then(function(){seq(k+1)}) })(0);
  }
}
SCREENS.home=function(){
  var u=st.user||{name:''}, n=st.stamps, left=TOTAL-n, since=st.since?new Date(st.since):new Date();
  var last=rd(LASTK), lastHtml;
  if(last&&last.items&&last.items.length){
    lastHtml='<div class="ah__last"><ul class="ah__items">'+last.items.map(function(x){var th=thumbOf(x.id);return '<li>'+(th?'<img src="'+th+'" alt="" width="40" height="40">':'<span class="ah__ph" aria-hidden="true"></span>')+'<span>'+x.qty+' × '+esc(nameOf(x.id))+'</span></li>'}).join('')+'</ul>'+
      (last.total?'<p class="ah__tot">'+money(last.total)+'</p>':'')+'<button type="button" class="btn btn--y ah__again" data-again>Pune în tavă</button></div>';
  } else lastHtml='<p class="ah__empty">Prima comandă directă îți aduce prima ștampilă. Data viitoare o refaci de aici, dintr-o atingere.</p>';
  var cu=st.custom&&st.custom.off&&st.custom.off.length?'Double Bacon, '+st.custom.off.map(function(i){return 'fără '+LBL[i].toLowerCase()}).join(', '):'Fără ceapă, fără sos. Îl salvezi o dată.';
  var bd=st.bday?'Pe '+st.bday.d+' '+LUNI[st.bday.m]+'. Te așteaptă un cadou.':'Adaugă data și primești un cadou.';
  return {title:'Contul tău',back:null,
    html:'<div class="ah"><span class="ah__av" aria-hidden="true">'+esc(initials(u.name))+'</span><div><p class="ah__hi">Salut, '+esc(u.name)+'</p><p class="ah__sub">În club din '+LUNI[since.getMonth()]+' '+since.getFullYear()+'</p></div></div>'+
      cardHtml(n)+
      '<p class="ah__left">'+(n>=TOTAL?'<b>Cartonaș plin.</b> Următorul burger e din partea noastră.':'Mai ai <b>'+left+(left===1?' ștampilă':' ștampile')+'</b> până la burgerul din partea noastră.')+'</p>'+
      '<h3 class="ah__h">Ca data trecută</h3>'+lastHtml+
      '<div class="ah__grid">'+
      tile('builder','Burgerul tău',cu)+tile('bday','Ziua ta',bd)+tile('friend','Adu un prieten','Amândoi primiți ceva bun.')+tile('wrap','Anul tău SNAQ','Anul tău, strivit în câteva cifre.')+
      '</div><button type="button" class="linkbtn ah__out" data-out>Ieși din cont</button>'+
      '<p class="acc__demo">Demo: contul, ștampilele și istoricul sunt simulate pe acest telefon. Recompensele se stabilesc cu SNAQ.</p>',
    bind:function(p){
      var a=$('[data-again]',p); if(a) a.onclick=function(){ var l=rd(LASTK); if(!l||!T()) return; T().addMany(l.items,a); closeThen(function(){ var o=$('[data-tava-open]'); if(o) o.click() }) };
      $$('[data-tile]',p).forEach(function(b){ b.onclick=function(){ var k=b.getAttribute('data-tile'); if(k==='wrap') openWrap(b); else go(k) } });
      $('[data-out]',p).onclick=function(){ st.user=null; save(); syncTop(); syncClubTiles(); go('login',-1) };
    }};
};
function tile(k,t,d){return '<button type="button" class="tile" data-tile="'+k+'"><span class="tile__t">'+t+'</span><span class="tile__d">'+esc(d)+'</span><span class="tile__c" aria-hidden="true">'+ICO.chev+'</span></button>'}
function closeThen(fn){ var m=M(); if(m&&m.current) m.close(m.current,{restore:false}); setTimeout(fn,320) }

/* ---------------------------------------------------------------- Burgerul tău */
var LBL=['Chiflă cu unt','Sos Dijon și Spicy','Castraveți murați','Ceapă prăjită','Bacon','Cheddar','Carne Black Angus','Chiflă jos'];
var OPT=[1,2,3,4,5];
SCREENS.builder=function(){
  var A=ASM['double-bacon'], off=(st.custom&&st.custom.off)||[];
  var layers=A?A.layers.map(function(l,i){return '<img class="bb__l" data-i="'+i+'" src="../img/double-bacon/'+l.f+'" alt="" style="left:'+l.l+'%;top:'+l.t+'%;width:'+l.w+'%;z-index:'+(20-i)+'" decoding="async">'}).join(''):'<img class="bb__all" src="../img/double-bacon/hero-600.webp" alt="">';
  var opts=OPT.map(function(i){var on=off.indexOf(i)<0;return '<li><button type="button" class="tg" role="switch" aria-checked="'+on+'" data-o="'+i+'"><span class="tg__l">'+LBL[i]+'</span><span class="tg__s" aria-hidden="true"><i></i></span></button></li>'}).join('');
  return {title:'Burgerul tău',back:'home',
    html:'<p class="acc__lead">Pornești de la <b>Double Bacon</b> și scoți ce nu-ți place. Îl salvezi o dată și apare la fiecare comandă.</p>'+
      '<div class="bb" style="--ar:'+(A?A.ar:1)+'"><span class="bb__glow" aria-hidden="true"></span><div class="bb__box" aria-hidden="true">'+layers+'</div></div>'+
      '<p class="bb__sum" role="status" aria-live="polite" data-sum></p><ul class="tgs">'+opts+'</ul>'+
      '<p class="acc__demo">Doar scoatem ingrediente, fără cost. Extra-urile cu preț se adaugă când avem prețurile SNAQ.</p>',
    foot:'<button type="button" class="btn btn--y acc__go" data-save>Salvează și pune în tavă</button>',
    bind:function(p,f){
      var cur=off.slice();
      function paint(anim){
        var ls=$$('.bb__l',p), h={};
        ls.forEach(function(l){h[l.getAttribute('data-i')]=l.offsetHeight});
        ls.forEach(function(l){
          var i=+l.getAttribute('data-i'), gone=cur.indexOf(i)>=0, dy=0;
          cur.forEach(function(r){ if(r>i) dy+=(h[r]||0)*.42 });
          l.classList.toggle('is-off',gone); l.style.setProperty('--dy',dy.toFixed(1)+'px');
        });
        $('[data-sum]',p).textContent=cur.length?'Double Bacon fără '+cur.slice().sort().map(function(i){return LBL[i].toLowerCase()}).join(', fără '):'Double Bacon, așa cum îl facem noi.';
      }
      $$('.tg',p).forEach(function(b){ b.onclick=function(){
        var i=+b.getAttribute('data-o'), k=cur.indexOf(i); if(k<0) cur.push(i); else cur.splice(k,1);
        b.setAttribute('aria-checked',String(k>=0)); paint(true);
      }});
      var imgs=$$('.bb__l',p), left=imgs.length; if(!left) paint(); imgs.forEach(function(im){ if(im.complete){if(--left===0) paint()} else im.onload=im.onerror=function(){ if(--left===0) paint() } });
      $('[data-save]',f).onclick=function(e){
        st.custom={slug:'double-bacon',off:cur.slice()}; save();
        var note=cur.length?'Burgerul meu: Double Bacon fără '+cur.slice().sort().map(function(i){return LBL[i].toLowerCase()}).join(', fără ')+'.':'';
        setNote(note);
        if(T()) T().add('double-bacon',1,e.currentTarget);
        closeThen(function(){ var o=$('[data-tava-open]'); if(o) o.click() });
      };
    }};
};
/* nota ajunge în mesajul comenzii (câmpul „Mențiuni" din tavă) */
var pendingNote=null;
function setNote(n){ pendingNote=n; applyNote() }
function applyNote(){ var C=window.SNAQCheckout; if(pendingNote==null||!C||!C.state) return; C.state.f.note=pendingNote; C.state.noteOpen=!!pendingNote; pendingNote=null }
document.addEventListener('modal:open',function(e){ if(e.detail&&e.detail.id==='tava') applyNote() });

/* ---------------------------------------------------------------- Ziua ta */
SCREENS.bday=function(){
  var b=st.bday||{d:'',m:''};
  var dd='<option value="">Ziua</option>'; for(var i=1;i<=31;i++) dd+='<option'+(+b.d===i?' selected':'')+'>'+i+'</option>';
  var mm='<option value="">Luna</option>'; LUNI.forEach(function(l,k){mm+='<option value="'+k+'"'+(b.m===k?' selected':'')+'>'+l+'</option>'});
  return {title:'Ziua ta',back:'home',
    html:'<div class="cake" aria-hidden="true"><span class="cake__glow"></span><img src="../img/double-bacon/hero-600.webp" alt="" width="600" height="745"><span class="cake__candle"><i class="cake__flame"></i></span></div>'+
      '<p class="acc__lead">În ziua ta îți trimitem un cadou de la SNAQ. Fără an, doar ziua și luna.</p>'+
      '<div class="fld2"><label class="fld"><span class="fld__l">Ziua</span><select class="fld__i" data-d>'+dd+'</select></label><label class="fld"><span class="fld__l">Luna</span><select class="fld__i" data-m>'+mm+'</select></label></div>'+
      '<p class="acc__fine" role="status" aria-live="polite" data-msg></p>'+
      '<p class="acc__demo">Cadoul se stabilește cu SNAQ.</p>',
    foot:'<button type="button" class="btn btn--y acc__go" data-save>Salvează</button>',
    bind:function(p,f){
      $('[data-save]',f).onclick=function(){
        var d=$('[data-d]',p).value, m=$('[data-m]',p).value, msg=$('[data-msg]',p);
        if(!d||m===''){msg.textContent='Alege ziua și luna.';return}
        st.bday={d:+d,m:+m}; save(); msg.textContent='Gata. Ne vedem pe '+d+' '+LUNI[+m]+'.';
        var c=$('.cake',p); if(c) c.classList.add('is-lit');
      };
    }};
};

/* ---------------------------------------------------------------- Adu un prieten */
function code(){ var n=((st.user&&st.user.name)||'SNAQ').normalize('NFD').replace(/[^A-Za-z]/g,'').toUpperCase().slice(0,6)||'SNAQ'; var t=((st.user&&st.user.tel)||'00').replace(/\D/g,''); return n+t.slice(-2) }
SCREENS.friend=function(){
  return {title:'Adu un prieten',back:'home',
    html:'<div class="tix"><p class="tix__k">Invitație SNAQ</p><p class="tix__c">'+esc(code())+'</p><p class="tix__d">Prietenul tău primește ceva bun la prima comandă. Tu primești o ștampilă în plus.</p><span class="tix__cut" aria-hidden="true"></span></div>'+
      '<p class="acc__fine" role="status" aria-live="polite" data-msg></p><p class="acc__demo">Ce primește prietenul se stabilește cu SNAQ.</p>',
    foot:'<button type="button" class="btn btn--y acc__go" data-share>Trimite invitația</button>',
    bind:function(p,f){
      $('[data-share]',f).onclick=function(){
        var txt='Hai la SNAQ, smash burgers pe Strada Jiului 5. Codul meu: '+code(), msg=$('[data-msg]',p);
        if(navigator.share){ navigator.share({title:'SNAQ',text:txt,url:location.href.split('#')[0]}).catch(function(){}) }
        else { try{ navigator.clipboard.writeText(txt+' '+location.href.split('#')[0]).then(function(){msg.textContent='Invitația e copiată. O lipești unde vrei.'},function(){msg.textContent=txt}) }catch(e){msg.textContent=txt} }
      };
    }};
};

/* ================================================================ Anul tău SNAQ (story-uri) */
var wrap=null, wrapT=null, wrapI=0, wrapN=0, wrapStart=0, DUR=4800, paused=false, pausedAt=0;
function wrapData(){
  var h=st.history, n=0, fav={}, day=[0,0,0,0,0,0,0];
  h.forEach(function(o){ (o.items||[]).forEach(function(x){ n+=x.qty; fav[x.id]=(fav[x.id]||0)+x.qty }); day[new Date(o.ts).getDay()]++ });
  if(h.length<3) return {demo:true,n:23,fav:'double-bacon',day:'vinerea',stamps:2,free:2};
  var f=Object.keys(fav).sort(function(a,b){return fav[b]-fav[a]})[0], d=day.indexOf(Math.max.apply(null,day));
  return {demo:false,n:n,fav:(ASM[f]?f:'double-bacon'),favName:nameOf(f),day:ZILE[d],stamps:st.stamps,free:Math.floor(h.length/TOTAL)};
}
function openWrap(opener){
  var D=wrapData(), yr=new Date().getFullYear(), nm=st.user?st.user.name:'';
  if(!wrap){ wrap=document.createElement('div'); wrap.className='wrap'; wrap.id='anul'; wrap.hidden=true; wrap.setAttribute('role','dialog'); wrap.setAttribute('aria-modal','true'); wrap.setAttribute('aria-label','Anul tău SNAQ'); document.body.appendChild(wrap) }
  var favN=D.favName||NAMES[D.fav];
  var S=[
    '<div class="ws ws--1"><p class="ws__k">Anul tău SNAQ</p><p class="ws__big">'+yr+'</p><p class="ws__t">'+(nm?esc(nm)+', a':'A')+'nul tău, strivit în câteva cifre.</p><img class="ws__b ws__b--float" src="../img/double-bacon/hero-600.webp" alt=""></div>',
    '<div class="ws ws--2"><p class="ws__k">Ai mâncat</p><p class="ws__big"><span data-count="'+D.n+'">0</span></p><p class="ws__t">smash-uri la noi anul ăsta.</p><div class="ws__stack" aria-hidden="true">'+Array.apply(null,Array(6)).map(function(_,i){return '<img src="../img/'+D.fav+'/thumb-128.webp" alt="" style="--k:'+i+'">'}).join('')+'</div></div>',
    '<div class="ws ws--3"><p class="ws__k">Preferatul tău</p><img class="ws__b ws__b--hero" src="../img/'+D.fav+'/hero-600.webp" alt=""><p class="ws__name">'+esc(favN)+'</p></div>',
    '<div class="ws ws--4"><p class="ws__k">Ziua ta de SNAQ</p><p class="ws__big ws__big--w">'+esc(D.day)+'</p><p class="ws__t">Atunci ți-e cel mai foame.</p></div>',
    '<div class="ws ws--5"><p class="ws__k">Cartonașul</p><p class="ws__big"><span data-count="'+D.free+'">0</span></p><p class="ws__t">'+(D.free===1?'burger din partea noastră.':'burgeri din partea noastră.')+'</p></div>',
    '<div class="ws ws--6"><img class="ws__logo" src="'+LOGO+'" alt=""><p class="ws__t ws__t--end">Ne vedem în '+(yr+1)+' pe Strada Jiului 5.</p><div class="ws__acts"><button type="button" class="btn btn--y" data-wshare>Distribuie</button><button type="button" class="btn btn--g" data-close>Închide</button></div></div>'
  ];
  wrapN=S.length;
  wrap.innerHTML='<div class="wrap__bg" data-close></div><div class="wrap__fr"><div class="wrap__bars">'+S.map(function(){return '<i><b></b></i>'}).join('')+'</div>'+
    '<button type="button" class="x wrap__x" data-close aria-label="Închide">'+ICO.x+'</button>'+
    '<div class="wrap__slides">'+S.map(function(s,i){return '<section class="wrap__s" data-k="'+i+'" aria-hidden="true">'+s+'</section>'}).join('')+'</div>'+
    '<button type="button" class="wrap__nav wrap__nav--p" aria-label="Înapoi" data-wp></button><button type="button" class="wrap__nav wrap__nav--n" aria-label="Înainte" data-wn></button>'+
    (D.demo?'<p class="wrap__demo">Exemplu cu date demo</p>':'')+'</div>';
  $('[data-wp]',wrap).onclick=function(){showSlide(wrapI-1)};
  $('[data-wn]',wrap).onclick=function(){ if(wrapI>=wrapN-1) return; showSlide(wrapI+1)};
  var fr=$('.wrap__fr',wrap);
  fr.addEventListener('pointerdown',function(e){ if(e.target.closest('button')) return; paused=true; pausedAt=Date.now() });
  ['pointerup','pointercancel','pointerleave'].forEach(function(ev){fr.addEventListener(ev,function(){ if(paused){ paused=false; wrapStart+=Date.now()-pausedAt } })});
  $('[data-wshare]',wrap).onclick=function(){
    var txt='Anul meu la SNAQ: '+D.n+' smash-uri, preferatul '+favN+'.';
    if(navigator.share) navigator.share({title:'Anul meu SNAQ',text:txt,url:location.href.split('#')[0]}).catch(function(){});
    else try{navigator.clipboard.writeText(txt)}catch(e){}
  };
  var m=M(); if(m) m.open(wrap,opener);
  showSlide(0); tick();
}
function showSlide(i){
  i=Math.max(0,Math.min(wrapN-1,i)); wrapI=i; wrapStart=Date.now();
  $$('.wrap__s',wrap).forEach(function(s,k){ var on=k===i; s.classList.toggle('is-on',on); s.setAttribute('aria-hidden',String(!on)) });
  $$('.wrap__bars i',wrap).forEach(function(b,k){ b.classList.toggle('is-done',k<i); var f=b.firstChild; f.style.transform='scaleX('+(k<i?1:0)+')' });
  var s=$$('.wrap__s',wrap)[i];
  $$('[data-count]',s).forEach(function(c){ var to=+c.getAttribute('data-count'); if(reduce){c.textContent=to;return} var t0=performance.now(); (function f(t){ var k=Math.min(1,(t-t0)/1100), e=1-Math.pow(1-k,3); c.textContent=Math.round(to*e); if(k<1) requestAnimationFrame(f) })(t0) });
}
function tick(){
  cancelAnimationFrame(wrapT);
  (function f(){
    if(!wrap||wrap.hidden) return;
    if(!paused){
      var k=(Date.now()-wrapStart)/DUR, bar=$$('.wrap__bars i b',wrap)[wrapI];
      if(bar) bar.style.transform='scaleX('+Math.min(1,k).toFixed(3)+')';
      if(k>=1&&wrapI<wrapN-1) showSlide(wrapI+1);
    }
    wrapT=requestAnimationFrame(f);
  })();
}

/* ================================================================ starea comenzii (live) */
var LSTEPS=[['plita','Pe plită','Carnea ta e pe plita încinsă.'],['strivit','Strivit','Presa o face subțire. Așa prinde crustă.'],['chifla','În chiflă','Cheddar, bacon, sosuri, chiflă unsă cu unt.'],['gata','Gata','Te așteptăm pe Strada Jiului 5.']];
var STEP_MS=7000;
var live=document.createElement('div'); live.className='live'; live.id='live'; live.hidden=true;
live.innerHTML='<div class="live__card" id="live-card" hidden><div class="live__scene" data-ls="0" aria-hidden="true"><span class="live__heat"></span><span class="live__steam"><i></i><i></i><i></i></span>'+
  '<img class="live__patty" src="../img/double-bacon/layer_06-s.webp" alt=""><img class="live__cheese" src="../img/double-bacon/layer_05-s.webp" alt=""><img class="live__bacon" src="../img/double-bacon/layer_04-s.webp" alt="">'+
  '<span class="live__press"><i></i></span><img class="live__final" src="../img/double-bacon/hero-600.webp" alt=""><span class="live__plate"></span></div>'+
  '<ol class="live__steps">'+LSTEPS.map(function(s){return '<li><span class="live__n"></span><span><b>'+s[1]+'</b><span>'+s[2]+'</span></span></li>'}).join('')+'</ol>'+
  '<p class="live__demo">Demo: la lansare, stările vin din bucătărie.</p></div>'+
  '<button type="button" class="live__pill" aria-expanded="false" aria-controls="live-card"><span class="live__dot" aria-hidden="true"></span><span class="live__txt"><span class="live__k">Comanda ta</span><b data-lt>Pe plită</b></span><span class="live__bar" aria-hidden="true"><i data-lb></i></span><span class="live__chev" aria-hidden="true">'+ICO.chev+'</span></button>';
document.body.appendChild(live);
var pill=$('.live__pill',live), lcard=$('.live__card',live), lscene=$('.live__scene',live), liveTimer=null, liveStep=-1, pendingLive=false;
pill.onclick=function(){
  if(live.classList.contains('is-done')&&!st.live.cer){ ceremony(); return }
  var open=lcard.hidden; lcard.hidden=!open; pill.setAttribute('aria-expanded',String(open)); live.classList.toggle('is-open',open);
};
function liveSync(){
  if(!st.live){ live.hidden=true; document.documentElement.classList.remove('has-live'); return }
  var el=Date.now()-st.live.ts, step=Math.min(LSTEPS.length-1,Math.floor(el/STEP_MS)), del=st.live.mode==='delivery';
  live.hidden=false; document.documentElement.classList.add('has-live');
  if(step!==liveStep){
    var prev=liveStep; liveStep=step;
    lscene.setAttribute('data-ls',step);
    var lbl=LSTEPS[step][1]; if(step===LSTEPS.length-1&&del) lbl='Pe drum spre tine';
    $('[data-lt]',live).textContent=lbl;
    $$('.live__steps li',live).forEach(function(li,k){ li.classList.toggle('is-done',k<step); li.classList.toggle('is-on',k===step) });
    if(del){ var last=$$('.live__steps li',live)[3]; $('b',last).textContent='Pe drum'; $('span span',last).textContent='Curierul a plecat spre tine.' }
    if(step===1&&prev!==-1&&!reduce) pressSlam();
    if(step===LSTEPS.length-1){
      live.classList.add('is-done');
      if(prev!==-1&&prev<step){ notifyReady(del); if(!reduce&&pill.animate) pill.animate([{transform:'scale(1)'},{transform:'scale(1.05)'},{transform:'scale(1)'}],{duration:420,easing:'cubic-bezier(.2,.8,.2,1)'}) }
      if(!st.live.cer) setTimeout(function(){ if(st.live&&!st.live.cer) ceremony() },prev===-1?400:1400);
    }
  }
  var k=(el%STEP_MS)/STEP_MS; var tot=step>=LSTEPS.length-1?1:(step+k)/(LSTEPS.length-1);
  $('[data-lb]',live).style.transform='scaleX('+tot.toFixed(3)+')';
  if(step<LSTEPS.length-1){ clearTimeout(liveTimer); liveTimer=setTimeout(liveSync,250) }
}
function pressSlam(){
  var p=$('.live__press',live); if(!p||!p.animate) return;
  p.animate([{transform:'translate(-50%,-140%)',opacity:0},{transform:'translate(-50%,-90%)',opacity:1,offset:.4},{transform:'translate(-50%,-8%) scaleY(.96)',opacity:1,offset:.58},{transform:'translate(-50%,-14%)',opacity:1,offset:.72},{transform:'translate(-50%,-140%)',opacity:0}],{duration:1300,easing:'cubic-bezier(.5,0,.2,1)'});
}
function notifyReady(del){
  try{
    if(!('Notification' in window)||Notification.permission!=='granted') return;
    var title=del?'SNAQ · Comanda ta e pe drum':'SNAQ · Comanda ta e gata', o={body:del?'Curierul a plecat spre tine.':'Te așteptăm pe Strada Jiului 5.',icon:new URL('icons/icon-192.png',location.href).href,tag:'snaq-ready'};
    if(navigator.serviceWorker&&navigator.serviceWorker.ready) navigator.serviceWorker.ready.then(function(r){r.showNotification(title,o)}).catch(function(){});
  }catch(e){}
}
document.addEventListener('snaq:order',function(e){
  var d=e.detail||{};
  st.history.push({ts:Date.now(),items:(d.lines||[]).map(function(l){return {id:l.id,qty:l.qty}}),total:d.total||0});
  if(st.stamps>=TOTAL) st.stamps=0; /* cartonaș plin: burgerul gratuit intră la comanda asta, cartonașul nou începe */
  st.stamps=Math.min(TOTAL,st.stamps+1);
  st.live={ts:Date.now(),mode:d.mode||'pickup',cer:false};
  save(); pendingLive=true; liveStep=-1;
});
document.addEventListener('modal:close',function(e){
  if(e.detail&&e.detail.id==='tava'&&pendingLive){
    pendingLive=false; st.live.ts=Date.now(); save(); liveStep=-1;
    setTimeout(function(){ liveSync(); lcard.hidden=false; pill.setAttribute('aria-expanded','true'); live.classList.add('is-open');
      if(!reduce&&live.animate) live.animate([{transform:'translateY(24px)',opacity:0},{transform:'none',opacity:1}],{duration:420,easing:'cubic-bezier(.2,.8,.2,1)'}) },380);
  }
  if(e.detail&&e.detail.id==='cer'&&st.live&&st.live.cer){ /* după ceremonie, pastila mai stă puțin, apoi pleacă */
    setTimeout(function(){ if(st.live&&st.live.cer){ st.live=null; save(); live.classList.remove('is-done','is-open'); lcard.hidden=true; liveSync() } },6000);
  }
});

/* ---------------------------------------------------------------- ceremonia ștampilei (la „Gata") */
var cer=document.createElement('div'); cer.className='cer'; cer.id='cer'; cer.hidden=true;
cer.setAttribute('role','dialog'); cer.setAttribute('aria-modal','true'); cer.setAttribute('aria-labelledby','cer-t');
document.body.appendChild(cer);
function ceremony(){
  if(!st.live) return; st.live.cer=true; save();
  var n=st.stamps, idx=n-1, full=n>=TOTAL, del=st.live.mode==='delivery';
  cer.innerHTML='<div class="cer__bg" data-close></div><div class="cer__panel"><p class="cer__k">'+(del?'Comanda ta e pe drum':'Comanda ta e gata')+'</p>'+
    '<h2 class="cer__t" id="cer-t" tabindex="-1" data-autofocus>'+(full?'Cartonaș plin':'Ai primit o ștampilă')+'</h2>'+
    cardHtml(Math.max(0,idx),'sc--cer')+
    '<p class="cer__d">'+(full?'Următorul burger e din partea noastră.':'Mai ai '+(TOTAL-n)+(TOTAL-n===1?' ștampilă':' ștampile')+' până la burgerul din partea noastră.')+'</p>'+
    '<div class="cer__acts">'+(st.user?'<button type="button" class="btn btn--y" data-cer-acc>Vezi cartonașul</button><button type="button" class="btn btn--o" data-close>Gata</button>'
                                    :'<button type="button" class="btn btn--y" data-cer-acc>Salvează-ți cartonașul</button><button type="button" class="btn btn--o" data-close>Mai târziu</button>')+'</div>'+
    (st.user?'':'<p class="cer__fine">Fără cont, ștampila rămâne doar pe acest telefon.</p>')+'</div>';
  var m=M(); if(m) m.open(cer,pill);
  var sc=$('[data-sc]',cer);
  setTimeout(function(){ stamp(sc,idx).then(function(){ if(full&&!reduce&&sc.animate) sc.animate([{transform:'rotate(0)'},{transform:'rotate(-2deg) scale(1.03)'},{transform:'rotate(0)'}],{duration:520,easing:'cubic-bezier(.2,.8,.2,1)'}) }) },reduce?0:520);
  $('[data-cer-acc]',cer).onclick=function(){ closeThen(function(){ openAcc(st.user?'home':'login') }) };
}

/* ================================================================ bara de sus + legături */
function syncTop(){
  $$('[data-acc-open]').forEach(function(b){
    var av=$('.top__av',b); if(av){ av.textContent=st.user?initials(st.user.name):''; b.classList.toggle('is-in',!!st.user) }
    if(b.classList.contains('top__acc')) b.setAttribute('aria-label',st.user?'Contul tău, '+st.user.name:'Intră în Clubul SNAQ');
  });
}
document.addEventListener('click',function(e){
  var b=e.target.closest('[data-acc-open]'); if(b){ e.preventDefault(); var m=M(); var go_=function(){openAcc(b.getAttribute('data-acc-open')||null,b)}; if(m&&m.current){ m.close(m.current,{restore:false}); setTimeout(go_,300) } else go_(); return }
  var w=e.target.closest('[data-wrap-open]'); if(w){ e.preventDefault(); openWrap(w); return }
  var g=e.target.closest('[data-go-app]'); if(g){ e.preventDefault(); var a=document.getElementById('aplicatie'); if(a) a.scrollIntoView({behavior:reduce?'auto':'smooth',block:'start'}); return }
});
document.addEventListener('keydown',function(e){
  if(!wrap||wrap.hidden) return;
  if(e.key==='ArrowRight') showSlide(wrapI+1); else if(e.key==='ArrowLeft') showSlide(wrapI-1);
});

mountClub(); syncTop();
if(st.live){ if(Date.now()-st.live.ts>LSTEPS.length*STEP_MS*3){ st.live=null; save() } else liveSync() }
window.SNAQClub={open:openAcc,wrap:openWrap,state:st,reset:function(){st={user:null,stamps:0,history:[],custom:null,bday:null,live:null,since:null};save();location.reload()}};
})();
