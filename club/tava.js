/* v2 · tava.js — fereastra „Tava" + checkout (3 pași) + ecran „Comandă trimisă" + notificări.
   Se încarcă leneș din v2.js (prima interacțiune sau 5 s după load). Fără server: comanda pleacă ca mesaj WhatsApp (link wa.me),
   iar datele personale nu ajung nicăieri altundeva (nici în URL-ul paginii, nici în vreo cerere de rețea). */
(function(){
'use strict';
var T=window.SNAQTava, CFG=T.cfg, G=window.gsap, ASM=window.SNAQ_ASM||{};
var $=function(s,r){return (r||document).querySelector(s)};
var $$=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))};
var root=$('#tava'); if(!root) return;
var panel=$('.tava__panel',root), titleEl=$('#tava-title',root), backBtn=$('.tava__back',root), stepsEl=$('.steps3',root),
    stageEl=$('.tava__stage',root), bodyEl=$('.tava__body',root), footEl=$('.tava__foot',root), stRegion=$('.tava__live',root);
var MIN=CFG.free_delivery_min||200;
var CK='snaq.contact.v1';
function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function rm(){return T.reduce()}
function money(n){return T.fmt(n)+' lei'}

var ICON={
  x:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>',
  plus:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M12 5v14M5 12h14"/></svg>',
  minus:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M5 12h14"/></svg>',
  check:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>',
  tray:'<svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 30h38l-3 9a2 2 0 0 1-2 1.5H10A2 2 0 0 1 8 39z"/><path d="M13 30c0-8 4.8-13 11-13s11 5 11 13"/><path d="M24 12v5"/></svg>',
  pick:'<svg class="omode__i" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5.5 8.5h13l-1 11.5h-11z"/><path d="M9 8.5V7a3 3 0 0 1 6 0v1.5"/></svg>',
  deliv:'<svg class="omode__i" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 7.5h11V16H3z"/><path d="M14 10.5h3.8L21 13.7V16h-7"/><circle cx="7" cy="17.6" r="1.6"/><circle cx="17" cy="17.6" r="1.6"/></svg>',
  card:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="6" width="18" height="12" rx="2"/><path d="M3 10h18M7 15h3"/></svg>',
  chat:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 5h16v11H9l-5 4z"/></svg>',
  bell:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 16V11a6 6 0 0 1 12 0v5l1.5 2h-15z"/><path d="M10 20.5a2 2 0 0 0 4 0"/></svg>',
  back:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg>'
};

/* ---------- starea ferestrei (în memorie, cât ține sesiunea; formularul trimis se resetează) ---------- */
var S={stage:'cart',mode:null,when:'asap',f:{name:'',tel:'',addr:'',addr2:'',note:''},remember:true,noteOpen:false,touched:{},sent:null,reached:null,dir:1,booted:false};
var WHEN=[['asap','Cât mai repede'],['30','În 30 de minute'],['60','Într-o oră']];
function loadContact(){
  var c=T.rd(CK); if(!c) return;
  S.f.name=c.name||''; S.f.tel=c.tel||''; S.f.addr=c.addr||''; S.f.addr2=c.addr2||''; if(c.mode) S.mode=c.mode;
}
function saveContact(){
  if(S.remember) T.wr(CK,{name:S.f.name,tel:S.f.tel,addr:S.f.addr,addr2:S.f.addr2,mode:S.mode}); else T.del(CK);
}
loadContact();

/* ---------- validare ---------- */
function normTel(v){
  var d=String(v||'').replace(/[\s().\-]/g,'');
  if(/^(\+40|0040)7\d{8}$/.test(d)) d='0'+d.replace(/^(\+40|0040)/,'');
  return /^07\d{8}$/.test(d)?d:null;
}
function fmtTel(d){return d.replace(/^(\d{4})(\d{3})(\d{3})$/,'$1 $2 $3')}
var RULES={
  name:function(v){v=v.trim(); return v.length<2?'Scrie cum te cheamă.':''},
  tel:function(v){ if(!v.trim()) return 'Scrie un număr de telefon la care te putem suna.'; return normTel(v)?'':'Numărul nu pare corect. Scrie-l ca 07xx xxx xxx sau +40 7xx xxx xxx.' },
  addr:function(v){v=v.trim(); return v.length<5?'Scrie adresa la care livrăm (stradă și număr).':''}
};
function fieldsFor(){return S.mode==='delivery'?['name','tel','addr']:['name','tel']}
function showErr(k,msg){
  var inp=$('#f-'+k,root), er=$('#e-'+k,root); if(!inp||!er) return;
  if(msg){er.textContent=msg;er.hidden=false;inp.setAttribute('aria-invalid','true')}
  else{er.textContent='';er.hidden=true;inp.removeAttribute('aria-invalid')}
}
function validateField(k){var m=RULES[k](S.f[k]);showErr(k,m);return !m}
function gateOn(){return S.mode==='delivery'&&T.total()<MIN}

