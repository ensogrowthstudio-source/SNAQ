/* SNAQ /club/ · pagina de experiență (17.12.2026).
   Deschiderea: carnea pe plită, presa o strivește, burgerul se construiește strat cu strat.
   La scroll: burgerul se desface și își arată ingredientele, apoi se strânge la loc.
   Tava și comanda: demo, mesajul pleacă pe WhatsApp (fără număr până la lansare). */
(function(){
'use strict';
var D=window.SNAQ_D, G=window.gsap, ST=window.ScrollTrigger;
var $=function(s,r){return (r||document).querySelector(s)}, $$=function(s,r){return [].slice.call((r||document).querySelectorAll(s))};
var root=document.documentElement, rmq=matchMedia('(prefers-reduced-motion: reduce)'), RM=rmq.matches||!G;
var esc=function(s){return String(s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})};
var lerp=function(a,b,t){return a+(b-a)*t}, clamp=function(v,a,b){return v<a?a:v>b?b:v};
var seg=function(p,a,b){return clamp((p-a)/(b-a),0,1)};
var eio=function(t){return t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2};
var eo=function(t){return 1-Math.pow(1-t,3)};
var PLUS='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M12 5v14M5 12h14"/></svg>';
var LOGO=$('.top__logo img').src;
if('scrollRestoration' in history) history.scrollRestoration='manual';
if(G){ G.registerPlugin(ST); ST.config({ignoreMobileResize:true}) }

/* ================================================================ date */
var byId={}; D.items.forEach(function(it){byId[it.id]=it});
var CFG=D.cfg, MIN=CFG.free_delivery_min||200;
function fmt(n){n=Math.round(n*100)/100; return n%1?n.toFixed(2).replace('.',','):String(n)}
function money(n){return fmt(n)+' lei'}
function rd(k){try{return JSON.parse(localStorage.getItem(k))}catch(e){return null}}
function wr(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}}

/* ================================================================ modale (focus, Esc, fundal blocat) */
var modalOpen=null, opener=null, inerted=[];
var FOC='a[href],button:not([disabled]),input,select,textarea,[tabindex]:not([tabindex="-1"])';
function inert(el,on){
  if(on){ inerted=[]; [].forEach.call(document.body.children,function(c){ if(c===el||c.tagName==='SCRIPT'||c.contains(el)) return; if(!c.hasAttribute('inert')){c.setAttribute('inert','');inerted.push(c)} }) }
  else { inerted.forEach(function(c){c.removeAttribute('inert')}); inerted=[] }
}
function openModal(el,from){
  if(modalOpen&&modalOpen!==el) closeModal(modalOpen,{restore:false});
  if(modalOpen===el) return;
  opener=from||document.activeElement; modalOpen=el;
  el.hidden=false; void el.offsetWidth; el.classList.add('is-open');
  document.body.style.setProperty('--sbw',(innerWidth-root.clientWidth)+'px'); document.body.classList.add('is-locked'); inert(el,true);
  var f=el.querySelector('[data-autofocus]')||el.querySelector('button'); if(f) try{f.focus({preventScroll:true})}catch(e){}
  document.dispatchEvent(new CustomEvent('modal:open',{detail:{id:el.id}}));
}
function closeModal(el,o){
  o=o||{}; if(modalOpen!==el) return;
  el.classList.remove('is-open'); modalOpen=null;
  setTimeout(function(){ if(!el.classList.contains('is-open')) el.hidden=true },RM?0:420);
  inert(el,false); document.body.classList.remove('is-locked');
  if(o.restore!==false&&opener&&opener.focus) try{opener.focus({preventScroll:true})}catch(e){}
  document.dispatchEvent(new CustomEvent('modal:close',{detail:{id:el.id}}));
}
window.SNAQModal={open:openModal,close:closeModal,get current(){return modalOpen}};
document.addEventListener('click',function(e){
  var c=e.target.closest('[data-close]'); if(c&&modalOpen&&modalOpen.contains(c)){ e.preventDefault(); var go=c.hasAttribute('data-goto-menu'); closeModal(modalOpen,{restore:!go}); if(go) toMenu(); return }
  var p=e.target.closest('[data-open-plats]'); if(p){ e.preventDefault(); openModal($('#plats'),p); return }
  var t=e.target.closest('[data-tava-open]'); if(t){ e.preventDefault(); openTray(t); return }
});
document.addEventListener('keydown',function(e){
  if(!modalOpen) return;
  if(e.key==='Escape'){ e.preventDefault(); closeModal(modalOpen); return }
  if(e.key==='Tab'){ var f=$$(FOC,modalOpen).filter(function(n){return n.offsetParent!==null}); if(!f.length) return;
    var a=document.activeElement; if(e.shiftKey&&(a===f[0]||!modalOpen.contains(a))){e.preventDefault();f[f.length-1].focus()} else if(!e.shiftKey&&(a===f[f.length-1]||!modalOpen.contains(a))){e.preventDefault();f[0].focus()} }
});
function toMenu(){ var m=$('#meniu'); if(m) m.scrollIntoView({behavior:RM?'auto':'smooth'}) }
var live=$('[data-live]'); function say(t){ live.textContent=''; setTimeout(function(){live.textContent=t},40) }

/* ================================================================ HERO: scena */
var whole=$('[data-whole]'), wimg=$('img',whole), ring=$('[data-ring]'), hint=$('[data-hint]'), isOpen=false;
var hero=$('#hero'), scene=$('.scene',hero), stage=$('[data-stage]'), labelsEl=$('[data-labels]'), info=$('[data-info]'), picker=$('[data-picker]');
var grill=$('[data-grill]'), plate=$('.plate',stage), heat=$('.plate__heat',stage), press=$('[data-press]'), steam=$('[data-steam]'), sparks=$('[data-sparks]'), shadow=$('.shadow',stage);
var kick=$('.hero__kick'), glow=$('.hero__glow'), cap=$('[data-caption]'), cue=$('[data-scrollcue]');
var cur=0, B=D.burgers[0], LY=[], LAB=[];
var L={}; /* geometria curentă */
var cam={k:1}; /* 0 = camera deschiderii, 1 = camera normală */
var P={t:0,c:0}; /* progresul scroll-ului: țintă și curent */
var par={x:0,y:0,tx:0,ty:0};
var desk=false;

function buildLayers(b){
  $$('.ly',stage).forEach(function(n){n.remove()});
  LY=b.layers.map(function(l,i){
    var d=document.createElement('div'); d.className='ly';
    d.style.cssText='left:'+((l.a.cx-l.a.w/2)*100)+'%;top:'+((l.a.cy-l.h/2)*100)+'%;width:'+(l.a.w*100)+'%;z-index:'+(20-i);
    d.innerHTML='<div class="ly__in"><img src="../img/'+b.slug+'/'+l.f+'.webp" alt="" draggable="false" decoding="async"'+(i<3?' fetchpriority="high"':'')+'></div>';
    d.style.opacity=isOpen?1:0; stage.insertBefore(d,press); return {el:d,inn:d.firstChild,l:l};
  });
  labelsEl.innerHTML=b.layers.map(function(l){return '<li class="lab"><span class="lab__d"></span><span class="lab__l"></span><span class="lab__t">'+esc(l.label)+'</span></li>'}).join('');
  LAB=$$('.lab',labelsEl);
  hero.style.setProperty('--glow',b.glow);
  wimg.src='../img/'+b.slug+'/hero-1000.webp';
}
function meatIndex(b){ for(var i=0;i<b.layers.length;i++) if(/carne|chiftel/i.test(b.layers[i].label)) return i; return Math.floor(b.layers.length/2) }

