/* The app's API keys page: the keys in their order, and what each was used for.
   A fragment: pages.py puts it inside the app's script (APP_JS), so $, $$, el, ask, p2, D, small and bindMenu
   are in scope, and api() calls Sadi's server. The keys come from GET /v1/keys and their use from GET /v1/usage,
   by key and day at the viewer's midnight. A key's text goes to the server when it is added, and the page keeps no
   copy: the box is emptied as it is sent. */
var day0=(function(){var d=new Date();d.setHours(0,0,0,0);return d.getTime();})();
var DAYS=150,MON=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
/* The series colours, in a fixed order. A key keeps its colour whatever its place in the list. */
var PAL=['#257de0','#f47230','#00b894','#f2a600','#ee7fac','#008a17','#6a4ce2','#ec4647'];
var PROV={anthropic:'Anthropic'};
var MN={cost:'Cost',tokens:'Tokens',calls:'Calls',errors:'Failed calls',refusals:'Refused calls'};
/* The cost comes whole from the server (its estimate at list prices), so it has no split by kind. */
var TY={tokens:['Input','Output'],calls:['Answered','Failed','Refused'],
  errors:['Key rejected','Billing','Rate limited','Other']};
var MOSTLY=['rejected keys','billing','rate limits','other failures'];
var EK={key:0,billing:1,rate:2,provider:3,request:3};
var keys=[],gone=[],use={};
/* use[key id][days ago] = {c: calls, i: input tokens, o: output tokens, u: dollars, e: failed calls by kind, r: refused calls} */
function slots(){var all=keys.concat(gone).slice().sort(function(a,b){return a.added-b.added;});all.forEach(function(k,i){k.slot=i%PAL.length;});}
function setKeys(list){keys=list.map(function(k){return {id:k.id,name:k.name,prov:k.provider,added:k.added*1000,active:k.active};});slots();}
function loadKeys(){var to=Date.now()/1000,from=day0/1000-(DAYS-1)*86400;
  return Promise.all([api('GET','/v1/keys'),api('GET','/v1/usage?from='+from+'&to='+to+'&step=day&by=key&tz='+(-new Date().getTimezoneOffset()))]).then(function(r){
    var live={};use={};gone=[];r[0].keys.forEach(function(k){live[k.id]=1;});
    r[1].rows.forEach(function(x){var m=/^(\d{4})-(\d\d)-(\d\d)$/.exec(x.period),i,e=[0,0,0,0],f,c,t=x.tokens;if(!m)return;
      i=Math.round((day0-new Date(+m[1],+m[2]-1,+m[3]).getTime())/D);
      for(f in x.calls.failed)e[EK[f]===undefined?3:EK[f]]+=x.calls.failed[f];
      c=x.calls.ok+x.calls.refused+e[0]+e[1]+e[2]+e[3];
      (use[x.key]=use[x.key]||[])[i]={c:c,i:t.input+t.cache_write+t.cache_read,o:t.output,u:x.cost_usd,e:e,r:x.calls.refused};
      if(!live[x.key]&&!gone.some(function(g){return g.id===x.key;}))gone.push({id:x.key,name:x.name||'A removed key',prov:x.provider||'anthropic',added:0,active:false,removed:true});});
    setKeys(r[0].keys);});}
