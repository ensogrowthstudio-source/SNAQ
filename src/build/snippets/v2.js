/* v2 · cele trei moduri de comanda: doar prezentare. Radio (aria-checked), tastatura, „Continuă" -> mesaj inline.
   Starea din sheet se goleste la fiecare deschidere (eveniment order:open din scriptul de stare). Fara alert(), fara navigare. */
(function(){
'use strict';
var MSG='Comanda online e în pregătire.', NONE='Alege mai întâi cum primești comanda.';
function $$(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))}
function rows(w){return $$('.omode',w)}
function setRoving(w){
  var rs=rows(w), cur=rs.filter(function(r){return r.getAttribute('aria-checked')==='true'})[0]||rs[0];
  rs.forEach(function(r){r.tabIndex=(r===cur)?0:-1});
}
function select(w,r,focus){
  rows(w).forEach(function(x){x.setAttribute('aria-checked',x===r?'true':'false')});
  setRoving(w); if(focus) r.focus();
  var m=w.querySelector('.omode__msg'); if(m) m.textContent='';
}
function reset(w){
  rows(w).forEach(function(x){x.setAttribute('aria-checked','false')});
  setRoving(w);
  var m=w.querySelector('.omode__msg'); if(m) m.textContent='';
}
$$('[data-omode]').forEach(function(w){
  rows(w).forEach(function(r,k,all){
    r.addEventListener('click',function(){select(w,r,false)});
    r.addEventListener('keydown',function(e){
      var n=all.length,j=null;
      if(e.key==='ArrowDown'||e.key==='ArrowRight') j=(k+1)%n;
      else if(e.key==='ArrowUp'||e.key==='ArrowLeft') j=(k-1+n)%n;
      else if(e.key==='Home') j=0; else if(e.key==='End') j=n-1; else return;
      e.preventDefault(); e.stopPropagation(); select(w,all[j],true);
    });
  });
  var go=w.querySelector('[data-omode-go]'), m=w.querySelector('.omode__msg');
  if(go&&m) go.addEventListener('click',function(){
    var ok=rows(w).some(function(r){return r.getAttribute('aria-checked')==='true'});
    m.textContent=ok?MSG:NONE;
  });
});
document.addEventListener('order:open',function(){
  var w=document.querySelector('#order [data-omode]'); if(w) reset(w);
});
})();
