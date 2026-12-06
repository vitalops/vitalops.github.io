/* company site: nav dropdowns, the mobile menu lock and the lifecycle tabs (src/pages.js) */
(function(){
  var drops=[].slice.call(document.querySelectorAll('.nav-drop'));
  function closeAll(except){drops.forEach(function(d){if(d!==except){d.classList.remove('open');d.querySelector('.nav-drop-btn').setAttribute('aria-expanded','false');}});}
  drops.forEach(function(d){
    var b=d.querySelector('.nav-drop-btn');
    b.addEventListener('click',function(e){e.stopPropagation();var o=!d.classList.contains('open');closeAll(d);d.classList.toggle('open',o);b.setAttribute('aria-expanded',o?'true':'false');});
  });
  document.addEventListener('click',function(e){if(!e.target.closest('.nav-drop'))closeAll();});
  document.addEventListener('keydown',function(e){if(e.key==='Escape')closeAll();});
  var t=document.getElementById('navToggle'),l=document.getElementById('navLinks');
  if(t&&l){
    new MutationObserver(function(){document.body.classList.toggle('nav-open',l.classList.contains('open'));}).observe(l,{attributes:true,attributeFilter:['class']});
    addEventListener('resize',function(){if(innerWidth>1040&&l.classList.contains('open')){l.classList.remove('open');t.setAttribute('aria-expanded','false');}});
  }
  var rail=document.querySelector('.lc-rail');
  if(rail){
    var cards=[].slice.call(rail.querySelectorAll('.lc-card'));
    function pick(c,focus){cards.forEach(function(x){var on=x===c;x.classList.toggle('on',on);x.setAttribute('aria-selected',on?'true':'false');x.tabIndex=on?0:-1;var p=document.getElementById(x.getAttribute('aria-controls'));if(p)p.hidden=!on;});if(focus)c.focus();}
    cards.forEach(function(c,i){c.tabIndex=i?-1:0;c.addEventListener('click',function(){pick(c);});
      c.addEventListener('keydown',function(e){var k=e.key==='ArrowRight'?1:e.key==='ArrowLeft'?-1:0;if(k){e.preventDefault();pick(cards[(i+k+cards.length)%cards.length],true);}});});
  }
})();
/* The banner recording: one Studio screen; a cursor moves and clicks through its places like a session would.
   Without motion (or without the script) the Overview stays as a still. */
(function(){
  var m=document.querySelector('.mock.rec');if(!m||!('IntersectionObserver' in window))return;
  if(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches)return;
  var apps={};[].forEach.call(m.querySelectorAll('.app'),function(a){apps[a.getAttribute('data-scr')]=a;});
  var cap=m.parentNode.parentNode.querySelector('.car-title');
  var CAP={over:'Overview · every workload on every kind of machine',scen:'Scenario · the proposal as edits, before and after',path:'Path · the whole project, down to one stage of a step',chg:'Changes · the evidence for a build'};
  var cur=document.createElement('div');cur.className='vo-cursor';
  cur.innerHTML='<svg viewBox="0 0 20 20" width="20" height="20" aria-hidden="true"><path d="M3 2l12.5 7.2-5.6 1.3-2.7 5.3z" fill="#ffffff" stroke="#0b0e14" stroke-width="1.4" stroke-linejoin="round"/></svg>';
  m.appendChild(cur);
  var tok=null,orig={};
  function Stop(){}
  function sleep(ms,t){return new Promise(function(res,rej){setTimeout(function(){t.x?rej(new Stop()):res();},ms);});}
  function all(root,sel){return [].slice.call(root.querySelectorAll(sel));}
  function txt(root,sel,s){return all(root,sel).filter(function(e){return e.textContent.trim().indexOf(s)===0;})[0];}
  function show(k){for(var n in apps)apps[n].classList.toggle('on',n===k);if(cap)cap.textContent=CAP[k];}
  function at(el,fx,fy){var mr=m.getBoundingClientRect(),sc=(mr.width/m.offsetWidth)||1,r=el.getBoundingClientRect();return [(r.left-mr.left+r.width*(fx==null?.5:fx))/sc,(r.top-mr.top+r.height*(fy==null?.55:fy))/sc];}
  function put(x,y,instant){if(instant){cur.style.transition='none';}cur.style.transform='translate('+x+'px,'+y+'px)';if(instant){cur.offsetWidth;cur.style.transition='';}}
  async function go(el,t,fx,fy){if(!el)return;var p=at(el,fx,fy);put(p[0],p[1]);await sleep(980,t);}
  async function click(el,t,fx,fy){if(!el)return;await go(el,t,fx,fy);var p=at(el,fx,fy),r=document.createElement('div');r.className='vo-ripple';r.style.left=p[0]+'px';r.style.top=p[1]+'px';m.appendChild(r);setTimeout(function(){r.remove();},700);await sleep(240,t);}
  function hov(el,on){if(el)el.classList.toggle('hov',on);}
  function pick(list,el){list.forEach(function(e){e.classList.toggle('sel',e===el);});}
  function reset(){
    all(m,'.hov').forEach(function(e){e.classList.remove('hov');});
    var st=all(apps.path,'.sg2');pick(st,txt(apps.path,'.sg2','Attention'));
    var gp=all(apps.path,'.fn.sel .gr i');pick(gp,gp[0]);
    var last=all(apps.path,'.ladder span');if(last.length)last[last.length-2].textContent='Attention';
  }
  async function run(t){
    put(m.offsetWidth*.62,m.offsetHeight*.78,true);cur.classList.add('on');
    while(!t.x){
      reset();show('over');await sleep(1500,t);
      var cell=apps.over.querySelector('td.prop');await click(cell,t,.5,.45);await sleep(700,t);
      var open=apps.over.querySelector('.ist-prop .run');await go(open,t);hov(open,true);await click(open,t);hov(open,false);
      show('scen');await sleep(1500,t);
      var eds=all(apps.scen,'.sed');await go(eds[1],t,.4);hov(eds[1],true);await sleep(900,t);hov(eds[1],false);
      var holds=all(apps.scen,'.holds .cg');await go(holds[1],t,.3);hov(holds[1],true);await sleep(1300,t);hov(holds[1],false);
      var tab=txt(apps.scen,'.ist-tabs span','Path');await go(tab,t);hov(tab,true);await click(tab,t);hov(tab,false);
      show('path');await sleep(1400,t);
      var gp=all(apps.path,'.fn.sel .gr i');await click(gp[2],t);pick(gp,gp[2]);await sleep(800,t);
      var mlp=txt(apps.path,'.sg2','MLP');await click(mlp,t,.5,.4);pick(all(apps.path,'.sg2'),mlp);
      var last=all(apps.path,'.ladder span');if(last.length)last[last.length-2].textContent='MLP';
      await sleep(1500,t);
      tab=txt(apps.path,'.ist-tabs span','Changes');await go(tab,t);hov(tab,true);await click(tab,t);hov(tab,false);
      show('chg');await sleep(1300,t);
      var rows=all(apps.chg,'.ist-chg .cg');var found=rows.filter(function(e){return e.textContent.indexOf('Your agent found')>=0;})[0];
      await go(rows[4],t,.3);hov(rows[4],true);await sleep(1100,t);hov(rows[4],false);
      await go(found,t,.3);hov(found,true);await sleep(1700,t);hov(found,false);
      tab=txt(apps.chg,'.ist-tabs span','Overview');await go(tab,t);hov(tab,true);await click(tab,t);hov(tab,false);
    }
  }
  function start(){if(tok)return;tok={x:false};run(tok).catch(function(e){if(!(e instanceof Stop))throw e;});}
  function stop(){if(!tok)return;tok.x=true;tok=null;cur.classList.remove('on');reset();show('over');}
  new IntersectionObserver(function(es){es.forEach(function(en){if(en.isIntersecting&&en.intersectionRatio>=.3)start();else stop();});},{threshold:[0,.3,.6]}).observe(m);
})();