function layout(){
  var vw=hero.clientWidth, vh=hero.clientHeight; desk=vw>=900;
  var b=B, ls=b.layers, asp=b.aspect;
  var maxw=0,t0=9,b0=-9,t1=9,b1=-9;
  ls.forEach(function(l){ maxw=Math.max(maxw,l.a.w); t0=Math.min(t0,l.a.cy-l.h/2); b0=Math.max(b0,l.a.cy+l.h/2); t1=Math.min(t1,l.e.cy-l.h/2); b1=Math.max(b1,l.e.cy+l.h/2) });
  var arB=maxw*asp/(b0-t0); /* lățime/înălțime burger asamblat */
  var hx,hy,bw;
  if(desk){
    fitName(); var bx=BOX[b.slug]||BOX['double-bacon'], pr=(bx[2]-bx[0])/(bx[3]-bx[1]);
    bw=Math.min(vw*.46,(vh-220)*pr,680); hx=vw*.69; hy=vh*.53;
  } else {
    fitName(); var hr=hero.getBoundingClientRect(), it=info.getBoundingClientRect().top-hr.top;
    var top=picker.getBoundingClientRect().bottom-hr.top+8, avail=it-top-10;
    var bx=BOX[b.slug]||BOX['double-bacon'], pr=(bx[2]-bx[0])/(bx[3]-bx[1]);
    bw=Math.min(vw*.92,(avail-16)*pr,560); hx=vw/2; hy=top+avail/2;
  }
  var sw=bw/maxw, sh=sw/asp;
  stage.style.width=sw+'px'; stage.style.height=sh+'px';
  var H1=(b1-t1)*sh, ex,ey,s2;
  if(desk){ s2=Math.min(1,(vh-210)/H1); ex=vw/2; ey=vh*.55 }
  else { var top2=Math.max(146,vh*.17); s2=Math.min(1,(vh-top2-86)/H1,(vw-150)/(maxw*sw)); ex=16+maxw*sw*s2/2+4; ey=top2+(vh-top2-86)/2 }
  var mi=meatIndex(b), m=ls[mi];
  var sI=desk?Math.min(1.25,vh*.36/(m.h*sh*2.6)):Math.max(1.12,Math.min(1.45,vw*.8/(m.a.w*sw)));
  L={vw:vw,vh:vh,sw:sw,sh:sh,maxw:maxw,cy0:(t0+b0)/2*sh,cy1:(t1+b1)/2*sh,hx:hx,hy:hy,ex:ex,ey:ey,s2:s2,mi:mi,
     icx:m.a.cx*sw,icy:m.a.cy*sh,sI:sI,ix:vw/2,iy:desk?vh*.56:vh*.54, bw:bw, top0:t0*sh, bot0:b0*sh};
  /* plita, presa, aburul, umbra (în coordonatele scenei) */
  var mw=m.a.w*sw, mb=(m.a.cy+m.h/2)*sh, mt=(m.a.cy-m.h/2)*sh;
  css(plate,{left:(m.a.cx*sw-mw*.56),top:mb-mw*.075,width:mw*1.12,height:mw*.15});
  css(press,{left:m.a.cx*sw-mw*.62,width:mw*1.24,height:mw*1.05,top:mt-mw*1.05+mw*.05});
  css(sparks,{left:m.a.cx*sw,top:mb-m.h*sh*.25});
  css(steam,{left:sw/2-maxw*sw*.45,width:maxw*sw*.9,height:maxw*sw*.9,top:t0*sh-maxw*sw*.62});
  css(shadow,{left:sw/2-maxw*sw*.62,width:maxw*sw*1.24,height:maxw*sw*.22,top:b0*sh-maxw*sw*.1});
  /* plita (fotografia), sub carnea din deschidere */
  var gh=Math.max(vh,vw*9/16), gw=gh*16/9, mbs=L.iy+(m.h/2*sh)*sI-6;
  css(grill,{width:gw,height:gh,top:mbs-gh*.74}); grill.style.marginLeft=(-gw/2)+'px';
  /* burgerul întreg (fotografia), peste straturi când e strâns */
  var bb=BOX[b.slug]||BOX['double-bacon'], W=bw*1000/(bb[2]-bb[0]), Hh=W*1.241, wt=hy-Hh*((bb[1]+bb[3])/2482);
  css(whole,{width:W,height:Hh,left:hx-W*((bb[0]+bb[2])/2000),top:wt});
  hero.style.setProperty('--hint-y',(wt+Hh*(bb[3]/1241)-34)+'px');
  hero.style.setProperty('--sh-top',(bb[3]/1241*100-3.5)+'%');
  /* etichetele, la burgerul desfăcut */
  var tx1=ex-sw/2*s2, ty1=ey-L.cy1*s2;
  LAB.forEach(function(n,i){
    var l=ls[i], y=ty1+l.e.cy*sh*s2, right=desk?(i%2===0):true;
    var edgeR=tx1+(l.e.cx+l.e.w/2*.94)*sw*s2, edgeL=tx1+(l.e.cx-l.e.w/2*.94)*sw*s2;
    n.classList.toggle('is-left',!right);
    if(right){ var lw=desk?56:14; n.style.setProperty('--lw',lw+'px'); n.style.setProperty('--tw',Math.max(90,vw-edgeR-lw-36)+'px'); n.style.left=(edgeR-3)+'px'; n.style.right='auto' }
    else { n.style.setProperty('--lw','56px'); n.style.setProperty('--tw','220px'); n.style.left='auto'; n.style.right=(vw-edgeL-3)+'px' }
    n.style.top=y+'px'; n.style.marginTop=(-n.offsetHeight/2)+'px';
  });
  glow.style.setProperty('--gx',hx+'px'); glow.style.setProperty('--gy',hy+'px'); glow.style.setProperty('--gw',(bw*2.6)+'px');
  render(true);
}
var BOX={'double-bacon':[43,274,957,962],'double-el-chapo':[60,310,944,1020],'italian-beef-roll':[46,275,956,964]};
function css(el,o){ for(var k in o) el.style[k]=o[k]+'px' }
function fitName(){
  var n=$('[data-name]'), len=Math.max(6,n.textContent.length), w=info.clientWidth-(desk?0:2*parseFloat(getComputedStyle(info).paddingLeft));
  var fs=desk?Math.min(136,w/(len*.47)):Math.min(hero.clientWidth*.12,w/(len*.5),46);
  n.style.fontSize=fs+'px';
}

