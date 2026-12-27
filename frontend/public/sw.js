/* Privacy-first PWA shell cache: never cache API responses or authenticated pages. */
// Bump this whenever the deployed application shell changes so installed clients
// do not keep serving an older JavaScript bundle from the static cache.
const VERSION='munipermit-static-v3';
const SHELL=['/offline.html','/icon.svg','/manifest.webmanifest'];
self.addEventListener('install',event=>{event.waitUntil(caches.open(VERSION).then(cache=>cache.addAll(SHELL)).then(()=>self.skipWaiting()));});
self.addEventListener('activate',event=>{event.waitUntil(Promise.all([caches.keys().then(keys=>Promise.all(keys.filter(key=>key.startsWith('munipermit-static-')&&key!==VERSION).map(key=>caches.delete(key)))),self.clients.claim()]));});
self.addEventListener('fetch',event=>{
 const request=event.request;
 if(request.method!=='GET')return;
 const url=new URL(request.url);
 if(url.origin!==self.location.origin)return;
 if(url.pathname.startsWith('/api/')||request.headers.has('Authorization'))return;
 if(request.mode==='navigate'){
  event.respondWith(fetch(request,{cache:'no-store'}).catch(()=>caches.match('/offline.html')));
  return;
 }
 if(url.pathname.startsWith('/assets/')&&/\.(?:js|css|svg|png|webp|woff2?)$/.test(url.pathname)){
  event.respondWith(caches.open(VERSION).then(async cache=>{const hit=await cache.match(request);if(hit)return hit;const response=await fetch(request);if(response.ok&&response.type==='basic')await cache.put(request,response.clone());return response;}));
 }
});