function dateOf(i){var d=new Date(day0);d.setDate(d.getDate()-i);return d;}
function dl(d,y){return d.getDate()+' '+MON[d.getMonth()]+(y?' '+d.getFullYear():'');}
function iso(d){return d.getFullYear()+'-'+p2(d.getMonth()+1)+'-'+p2(d.getDate());}
function c3(x){return x>=100?Math.round(x):x>=10?Math.round(x*10)/10:Math.round(x*100)/100;}
function compact(n){n=Math.round(n);return n<1e4?n.toLocaleString('en-US'):n<1e6?c3(n/1e3)+'K':n<1e9?c3(n/1e6)+'M':c3(n/1e9)+'B';}
function money(v){return '$'+v.toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2});}
function pct(a,b){if(!b)return '–';var p=a/b*100;return p===0?'0%':p<0.05?'<0.1%':p<10?p.toFixed(1)+'%':Math.round(p)+'%';}
function fmt(v,m){return m==='cost'?money(v):compact(v);}
function allKeys(){return keys.concat(gone);}
function errs(t){return t.e[0]+t.e[1]+t.e[2]+t.e[3];}
function sum(id,a,b){var t={c:0,i:0,o:0,u:0,e:[0,0,0,0],r:0},u=use[id]||[],k,x,j;
  for(k=b;k<=a;k++){x=u[k];if(!x)continue;t.c+=x.c;t.i+=x.i;t.o+=x.o;t.u+=x.u;t.r+=x.r;for(j=0;j<4;j++)t.e[j]+=x.e[j];}return t;}
function add2(t,s){var j;t.c+=s.c;t.i+=s.i;t.o+=s.o;t.u+=s.u;t.r+=s.r;for(j=0;j<4;j++)t.e[j]+=s.e[j];return t;}
function parts(x,m){var e=errs(x);return m==='cost'?[x.u]:m==='tokens'?[x.i,x.o]:m==='calls'?[x.c-e-x.r,e,x.r]:m==='errors'?x.e:[x.r];}
function mval(x,m){var p=parts(x,m),t=0,i;for(i=0;i<p.length;i++)t+=p[i];return t;}

/* ---- the keys, in their order ---- */
/* How a key is doing, from its last seven days: what tells a person which key to replace. */
function health(k){var u=use[k.id]||[],i,last=-1,x,first;
  function dead(y){return y&&y.c&&y.e[0]+y.e[1]>=y.c;}
  for(i=0;i<u.length;i++)if(u[i]&&u[i].c){last=i;break;}
  if(last<0)return {lvl:0,text:'Not used yet'};
  x=u[last];
  if(dead(x)){first=last;while(dead(u[first+1]))first++;
    return {lvl:2,text:(x.e[1]>x.e[0]?'Billing problem at ':'Rejected by ')+PROV[k.prov]+' since '+dl(dateOf(first))+'. Replace it.'};}
  var t=sum(k.id,6,0),e=errs(t),top=0,j;
  if(!t.c)return {lvl:0,text:'No calls in the last 7 days'};
  for(j=1;j<4;j++)if(t.e[j]>t.e[top])top=j;
  var bad=e/t.c>=0.05;
  return {lvl:bad?1:0,text:pct(e,t.c)+' errors'+(bad?', mostly '+MOSTLY[top]:'')+' · '+pct(t.r,t.c)+' refusals, last 7 days'};}
function rankOf(k){var n=0,i;for(i=0;i<keys.length;i++){if(keys[i].active)n++;if(keys[i]===k)return k.active?n:0;}return 0;}
function move(from,to,sel){if(to<0||to>=keys.length||to===from)return;var k=keys.splice(from,1)[0];keys.splice(to,0,k);keysList(k.id,sel);
  api('PUT','/v1/keys/order',{order:keys.map(function(x){return x.id;})}).then(function(r){setKeys(r.keys);keysList(k.id,sel);},function(e){oops(e);loadKeys().then(keysView);});}