/* camera + straturile, la fiecare cadru */
var last={};
function render(force){
  if(!L.sw) return;
  var p=P.c, k=eio(seg(p,.04,.36))*(1-eio(seg(p,.68,.9)));
  if(RM) k=p>.15&&p<.85?1:0;
  var s=lerp(1,L.s2,k), ax=L.sw/2, ay=lerp(L.cy0,L.cy1,k), cx=lerp(L.hx,L.ex,k), cy=lerp(L.hy,L.ey,k);
  if(cam.k<1){ var q=cam.k; s=lerp(L.sI,s,q); ax=lerp(L.icx,ax,q); ay=lerp(L.icy,ay,q); cx=lerp(L.ix,cx,q); cy=lerp(L.iy,cy,q) }
  par.x+=(par.tx-par.x)*.08; par.y+=(par.ty-par.y)*.08;
  var key=[p.toFixed(4),cam.k.toFixed(4),par.x.toFixed(3),par.y.toFixed(3)].join();
  if(!force&&key===last.key) return; last.key=key;
  stage.style.transform='translate3d('+(cx-ax*s+par.x*10)+'px,'+(cy-ay*s+par.y*6)+'px,0) scale('+s+')';
  whole.style.transform='translate3d('+(par.x*10)+'px,'+(par.y*6)+'px,0)';
  var n=LY.length, mid=(n-1)/2;
  LY.forEach(function(o,i){ var l=o.l, d=(i-mid)/n;
    o.el.style.transform='translate3d('+((l.e.cx-l.a.cx)*L.sw*k+par.x*d*-18)+'px,'+((l.e.cy-l.a.cy)*L.sh*k+par.y*d*-8)+'px,0)' });
  /* etichete */
  var lo=1-seg(p,.66,.71);
  LAB.forEach(function(el,i){ var a=seg(p,.3+i*.022,.36+i*.022)*lo; el.style.opacity=a; el.style.transform='translate3d('+((1-a)*(el.classList.contains('is-left')?12:-12))+'px,0,0)' });
  var io=1-seg(p,0,.09), ib=seg(p,.9,1), iv=Math.max(io,ib);
  info.style.opacity=iv; info.style.transform=(desk?'translateY(-50%) ':'')+'translate3d(0,'+((1-iv)*(p<.5?-24:24))+'px,0)';
  info.style.pointerEvents=iv>.5?'':'none'; info.style.visibility=iv<.01?'hidden':'';
  picker.style.opacity=iv; picker.style.pointerEvents=iv>.5?'':'none'; picker.style.visibility=iv<.01?'hidden':''; kick.style.opacity=iv;
  cue.style.opacity=io;
  var ca=seg(p,.18,.28)*(1-seg(p,.64,.7)); cap.style.opacity=ca; cap.style.transform='translate3d(0,'+((1-ca)*10)+'px,0)';
  shadow.style.opacity=isOpen?(1-k*.85)*.9:0;
  if(!glow._intro) glow.style.opacity=1-k*.4;
  /* strângerea: o mică presare când burgerul se reface */
  if(p>.9&&last.p<=.9&&!RM) squashAll(.5);
  last.p=p;
}
function squashAll(f){
  if(!G) return; f=f||1;
  LY.forEach(function(o,i){ G.fromTo(o.inn,{scaleY:1-.08*f,scaleX:1+.03*f},{scaleY:1,scaleX:1,duration:.55,delay:(LY.length-1-i)*.012,ease:'elastic.out(1,.4)',overwrite:'auto'}) });
}

/* scroll: secțiunea fixată, burgerul se desface */
var pinST=null;
function initScroll(){
  if(!G||!ST){ return }
  /* fără scroll forțat (17.12): burgerul se desface doar la „Ce are?” */
  G.ticker.add(function(t,dt){ var d=P.t-P.c, a=RM?1:1-Math.exp(-(dt||16)/95); P.c=Math.abs(d)<.0004?P.t:P.c+d*a; render() });
}

