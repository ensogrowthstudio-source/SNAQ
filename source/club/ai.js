/* ai.js — asistentul SNAQ (DEMO). Conversație simulată, cu răspunsuri pregătite doar din meniul de pe site.
   Nu e legat niciun model sau serviciu. Vorbește strict despre meniu; la orice altceva refuză politicos.
   Fapte folosite: numele, categoriile și prețurile din meniu + descrierile celor 3 burgeri confirmați. Nimic altceva. */
(function(){
'use strict';
var $=function(s,r){return (r||document).querySelector(s)}, $$=function(s,r){return [].slice.call((r||document).querySelectorAll(s))};
var T=window.SNAQTava; if(!T||!T.byId) return;
var G=window.gsap||null, reduce=!!(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches); if(reduce) G=null;
var root=document.documentElement;
var LOGO=(function(){var i=$('.top__logo img');return i?i.src:''})();
var DESC={
  'double-bacon':'O carne Black Angus strivită pe plită, două felii de bacon și cheddar, în chiflă unsă cu unt.',
  'double-el-chapo':'Două cărni Black Angus strivite, cheddar și trei feluri de ceapă, cu sos andalouse.',
  'italian-beef-roll':'Două chiftele Black Angus zdrobite, parmesan, rucola și sos de trufe negre, rulate în lipie crocantă.'
};
var CAT_IMG={'Cartofi':'img/cartofi-alb.webp','Salate':'img/salate-alb.webp','Sosuri':'img/sosuri-alb.webp','Baby':'img/baby-alb.webp'};
function it(id){return T.byId[id]}
function lei(n){return T.fmt(n)+' lei'}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function norm(s){return String(s||'').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g,'').replace(/[^a-z0-9 &]/g,' ').replace(/\s+/g,' ').trim()}
function pick(a){return a[Math.floor(Math.random()*a.length)]}

/* ------------------------------------------------------------ interfața */
var fab=document.createElement('button');
fab.type='button'; fab.className='ai-fab'; fab.setAttribute('aria-haspopup','dialog'); fab.setAttribute('aria-controls','ai');
fab.innerHTML='<span class="ai-fab__i" aria-hidden="true"><i></i><i></i><i></i></span><span class="ai-fab__t">Ce mănânc azi?</span>';
fab.setAttribute('aria-label','Deschide asistentul pentru meniu');
var box=document.createElement('div'); box.className='ai'; box.id='ai'; box.hidden=true;
box.setAttribute('role','dialog'); box.setAttribute('aria-modal','true'); box.setAttribute('aria-labelledby','ai-t');
box.innerHTML='<div class="ai__bg" data-ai-x></div><section class="ai__p">'+
  '<header class="ai__h"><span class="ai__av"><img src="'+LOGO+'" alt=""><i class="ai__on" aria-hidden="true"></i></span>'+
  '<div class="ai__ht"><h2 id="ai-t" tabindex="-1">Asistentul SNAQ</h2><p>Te ajută să alegi din meniu</p></div>'+
  '<button type="button" class="ai__x" data-ai-x aria-label="Închide"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg></button></header>'+
  '<div class="ai__log" data-ai-log role="log" aria-live="polite"></div>'+
  '<div class="ai__chips" data-ai-chips></div>'+
  '<form class="ai__f" data-ai-f><label class="sr-only" for="ai-in">Scrie ce poftă ai</label>'+
  '<input id="ai-in" class="ai__in" autocomplete="off" enterkeyhint="send" placeholder="Scrie ce poftă ai…" maxlength="160">'+
  '<button class="ai__send" type="submit" aria-label="Trimite"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h13M13 6l6 6-6 6"/></svg></button></form>'+
  '<p class="ai__demo">Demo: răspunsuri pregătite din meniul de pe site. Vorbește doar despre meniu.</p></section>';
document.body.appendChild(fab); document.body.appendChild(box);
var log=$('[data-ai-log]',box), chips=$('[data-ai-chips]',box), form=$('[data-ai-f]',box), inp=$('#ai-in',box), panel=$('.ai__p',box);

/* butonul nu acoperă butonul galben din primul ecran și urcă peste bara tăvii */
var heroCta=$('[data-add-hero]'), heroIn=true, mq=matchMedia('(min-width:900px)');
function syncFab(){ var show=mq.matches||!heroIn; fab.classList.toggle('is-on',show&&box.hidden); fab.tabIndex=show?0:-1; fab.setAttribute('aria-hidden',String(!show)) }
if(heroCta&&'IntersectionObserver' in window){ new IntersectionObserver(function(es){ heroIn=es[0].isIntersecting; syncFab() },{threshold:0}).observe(heroCta) } else heroIn=false;
(mq.addEventListener?mq.addEventListener('change',syncFab):mq.addListener(syncFab));
var tbar=$('[data-tbar]');
function syncBar(){ root.classList.toggle('has-tbar',!!(tbar&&tbar.classList.contains('is-on'))) }
if(tbar&&'MutationObserver' in window) new MutationObserver(syncBar).observe(tbar,{attributes:true,attributeFilter:['class']});
syncFab(); syncBar();
/* o singură dată: eticheta „Ce mănânc azi?” se deschide, apoi butonul rămâne rotund */
var SEEN='snaq.ai.v1'; function seen(){try{return localStorage.getItem(SEEN)}catch(e){return 1}}
var peeked=false;
function peek(){ if(peeked||!fab.classList.contains('is-on')) return; peeked=true; fab.classList.add('is-wide'); setTimeout(function(){fab.classList.remove('is-wide')},4200) }
var pk=setInterval(function(){ if(fab.classList.contains('is-on')){ clearInterval(pk); setTimeout(peek,seen()?0:900) } },400);

/* ------------------------------------------------------------ mesajele */
var busy=false, step='start', want={};
function scrollEnd(){ log.scrollTop=log.scrollHeight }
function enter(el){ if(G) G.fromTo(el,{y:14,opacity:0,scale:.97},{y:0,opacity:1,scale:1,duration:.42,ease:'back.out(1.6)',transformOrigin:el.classList.contains('ai__m--me')?'100% 100%':'0 100%'}) }
function me(t){ var m=document.createElement('div'); m.className='ai__m ai__m--me'; m.textContent=t; log.appendChild(m); enter(m); scrollEnd() }
function typing(){ var m=document.createElement('div'); m.className='ai__m ai__m--bot ai__typing'; m.innerHTML='<i></i><i></i><i></i>'; m.setAttribute('aria-label','scrie'); log.appendChild(m); enter(m); scrollEnd(); return m }
function bot(html,opts,delay){
  busy=true; setChips([]);
  return new Promise(function(res){
    var t=typing();
    setTimeout(function(){
      t.remove(); var m=document.createElement('div'); m.className='ai__m ai__m--bot'+(opts&&opts.card?' ai__m--card':''); m.innerHTML=html; log.appendChild(m); enter(m);
      if(opts&&opts.card){ var top=function(){ log.scrollTop=Math.max(0,m.offsetTop-log.offsetTop-56) }; top(); $$('img',m).forEach(function(i){ if(!i.complete) i.addEventListener('load',top,{once:true}) }) } else scrollEnd();
      if(opts&&opts.bind) opts.bind(m);
      busy=false; res(m);
    },reduce?0:(delay||Math.min(1300,520+html.replace(/<[^>]+>/g,'').length*9)));
  });
}
function setChips(list){
  chips.innerHTML='';
  list.forEach(function(c,i){
    var b=document.createElement('button'); b.type='button'; b.className='ai__c'+(c.y?' ai__c--y':''); b.textContent=c.t;
    b.onclick=function(){ if(busy) return; me(c.t); c.go() }; chips.appendChild(b);
    if(G) G.fromTo(b,{y:10,opacity:0},{y:0,opacity:1,duration:.35,delay:.05*i,ease:'power3.out'});
  });
}

/* ------------------------------------------------------------ fluxul: poftă → foame → cartofi → recomandare */
var CRAVE=[
  {t:'Ceva cu bacon',k:'bacon'},{t:'Ceva sățios',k:'big'},{t:'Ceva cu pui',k:'chicken'},
  {t:'Un rulou',k:'roll'},{t:'Ceva mai ușor',k:'light'},{t:'Surprinde-mă',k:'any'}
];
function start(){
  step='crave'; want={};
  bot('Salut. Te ajut să alegi din meniul SNAQ în trei întrebări scurte.<br><b>Ce poftă ai acum?</b>',null,700).then(function(){
    setChips(CRAVE.map(function(c){return {t:c.t,go:function(){ crave(c.k) }}}));
  });
}
function crave(k){
  want.k=k;
  if(k==='light'||k==='chicken'||k==='kids') return recommend();
  step='hunger';
  bot(pick(['Bună alegere.','Se poate.','Am ceva pentru asta.'])+' <b>Cât de foame ți-e?</b>').then(function(){
    setChips([{t:'Normal',go:function(){want.h=1;fries()}},{t:'Mult',go:function(){want.h=2;fries()}},{t:'Foarte mult',go:function(){want.h=3;fries()}}]);
  });
}
function fries(){
  step='fries';
  bot('<b>Iei și cartofi lângă?</b>').then(function(){
    setChips([{t:'Da, cu cartofi',go:function(){want.f=true;recommend()}},{t:'Doar burgerul',go:function(){want.f=false;recommend()}}]);
  });
}
function choose(){
  var k=want.k, h=want.h||1;
  if(k==='bacon') return {main:'double-bacon',alt:h>=2?'big-double-bacon':'egg-bacon',why:h>=2?'Dacă ți-e foarte foame, în meniu e și <b>Big Double Bacon</b>, la '+lei(64)+'.':null};
  if(k==='big') return {main:'double-el-chapo',alt:'triple-smash',why:h>=3?'Pentru foame mare, în meniu e și <b>Triple Smash</b>.':null};
  if(k==='roll') return {main:'italian-beef-roll',alt:'smashed-beef-roll'};
  if(k==='chicken') return {main:'chicken-smash',alt:'smashed-chicken-roll',list:['chicken-smash','double-chicken-smash','smashed-chicken-roll']};
  if(k==='light') return {main:'classic',alt:'salata-chicken-parmesan',list:['classic','salata-chicken-parmesan','salata-greceasca']};
  if(k==='kids') return {main:'cheeseburger',list:['cheeseburger','snaq-dog']};
  if(k==='onion'||k==='sauce') return {main:'double-el-chapo',alt:'el-chapo'};
  if(k==='truffle') return {main:'italian-beef-roll',alt:'truffle-mayo'};
  return {main:pick(['double-bacon','double-el-chapo','italian-beef-roll'])};
}
function recommend(){
  step='rec'; var c=choose(), m=it(c.main); if(!m) return start();
  if(c.list) return listRec(c);
  var side=want.f?it('naked-fries'):null, tot=m.price+(side?side.price:0);
  var intro=pick(['Pentru tine aș alege','Eu aș merge pe','Îți recomand']);
  bot(intro+':').then(function(){
    return bot(card(m,side,tot,c.why),{card:true,bind:bindCard},500);
  }).then(function(){ after(c) });
}
function card(m,side,tot,why){
  var img=DESC[m.id]?'../img/'+m.id+'/hero-1000.webp':(m.hero||m.thumb);
  return '<article class="ai__rec">'+
    (img?'<div class="ai__ph"><img src="'+esc(img)+'" alt="" decoding="async"></div>':'')+
    '<div class="ai__rb"><p class="ai__rk">'+esc(m.cat)+'</p><h3>'+esc(m.name)+'</h3>'+
    (DESC[m.id]?'<p class="ai__rd">'+DESC[m.id]+'</p>':'')+
    '<ul class="ai__ln"><li><span>'+esc(m.name)+'</span><b>'+lei(m.price)+'</b></li>'+(side?'<li><span>'+esc(side.name)+'</span><b>'+lei(side.price)+'</b></li>':'')+'</ul>'+
    (why?'<p class="ai__why">'+why+'</p>':'')+
    '<button type="button" class="btn btn--y ai__add" data-ai-add="'+m.id+(side?','+side.id:'')+'">Adaugă în tavă · '+lei(tot)+'</button></div></article>';
}
function listRec(c){
  var rows=c.list.map(function(id){var x=it(id);return x?'<li><button type="button" class="ai__row" data-ai-add="'+x.id+'">'+thumb(x)+'<span>'+esc(x.name)+'<small>'+esc(x.cat)+'</small></span><b>'+lei(x.price)+'</b><i aria-hidden="true">+</i></button></li>':''}).join('');
  var head=want.k==='light'?'Pentru ceva mai ușor, din meniu aș alege dintre:':want.k==='kids'?'Pentru cei mici, meniul are:':'Cu pui, în meniu ai:';
  bot(head).then(function(){ return bot('<ul class="ai__list">'+rows+'</ul><p class="ai__fine">Atinge ce vrei și intră direct în tavă.</p>',{card:true,bind:bindCard},450) }).then(function(){ after(c) });
}
function thumb(x){
  var src=x.thumb||CAT_IMG[x.cat];
  return src?'<img class="ai__th" src="'+esc(src)+'" alt="" decoding="async">':'<span class="ai__th ai__th--n" aria-hidden="true">'+esc(x.name.replace(/[^A-Za-z]/g,'').slice(0,2))+'</span>';
}
function bindCard(m){
  $$('[data-ai-add]',m).forEach(function(b){
    b.onclick=function(){
      if(b.disabled) return; var ids=b.getAttribute('data-ai-add').split(',');
      ids.forEach(function(id){ T.add(id,1,b) });
      b.disabled=true; b.classList.add('is-done');
      if(b.classList.contains('ai__add')) b.textContent='E în tavă';
      try{ if(navigator.vibrate) navigator.vibrate(12) }catch(e){}
      if(G) G.fromTo(b,{scale:.94},{scale:1,duration:.5,ease:'elastic.out(1,.4)'});
      added(ids);
    };
  });
}
function added(ids){
  var names=ids.map(function(id){return it(id).name}).join(' și ');
  bot('Gata, '+esc(names)+(ids.length>1?' sunt':' e')+' în tavă. Vrei și un sos lângă? Toate sosurile sunt '+lei(7)+'.').then(function(){
    setChips([{t:'Arată-mi sosurile',go:sauces},{t:'Mergi la tavă',y:true,go:goTray},{t:'Altceva',go:start}]);
  });
}
function after(c){
  setChips([{t:'Altă recomandare',go:function(){ want.k=c.main==='double-bacon'?'big':c.main==='double-el-chapo'?'roll':'bacon'; recommend() }},{t:'O iau de la capăt',go:start}]);
}
function sauces(){
  var ids=['andalouse','truffle-mayo','beconnaise','spicy-ketchup','tzatziki','pesto'];
  bot('<div class="ai__sauce">'+ids.map(function(id){var x=it(id);return x?'<button type="button" class="ai__chip2" data-ai-add="'+id+'">'+esc(x.name)+'</button>':''}).join('')+'</div>',{card:true,bind:bindCard},500).then(function(){
    setChips([{t:'Mergi la tavă',y:true,go:goTray},{t:'Altceva',go:start}]);
  });
}
function goTray(){ close(); var b=$('.top__tray'); setTimeout(function(){ if(b) b.click() },320) }

/* ------------------------------------------------------------ text liber: doar meniul */
var NAMES=Object.keys(T.byId).map(function(id){return {id:id,n:norm(T.byId[id].name)}}).sort(function(a,b){return b.n.length-a.n.length});
var KW=[
  [/bacon|becon|slanina/,'bacon'],[/pui|chicken/,'chicken'],[/rulou|roll|lipie|wrap/,'roll'],[/trufe|truffle|italian/,'truffle'],
  [/ceapa|onion/,'onion'],[/usor|light|dieta|salat|putin/,'light'],[/copil|copii|baby|mic(ut|i)? /,'kids'],
  [/satios|foame|mult|mare|dublu|double|triplu|triple|lihnit/,'big'],[/orice|surprinde|recomand|ce imi|ce mananc|nu stiu|alege tu/,'any']
];
var FOOD=/burger|meniu|mancare|mananc|foame|pofta|cartof|fries|sos|salat|pui|vita|carne|angus|bacon|cheddar|branza|ceapa|rulou|roll|pret|cost|lei|ieftin|scump|vegetar|vegan|alerg|gluten|picant|spicy|desert|bautur|suc|cola|bere|apa|meniul|snaq|smash|copii|baby|livr|ridic|comand|tava/;
function answer(raw){
  var t=norm(raw); if(!t) return;
  me(raw);
  if(/^(salut|buna|hei|hey|hello|neata|servus|ceau)\b/.test(t)&&t.split(' ').length<4){ return bot('Salut. Spune-mi ce poftă ai, sau alege mai jos.').then(function(){ setChips(CRAVE.map(function(c){return {t:c.t,go:function(){crave(c.k)}}})) }) }
  /* întrebări de preț pe un produs anume */
  var hit=null; NAMES.some(function(x){ if(x.n.length>2&&t.indexOf(x.n)>=0){hit=x.id;return true} return false });
  if(hit&&/cat|pret|cost|lei/.test(t)){ var x=it(hit); return bot('<b>'+esc(x.name)+'</b> e '+lei(x.price)+'.'+(DESC[hit]?' '+DESC[hit]:'')).then(function(){ setChips([{t:'Adaugă în tavă',y:true,go:function(){ T.add(hit,1,fab); added([hit]) }},{t:'Altceva',go:start}]) }) }
  if(hit){ want={k:'x',f:false}; var y=it(hit); return bot(card(y,null,y.price,null),{card:true,bind:bindCard},600).then(function(){ setChips([{t:'O iau de la capăt',go:start}]) }) }
  if(/vegetar|vegan|alerg|gluten|lactoz|calori|ingredient/.test(t)) return bot('Ingredientele exacte și alergenii îi confirmăm cu SNAQ, ca să nu-ți spun ceva greșit. Din meniu pot să-ți arăt salatele.').then(function(){ setChips([{t:'Arată-mi salatele',go:function(){ want.k='light'; recommend() }},{t:'Altceva',go:start}]) });
  if(/bautur|suc|cola|bere|apa|desert|inghetat/.test(t)) return bot('Pe meniul de pe site am burgeri, rulouri, cartofi, salate, sosuri și meniul pentru copii. Băuturile și deserturile le confirmăm cu SNAQ.').then(function(){ setChips(CRAVE.slice(0,3).map(function(c){return {t:c.t,go:function(){crave(c.k)}}})) });
  if(/cartof|fries/.test(t)) return bot('<ul class="ai__list">'+['naked-fries','cheesy-garlic-fries','crispy-bacon-fries','el-chapo-fries'].map(function(id){var x=it(id);return '<li><button type="button" class="ai__row" data-ai-add="'+id+'">'+thumb(x)+'<span>'+esc(x.name)+'<small>Cartofi</small></span><b>'+lei(x.price)+'</b><i aria-hidden="true">+</i></button></li>'}).join('')+'</ul>',{card:true,bind:bindCard},600).then(function(){ setChips([{t:'Altceva',go:start}]) });
  if(/sos/.test(t)) return sauces();
  if(/ieftin|buget|putini bani|economic/.test(t)){ want.k='light'; return recommend() }
  for(var i=0;i<KW.length;i++){ if(KW[i][0].test(t)){ var k=KW[i][1]; if(k==='onion'||k==='truffle'){ want={k:k,f:false}; return recommend() } return crave(k) } }
  if(FOOD.test(t)) return bot('Hai să găsim ceva. Ce poftă ai?').then(function(){ setChips(CRAVE.map(function(c){return {t:c.t,go:function(){crave(c.k)}}})) });
  /* orice altceva: refuz politicos, înapoi la meniu */
  return bot(pick(['Aici vorbesc doar despre meniul SNAQ.','La asta nu te pot ajuta, eu știu doar meniul SNAQ.'])+' Spune-mi ce poftă ai și îți găsesc ceva bun.').then(function(){
    setChips(CRAVE.slice(0,4).map(function(c){return {t:c.t,go:function(){crave(c.k)}}}));
  });
}
form.addEventListener('submit',function(e){ e.preventDefault(); if(busy) return; var v=inp.value.trim(); if(!v) return; inp.value=''; answer(v) });

/* ------------------------------------------------------------ deschidere / închidere */
var opener=null, started=false;
function open(){
  opener=document.activeElement; box.hidden=false; fab.classList.remove('is-on','is-wide');
  try{localStorage.setItem(SEEN,'1')}catch(e){}
  root.classList.add('ai-open');
  requestAnimationFrame(function(){ box.classList.add('is-open') });
  if(G){ G.fromTo(panel,{y:mq.matches?24:'60%',scale:mq.matches?.96:1,opacity:mq.matches?0:1},{y:0,scale:1,opacity:1,duration:.55,ease:mq.matches?'back.out(1.4)':'expo.out',transformOrigin:'100% 100%'}) }
  setTimeout(function(){ try{ $('#ai-t',box).focus({preventScroll:true}) }catch(e){} },60);
  if(!started){ started=true; start() }
}
function close(){
  if(box.hidden) return;
  box.classList.remove('is-open'); root.classList.remove('ai-open');
  var done=function(){ box.hidden=true; syncFab(); try{ (opener&&opener!==document.body?opener:fab).focus({preventScroll:true}) }catch(e){} };
  if(G) G.to(panel,{y:mq.matches?16:'100%',opacity:mq.matches?0:1,duration:.32,ease:'power2.in',onComplete:done}); else done();
}
fab.addEventListener('click',open);
$$('[data-ai-x]',box).forEach(function(b){ b.addEventListener('click',close) });
box.addEventListener('keydown',function(e){
  if(e.key==='Escape'){ e.preventDefault(); close(); return }
  if(e.key!=='Tab') return;
  var f=$$('button:not([disabled]),input,[tabindex="0"]',panel).filter(function(x){return x.offsetParent!==null}); if(!f.length) return;
  var a=f[0], z=f[f.length-1];
  if(e.shiftKey&&document.activeElement===a){e.preventDefault();z.focus()} else if(!e.shiftKey&&document.activeElement===z){e.preventDefault();a.focus()}
});
window.SNAQAi={open:open,close:close,ask:function(t){ if(box.hidden) open(); setTimeout(function(){answer(t)},started?0:1600) }};
})();