/* ---------- mesajul WhatsApp ---------- */
function whenTxt(){return {asap:'cât mai repede','30':'în 30 de minute','60':'într-o oră'}[S.when]}
function buildMsg(lines,total){
  var tel=fmtTel(normTel(S.f.tel)||S.f.tel);
  var head=S.mode==='delivery'?'Comandă SNAQ — LIVRARE':'Comandă SNAQ — RIDICARE ('+whenTxt()+')';
  var out=[head];
  lines.forEach(function(l){out.push(l.qty+' × '+l.name)});
  out.push('Total: '+money(total));
  out.push('Nume: '+S.f.name.trim()+' · Tel: '+tel);
  if(S.mode==='delivery') out.push('Adresă: '+S.f.addr.trim()+(S.f.addr2.trim()?', '+S.f.addr2.trim():''));
  if(S.f.note.trim()) out.push('Mențiuni: '+S.f.note.trim().replace(/\s*\n\s*/g,' '));
  out.push('Plată: '+(S.mode==='delivery'?'la livrare':'la ridicare'));
  return out.join('\n');
}
function waUrl(msg){
  var n=String(CFG.whatsapp_number||'').replace(/\D/g,'');
  return 'https://wa.me/'+n+'?text='+encodeURIComponent(msg);
}

/* ---------- panouri ---------- */
function rowHtml(l){
  var img=l.thumb?'<span class="tl__img"><img src="'+esc(l.thumb)+'" width="52" height="52" alt=""></span>':'';
  return '<li class="tl__row'+(l.thumb?'':' tl__row--noimg')+'" data-id="'+esc(l.id)+'">'+img+
    '<div class="tl__main"><p class="tl__n">'+esc(l.name)+'</p><p class="tl__u">'+money(l.price)+' / buc</p></div>'+
    '<p class="tl__p">'+money(l.line)+'</p>'+
    '<div class="stp" role="group" aria-label="Cantitate, '+esc(l.name)+'"><button type="button" data-d="-1" data-id="'+esc(l.id)+'" aria-label="Scoate unul: '+esc(l.name)+'">'+ICON.minus+'</button><output aria-live="polite">'+l.qty+'</output><button type="button" data-d="1" data-id="'+esc(l.id)+'" aria-label="Adaugă încă unul: '+esc(l.name)+'">'+ICON.plus+'</button></div></li>';
}
function upsellHtml(){
  var hasFries=T.lines().some(function(l){return l.cat==='Cartofi'});
  if(hasFries) return '';
  var ids=(CFG.upsell_ids||[]).filter(function(id){return T.byId[id]}); if(!ids.length) return '';
  return '<div class="ups" data-ups><p class="ups__t">Adaugi cartofi?</p><div class="ups__row">'+ids.map(function(id){var it=T.byId[id];
    return '<div class="ups__it"><span class="ups__n">'+esc(it.name)+'</span><span class="ups__p">'+money(it.price)+'</span><button type="button" class="ups__add" data-ups-add="'+esc(id)+'" aria-label="Adaugă în tavă: '+esc(it.name)+', '+money(it.price)+'">'+ICON.plus+'</button></div>'}).join('')+'</div></div>';
}
function shipHtml(){
  return '<div class="ship" data-ship><div class="ship__top"><span class="ship__ck" aria-hidden="true"><i class="ship__pulse"></i><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path class="ship__path" d="M5 12.5l4.5 4.5L19 7.5"/></svg></span><p class="ship__t" aria-live="polite"></p></div><div class="ship__track" aria-hidden="true"><i class="ship__fill"></i></div></div>';
}
var PANES={};
PANES.cart=function(){
  var ls=T.lines();
  if(!ls.length) return {title:'Tava',steps:0,back:null,
    html:'<div class="empty"><span class="empty__ico">'+ICON.tray+'</span><p class="empty__t">Tava e goală</p><p class="empty__d">Alege un burger din meniu și îl punem aici.</p></div>',
    foot:'<button type="button" class="btn btn--y tava__go" data-menu>Vezi meniul</button>',
    bind:function(p){$('[data-menu]',footEl).onclick=goMenu}};
  return {title:'Tava',steps:1,back:null,
    html:'<ul class="tl">'+ls.map(rowHtml).join('')+'</ul>'+shipHtml()+'<div data-ups-slot>'+upsellHtml()+'</div>'+
      '<p class="tl__tot"><span>Total</span><b data-total>'+money(T.total())+'</b></p><p class="fine">Prețuri orientative; le confirmă SNAQ la preluarea comenzii.</p>'+
      '<p class="alt"><button type="button" class="linkbtn" data-menu>Mai adaugi din meniu</button></p>',
    foot:'<button type="button" class="btn btn--y tava__go" data-next><span data-go-t>Continuă</span></button>',
    bind:function(p){
      $$('[data-menu]',root).forEach(function(b){b.onclick=goMenu});
      $('[data-next]',footEl).onclick=function(){go('how',1)};
      updateShip(false); updateGo(); bindUps();
    }};
};
function updateGo(){var g=$('[data-go-t]',footEl); if(g) g.textContent='Continuă · '+money(T.total())}