var dragId=null;
function drag(li,idx){var g=$('.ap-grip',li);
  function clear(){$$('.ap-k').forEach(function(x){x.classList.remove('ot','ob');});}
  g.addEventListener('pointerdown',function(){li.draggable=true;});
  g.addEventListener('pointerup',function(){li.draggable=false;});
  li.addEventListener('dragstart',function(e){dragId=li.getAttribute('data-id');li.classList.add('drag');
    e.dataTransfer.effectAllowed='move';try{e.dataTransfer.setData('text/plain',dragId);}catch(x){}});
  li.addEventListener('dragend',function(){li.draggable=false;li.classList.remove('drag');dragId=null;clear();});
  li.addEventListener('dragover',function(e){if(!dragId||dragId===li.getAttribute('data-id'))return;e.preventDefault();
    var r=li.getBoundingClientRect();clear();li.classList.add(e.clientY<r.top+r.height/2?'ot':'ob');});
  li.addEventListener('drop',function(e){if(!dragId)return;e.preventDefault();var from=-1,i,to=idx+(li.classList.contains('ob')?1:0);
    for(i=0;i<keys.length;i++)if(keys[i].id===dragId)from=i;
    if(from<to)to--;dragId=null;if(from>=0)move(from,to);else keysList();});}
function keysList(focusId,sel){var box=$('#ap-keys'),tpl=$('#ap-krow').content.firstElementChild,act=0;
  keys.forEach(function(k){if(k.active)act++;});
  closeMenu();box.textContent='';
  $('#ap-kwarn').hidden=!(keys.length&&!act);$('#ap-knone').hidden=keys.length>0;$('#ap-klede').hidden=!keys.length;
  var add=$('#ap-kadd'),full=keys.length>=PAL.length;add.disabled=full;add.title=full?'Eight keys at most':'';
  keys.forEach(function(k,idx){var li=tpl.cloneNode(true),r=rankOf(k),h=health(k),rk=$('.ap-rank',li),hh=$('.ap-kh',li),sw=$('input',li),
      pb=$('.ap-pop button',li),pm=$('.ap-menu',li);
    li.setAttribute('data-id',k.id);if(!k.active)li.classList.add('off');
    rk.textContent=r||'';rk.title=r===1?'Used first':r?'Used when the keys above it fail':'Not used';
    $('b',li).textContent=k.name;$('b',li).title='Added '+dl(new Date(k.added),1);
    $('.ap-kp',li).textContent=PROV[k.prov];
    hh.classList.add('l'+h.lvl);$('span',hh).textContent=h.text;
    $('.ap-kst',li).textContent=r===1?'In use':r?'Fallback':'Off';
    sw.checked=k.active;sw.setAttribute('aria-label','Use '+k.name);
    sw.addEventListener('change',function(){k.active=sw.checked;keysList(k.id,'input');
      api('PATCH','/v1/keys/'+k.id,{active:sw.checked}).then(function(r){setKeys(r.keys);keysList(k.id,'input');},function(e){oops(e);loadKeys().then(keysView);});});
    pb.setAttribute('aria-label','More for '+k.name);bindMenu(pb,pm);
    $('[data-a=up]',pm).disabled=idx===0;$('[data-a=down]',pm).disabled=idx===keys.length-1;
    pm.addEventListener('click',function(e){var b=e.target.closest('[data-a]'),a=b&&b.getAttribute('data-a');
      if(a==='up'||a==='down')move(idx,idx+(a==='up'?-1:1),'.ap-pop button');
      else if(a==='rename')keyDialog(k);
      else if(a==='remove')ask('Remove '+k.name+'?','Sadi stops using it at once. What it was used for stays in the record.','Remove',
        function(){api('DELETE','/v1/keys/'+k.id).then(function(r){k.removed=true;k.active=false;gone.push(k);setKeys(r.keys);keysView();},oops);});});
    drag(li,idx);box.appendChild(li);});
  if(focusId&&sel){var f=$('[data-id="'+focusId+'"] '+sel,box);if(f)f.focus();}}
var kd=$('#ap-kdlg'),kform=$('#ap-kform'),kedit=null;
var KNOTE=$('#ap-knote').textContent;
function keyDialog(k){kedit=k||null;kform.reset();$('#ap-knote').textContent=KNOTE;
  $('h2',kd).textContent=k?'Rename key':'Add key';$('#ap-kok').textContent=k?'Save':'Add key';
  $('#ap-kprov-l').hidden=$('#ap-kkey-l').hidden=$('#ap-knote').hidden=!!k;$('#ap-kkey').required=!k;
  if(k)$('#ap-kname').value=k.name;
  if(kd.showModal)kd.showModal();else kd.setAttribute('open','');
  $('#ap-kname').focus();}
