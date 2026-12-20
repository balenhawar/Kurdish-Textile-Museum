// Keeps the system working with no internet, and even if the website ever goes offline:
// use the newest version when the site answers normally, otherwise the saved copy.
const C='ktm-v1';const FILES=['./','index.html','manifest.webmanifest','icon-192.png','icon-512.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(FILES)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(self.clients.claim())});
const saved=req=>caches.match(req,{ignoreSearch:true}).then(r=>r||caches.match('index.html'));
self.addEventListener('fetch',e=>{if(e.request.method!=='GET')return;
 e.respondWith(fetch(e.request).then(r=>{
   if(r.ok){const cp=r.clone();caches.open(C).then(c=>c.put(e.request,cp));return r}
   return saved(e.request).then(s=>s||r);   // site error (404/500): keep using the saved copy
 }).catch(()=>saved(e.request)))});