PANES.how=function(){
  var pick=S.mode==='pickup', del=S.mode==='delivery', gate=gateOn();
  var h='<div class="omodes" role="radiogroup" aria-label="Cum primești comanda">'+
    '<button type="button" class="omode" role="radio" aria-checked="'+pick+'" tabindex="'+(del?-1:0)+'" data-mode="pickup">'+ICON.pick+'<span class="omode__txt"><span class="omode__t">Ridic din locație</span><span class="omode__d">'+esc(CFG.pickup_address)+'</span></span><span class="omode__dot" aria-hidden="true"></span></button>'+
    '<button type="button" class="omode" role="radio" aria-checked="'+del+'" tabindex="-1" data-mode="delivery">'+ICON.deliv+'<span class="omode__txt"><span class="omode__t">Livrare</span><span class="omode__d">Livrăm noi comenzile de peste '+MIN+' lei</span></span><span class="omode__dot" aria-hidden="true"></span></button></div>';
  if(!pick&&!del) h+='<p class="hint" data-hint>Alege una dintre variante ca să continui.</p>';
  if(gate){
    var rest=MIN-T.total();
    h+='<div class="gate" role="group" aria-label="Livrare sub '+MIN+' lei"><p class="gate__t">Livrăm noi comenzile de peste '+MIN+' lei.</p><p class="gate__d">Mai adaugi <b>'+money(rest)+'</b>.</p>'+
      '<button type="button" class="btn btn--o gate__add" data-menu>Adaugă din meniu</button>'+
      '<p class="gate__or">sau comandă prin</p>'+platHtml()+
      '<p class="alt"><button type="button" class="linkbtn" data-switch-pick>Sau ridici din locație</button></p></div>';
  } else if(pick||del){
    h+='<div class="frm" data-frm>'+
      fld('name','Prenume','given-name','text','')+fld('tel','Telefon','tel','tel','tel')+
      (del?fld('addr','Adresă','street-address','text','')+fld('addr2','Bloc, scară, etaj, interfon (opțional)','address-line2','text',''):'')+
      (pick?'<fieldset class="when"><legend>Când vii?</legend><div class="chips" role="radiogroup" aria-label="Când vii?">'+WHEN.map(function(w,i){return '<button type="button" class="chip" role="radio" aria-checked="'+(S.when===w[0])+'" tabindex="'+(S.when===w[0]?0:-1)+'" data-when="'+w[0]+'">'+w[1]+'</button>'}).join('')+'</div></fieldset>':'')+
      '<div class="note"><button type="button" class="note__btn" aria-expanded="'+S.noteOpen+'" aria-controls="note-box" data-note>'+ICON.plus+'<span>'+(S.f.note?'Mențiune adăugată':'Adaugă o mențiune')+'</span></button><div id="note-box" class="note__box"'+(S.noteOpen?'':' hidden')+'><label for="f-note">Mențiuni</label><textarea id="f-note" name="note" rows="3" maxlength="300" autocomplete="off">'+esc(S.f.note)+'</textarea></div></div>'+
      '<p class="pay">'+ICON.card+'<span>Plătești la '+(del?'livrare':'ridicare')+'.</span></p>'+
      '<label class="chk"><input type="checkbox" data-remember'+(S.remember?' checked':'')+'><span class="chk__box" aria-hidden="true">'+ICON.check+'</span><span>Ține minte datele pe acest telefon</span></label><p class="fine fine--chk">Rămân doar pe acest dispozitiv.</p></div>';
  }
  h+='<p class="how__msg" id="how-msg" role="alert" hidden></p>';
  return {title:'Cum primești comanda?',steps:2,back:'cart',html:h,
    foot:'<button type="button" class="btn btn--y tava__go" data-next>Continuă</button>',
    bind:bindHow};
};
function fld(k,label,ac,type,im){
  var v=S.f[k]||'';
  return '<div class="fld"><label for="f-'+k+'">'+label+'</label><input id="f-'+k+'" name="'+k+'" type="'+type+'"'+(im?' inputmode="'+im+'"':'')+' autocomplete="'+ac+'" value="'+esc(v)+'"'+(k==='name'?' autocapitalize="words"':'')+' aria-describedby="e-'+k+'"'+(k==='addr2'?'':' required')+'><p class="err" id="e-'+k+'" hidden></p></div>';
}
function platHtml(){
  var L=(CFG.links||{});
  return '<div class="plats plats--tava">'+[['glovo','Glovo'],['wolt','Wolt'],['bolt','Bolt']].map(function(p){
    var href=L[p[0]]||''; return '<a class="plat plat--nav" data-platform="'+p[0]+'" href="'+esc(href)+'" target="_blank" rel="noopener noreferrer" aria-label="Comandă pe '+p[1]+'"><span>'+p[1]+'</span></a>'}).join('')+'</div>';
}
function bindHow(p){
  $$('[data-menu]',root).forEach(function(b){b.onclick=goMenu});
  $$('.plat',p).forEach(function(a){a.addEventListener('click',function(e){if(!a.getAttribute('href')) e.preventDefault()})});
  var sw=$('[data-switch-pick]',p); if(sw) sw.onclick=function(){S.mode='pickup';render(false);focusTitle()};
  var rs=$$('.omode',p);
  rs.forEach(function(r,k){
    r.onclick=function(){ if(S.mode===r.dataset.mode) return; S.mode=r.dataset.mode; S.justPicked=true; render(false); var n=$('.omode[data-mode="'+S.mode+'"]',stageEl); if(n) n.focus({preventScroll:true}); revealForm() };
    r.onkeydown=function(e){
      var j=null; if(e.key==='ArrowDown'||e.key==='ArrowRight') j=(k+1)%2; else if(e.key==='ArrowUp'||e.key==='ArrowLeft') j=(k+1)%2; else return;
      e.preventDefault(); e.stopPropagation(); rs[j].click();
    };
  });
  $$('.fld input',p).forEach(function(inp){
    var k=inp.name;
    inp.addEventListener('input',function(){S.f[k]=inp.value; if(S.touched[k]&&RULES[k]) validateField(k)});
    inp.addEventListener('blur',function(){S.touched[k]=true; if(RULES[k]&&fieldsFor().indexOf(k)>-1) validateField(k)});
    inp.addEventListener('focus',function(){keepVisible(inp)});
  });
  $$('[data-when]',p).forEach(function(c,i,all){
    c.onclick=function(){S.when=c.dataset.when;all.forEach(function(x){var on=x===c;x.setAttribute('aria-checked',on);x.tabIndex=on?0:-1})};
    c.onkeydown=function(e){var j=null;if(e.key==='ArrowRight'||e.key==='ArrowDown')j=(i+1)%all.length;else if(e.key==='ArrowLeft'||e.key==='ArrowUp')j=(i-1+all.length)%all.length;else return;e.preventDefault();e.stopPropagation();all[j].click();all[j].focus()};
  });
  var nb=$('[data-note]',p); if(nb) nb.onclick=function(){
    S.noteOpen=!S.noteOpen; nb.setAttribute('aria-expanded',S.noteOpen); var box=$('#note-box',p); box.hidden=!S.noteOpen;
    if(S.noteOpen){ if(G&&!rm()) G.fromTo(box,{opacity:0,y:-6},{opacity:1,y:0,duration:.2,ease:'power2.out'}); $('#f-note',p).focus() }
  };
  var tn=$('#f-note',p); if(tn){ tn.addEventListener('input',function(){S.f.note=tn.value;var sp=$('[data-note] span',p);if(sp)sp.textContent=tn.value?'Mențiune adăugată':'Adaugă o mențiune'}); tn.addEventListener('focus',function(){keepVisible(tn)}) }
  var rem=$('[data-remember]',p); if(rem) rem.onchange=function(){S.remember=rem.checked};
  $('[data-next]',footEl).onclick=submitHow;
  if(G&&!rm()&&S.justPicked){ var f=$('[data-frm],.gate',p); if(f) G.fromTo(f,{opacity:0,y:10},{opacity:1,y:0,duration:.25,ease:'power2.out'}); S.justPicked=false }
}
function revealForm(){}
function submitHow(){
  var msg=$('#how-msg',root);
  function say(t){msg.textContent=t;msg.hidden=false}
  msg.hidden=true;
  if(!S.mode){ say('Alege cum primești comanda.'); var r=$('.omode',stageEl); if(r) r.focus(); return }
  if(gateOn()){ say('Pentru livrare mai adaugi '+money(MIN-T.total())+'. Poți alege și ridicarea din locație.'); var g=$('.gate .btn',stageEl); if(g) g.focus(); return }
  var bad=null;
  fieldsFor().forEach(function(k){S.touched[k]=true; if(!validateField(k)&&!bad) bad=k});
  if(bad){ var f=$('#f-'+bad,root); f.focus(); keepVisible(f); return }
  S.f.tel=fmtTel(normTel(S.f.tel));
  go('send',1);
}