/* alegerea burgerului */
function buildPicker(){
  picker.innerHTML=D.burgers.map(function(b,i){var it=byId[b.slug];return '<button type="button" class="pk" role="tab" aria-selected="'+(i===cur)+'" data-pk="'+i+'"><img src="../img/'+b.slug+'/thumb-128.webp" alt="" width="38" height="38"><span>'+esc(b.name)+'</span></button>'}).join('');
  picker.addEventListener('click',function(e){var b=e.target.closest('[data-pk]'); if(b) choose(+b.getAttribute('data-pk'))});
}
function fillInfo(b){
  var nm=$('[data-name]'); nm.innerHTML='<span>'+esc(b.name)+'</span>';
  $('[data-desc]').textContent=b.desc; $('[data-price]').textContent=fmt(b.price); $('[data-cta-price]').textContent=fmt(b.price);
  cap.innerHTML='Ce e într-un<b>'+esc(b.name)+'</b>';
  $$('.pk',picker).forEach(function(p,i){p.setAttribute('aria-selected',String(i===cur))});
  $('[data-add-hero]').setAttribute('aria-label','Adaugă '+b.name+' în tavă, '+fmt(b.price)+' lei');
}
var busy=false;
function choose(i,dir){
  i=(i+D.burgers.length)%D.burgers.length; if(i===cur||busy) return;
  dir=dir||(i>cur?1:-1); var nb=D.burgers[i];
  if(RM||!G){ cur=i; B=nb; buildLayers(B); fillInfo(B); layout(); return }
  busy=true;
  var out=G.timeline();
  out.to(wimg,{x:-dir*L.vw*.9,rotation:-dir*12,opacity:0,duration:.45,ease:'power3.in'},0)
     .to($('[data-name] span'),{yPercent:-110,duration:.35,ease:'power2.in'},0)
     .to(glow,{opacity:.2,duration:.4},0);
  out.add(function(){
    cur=i; B=nb; buildLayers(B); fillInfo(B); layout();
    var ns=$('[data-name] span'); G.set(ns,{yPercent:110});
    var tl=G.timeline();
    tl.fromTo(wimg,{x:dir*L.vw*.9,rotation:dir*12,opacity:0,scaleX:1,scaleY:1},{x:0,rotation:0,opacity:1,duration:.6,ease:'power3.out'},.05)
      .to(wimg,{scaleY:.93,scaleX:1.04,duration:.09,ease:'power1.out'},.6).to(wimg,{scaleY:1,scaleX:1,duration:.6,ease:'elastic.out(1,.4)'},.69)
      .to(ns,{yPercent:0,duration:.6,ease:'power3.out'},.35).to(glow,{opacity:1,duration:.8},.3).add(function(){busy=false});
  });
}
/* straturile cad de sus, de jos în sus, cu o mică strivire la aterizare */
function dropIn(t0){
  var tl=G.timeline(), n=LY.length, H=L.vh*1.2/(L.sI||1);
  LY.forEach(function(o){G.set(o.inn,{y:-H,x:0,rotation:0,opacity:1,scaleX:1,scaleY:1})});
  for(var j=n-1,c=0;j>=0;j--,c++){
    var o=LY[j], t=t0+c*.085, below=LY.slice(j+1).map(function(x){return x.inn});
    tl.to(o.inn,{y:0,duration:.46,ease:'power3.in'},t)
      .set(o.inn,{scaleY:.84,scaleX:1.07},t+.46)
      .to(o.inn,{scaleY:1,scaleX:1,duration:.5,ease:'elastic.out(1,.42)'},t+.46);
    if(below.length) tl.to(below,{y:4,duration:.07,yoyo:true,repeat:1,ease:'power1.out'},t+.46);
  }
  return tl;
}
/* glisare pe burger: următorul / anteriorul */
(function(){
  var sx=0,sy=0,on=false;
  hero.addEventListener('touchstart',function(e){ if(P.c>.02||root.classList.contains('is-intro')) return; var t=e.touches[0]; sx=t.clientX; sy=t.clientY; on=true },{passive:true});
  hero.addEventListener('touchend',function(e){ if(!on) return; on=false; var t=e.changedTouches[0], dx=t.clientX-sx, dy=t.clientY-sy;
    if(Math.abs(dx)>56&&Math.abs(dy)<44&&!e.target.closest('.picker')) choose(cur+(dx<0?1:-1),dx<0?1:-1) },{passive:true});
})();
/* paralaxă cu mouse-ul (desktop) */
if(matchMedia('(hover:hover) and (pointer:fine)').matches&&!RM){
  hero.addEventListener('pointermove',function(e){ par.tx=(e.clientX/innerWidth-.5)*2; par.ty=(e.clientY/innerHeight-.5)*2 });
  hero.addEventListener('pointerleave',function(){par.tx=0;par.ty=0});
}
/* „Ce are?”: duce scroll-ul la burgerul desfăcut */
var xBtn=$('[data-unsee]');
/* Apăsarea pe burger: ții apăsat, burgerul se strivește sub deget, la prag se desface. „Ce are?” face același gest singur. */
var HOLD=.7, hold=null, holdT=0, sx0=0, sy0=0, tDown=0, fired=false;
function layersOn(v){ LY.forEach(function(o){o.el.style.opacity=v}) }
function hideHint(){ if(!hint.hidden){ if(G) G.to(hint,{opacity:0,y:6,duration:.3,onComplete:function(){hint.hidden=true}}); else hint.hidden=true } try{localStorage.setItem('snaq.push.v1','1')}catch(e){} }
function pushDown(x,y,dur){
  if(!G||RM) return;
  fired=false; if(hold) hold.kill();
  var r=whole.getBoundingClientRect(); G.set(ring,{left:x-r.left,top:y-r.top});
  hold=G.timeline()
    .to(wimg,{scaleY:.84,scaleX:1.08,duration:dur,ease:'power2.in'},0)
    .fromTo(ring,{scale:.25,opacity:0},{scale:1,opacity:1,duration:dur,ease:'power1.in'},0);
  if(navigator.vibrate) try{navigator.vibrate(6)}catch(e){}
  clearTimeout(holdT); holdT=setTimeout(fire,dur*1000);
}
function release(){
  clearTimeout(holdT); if(fired||!G) return;
  if(hold) hold.kill(); hold=null;
  G.to(wimg,{scaleY:1,scaleX:1,duration:.7,ease:'elastic.out(1,.35)'});
  G.to(ring,{opacity:0,scale:1.3,duration:.3});
}
function fire(){
  if(fired||isOpen) return; fired=true; hideHint();
  if(navigator.vibrate) try{navigator.vibrate(22)}catch(e){}
  see(true);
}
function see(on){
  if(on===isOpen) return; isOpen=on; xBtn.hidden=!on; hero.classList.toggle('is-open',on);
  if(!G||RM){ layersOn(on?1:0); whole.style.opacity=on?0:1; P.t=on?.5:0; P.c=P.t; render(true); return }
  G.killTweensOf(P);
  if(on){
    layersOn(1);
    LY.forEach(function(o){G.set(o.inn,{scaleY:.84,scaleX:1.07,x:0,y:0,rotation:0,opacity:1})});
    G.to(ring,{opacity:0,scale:1.5,duration:.35});
    G.to(whole,{opacity:0,duration:.14,onComplete:function(){G.set(wimg,{scaleX:1,scaleY:1})}});
    shake();
    G.to(P,{t:.5,duration:1.05,ease:'power3.out'});
    LY.forEach(function(o,i){ G.to(o.inn,{scaleY:1,scaleX:1,duration:.8,delay:.08+i*.03,ease:'elastic.out(1,.45)'}) });
    xBtn.focus({preventScroll:true});
  } else {
    G.to(P,{t:0,duration:.75,ease:'power3.inOut',onComplete:function(){
      G.fromTo(whole,{opacity:0},{opacity:1,duration:.16,onComplete:function(){layersOn(0)}});
      G.fromTo(wimg,{scaleY:.9,scaleX:1.05},{scaleY:1,scaleX:1,duration:.7,ease:'elastic.out(1,.4)'});
      if(navigator.vibrate) try{navigator.vibrate(8)}catch(e){}
    }});
  }
}
whole.addEventListener('contextmenu',function(e){e.preventDefault()});
whole.addEventListener('pointerdown',function(e){
  if(isOpen||busy||root.classList.contains('is-intro')) return;
  sx0=e.clientX; sy0=e.clientY; tDown=Date.now();
  if(RM||!G){ return }
  pushDown(e.clientX,e.clientY,HOLD);
});
whole.addEventListener('pointermove',function(e){ if(hold&&!fired&&Math.hypot(e.clientX-sx0,e.clientY-sy0)>12) release() });
['pointerup','pointercancel','pointerleave'].forEach(function(ev){ whole.addEventListener(ev,function(e){
  var quick=ev==='pointerup'&&Date.now()-tDown<220&&Math.hypot(e.clientX-sx0,e.clientY-sy0)<12;
  release();
  if(RM&&quick){ see(true); return }
  if(quick&&!fired&&!isOpen&&hint.hidden){ /* atingere scurtă: îi arătăm că se ține apăsat */
    hint.hidden=false; if(G) G.fromTo(hint,{opacity:0,y:6},{opacity:1,y:0,duration:.35,ease:'power2.out'}); setTimeout(hideHint,2600);
  }
}) });
$('[data-see]').addEventListener('click',function(e){ e.preventDefault(); if(isOpen) return;
  if(!G||RM){ see(true); return }
  var r=whole.getBoundingClientRect(); pushDown(r.left+r.width/2,r.top+r.height*.45,.45);
});
xBtn.addEventListener('click',function(){ see(false) });
addEventListener('keydown',function(e){ if(e.key==='Escape'&&isOpen) see(false) });
addEventListener('scroll',function(){ if(isOpen&&scrollY>60) see(false) },{passive:true});