/* The key goes to the server, which tries it with the provider before keeping it; the box is emptied as it is sent. */
kform.addEventListener('submit',function(e){e.preventDefault();var n=$('#ap-kname').value.trim(),p=$('#ap-kprov').value,kb=$('#ap-kkey'),key=kb.value,k=kedit,ok=$('#ap-kok'),q;
  kb.value='';if(!n)return;ok.disabled=true;
  q=k?api('PATCH','/v1/keys/'+k.id,{name:n}):api('POST','/v1/keys',{provider:p,name:n,key:key});key='';
  q.then(function(r){ok.disabled=false;kform.reset();setKeys(r.keys);if(kd.close)kd.close();else kd.removeAttribute('open');keysView();},
    function(x){ok.disabled=false;var m=$('#ap-knote');m.hidden=false;m.textContent=x.message||(x.code==='keys_name'?'A name of letters, digits, spaces and . _ - only.':'That key did not work. Check it and try again.');});});
kd.addEventListener('close',function(){kform.reset();});
$('#ap-kclose').addEventListener('click',function(){kform.reset();if(kd.close)kd.close();else kd.removeAttribute('open');});
$('#ap-kadd').addEventListener('click',function(){keyDialog(null);});

/* ---- what the keys were used for ---- */
var U={range:'30',split:'key',step:'auto',metric:'cost',view:'chart',hide:{}};
function agoOf(v,dflt){var m=/^(\d{4})-(\d\d)-(\d\d)$/.exec(v||'');return m?Math.round((day0-new Date(+m[1],+m[2]-1,+m[3]).getTime())/D):dflt;}
function span(){var d=new Date(day0),a,b,t;
  if(U.range==='month'){a=agoOf(iso(new Date(d.getFullYear(),d.getMonth(),1)),0);b=0;}
  else if(U.range==='last'){a=agoOf(iso(new Date(d.getFullYear(),d.getMonth()-1,1)),0);b=agoOf(iso(new Date(d.getFullYear(),d.getMonth(),0)),0);}
  else if(U.range==='custom'){a=agoOf($('#ap-ufrom').value,29);b=agoOf($('#ap-uto').value,0);if(a<b){t=a;a=b;b=t;}}
  else{a=(+U.range)-1;b=0;}
  b=Math.max(0,Math.min(b,DAYS-1));a=Math.max(b,Math.min(a,DAYS-1));return {a:a,b:b};}
function weekOf(d){return Math.floor((Date.UTC(d.getFullYear(),d.getMonth(),d.getDate())/D+3)/7);}
function buckets(sp){var n=sp.a-sp.b+1,step=U.step==='auto'?(n<=45?'day':n<=200?'week':'month'):U.step,out=[],cur=null,i,d,k;
  for(i=sp.a;i>=sp.b;i--){d=dateOf(i);k=step==='day'?i:step==='week'?weekOf(d):d.getFullYear()*12+d.getMonth();
    if(!cur||cur.k!==k){cur={k:k,a:i,b:i,d:d};out.push(cur);}cur.b=i;}
  out.forEach(function(x){x.label=step==='month'?MON[x.d.getMonth()]:dl(x.d);
    x.long=x.a===x.b?dl(x.d,1):dl(x.d)+' to '+dl(dateOf(x.b),1);});
  return {step:step,list:out};}