PANES.send=function(){
  var ls=T.lines(), tot=T.total(), msg=buildMsg(ls,tot), url=waUrl(msg), del=S.mode==='delivery';
  var when=del?'Livrare':'Ridicare · '+whenTxt();
  var h='<section class="sum"><div class="sum__h"><h3>Comanda ta</h3><button type="button" class="linkbtn" data-edit="cart">Modifică</button></div><ul class="sum__l">'+
    ls.map(function(l){return '<li><span>'+l.qty+' × '+esc(l.name)+'</span><b>'+money(l.line)+'</b></li>'}).join('')+'</ul><p class="sum__t"><span>Total</span><b>'+money(tot)+'</b></p></section>'+
    '<section class="sum"><div class="sum__h"><h3>'+esc(when)+'</h3><button type="button" class="linkbtn" data-edit="how">Modifică</button></div>'+
    '<p class="sum__p">'+esc(S.f.name.trim())+' · '+esc(S.f.tel)+'</p>'+
    (del?'<p class="sum__p">'+esc(S.f.addr.trim())+(S.f.addr2.trim()?', '+esc(S.f.addr2.trim()):'')+'</p>':'<p class="sum__p">'+esc(CFG.pickup_address)+'</p>')+
    (S.f.note.trim()?'<p class="sum__p sum__p--m">Mențiuni: '+esc(S.f.note.trim())+'</p>':'')+
    '<p class="sum__p sum__p--m">Plătești la '+(del?'livrare':'ridicare')+'.</p></section>'+
    '<p class="prev__lbl" id="prev-l">Mesajul care pleacă pe WhatsApp</p><pre class="prev" aria-labelledby="prev-l" tabindex="0">'+esc(msg)+'</pre>'+
    (CFG.whatsapp_number?'':'<p class="demo">Demo: numărul locației se adaugă la lansare.</p>');
  return {title:'Verifici și trimiți',steps:3,back:'how',html:h,msg:msg,url:url,
    foot:'<a class="btn btn--y tava__go" id="wa-send" href="'+esc(url)+'" target="_blank" rel="noopener">Trimite comanda pe WhatsApp</a>',
    bind:function(p){
      $$('[data-edit]',p).forEach(function(b){b.onclick=function(){go(b.dataset.edit,-1)}});
      $('#wa-send',footEl).addEventListener('click',function(){
        saveContact();
        S.sent={lines:ls,total:tot,msg:msg,url:url,mode:S.mode,when:whenTxt(),slug:pickSlug(ls)};
        setTimeout(function(){go('confirm',1)},80);
      });
    }};
};
function pickSlug(ls){
  for(var i=0;i<ls.length;i++) if(ASM[ls[i].id]) return ls[i].id;
  return 'double-bacon';
}

