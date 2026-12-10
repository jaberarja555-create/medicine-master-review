/* Offline copy, fast opening and quick updates (owner, 12 Nov 2026; the same file in the three books).
   - First opening: the book's page and its small files are saved at once; the pictures are saved in the background (and whenever shown).
   - Every later opening: the saved page opens AT ONCE from the device, with no waiting for the internet (owner, 12 Nov 2026: "the app is
     very slow, especially opening each book"). Pictures and fonts always come from the device.
   - A new version = a new copy of this file (new cache name): the browser finds it in the background at each opening (the page also asks,
     see shell.html), it copies the pictures already saved from the older copy (no download again) and saves only the new page. A book that is not on
     the screen then reloads itself (shell.html); a book the student is looking at shows the new version at its next opening. */
var C='mrr-0',ASSETS=[],H={};   // H = picture path -> hash of its content (build.py)
var SKIP=/^\/(check|activate|sync|release|trial|api\/|admin|audio\/|video\/)|^\/img$/;   // server calls and media, never saved
function fill(c,list){var n=0;function more(){var part=list.splice(0,6);if(!part.length)return Promise.resolve();
  return Promise.all(part.map(function(u){return c.match(u).then(function(m){if(m)return;return fetch(u,{cache:'no-cache'}).then(function(r){if(r.ok)return c.put(u,r)}).catch(function(){})})})).then(more)}return more()}
self.addEventListener('install',function(e){e.waitUntil(caches.open(C).then(function(c){
  var small=ASSETS.filter(function(u){return !/^img\//.test(u)});   // the page, scripts, fonts: needed to open; pictures come after
  return caches.keys().then(function(ks){var old=ks.filter(function(k){return k!==C&&/^(orr|prr|mrr)-/.test(k)&&!/-audio$/.test(k)});
    /* pictures already on the device from an older copy are copied, not downloaded again */
    /* only a picture whose content is unchanged (same hash in both copies) is copied: a picture changed under the same name is downloaded
       again (9 Dec 2026: phones kept showing an old logo because img/v2_logo.webp was copied from the older copy for ever) */
    var base=self.registration.scope;
    return Promise.all(old.map(function(k){return caches.open(k).then(function(o){return o.match('__h').then(function(hm){return hm?hm.json():{}}).catch(function(){return {}}).then(function(oh){
      return o.keys().then(function(rs){return Promise.all(rs.map(function(r){
      if(!/\/img\//.test(r.url))return;var p=r.url.indexOf(base)===0?r.url.slice(base.length):'';if(!p||!H[p]||oh[p]!==H[p])return;
      return o.match(r).then(function(m){if(m)return c.put(r,m)})}))})})})}))}).then(function(){
    return c.put('__h',new Response(JSON.stringify(H),{headers:{'Content-Type':'application/json'}}))}).then(function(){
    return Promise.all(small.map(function(u){return fetch(u,{cache:'no-cache'}).then(function(r){if(r.ok)return c.put(u,r)}).catch(function(){})}))})}).then(function(){return self.skipWaiting()}))});
self.addEventListener('activate',function(e){e.waitUntil(caches.keys().then(function(ks){var old=ks.filter(function(k){return k!==C&&/^(orr|prr|mrr)-/.test(k)&&!/-audio$/.test(k)});
  return Promise.all(old.map(function(k){return caches.delete(k)})).then(function(){return self.clients.claim()}).then(function(){
    caches.open(C).then(function(c){fill(c,ASSETS.filter(function(u){return /^img\//.test(u)}))});   // the remaining pictures, in the background
    /* the open pages are NOT reloaded from here any more (13 Nov 2026: a book on the screen restarted and showed its greeting again);
       each page reloads itself when the student cannot see it (shell.html), otherwise the new version shows at the next opening */
    })}))});
self.addEventListener('fetch',function(e){var r=e.request,u=new URL(r.url);
  if(r.method!=='GET'||r.headers.has('range')||r.destination==='video'||r.destination==='audio')return;
  if(u.origin!==location.origin||SKIP.test(u.pathname))return;
  if(r.mode==='navigate'||/\/(index\.html)?$/.test(u.pathname)){   // the book itself: the saved copy at once; the internet only when nothing is saved yet
    e.respondWith(caches.open(C).then(function(c){return c.match('./').then(function(m){if(m)return m;
      return fetch(r,{cache:'no-cache'}).then(function(res){if(res&&res.ok)c.put('./',res.clone());return res})})}).catch(function(){return fetch(r)}));return}
  /* asked with no-cache (10 Dec 2026): the browser keeps pictures for 4 hours, so a picture changed by a new version was taken from that
     store and then saved here for good (the owner's phone kept the old Cardiology picture); now the server is asked (a small 304 when unchanged) */
  e.respondWith(caches.match(r).then(function(m){return m||fetch(r,{cache:'no-cache'}).then(function(res){if(res&&res.ok){var cp=res.clone();caches.open(C).then(function(c){c.put(r,cp)})}return res})}))});