/* How it works: the server panel steps through probe results, the model of the chip, the solver and the code. */
(function(){
  var s=document.querySelector('.cs-stg');if(!s||!('IntersectionObserver' in window))return;
  if(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches){s.className='cs-stg st-1';return;}
  var k=0,timer=null,dur=[3200,3000,3800,4400];
  function set(n){s.className='cs-stg st-'+n;}
  function next(){k=(k+1)%4;set(k);timer=setTimeout(next,dur[k]);}
  function go(){if(timer)return;k=0;set(0);timer=setTimeout(next,dur[0]);}
  function stop(){clearTimeout(timer);timer=null;set(0);}
  new IntersectionObserver(function(es){es.forEach(function(e){e.isIntersecting?go():stop();});},{threshold:.25}).observe(s);
})();
/* The stack in 3D: while the section is pinned, scrolling stands up one slab at a time, Studio first, cimo last. */
(function(){
  var sec=document.querySelector('section.stk');if(!sec)return;
  var reduce=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
  var wide=window.matchMedia('(min-width: 900px) and (min-height: 640px)');
  var slabs=[].slice.call(sec.querySelectorAll('.stk-l')),dots=[].slice.call(sec.querySelectorAll('.stk-dots i')),stage=sec.querySelector('.stk-stack');
  var cur=-1;
  function layout(){
    var h=stage.clientHeight,tall=0;slabs.forEach(function(s){tall=Math.max(tall,s.offsetHeight);});
    var pile=tall*0.72+8,gap=Math.max(30,Math.min(84,(h-56-pile-tall*0.72)/3));
    stage.style.setProperty('--gap',gap+'px');
    slabs.forEach(function(s,i){s.style.setProperty('--i',i);s.style.setProperty('--up','0px');s.style.setProperty('--pile',pile+'px');});
  }
  function pick(){
    var r=sec.getBoundingClientRect(),run=sec.offsetHeight-window.innerHeight,p=run>0?Math.min(.9999,Math.max(0,-r.top/run)):0;
    var k=Math.floor(p*slabs.length);if(k===cur)return;cur=k;
    slabs.forEach(function(s,i){s.classList.toggle('on',i===k);});dots.forEach(function(d,i){d.classList.toggle('on',i===k);});
  }
  function on(){
    if(reduce||!wide.matches){sec.classList.remove('stk3d');slabs.forEach(function(s){s.classList.remove('on');});cur=-1;return;}
    sec.classList.add('stk3d');layout();cur=-1;pick();
  }
  on();
  window.addEventListener('scroll',function(){if(sec.classList.contains('stk3d'))pick();},{passive:true});
  window.addEventListener('resize',on);if(wide.addEventListener)wide.addEventListener('change',on);
})();