PANES.confirm=function(){
  var s=S.sent; if(!s) return PANES.cart();
  return {title:'Trimite pe WhatsApp',steps:0,back:null,
    html:'<div class="cf"><span class="cf__ico">'+ICON.chat+'</span><p class="cf__t">Am deschis WhatsApp cu comanda ta.</p><p class="cf__d">Apasă trimite acolo.</p>'+
      '<div class="cf__acts"><a class="linkbtn" href="'+esc(s.url)+'" target="_blank" rel="noopener">Nu s-a deschis? Deschide din nou</a><button type="button" class="linkbtn" data-copy>Copiază mesajul</button><button type="button" class="linkbtn" data-edit>Înapoi la comandă</button></div><p class="cf__m" role="status" data-copy-msg></p></div>',
    foot:'<button type="button" class="btn btn--y tava__go" data-sent>Am trimis</button>',
    bind:function(p){
      $('[data-edit]',p).onclick=function(){go('send',-1)};
      $('[data-copy]',p).onclick=function(){
        var m=$('[data-copy-msg]',p), ok=function(){m.textContent='Mesajul e copiat.'}, no=function(){m.textContent='Nu am putut copia. Selectează textul din pasul anterior.'};
        try{ navigator.clipboard.writeText(s.msg).then(ok,no) }catch(e){no()}
      };
      $('[data-sent]',footEl).onclick=finishOrder;
    }};
};
function finishOrder(){
  var s=S.sent; if(!s) return;
  T.wr(T.LAST,{items:s.lines.map(function(l){return {id:l.id,qty:l.qty}}),total:s.total,ts:Date.now()});
  try{document.dispatchEvent(new CustomEvent('snaq:order',{detail:{lines:s.lines,total:s.total,mode:s.mode}}))}catch(e){} /* club.js: ștampila + starea comenzii (demo) */
  S.stage='done';
  T.clear(); T.syncReorder();
  /* formularul trimis se resetează (datele de contact rămân doar dacă omul a bifat „Ține minte") */
  S.mode=null; S.when='asap'; S.f.note=''; S.noteOpen=false; S.touched={}; S.reached=null;
  if(!S.remember){S.f.name=S.f.tel=S.f.addr=S.f.addr2=''} else loadContact();
  render(true,1);
}

PANES.done=function(){
  var s=S.sent||{lines:[],total:0,mode:'pickup',when:'',slug:'double-bacon'}, del=s.mode==='delivery';
  var h='<div class="done"><div class="asm" data-asm aria-hidden="true"></div><h3 class="done__t" tabindex="-1">Comandă trimisă</h3><p class="done__d">Ai trimis comanda pe WhatsApp.</p>'+
    '<ul class="sum__l done__l">'+s.lines.map(function(l){return '<li><span>'+l.qty+' × '+esc(l.name)+'</span><b>'+money(l.line)+'</b></li>'}).join('')+'</ul>'+
    '<p class="sum__t"><span>Total</span><b>'+money(s.total)+'</b></p><p class="sum__p sum__p--m">'+(del?'Livrare':'Ridicare · '+esc(s.when))+' · Plată la '+(del?'livrare':'ridicare')+'</p>'+
    notifyHtml()+'</div>';
  return {title:'Comandă trimisă',steps:0,back:null,html:h,
    foot:'<button type="button" class="btn btn--y tava__go" data-close>Gata</button>',
    bind:function(p){ playAssembly($('[data-asm]',p),s.slug); bindNotify(p,s) }};
};