/* ================================================================ DESCHIDEREA: presa pe plită */
var intro=null;
function runIntro(){
  if(RM||!G){ endIntro(); return }
  var mi=L.mi, meat=LY[mi], others=LY.filter(function(o,i){return i!==mi}), H=L.vh*1.3/L.sI;
  cam.k=0; glow._intro=true; render(true);
  var skip=document.createElement('button'); skip.type='button'; skip.className='skipintro'; skip.textContent='Sari peste'; hero.appendChild(skip);
  G.set(others.map(function(o){return o.inn}),{y:-H,opacity:1});
  G.set(meat.inn,{scaleX:.56,scaleY:1.5,y:0});
  G.set(press,{y:-H,opacity:1}); G.set(plate,{opacity:0,scale:.9}); G.set(heat,{opacity:0}); G.set(glow,{opacity:0}); G.set(meat.inn,{opacity:0});
  G.set(shadow,{opacity:0});
  var sp=[]; for(var i=0;i<30;i++){ var s=document.createElement('i'); if(i%5===0) s.className='is-fat'; sparks.appendChild(s); sp.push(s) }
  var tl=G.timeline({onComplete:endIntro}); intro=tl;
  G.set(grill,{opacity:0,scale:1.06});
  tl.to(grill,{opacity:1,scale:1,duration:1.2,ease:'power2.out'},0)
    .to(plate,{opacity:1,scale:1,duration:.4},.4)
    .to(glow,{opacity:.45,duration:1,ease:'sine.inOut'},.3)
    .fromTo(meat.inn,{opacity:0,y:-30},{opacity:1,y:0,duration:.35,ease:'power2.in'},.35)
    .to(meat.inn,{scaleY:1.42,scaleX:.6,duration:.12,yoyo:true,repeat:1,ease:'sine.inOut'},.7)
    .add(function(){steam.classList.add('is-on')},.6)
    /* presa coboară, grea */
    .to(press,{y:0,duration:.42,ease:'power4.in'},1.05)
    /* impactul */
    .addLabel('hit',1.47)
    .set(meat.inn,{scaleX:1.16,scaleY:.78},'hit')
    .to(meat.inn,{scaleX:1,scaleY:1,duration:.7,ease:'elastic.out(1,.35)'},'hit+=.12')
    .fromTo(press,{scaleY:.9,scaleX:1.04},{scaleY:1,scaleX:1,duration:.4,ease:'elastic.out(1,.4)'},'hit')
    .to(glow,{opacity:1,duration:.08,ease:'none'},'hit').to(glow,{opacity:.6,duration:.6,ease:'power2.out'},'hit+=.08')
    .fromTo(grill,{scale:1.012},{scale:1,duration:.5,ease:'power2.out'},'hit')
    .add(function(){shake(); burst(sp)},'hit')
    /* presa pleacă */
    .to(press,{y:-H,duration:.55,ease:'power3.in'},'hit+=.5')
    .to(grill,{opacity:0,scale:.9,duration:1.0,ease:'power2.inOut'},'hit+=.7')
    .to(plate,{opacity:0,duration:.5},'hit+=.7')
    /* camera se trage înapoi, burgerul se construiește */
    .to(cam,{k:1,duration:1.15,ease:'power3.inOut',onUpdate:function(){render(true)}},'hit+=.72');
  var n=LY.length, c=0;
  for(var j=n-1;j>=0;j--){ if(j===mi) continue;
    var o=LY[j], t=tl.labels.hit+.95+c*.1; c++;
    var below=LY.slice(j+1).map(function(x){return x.inn});
    if(j>mi){ /* chifla de jos urcă de dedesubt */
      tl.fromTo(o.inn,{y:H*.7,opacity:0},{y:0,opacity:1,duration:.55,ease:'power3.out'},t-.1);
    } else {
      tl.to(o.inn,{y:0,duration:.44,ease:'power3.in'},t)
        .set(o.inn,{scaleY:.84,scaleX:1.07},t+.44)
        .to(o.inn,{scaleY:1,scaleX:1,duration:.5,ease:'elastic.out(1,.42)'},t+.44);
      if(below.length) tl.to(below,{y:4,duration:.07,yoyo:true,repeat:1},t+.44);
    }
  }
  var tEnd=tl.duration();
  tl.to(shadow,{opacity:.9,duration:.6},tEnd-.6)
    .add(function(){revealInfo()},tEnd-.35);
  var sk=function(){ if(intro&&intro.progress()<1){ intro.progress(1) } };
  skip.addEventListener('click',sk);
  ['wheel','touchmove','keydown'].forEach(function(ev){ window.addEventListener(ev,sk,{once:true,passive:true}) });
  hero.addEventListener('pointerdown',function(e){ if(!e.target.closest('.skipintro')) sk() },{once:true});
}
function burst(sp){
  var m=LY[L.mi].l, R=m.a.w*L.sw*.75;
  sp.forEach(function(s,i){
    var a=Math.PI*(1.05+Math.random()*.9)+(i%2?0:Math.PI*0), side=i%2?1:-1;
    var dx=side*(R*.55+Math.random()*R*.9), up=40+Math.random()*130, fat=s.classList.contains('is-fat');
    G.fromTo(s,{x:side*R*.4,y:0,opacity:1,scale:fat?1:.6+Math.random()*.8},
      {keyframes:{x:[side*R*.4,dx*.6,dx],y:[0,-up,-up*.35+60],opacity:[1,1,0],easeEach:'sine.out'},duration:fat?.7:.55+Math.random()*.5,ease:'none'});
  });
}
function shake(){
  if(!G) return;
  G.timeline().to(scene,{x:-7,y:5,duration:.04}).to(scene,{x:6,y:-4,duration:.04}).to(scene,{x:-4,y:3,duration:.05}).to(scene,{x:2,y:-1,duration:.06}).to(scene,{x:0,y:0,duration:.08});
  if(navigator.vibrate) try{navigator.vibrate(18)}catch(e){}
}
function revealInfo(){
  if(!root.classList.contains('is-intro')) return;
  root.classList.remove('is-intro');
  if(!G||RM) return;
  var ns=$('[data-name] span');
  G.fromTo($('.hero__kick'),{opacity:0,y:10},{opacity:1,y:0,duration:.6,ease:'power3.out'});
  G.fromTo(ns,{yPercent:110},{yPercent:0,duration:.8,ease:'power4.out',delay:.05});
  G.fromTo([$('.hero__desc'),$('.hero__row'),$('.hero__cta')],{opacity:0,y:16},{opacity:1,y:0,duration:.7,ease:'power3.out',stagger:.08,delay:.18});
  G.fromTo($$('.pk',picker),{opacity:0,y:14},{opacity:1,y:0,duration:.6,ease:'power3.out',stagger:.06,delay:.35});
}
function endIntro(){
  cam.k=1; glow._intro=false; render(true);
  var s=$('.skipintro'); if(s) s.remove();
  if(G){ var mi=L.mi; LY.forEach(function(o){G.set(o.inn,{y:0,x:0,scaleX:1,scaleY:1,opacity:1,rotation:0})}); G.set(press,{opacity:0}); G.set(plate,{opacity:0}); G.set(grill,{opacity:0}); G.set(glow,{opacity:1}) }
  steam.classList.add('is-on');
  revealInfo(); intro=null;
  if(ST) ST.refresh();
}

/* ================================================================ TAVA (stare) */
var KEY='snaq.club.tray.v1', LAST='snaq.last.v1';
var tray=rd(KEY)||[];
function save(){wr(KEY,tray)}
function lines(){return tray.filter(function(l){return byId[l.id]&&l.qty>0}).map(function(l){var it=byId[l.id];return {id:l.id,qty:l.qty,name:it.name,price:it.price,sum:l.qty*it.price,thumb:it.thumb}})}
function count(){return lines().reduce(function(a,l){return a+l.qty},0)}
function total(){return lines().reduce(function(a,l){return a+l.sum},0)}
function setQty(id,q){ var l=tray.filter(function(x){return x.id===id})[0]; if(l) l.qty=Math.max(0,q); else if(q>0) tray.push({id:id,qty:q}); tray=tray.filter(function(x){return x.qty>0}); save(); syncTray() }
function add(id,n,from){ if(!byId[id]) return; var l=tray.filter(function(x){return x.id===id})[0]; setQty(id,(l?l.qty:0)+(n||1)); flyFrom(from,id); say(byId[id].name+' e în tavă. '+count()+' '+(count()===1?'produs':'produse')+', '+money(total())+'.') }
function addMany(arr,from){ (arr||[]).forEach(function(x){ var l=tray.filter(function(y){return y.id===x.id})[0]; if(byId[x.id]){ if(l) l.qty+=x.qty; else tray.push({id:x.id,qty:x.qty}) } }); save(); syncTray(); if(from) flyFrom(from,(arr[0]||{}).id) }
function clear(){tray=[];save();syncTray()}
window.SNAQTava={cfg:CFG,byId:byId,fmt:fmt,count:count,total:total,lines:lines,add:add,addMany:addMany,setQty:setQty,clear:clear,rd:rd,wr:wr,LAST:LAST};