function build(){var sp=span(),bk=buckets(sp),m=U.metric,ks=allKeys(),S=[],split=U.split,pn=Object.keys(PROV);
  if(split==='type'&&!TY[m])split='none';
  function rec(k,i){return (use[k.id]||[])[i];}
  function add(id,name,color,fn,keep){var tot=0,v=bk.list.map(function(b){var t=0,i;for(i=b.b;i<=b.a;i++)t+=fn(i);tot+=t;return t;});
    if(tot>0||keep)S.push({id:id,name:name,color:color,v:v,total:tot});}
  if(split==='key')ks.forEach(function(k){add(k.id,k.name+(k.removed?' (removed)':''),PAL[k.slot],function(i){var x=rec(k,i);return x?mval(x,m):0;},!k.removed);});
  else if(split==='prov')pn.forEach(function(p,n){add('p_'+p,PROV[p],PAL[n%PAL.length],function(i){var t=0;ks.forEach(function(k){var x=rec(k,i);if(x&&k.prov===p)t+=mval(x,m);});return t;},
    ks.some(function(k){return k.prov===p;}));});
  else if(split==='type')TY[m].forEach(function(nm,n){add('t_'+m+n,nm,PAL[n],function(i){var t=0;ks.forEach(function(k){var x=rec(k,i);if(x)t+=parts(x,m)[n];});return t;},true);});
  else add('all',MN[m],PAL[0],function(i){var t=0;ks.forEach(function(k){var x=rec(k,i);if(x)t+=mval(x,m);});return t;},true);
  return {sp:sp,bk:bk,S:S,split:split};}
function shown(B){return B.S.filter(function(s){return !U.hide[s.id];});}
function capOf(B){return MN[U.metric]+({day:' a day',week:' a week',month:' a month'})[B.bk.step]+({key:', by key',prov:', by provider',type:', by kind',none:''})[B.split];}
function th(row,x){var c=document.createElement('th');c.textContent=x;c.scope='col';row.appendChild(c);return c;}
function td(row,x,small,title){var c=row.insertCell();c.textContent=x;if(small){var s=el('small','',small);c.appendChild(s);}if(title)c.title=title;return c;}
function named(row,name,color){var c=row.insertCell();if(color){var i=el('i');i.style.background=color;c.appendChild(i);}c.appendChild(document.createTextNode(name));return c;}
function sv(t,a){var n=document.createElementNS('http://www.w3.org/2000/svg',t),k;for(k in a)n.setAttribute(k,a[k]);return n;}
function ticks(max,whole){var raw=max/4,mag=Math.pow(10,Math.floor(Math.log(raw)/Math.LN10)),f=raw/mag,st=(f<=1?1:f<=2?2:f<=2.5?2.5:f<=5?5:10)*mag,out=[],v,k=0;
  if(whole)st=Math.max(1,Math.round(st));
  for(v=0;v<max+st*0.999&&k<12;v=st*(++k))out.push(v);return out;}
function axis(v,m,st){return m==='cost'?(v>=1e4?'$'+compact(v):st%1?'$'+v.toFixed(2):'$'+v.toLocaleString('en-US')):compact(v);}
function legend(B){var box=$('#ap-leg');box.textContent='';if(B.S.length<2)return;
  B.S.forEach(function(s,n){var b=el('button'),i=el('i');b.type='button';i.style.background=s.color;b.appendChild(i);b.appendChild(document.createTextNode(s.name));
    b.setAttribute('aria-pressed',U.hide[s.id]?'false':'true');b.title=U.hide[s.id]?'Show in the chart':'Hide from the chart';
    b.addEventListener('click',function(){U.hide[s.id]=!U.hide[s.id];usage();var bs=$$('#ap-leg button');if(bs[n])bs[n].focus();});box.appendChild(b);});}