/* ---------- notificări + instalare (cerute doar la apăsarea unui buton) ---------- */
function notifyHtml(){
  var A=T.app, sup='Notification' in window, iosBr=A.needsIosHint();
  if(iosBr) return '<div class="ncard"><span class="ncard__ico">'+ICON.bell+'</span><div><p class="ncard__t">Vrei să știi când e gata?</p><p class="ncard__d">Instalează SNAQ pe telefon: te anunțăm când e gata și primești ofertele din locație.</p><p class="ncard__i">Apasă '+A.shareIcon+' Partajează, apoi «Adaugă pe ecranul principal».</p></div></div>';
  if(!sup&&!A.canInstall()) return '';
  var perm=sup?Notification.permission:'default';
  var txt=A.standalone?'Pornește notificările: te anunțăm când e gata și primești ofertele din locație.':'Instalează SNAQ pe telefon: te anunțăm când e gata și primești ofertele din locație.';
  var btns='';
  if(A.canInstall()) btns+='<button type="button" class="btn btn--o" data-ncard-install>Instalează aplicația</button>';
  if(sup&&perm!=='denied') btns+='<button type="button" class="btn '+(A.canInstall()?'btn--o':'btn--o')+'" data-ncard-notify>Anunță-mă când e gata</button>';
  return '<div class="ncard"><span class="ncard__ico">'+ICON.bell+'</span><div><p class="ncard__t">Vrei să știi când e gata?</p><p class="ncard__d">'+txt+'</p>'+(perm==='denied'?'<p class="ncard__i">Notificările sunt blocate în browser. Le poți porni din setările site-ului.</p>':'')+'<div class="ncard__b">'+btns+'</div><p class="ncard__m" role="status" data-ncard-msg></p></div></div>';
}
function abs(p){return new URL(p,location.href).href}
function localNotify(total){
  var title='SNAQ · Am notat comanda ta.', opts={body:'Total '+money(total)+'.',icon:abs('icons/icon-192.png'),badge:abs('icons/icon-192.png'),tag:'snaq-order',data:{url:abs('./')}};
  var fallback=function(){try{new Notification(title,opts)}catch(e){}};
  if(!('serviceWorker' in navigator)){fallback();return Promise.resolve()}
  var rdy=T.app.reg?Promise.resolve(T.app.reg):navigator.serviceWorker.ready;
  var to=new Promise(function(_,rej){setTimeout(function(){rej(new Error('no sw'))},1500)});
  return Promise.race([rdy,to]).then(function(r){return r.showNotification(title,opts)}).catch(fallback);
}
function bindNotify(p,s){
  var m=$('[data-ncard-msg]',p);
  var ins=$('[data-ncard-install]',p); if(ins) ins.onclick=function(){T.app.install().then(function(o){ if(o==='accepted'&&m) m.textContent='Aplicația se instalează.'; ins.hidden=true })};
  var nb=$('[data-ncard-notify]',p); if(nb) nb.onclick=function(){
    Notification.requestPermission().then(function(r){
      if(r==='granted'){ localNotify(s.total); if(m) m.textContent='Notificările sunt pornite pe acest telefon.'; nb.hidden=true }
      else if(m) m.textContent='Notificările sunt blocate. Le poți porni din setările browserului.';
    }).catch(function(){ if(m) m.textContent='Nu am putut porni notificările.' });
  };
}