var trayBtn=$('.top__tray'), nEl=$('[data-tray-n]'), tbar=$('[data-tbar]');
function syncTray(){
  var c=count(), t=total();
  nEl.hidden=!c; nEl.textContent=c; trayBtn.setAttribute('aria-label',c?'Tava, '+c+(c===1?' produs':' produse')+', '+money(t):'Tava, goală');
  $('[data-tbar-n]').textContent=c+(c===1?' produs':' produse'); $('[data-tbar-t]').textContent=fmt(t);
  syncBar();
  if(modalOpen&&modalOpen.id==='tava'&&S.step==='cart') paint(0);
}
function syncBar(){ var on=count()>0&&!root.classList.contains('is-intro')&&scrollY>hero.offsetHeight*.6; tbar.classList.toggle('is-on',on); tbar.setAttribute('aria-hidden',String(!on)); tbar.inert=!on }
function flyFrom(from,id){
  var it=byId[id]; if(!from||RM||!G) { bump(); return }
  var r=from.getBoundingClientRect(), tr=trayBtn.getBoundingClientRect();
  var img=document.createElement(it&&it.thumb?'img':'span'); img.className='fly';
  if(it&&it.thumb){ img.src=it.thumb; img.alt='' } else { img.style.background='var(--y)' }
  document.body.appendChild(img);
  var x0=r.left+r.width/2-28, y0=r.top+r.height/2-28, x1=tr.left+tr.width/2-28, y1=tr.top+tr.height/2-28;
  G.set(img,{x:x0,y:y0,scale:.6,opacity:0});
  var tl=G.timeline({onComplete:function(){img.remove();bump()}});
  tl.to(img,{opacity:1,scale:1.1,duration:.18,ease:'power2.out'})
    .to(img,{x:x1,duration:.62,ease:'power1.inOut'},.12)
    .to(img,{y:Math.min(y0,y1)-90,duration:.3,ease:'power2.out'},.12).to(img,{y:y1,duration:.32,ease:'power2.in'},.42)
    .to(img,{scale:.35,opacity:.2,duration:.2,ease:'power2.in'},.56);
}
function bump(){ if(G&&!RM){ G.fromTo(trayBtn,{scale:1.22},{scale:1,duration:.6,ease:'elastic.out(1,.35)'}); if(!nEl.hidden) G.fromTo(nEl,{scale:1.5},{scale:1,duration:.5,ease:'back.out(3)'}) } }
$('[data-add-hero]').addEventListener('click',function(e){ add(B.slug,1,e.currentTarget.closest('.hero')?LY[0].el:e.currentTarget); });

