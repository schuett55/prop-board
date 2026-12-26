// Only shows alerts. It keeps no copies of pages, so it can never serve an old one.
self.addEventListener('install',()=>self.skipWaiting());
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('push',e=>{let d={};try{d=e.data.json()}catch(x){}e.waitUntil(self.registration.showNotification(d.title||'Pops & Props',{body:d.body||'',icon:'icon-192.png',tag:d.tag||undefined,data:{url:d.url||'./'}}))});
self.addEventListener('notificationclick',e=>{e.notification.close();const u=new URL(e.notification.data?.url||'./',self.registration.scope).href;e.waitUntil(self.clients.matchAll({type:'window'}).then(c=>c.length?(c[0].postMessage({go:u}),c[0].focus()):self.clients.openWindow(u)))});