function chart(B){var box=$('#ap-plot'),W=Math.max(280,box.clientWidth),Ht=232,L=48,R=6,T=10,Bm=24,pw=W-L-R,ph=Ht-T-Bm,S=shown(B),n=B.bk.list.length,m=U.metric,
    max=0,tot=[],i,j;
  for(i=0;i<n;i++){tot[i]=0;for(j=0;j<S.length;j++)tot[i]+=S[j].v[i];if(tot[i]>max)max=tot[i];}
  box.textContent='';
  if(!max){box.appendChild(el('p','ap-none','Nothing in this period.'));return;}
  var tk=ticks(max,m!=='cost'),top=tk[tk.length-1],st=tk[1]||1,
    svg=sv('svg',{width:W,height:Ht,viewBox:'0 0 '+W+' '+Ht,role:'img',tabindex:0,
      'aria-label':capOf(B)+', '+B.bk.list[0].long+' to '+B.bk.list[n-1].long+'. The arrow keys read each bar; the table button shows the same numbers.'}),
    band=pw/n,bw=Math.max(1,Math.min(24,band-Math.max(2,band*0.3))),every=Math.ceil(n/Math.max(1,Math.floor(pw/62))),cols=[],cur=-1,tip=el('div','ap-tip');
  tk.forEach(function(v){var y=Math.round(T+ph-v/top*ph)+0.5,t=sv('text',{x:L-8,y:y+3.5,'text-anchor':'end'});
    svg.appendChild(sv('line',{x1:L,x2:W-R,y1:y,y2:y,'class':v?'g':'b'}));t.textContent=axis(v,m,st);svg.appendChild(t);});
  for(i=0;i<n;i++){var g=sv('g',{'class':'c'}),x=L+band*i+(band-bw)/2,y=T+ph,last=-1,h,gap,yt,r,t;
    for(j=0;j<S.length;j++)if(S[j].v[i]>0)last=j;
    for(j=0;j<S.length;j++){h=S[j].v[i]/top*ph;if(h<=0)continue;gap=j!==last&&h>3?2:0;yt=y-h+gap;
      if(j===last){r=Math.min(4,bw/2,h);
        g.appendChild(sv('path',{'class':'s',fill:S[j].color,d:'M'+x+' '+y+'V'+(yt+r)+'Q'+x+' '+yt+' '+(x+r)+' '+yt+'H'+(x+bw-r)+'Q'+(x+bw)+' '+yt+' '+(x+bw)+' '+(yt+r)+'V'+y+'Z'}));}
      else g.appendChild(sv('rect',{'class':'s',fill:S[j].color,x:x,y:yt,width:bw,height:Math.max(0.5,h-gap)}));
      y-=h;}
    if(i%every===0){var cx=L+band*i+band/2,far=cx+24>W;t=sv('text',{x:far?W-1:cx,y:Ht-6,'text-anchor':far?'end':'middle'});t.textContent=B.bk.list[i].label;g.appendChild(t);}
    svg.appendChild(g);cols.push(g);}
  function at(k){var b=B.bk.list[k],left,tw,x0=L+band*k;cur=k;tip.textContent='';tip.appendChild(el('p','',b.long));
    S.forEach(function(s){var d=el('div'),c=el('i');c.style.background=s.color;d.appendChild(c);d.appendChild(el('b','',fmt(s.v[k],m)));d.appendChild(el('span','',s.name));tip.appendChild(d);});
    if(S.length>1){var d=el('div','t');d.appendChild(el('b','',fmt(tot[k],m)));d.appendChild(el('span','','Total'));tip.appendChild(d);}
    tip.hidden=false;tw=tip.offsetWidth;left=x0+band+10+tw<=W?x0+band+10:x0-10-tw;if(left<0)left=Math.max(0,Math.min(W-tw,x0+band/2-tw/2));
    tip.style.left=left+'px';svg.classList.add('hov');cols.forEach(function(c,q){c.classList.toggle('on',q===k);});}
  function off(){cur=-1;tip.hidden=true;svg.classList.remove('hov');cols.forEach(function(c){c.classList.remove('on');});}
  function point(e){var k=Math.floor((e.clientX-svg.getBoundingClientRect().left-L)/band);if(k<0||k>=n)off();else if(k!==cur)at(k);}
  svg.addEventListener('pointermove',point);svg.addEventListener('pointerdown',point);svg.addEventListener('pointerleave',off);
  svg.addEventListener('focus',function(){if(cur<0)at(n-1);});svg.addEventListener('blur',off);
  svg.addEventListener('keydown',function(e){if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();at(Math.max(0,Math.min(n-1,(cur<0?n-1:cur)+(e.key==='ArrowLeft'?-1:1))));}
    else if(e.key==='Escape')off();});
  tip.hidden=true;box.appendChild(svg);box.appendChild(tip);}