/* ================================================================ TAVA (fereastra, 3 pași) */
var TV=$('#tava'), tBody=$('[data-tbody]'), tFoot=$('[data-tfoot]'), tBack=$('[data-back]'), tTitle=$('#tava-t'), tSteps=$$('[data-steps] li');
var S={step:'cart',mode:'pickup',when:'asap',f:{name:'',tel:'',addr:'',note:''},noteOpen:false,err:{}};
window.SNAQCheckout={state:S,open:function(o){openTray(o)}};
function openTray(o){ S.step=S.step==='done'?'cart':S.step; if(S.step!=='cart'&&!count()) S.step='cart'; paint(0); openModal(TV,o) }
var ORDER=['cart','how','send','done'];
function go(step){ var d=ORDER.indexOf(step)-ORDER.indexOf(S.step); S.step=step; paint(d) }
function paint(dir){
  var c=count(), t=total(), h='', f='', title='Tava', back=null;
  if(S.step==='cart'){
    if(!c){ h='<div class="empty"><img src="../img/'+B.slug+'/hero-600.webp" alt="" width="140" height="174"><p>Tava e goală. Alege un smash din meniu.</p></div>';
      f='<button type="button" class="btn btn--y btn--block btn--xl" data-close data-goto-menu>Vezi meniul</button>' }
    else{
      h='<ul class="tl">'+lines().map(function(l){return '<li>'+(l.thumb?'<img src="'+l.thumb+'" alt="" width="48" height="48">':'<span class="mi__ph" aria-hidden="true">'+esc(l.name.charAt(0))+'</span>')+
        '<span class="tl__n">'+esc(l.name)+'<small>'+money(l.price)+'</small></span><span class="qty"><button type="button" data-q="-1" data-id="'+l.id+'" aria-label="Scade '+esc(l.name)+'">−</button><output aria-live="polite">'+l.qty+'</output><button type="button" data-q="1" data-id="'+l.id+'" aria-label="Adaugă încă un '+esc(l.name)+'">+</button></span></li>'}).join('')+'</ul>';
      var rest=MIN-t, pr=clamp(t/MIN,0,1);
      h+='<div class="prog"><p class="prog__t">'+(rest>0?'Mai adaugi <b>'+money(rest)+'</b> și îți livrăm noi.':'Îți putem livra noi comanda.')+' Ridicarea din locație merge oricând.</p><div class="prog__b"><i style="transform:scaleX('+pr+')"></i></div></div>';
      var ups=(CFG.upsell_ids||[]).filter(function(id){return byId[id]&&!tray.some(function(x){return x.id===id})});
      if(ups.length) h+='<div class="ups"><p class="ups__t">Merge lângă</p><div class="ups__l">'+ups.map(function(id){var it=byId[id];return '<button type="button" class="up" data-up="'+id+'"><img class="up__i" src="img/cartofi-alb.webp" alt="" width="64" height="36"><span>'+esc(it.name)+' <small>'+money(it.price)+'</small></span><span class="add add--sm" aria-hidden="true" style="width:36px;height:36px;flex:none">'+PLUS+'</span></button>'}).join('')+'</div></div>';
      h+='<div style="margin-top:16px"><button type="button" class="lnk" data-note aria-expanded="'+S.noteOpen+'">'+(S.f.note?'Mențiunea ta':'Adaugă o mențiune')+'</button>'+
        (S.noteOpen?'<label class="fld" style="margin-top:8px"><span class="sr-only">Mențiuni</span><textarea class="fld__i" data-f="note" rows="3" placeholder="Fără ceapă, sosul separat…">'+esc(S.f.note)+'</textarea></label>':'')+'</div>';
      f='<p class="tot"><span>Total</span><b>'+money(t)+'</b></p><button type="button" class="btn btn--y btn--block btn--xl" data-next>Continuă</button>';
    }
  } else if(S.step==='how'){
    title='Cum primești'; back='cart';
    var del=S.mode==='delivery', canDel=t>=MIN;
    if(del&&!canDel){S.mode='pickup';del=false}
    h='<div class="seg" role="group" aria-label="Cum primești comanda"><button type="button" aria-pressed="'+!del+'" data-mode="pickup"><b>Ridic din locație</b><span>'+esc(CFG.pickup_address)+'</span></button>'+
      '<button type="button" aria-pressed="'+del+'" data-mode="delivery"'+(canDel?'':' disabled')+'><b>Livrare</b><span>'+(canDel?'Livrăm noi':'De la '+MIN+' lei')+'</span></button></div>'+
      fld('name','Prenume','text','given-name')+fld('tel','Telefon','tel','tel')+(del?fld('addr','Adresa','text','street-address'):'')+
      (del?'':'<p class="fld__l">Când vii?</p><div class="seg" style="grid-template-columns:repeat(3,1fr)" role="group" aria-label="Când vii">'+[['asap','Cât mai repede'],['30','În 30 min'],['60','Într-o oră']].map(function(w){return '<button type="button" style="min-height:52px" aria-pressed="'+(S.when===w[0])+'" data-when="'+w[0]+'"><b>'+w[1]+'</b></button>'}).join('')+'</div>');
    f='<p class="tot"><span>Total</span><b>'+money(t)+'</b></p><button type="button" class="btn btn--y btn--block btn--xl" data-next>Vezi mesajul</button>';
  } else if(S.step==='send'){
    title='Trimite'; back='how';
    h='<p class="wa__h">Comanda pleacă pe WhatsApp, ca mesaj. Îl vezi înainte să-l trimiți.</p><div class="wa"><div class="wa__b">'+esc(msg())+'</div></div>'+
      '<p class="demo">Demo: numărul SNAQ se adaugă la lansare. Acum WhatsApp îți cere să alegi cui trimiți.</p>';
    f='<a class="btn btn--y btn--block btn--xl" href="https://wa.me/?text='+encodeURIComponent(msg())+'" target="_blank" rel="noopener" data-wa>Trimite pe WhatsApp</a><button type="button" class="btn btn--o btn--block" style="margin-top:8px" data-sent>Am trimis</button>';
  } else {
    title='Gata';
    h='<div class="empty"><img src="../img/'+B.slug+'/hero-600.webp" alt="" width="140" height="174"><p style="font:400 1.75rem/1 var(--display);text-transform:uppercase;color:var(--ink);margin:0 0 8px">Comanda a plecat</p><p>Îți arătăm aici, pe pagină, când e pe plită, strivită și gata.</p></div>';
    f='<button type="button" class="btn btn--y btn--block btn--xl" data-close>Gata</button>';
  }
  tTitle.textContent=title; tBack.hidden=!back; tBack.onclick=back?function(){go(back)}:null;
  var si=Math.min(2,ORDER.indexOf(S.step)); tSteps.forEach(function(li,i){li.className=i<si?'is-done':i===si?'is-on':''});
  $('[data-steps]').hidden=S.step==='done';
  tBody.innerHTML=h; tFoot.innerHTML=f; bindPane();
  if(dir&&G&&!RM) G.fromTo(tBody,{x:dir*24,opacity:0},{x:0,opacity:1,duration:.32,ease:'power2.out'});
}
function fld(k,l,type,ac){ var e=S.err[k]; return '<label class="fld"><span class="fld__l">'+l+'</span><input class="fld__i" data-f="'+k+'" type="'+type+'" autocomplete="'+ac+'"'+(k==='tel'?' inputmode="tel" placeholder="07xx xxx xxx"':'')+' value="'+esc(S.f[k])+'"'+(e?' aria-invalid="true"':'')+'>'+(e?'<span class="fld__e">'+e+'</span>':'')+'</label>' }
function normTel(v){ v=String(v).replace(/[\s.\-()]/g,''); if(/^\+?40/.test(v)) v='0'+v.replace(/^\+?40/,''); return /^07\d{8}$/.test(v)?v:'' }
function validate(){
  var e={}; if(S.f.name.trim().length<2) e.name='Scrie prenumele, ca să știm a cui e comanda.';
  if(!normTel(S.f.tel)) e.tel='Scrie un număr de mobil, de forma 07xx xxx xxx.';
  if(S.mode==='delivery'&&S.f.addr.trim().length<5) e.addr='Scrie adresa (stradă și număr).';
  S.err=e; return !Object.keys(e).length;
}
function msg(){
  var del=S.mode==='delivery', o=[del?'Comandă SNAQ — LIVRARE':'Comandă SNAQ — RIDICARE ('+{asap:'cât mai repede','30':'în 30 de minute','60':'într-o oră'}[S.when]+')'];
  lines().forEach(function(l){o.push(l.qty+' × '+l.name)});
  o.push('Total: '+money(total())); o.push('Nume: '+S.f.name.trim()+' · Tel: '+S.f.tel.trim());
  if(del) o.push('Adresă: '+S.f.addr.trim()); if(S.f.note.trim()) o.push('Mențiuni: '+S.f.note.trim().replace(/\s*\n\s*/g,' '));
  o.push('Plată: '+(del?'la livrare':'la ridicare')); return o.join('\n');
}
function bindPane(){
  $$('[data-q]',TV).forEach(function(b){b.onclick=function(){var id=b.getAttribute('data-id'),l=tray.filter(function(x){return x.id===id})[0]; setQty(id,(l?l.qty:0)+(+b.getAttribute('data-q'))); paint(0); var nb=$('[data-id="'+id+'"][data-q="'+b.getAttribute('data-q')+'"]',TV); if(nb) nb.focus()}});
  $$('[data-up]',TV).forEach(function(b){b.onclick=function(){var id=b.getAttribute('data-up'); setQty(id,1); paint(0); say(byId[id].name+' e în tavă.')}});
  var nt=$('[data-note]',TV); if(nt) nt.onclick=function(){S.noteOpen=!S.noteOpen; paint(0); var a=$('[data-f="note"]',TV); if(a) a.focus()};
  $$('[data-f]',TV).forEach(function(i){i.oninput=function(){S.f[i.getAttribute('data-f')]=i.value}});
  $$('[data-mode]',TV).forEach(function(b){b.onclick=function(){S.mode=b.getAttribute('data-mode'); S.err={}; paint(0)}});
  $$('[data-when]',TV).forEach(function(b){b.onclick=function(){S.when=b.getAttribute('data-when'); paint(0)}});
  var nx=$('[data-next]',TV); if(nx) nx.onclick=function(){ if(S.step==='cart') go('how'); else if(S.step==='how'){ if(validate()){S.err={};go('send')} else { paint(0); var bad=$('[aria-invalid="true"]',TV); if(bad) bad.focus(); say('Mai e ceva de completat.') } } };
  var wa=$('[data-wa]',TV); if(wa) wa.onclick=function(){ var s=$('[data-sent]',TV); if(s){ s.className='btn btn--d btn--block btn--xl'; s.style.marginTop='8px' } };
  var sent=$('[data-sent]',TV); if(sent) sent.onclick=finish;
}
function finish(){
  var ls=lines(), t=total();
  wr(LAST,{items:ls.map(function(l){return {id:l.id,qty:l.qty}}),total:t,ts:Date.now()});
  try{document.dispatchEvent(new CustomEvent('snaq:order',{detail:{lines:ls,total:t,mode:S.mode}}))}catch(e){}
  clear(); S.step='done'; paint(1);
}