/* ---------- momentul mare: straturile cad, se asamblează, smash, bifă ---------- */
var asmTl=null;
function playAssembly(box,slug){
  var d=ASM[slug]; if(!box||!d) return;
  var imgs=d.layers.map(function(l,k){return '<img class="asm__l" alt="" src="../img/'+slug+'/'+l.f+'" style="z-index:'+(d.layers.length-k)+';left:'+l.l+'%;top:'+l.t+'%;width:'+l.w+'%">'}).join('');
  box.innerHTML='<div class="asm__stack" style="aspect-ratio:'+d.ar+'">'+imgs+'</div><span class="asm__ck"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path class="asm__path" d="M5 12.5l4.5 4.5L19 7.5"/></svg></span>';
  var st=$('.asm__stack',box), ls=$$('.asm__l',box), ck=$('.asm__ck',box), path=$('.asm__path',box), t=$('.done__t',root), dd=$('.done__d',root);
  var L=path.getTotalLength?path.getTotalLength():24;
  path.style.strokeDasharray=L;
  if(!G||rm()){ // doar fade
    path.style.strokeDashoffset=0;
    if(G) G.fromTo([box,t],{opacity:0},{opacity:1,duration:.25}); return;
  }
  G.set(ls,{opacity:0}); G.set(ck,{opacity:0}); G.set(path,{strokeDashoffset:L}); G.set([t,dd],{opacity:0,y:8});
  var ready=imgs.length?Promise.all(ls.map(function(i){return i.decode?i.decode().catch(function(){}):Promise.resolve()})):Promise.resolve();
  var guard=new Promise(function(r){setTimeout(r,1200)});
  Promise.race([ready,guard]).then(function(){
    if(!root.classList.contains('is-open')||S.stage!=='done') return;
    if(asmTl) asmTl.kill();
    var tl=asmTl=G.timeline({delay:.1}), rev=ls.slice().reverse();
    rev.forEach(function(im,k){ tl.fromTo(im,{y:-250-k*14,opacity:0,rotation:(k%2?1:-1)*7},{y:0,opacity:1,rotation:0,duration:.34,ease:'power2.in'},k*.07) });
    tl.to(st,{scaleY:.85,scaleX:1.07,duration:.09,ease:'power2.in',transformOrigin:'50% 100%'})
      .to(st,{scaleY:1,scaleX:1,duration:.3,ease:'elastic.out(1,.45)'})
      .fromTo(ck,{scale:.4,opacity:0},{scale:1,opacity:1,duration:.24,ease:'back.out(2.2)'},'-=.22')
      .to(path,{strokeDashoffset:0,duration:.28,ease:'power2.out'},'<.04')
      .to([t,dd],{opacity:1,y:0,duration:.25,stagger:.05,ease:'power2.out'},'<');
  });
}

/* ---------- bara de progres spre livrarea proprie ---------- */
function updateShip(animate){
  var sh=$('[data-ship]',root); if(!sh) return;
  var tot=T.total(), r=Math.min(1,tot/MIN), reached=tot>=MIN;
  var fill=$('.ship__fill',sh), txt=$('.ship__t',sh), ck=$('.ship__ck',sh), path=$('.ship__path',sh), pulse=$('.ship__pulse',sh);
  txt.innerHTML=reached?'Îți livrăm noi comanda.':'Mai adaugi <b>'+money(MIN-tot)+'</b> și îți livrăm noi';
  sh.classList.toggle('is-done',reached);
  sh.setAttribute('data-ratio',r.toFixed(3));
  var L=path.getTotalLength?path.getTotalLength():24; path.style.strokeDasharray=L;
  var firstTime=S.reached===null, was=!!S.reached; S.reached=reached;
  if(!G||rm()||!animate||firstTime){
    if(G) G.set(fill,{scaleX:r}); else fill.style.transform='scaleX('+r+')';
    path.style.strokeDashoffset=reached?0:L; return;
  }
  G.to(fill,{scaleX:r,duration:.55,ease:'power3.out',overwrite:true});
  if(reached&&!was){
    G.fromTo(path,{strokeDashoffset:L},{strokeDashoffset:0,duration:.35,ease:'power2.out',delay:.3});
    G.fromTo(ck,{scale:.7},{scale:1,duration:.4,ease:'back.out(2.4)',delay:.3});
    G.fromTo(pulse,{scale:.8,opacity:.65},{scale:2.1,opacity:0,duration:.6,ease:'power2.out',delay:.3});
  } else if(!reached&&was){ G.to(path,{strokeDashoffset:L,duration:.15}) }
}

/* ---------- randare + tranziții ---------- */
var STEPNAMES=['Tava','Cum primești','Trimite'];
function renderSteps(n){
  stepsEl.hidden=!n; if(!n) return;
  var cur=n;
  $$('.steps3__i',stepsEl).forEach(function(li,i){
    var k=i+1; li.classList.toggle('is-on',k===cur); li.classList.toggle('is-done',k<cur);
    li.setAttribute('aria-current',k===cur?'step':'false');
    $('.steps3__n',li).innerHTML=k<cur?ICON.check:String(k);
  });
  var f=$('.steps3__fill',stepsEl), r=cur/3;
  if(G&&!rm()) G.to(f,{scaleX:r,duration:.4,ease:'power2.out',overwrite:true}); else if(G) G.set(f,{scaleX:r}); else f.style.transform='scaleX('+r+')';
}
function render(anim,dir){
  var spec=PANES[S.stage]();
  var pane=document.createElement('div'); pane.className='pane'; pane.setAttribute('data-pane',S.stage); pane.innerHTML=spec.html;
  titleEl.textContent=spec.title;
  backBtn.hidden=!spec.back; backBtn.onclick=spec.back?function(){go(spec.back,-1)}:null;
  renderSteps(spec.steps);
  footEl.innerHTML=spec.foot;
  var old=$('.pane',stageEl);
  if(old&&anim&&G){
    dir=dir||1; var d=rm()?0:34;
    $$('.pane',stageEl).forEach(function(o){ if(o!==old) o.remove() });
    old.setAttribute('inert',''); old.setAttribute('aria-hidden','true');
    stageEl.appendChild(pane); G.killTweensOf(old);
    G.to(old,{x:-d*dir,opacity:0,duration:rm()?.12:.2,ease:'power2.in',onComplete:function(){old.remove()}});
    G.fromTo(pane,{x:d*dir,opacity:0},{x:0,opacity:1,duration:rm()?.12:.28,ease:'power2.out',delay:rm()?0:.08,clearProps:'transform'});
    G.fromTo(footEl,{opacity:0},{opacity:1,duration:.2});
  } else { stageEl.innerHTML=''; stageEl.appendChild(pane) }
  bodyEl.scrollTop=0;
  spec.bind(pane);
  if(S.stage==='cart'&&$('.tl',pane)) updateShip(false);
}
function go(stage,dir){S.stage=stage;S.justPicked=false;render(true,dir);focusTitle()}
function focusTitle(){ if(titleEl) titleEl.focus({preventScroll:true}) }
function goMenu(){
  var m=window.SNAQModal; if(m&&m.current) m.close(m.current,{restore:false});
  setTimeout(function(){var el=document.getElementById('meniu'); if(el) el.scrollIntoView({behavior:rm()?'auto':'smooth',block:'start'})},rm()?0:280);
}
function keepVisible(el){ setTimeout(function(){ try{el.scrollIntoView({block:'center',behavior:rm()?'auto':'smooth'})}catch(e){} },260) }