function periods(B){var box=$('#ap-plot'),S=shown(B),m=U.metric,t=el('table','ap-t'),h=t.createTHead().insertRow(),b=t.createTBody(),many=S.length>1,w=el('div','ap-tw ap-tall');
  box.textContent='';th(h,'Period');S.forEach(function(s){th(h,s.name);});if(many)th(h,'Total');
  B.bk.list.forEach(function(k,i){var r=b.insertRow(),tot=0;td(r,k.long);S.forEach(function(s){td(r,fmt(s.v[i],m));tot+=s.v[i];});if(many)td(r,fmt(tot,m));});
  w.appendChild(t);box.appendChild(w);}
function breakdown(B){var t=$('#ap-ubreak'),m=U.metric,ks=allKeys(),rows=[],all={c:0,i:0,o:0,u:0,e:[0,0,0,0],r:0},h,b,f,sumAll=0;
  t.textContent='';h=t.createTHead().insertRow();b=t.createTBody();
  function line(body,nm,color,x){var r=body.insertRow(),e=errs(x);named(r,nm,color);td(r,money(x.u));
    td(r,compact(x.i),null,x.i.toLocaleString('en-US')+' tokens');td(r,compact(x.o),null,x.o.toLocaleString('en-US')+' tokens');td(r,compact(x.c));
    td(r,compact(e),pct(e,x.c),TY.errors.map(function(n,j){return n+' '+x.e[j];}).join(', '));td(r,compact(x.r),pct(x.r,x.c));}
  if(B.split==='type'){th(h,'Kind');th(h,MN[m]);th(h,'Share');B.S.forEach(function(s){sumAll+=s.total;});
    B.S.forEach(function(s){var r=b.insertRow();named(r,s.name,s.color);td(r,fmt(s.total,m));td(r,pct(s.total,sumAll));});
    f=t.createTFoot().insertRow();named(f,'Total');td(f,fmt(sumAll,m));td(f,'');return;}
  th(h,B.split==='key'?'Key':B.split==='prov'?'Provider':'');
  ['Cost','Input','Output','Calls','Errors','Refusals'].forEach(function(x){th(h,x);});
  if(B.split==='key')ks.forEach(function(k){var x=sum(k.id,B.sp.a,B.sp.b);if(x.c||!k.removed)rows.push([k.name+(k.removed?' (removed)':''),PAL[k.slot],x]);});
  else if(B.split==='prov')Object.keys(PROV).forEach(function(p,n){var x={c:0,i:0,o:0,u:0,e:[0,0,0,0],r:0},any=false;
    ks.forEach(function(k){if(k.prov===p){any=true;add2(x,sum(k.id,B.sp.a,B.sp.b));}});if(any)rows.push([PROV[p],PAL[n%PAL.length],x]);});
  ks.forEach(function(k){add2(all,sum(k.id,B.sp.a,B.sp.b));});
  rows.forEach(function(r){line(b,r[0],r[1],r[2]);});
  if(rows.length!==1)line(rows.length?t.createTFoot():b,rows.length?'Total':'All keys',null,all);}