/* ================================================================ MENIUL */
var CAT_IMG={
  'Burgeri':{src:'../img/double-bacon/hero-600.webp',cut:1},
  'Double':{src:'../img/double-el-chapo/hero-600.webp',cut:1},
  'Rolls':{src:'../img/italian-beef-roll/hero-600.webp',cut:1},
  'Cartofi':{src:'img/cartofi-alb.webp'},'Salate':{src:'img/salate-alb.webp'},'Sosuri':{src:'img/sosuri-alb.webp'},'Baby':{src:'img/baby-alb.webp'}
};
function buildMenu(){
  $('[data-feat]').innerHTML=D.burgers.map(function(b){
    return '<article class="fc" style="--g:'+b.glow+'"><span class="fc__badge">'+esc(b.badge||'')+'</span><div class="fc__pic"><img src="../img/'+b.slug+'/hero-600.webp" alt="'+esc(b.name)+'" width="600" height="745" loading="lazy" decoding="async"></div>'+
      '<div class="fc__b"><h3 class="fc__n">'+esc(b.name)+'</h3><p class="fc__d">'+esc(b.desc)+'</p><div class="fc__f"><span class="fc__p">'+fmt(b.price)+'<small>lei</small></span><button type="button" class="add" data-add="'+b.slug+'" aria-label="Adaugă '+esc(b.name)+' în tavă">'+PLUS+'</button></div></div></article>'}).join('');
  var cats=[]; D.items.forEach(function(it){ if(cats.indexOf(it.cat)<0) cats.push(it.cat) });
  var tabs=$('[data-mtabs]'), list=$('[data-mlist]'), sel=cats[0], ban=$('[data-mban]');
  function paintList(){
    var ci=CAT_IMG[sel]; ban.classList.toggle('is-cut',!!(ci&&ci.cut));
    if(ci){ var im=$('img',ban); if(im.getAttribute('src')!==ci.src){ if(G&&!RM){ G.fromTo(im,{opacity:0,scale:1.06},{opacity:1,scale:1,duration:.7,ease:'power3.out'}) } im.src=ci.src } ban.hidden=false; $('figcaption',ban).textContent=ci.cap||'' } else ban.hidden=true;
    tabs.innerHTML=cats.map(function(c){return '<button type="button" class="mt" role="tab" aria-selected="'+(c===sel)+'" data-cat="'+esc(c)+'">'+esc(c)+'</button>'}).join('');
    list.innerHTML=D.items.filter(function(it){return it.cat===sel}).map(function(it){
      return '<li class="mi">'+(it.thumb?'<img class="mi__th" src="'+it.thumb+'" alt="" width="52" height="52" loading="lazy">':'')+
        '<span class="mi__n">'+esc(it.name)+'</span><span class="mi__p">'+fmt(it.price)+'<small>lei</small></span><button type="button" class="add add--sm" data-add="'+it.id+'" aria-label="Adaugă '+esc(it.name)+' în tavă">'+PLUS+'</button></li>'}).join('');
    if(G&&!RM) G.fromTo($$('.mi',list),{opacity:0,y:12},{opacity:1,y:0,duration:.4,stagger:.03,ease:'power2.out'});
  }
  tabs.addEventListener('click',function(e){var b=e.target.closest('[data-cat]'); if(!b) return; sel=b.getAttribute('data-cat'); paintList(); var nb=$('[data-cat="'+sel+'"]',tabs); if(nb){nb.focus({preventScroll:true}); nb.scrollIntoView({inline:'center',block:'nearest',behavior:RM?'auto':'smooth'})}});
  paintList();
  document.addEventListener('click',function(e){ var a=e.target.closest('[data-add]'); if(!a) return; var card=a.closest('.fc'), img=card?$('img',card):(a.closest('.mi')&&$('.mi__th',a.closest('.mi'))); add(a.getAttribute('data-add'),1,img||a); if(G&&!RM) G.fromTo(a,{scale:.8},{scale:1,duration:.5,ease:'elastic.out(1,.4)'}) });
}

/* ================================================================ aplicația: notificările */
function buildApp(){
  var N=[['acum','Comanda ta e gata','Te așteptăm pe Jiului 5. E caldă.'],['ieri','Ai o ștampilă nouă','Mai ai 4 până la burgerul din partea noastră.'],['luni','Comanda ta e pe drum','A plecat de pe Jiului 5. Ajunge caldă.']];
  $('[data-ntfs]').innerHTML=N.map(function(n){return '<div class="ntf"><img src="'+LOGO+'" alt="" width="36" height="36"><span class="ntf__t"><b>'+n[1]+'</b><span>'+n[2]+'</span></span><small>'+n[0]+'</small></div>'}).join('');
  $('[data-app-install]').addEventListener('click',function(){ $('[data-app-hint]').textContent='În demo nu se instalează. La lansare, butonul pune SNAQ pe ecranul telefonului, lângă celelalte aplicații.' });
}

/* ================================================================ apariții la scroll + bara de sus */
function reveals(){
  if(!G||!ST||RM) return;
  $$('.sec__head,.club__head,.app__copy,.local__copy,.local__pic').forEach(function(el){ G.from(el,{opacity:0,y:40,duration:.9,ease:'power3.out',scrollTrigger:{trigger:el,start:'top 86%',once:true}}) });
  ST.batch('.fc',{start:'top 90%',once:true,onEnter:function(b){ G.from(b,{opacity:0,y:60,duration:.9,ease:'power3.out',stagger:.1}); G.from(b.map(function(x){return $('img',x)}),{yPercent:18,rotation:-6,scale:.9,duration:1.1,ease:'power3.out',stagger:.1}) }});
  ST.batch('.perk',{start:'top 92%',once:true,onEnter:function(b){G.from(b,{opacity:0,y:24,duration:.6,ease:'power2.out',stagger:.06})}});
  ST.batch('.ntf',{start:'top 92%',once:true,onEnter:function(b){G.from(b,{opacity:0,x:40,duration:.7,ease:'power3.out',stagger:.12})}});
}
var top=$('#top'), lights=null;
function syncTop(){
  if(!lights) lights=$$('.hero,.menu,.club,.app,.local');
  var y=40, light=lights.some(function(s){var r=s.getBoundingClientRect(); return r.top<=y&&r.bottom>y});
  top.classList.toggle('is-light',light); top.classList.toggle('is-solid',scrollY>8&&(light||P.c>=.999||scrollY>hero.offsetHeight*2.5));
  syncBar();
}
addEventListener('scroll',syncTop,{passive:true});

window.__snaq={get intro(){return intro},P:P,render:render,L:function(){return L},cam:cam};
/* ================================================================ pornire */
B=D.burgers[0]; buildLayers(B); fillInfo(B); buildPicker(); buildMenu(); buildApp(); syncTray();
var ready=function(){
  var ld=$('[data-loader]'); if(ld){ ld.classList.add('is-gone'); setTimeout(function(){ld.remove()},600) }
  window.scrollTo(0,0); layout(); initScroll(); reveals(); syncTop();
  endIntro(); revealInfo();
  var seen=false; try{seen=!!localStorage.getItem('snaq.push.v1')}catch(e){}
  if(!seen&&!RM) setTimeout(function(){ if(isOpen||!hint.hidden) return; hint.hidden=false; if(G) G.fromTo(hint,{opacity:0,y:6},{opacity:1,y:0,duration:.4,ease:'power2.out'}); setTimeout(hideHint,5200) },1400);
};
var imgs=[wimg];
var waitImgs=Promise.all(imgs.map(function(i){return i.decode?i.decode().catch(function(){}):Promise.resolve()}));
var waitFonts=document.fonts&&document.fonts.ready?document.fonts.ready:Promise.resolve();
window.scrollTo(0,0);
Promise.race([Promise.all([waitImgs,waitFonts]),new Promise(function(r){setTimeout(r,1200)})]).then(ready);
var rt=0; addEventListener('resize',function(){ clearTimeout(rt); rt=setTimeout(function(){ layout(); if(ST) ST.refresh() },120) });
})();