/* ---------- reacții la schimbarea tăvii (din interior sau din altă filă) ---------- */
var lastFocus=null;
function refreshCart(info){
  var ul=$('.tl',stageEl);
  if(!T.count()){ render(false); return }
  if(!ul){ render(false); return }
  var act=document.activeElement, keep=act&&act.closest&&act.closest('.tl')?{id:act.getAttribute('data-id'),d:act.getAttribute('data-d')}:null;
  var prev=$$('.tl__row',ul).map(function(r){return r.dataset.id});
  ul.innerHTML=T.lines().map(rowHtml).join('');
  T.lines().forEach(function(l){ if(prev.indexOf(l.id)<0&&G&&!rm()){var r=$('.tl__row[data-id="'+l.id+'"]',ul); G.from(r,{opacity:0,y:8,duration:.25}); } });
  if(keep){ var b=$('.tl__row[data-id="'+keep.id+'"] [data-d="'+keep.d+'"]',ul)||$('.tl__row [data-d="1"]',ul); if(b) b.focus({preventScroll:true}) }
  var tot=$('[data-total]',stageEl); if(tot) tot.textContent=money(T.total());
  var slot=$('[data-ups-slot]',stageEl); if(slot){ var h=upsellHtml(); if(!h&&slot.innerHTML&&G&&!rm()){ G.to(slot,{opacity:0,duration:.15,onComplete:function(){slot.innerHTML='';G.set(slot,{opacity:1})}}) } else if(!!h!==!!slot.innerHTML){ slot.innerHTML=h; bindUps() } }
  updateShip(true); updateGo();
}
function bindUps(){ $$('[data-ups-add]',stageEl).forEach(function(b){b.onclick=function(){T.add(b.getAttribute('data-ups-add'),1,null)}}) }
T.on(function(info){
  if(!root.classList.contains('is-open')) return;
  if(S.stage==='cart'){ refreshCart(info); bindUps() }
  else if(S.stage==='how'||S.stage==='send'){ if(!T.count()){S.stage='cart';render(false)} else if(S.stage==='how'&&S.mode==='delivery') render(false) }
});
/* pași: delegare pentru stepper în tavă */
root.addEventListener('click',function(e){
  var b=e.target.closest&&e.target.closest('.tl .stp [data-d]'); if(!b) return;
  var id=b.getAttribute('data-id'); T.setQty(id,T.qty(id)+parseInt(b.getAttribute('data-d'),10));
});

/* tastatură mobilă: panoul urcă deasupra tastaturii (visualViewport) */
(function(){
  var vv=window.visualViewport; if(!vv) return;
  function f(){ var kb=Math.max(0,window.innerHeight-vv.height-vv.offsetTop); root.style.setProperty('--kb',kb+'px'); root.classList.toggle('has-kb',kb>80) }
  vv.addEventListener('resize',f); vv.addEventListener('scroll',f);
})();

document.addEventListener('modal:close',function(e){
  if(!e.detail||e.detail.id!=='tava') return;
  if(S.stage==='done') S.stage='cart';
  if(asmTl){asmTl.kill();asmTl=null}
});

window.SNAQCheckout={
  open:function(opener){
    if(S.stage==='confirm'&&S.sent){}
    else if((S.stage==='how'||S.stage==='send')&&T.count()){}
    else S.stage='cart';
    S.reached=null;
    render(false);
    var m=window.SNAQModal; if(m) m.open(root,opener);
    focusTitle();
  },
  state:S, buildMsg:buildMsg, waUrl:waUrl
};
})();