function tile(m,v,s){var b=$('#ap-tiles [data-m='+m+']');$('b',b).textContent=v;$('small',b).textContent=s;b.setAttribute('aria-pressed',m===U.metric?'true':'false');}
function usage(){var has=allKeys().length>0;$('#ap-use').hidden=!has;if(!has)return;
  var B=build(),t={c:0,i:0,o:0,u:0,e:[0,0,0,0],r:0},nd=B.sp.a-B.sp.b+1,e,cost;
  allKeys().forEach(function(k){add2(t,sum(k.id,B.sp.a,B.sp.b));});e=errs(t);cost=t.u;
  tile('cost',money(cost),money(cost/nd)+' a day');
  tile('tokens',compact(t.i+t.o),compact(t.i)+' in · '+compact(t.o)+' out');
  tile('calls',compact(t.c),compact(t.c/nd)+' a day');
  tile('errors',pct(e,t.c),compact(e)+(e===1?' call':' calls'));
  tile('refusals',pct(t.r,t.c),compact(t.r)+(t.r===1?' call':' calls'));
  $('#ap-ucap').textContent=capOf(B);
  $('#ap-uchart').setAttribute('aria-pressed',U.view==='chart'?'true':'false');$('#ap-utable').setAttribute('aria-pressed',U.view==='table'?'true':'false');
  legend(B);if(U.view==='chart')chart(B);else periods(B);breakdown(B);}
/* A name is the customer's own text: it is quoted, and one that a spreadsheet would run as a formula gets a quote mark first. */
function cell(s){s=String(s);if(/^[=+\-@\t\r]/.test(s))s="'"+s;return '"'+s.replace(/"/g,'""')+'"';}
function csv(B){var rows=[['period_start','period_end','key','provider','cost_usd','input_tokens','output_tokens','calls',
    'errors_key_rejected','errors_billing','errors_rate_limited','errors_provider_failed','refusals']];
  B.bk.list.forEach(function(b){allKeys().forEach(function(k){var t=sum(k.id,b.a,b.b);if(!t.c)return;
    rows.push([iso(dateOf(b.a)),iso(dateOf(b.b)),cell(k.name),cell(PROV[k.prov]),t.u.toFixed(2),t.i,t.o,t.c,t.e[0],t.e[1],t.e[2],t.e[3],t.r]);});});
  return rows.map(function(r){return r.join(',');}).join('\n')+'\n';}
function keysView(){keysList();usage();}
function relayout(){if(!$('#v-keys').hidden&&U.view==='chart')usage();}
$('#ap-ufrom').min=$('#ap-uto').min=iso(dateOf(DAYS-1));$('#ap-ufrom').max=$('#ap-uto').max=iso(dateOf(0));
$('#ap-urange').addEventListener('change',function(){U.range=this.value;$('#ap-udates').hidden=U.range!=='custom';
  if(U.range==='custom'&&!$('#ap-ufrom').value){$('#ap-ufrom').value=iso(dateOf(29));$('#ap-uto').value=iso(dateOf(0));}usage();});
$('#ap-ufrom').addEventListener('change',function(){usage();});$('#ap-uto').addEventListener('change',function(){usage();});
$('#ap-usplit').addEventListener('change',function(){U.split=this.value;U.hide={};usage();});
$('#ap-ustep').addEventListener('change',function(){U.step=this.value;usage();});
$$('#ap-tiles button').forEach(function(b){b.addEventListener('click',function(){U.metric=b.getAttribute('data-m');if(U.split==='type')U.hide={};usage();});});
$('#ap-uchart').addEventListener('click',function(){U.view='chart';usage();});
$('#ap-utable').addEventListener('click',function(){U.view='table';usage();});
$('#ap-ucsv').addEventListener('click',function(){var a=el('a'),u=URL.createObjectURL(new Blob([csv(build())],{type:'text/csv'}));
  a.href=u;a.download='sadi-usage.csv';document.body.appendChild(a);a.click();a.remove();setTimeout(function(){URL.revokeObjectURL(u);},2000);});
var rz=null;window.addEventListener('resize',function(){clearTimeout(rz);rz=setTimeout(relayout,120);});
