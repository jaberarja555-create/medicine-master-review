/* ===== Book adapter, end of the closure (src/v2.book.js has the start) ===== */
var _ur2=upgRebuild;upgRebuild=function(){_ur2.apply(this,arguments);v2names();v2tp()};
/* sync status for Settings → «المزامنة» (the Obstetrics code asks window.__obsSync) */
window.__obsSync={act:function(){return !!SYNC},on:function(){return !!SYNC}};window.__obsSyncNow=function(){return syncNow()};
/* About the book (owner, 12 Nov 2026): the front pages are in the poster design (tools/frontpages.py); each tile opens its page as a
   poster picture (content/img/ab_<name>.jpg made by tools/frontshots.js, or the owner's own poster), as in Obstetrics */
ABOUT=[['authors','مؤلفا الكتاب','p'],['reviewers','فريق المراجعة','p'],['edition','عن هذه الطبعة','p'],
  ['howto','كيف تستخدم الكتاب','p'],['tools','أدوات الدراسة','p'],['refs','مراجع الكتاب','p'],
  ['contents','محتويات الكتاب','v2chapters'],['rr','المراجعة السريعة','pg:rr'],['rights','حقوق النشر وشروط الاستخدام','p']].filter(function(a){return a[0]!=='reviewers'||PAGES.some(function(p){return p.id==='reviewers'})}).map(function(a){a.push((BK.aboutImg||{})[a[0]]||BK.cover);return a});
var _ab=R.v2about;R.v2about=function(){_ab();[].forEach.call(document.querySelectorAll('#v2aboutW .abt'),function(b){var a=ABOUT.filter(function(x){return x[0]===b.dataset.k})[0];var im=b.querySelector('.im');if(a&&a[3]&&im)im.style.backgroundImage='url('+a[3]+')'})};
var _aba=ACT.about;ACT.about=function(b){var a=ABOUT.filter(function(x){return x[0]===b.dataset.k})[0];
  if(a&&a[2].indexOf('pg:')===0){var id=a[2].slice(3),i=id==='rr'?(META.rr||1)-1:-1;if(i<0)for(var k=0;k<PAGES.length;k++)if(PAGES[k].id===id&&!PAGES[k].user){i=k;break}if(i>=0)goIdx(i);return}
  _aba(b)};
/* the user manual has no poster pages here; it opens with the steps and the screenshots of this app (content/img/help_*.jpg, tools/help_shots.js) */
UG5=[];
/* bookmarks of the new app sync with the rest (as in Obstetrics: SM key bm) */
if(typeof SM!=='undefined'&&!SM.bm){SM.bm={get:function(){return stj('bm')||{}},set:function(v){stj('bm',v);if(window.__bmSet)window.__bmSet(v)}};try{SMU.bm=SMU.bm||{};SMP.bm=smSnap('bm')}catch(e){}}
/* a page size saved by the old design of this book (pinch or ×1.5 …) is reset once, so the page fits the screen in the new reader (owner, 12 Nov 2026) */
if(!st('v2z')){st('v2z','1');if(st('zoom')){try{localStorage.removeItem(BK.prefix+'-zoom')}catch(e){}if(typeof ZM!=='undefined')ZM='auto'}}

/* the device Back button first returns to the page a topic link was tapped on (app.js xrPush / xrBack, owner 14 Nov 2026) */
var _bo1=backOne;backOne=function(){if(window.__pvClose&&window.__pvClose())return true;var open=['penFly','v2msheet','tocDr','v2tsheet','nsheet','bmMenu','hlbar'].some(function(id){var e=$(id);return e&&!e.hidden})||
    (FNB&&!FNB.hidden)||[].some.call(document.querySelectorAll('.sheet,.nbox,.itx'),function(x){return !x.hidden&&x.offsetParent!==null});
  if(!open&&CURV==='reader'&&window.__xrBack&&window.__xrBack())return true;return _bo1()};
/* Surgical Drugs archived for the House Officer handbook (owner, 14 Nov 2026): drop its search place when the book has no drug pages */
if(!META.dr&&typeof SPLACES!=='undefined'&&SPLACES.filter)SPLACES=SPLACES.filter(function(p){return p[2]!=='a:dr'});

/* About posters follow the app language (owner, 16 Nov 2026: front pages in the chosen language): ab_<name>_en.jpg in English; the
   references are two pages, so their poster shows both (tools/frontshots.js) */
var _vpo=R.v2poster;R.v2poster=function(){_vpo();var w=document.querySelector('#v2posterW .abp');if(!w)return;var im=w.querySelector('img'),en=document.documentElement.getAttribute('data-lang')==='en';
  if(!im)return;var k=(im.getAttribute('src').match(/ab_(\w+)\.jpg/)||[])[1];if(!k)return;var s=en?'_en':'';im.src='img/ab_'+k+s+'.jpg';
  if(k==='refs'){var i2=document.createElement('img');i2.src='img/ab_refs2'+s+'.jpg';i2.alt='';i2.style.marginTop='12px';w.appendChild(i2)}};

/* Home reading card on a page that is not in a topic (a chapter opening page, owner 9 Dec 2026: the card showed no picture): the picture of
   that page's chapter is shown */
var _vhm=R.v2home;R.v2home=function(){_vhm.apply(this,arguments);try{var ph=document.querySelector('#v2homeW .hc3 .ph');if(!ph||ph.style.backgroundImage)return;
  var lp=lastPage(),p=PAGES[lp],ch=p&&(p.ch||(topicAt(lp)||{}).ch);if(ch)ph.style.backgroundImage='url('+chImg(ch)+')'}catch(e){}};
setTimeout(function(){try{if(CURV==='v2home')R.v2home()}catch(e){}},0);
