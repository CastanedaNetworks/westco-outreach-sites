document.addEventListener('DOMContentLoaded',function(){
  var v=document.querySelector('.hero video');
  var vb=document.querySelector('.vidtoggle');
  function vset(){if(vb){var p=v.paused;vb.textContent=p?'Play':'Pause';vb.setAttribute('aria-label',(p?'Play':'Pause')+' background video')}}
  if(v){
    // Muted inline autoplay. If the phone still blocks it (e.g. iPhone Low Power Mode),
    // start it on the first tap anywhere, unless the visitor paused it on purpose.
    var userPaused=false;v.muted=true;
    function go(){if(!userPaused&&v.paused){var q=v.play();if(q&&q.catch)q.catch(function(){})}}
    go();v.addEventListener('canplay',go,{once:true});
    ['touchend','click','keydown'].forEach(function(ev){document.addEventListener(ev,function h(e){if(vb&&e.target===vb)return;go();document.removeEventListener(ev,h)},{passive:true})});
    if(vb){vb.addEventListener('click',function(){if(v.paused){userPaused=false;v.play()}else{userPaused=true;v.pause()}});v.addEventListener('play',vset);v.addEventListener('pause',vset);vset()}
  }
  var t=document.querySelector('.navtoggle'),m=document.getElementById('menu');
  if(t&&m){t.addEventListener('click',function(){var o=m.classList.toggle('open');t.setAttribute('aria-expanded',o)})}
  document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href^="tel:"]');if(a&&window.gtag)gtag('event','click_to_call',{page_path:location.pathname})});
  var f=document.getElementById('quote-form');if(!f)return;
  var p=new URLSearchParams(location.search).get('type');if(p){var s=f.querySelector('[name=eventType]');if(s)s.value=p}
  f.addEventListener('submit',async function(ev){
    ev.preventDefault();var msg=document.getElementById('formmsg'),btn=f.querySelector('button');
    var d=Object.fromEntries(new FormData(f).entries());
    if(f.dataset.preview==='1'){msg.textContent='Preview only: this form is not connected yet, nothing was sent.';return}
    var trap=d.company_website;delete d.company_website;
    if(trap){f.reset();msg.textContent="Thank you! We'll be in touch shortly.";return}
    btn.disabled=true;btn.textContent='Sending...';
    // Sent to every destination at once; the visitor sees success if any of them got it.
    var cfg=window.FMV_FORM||{},json={'Content-Type':'application/json'},sends=[];
    function ok(r){if(!r.ok)throw new Error(r.status);return r}
    if(cfg.webhook)sends.push(fetch(cfg.webhook,{method:'POST',headers:json,body:JSON.stringify(d)}).then(ok));
    if(cfg.mailer)sends.push(fetch(cfg.mailer,{method:'POST',headers:json,body:JSON.stringify(Object.assign({page:location.pathname},d))}).then(ok));
    if(cfg.supabaseUrl&&cfg.supabaseKey)sends.push(fetch(cfg.supabaseUrl+'/rest/v1/contact_inquiries',{method:'POST',headers:{'Content-Type':'application/json',apikey:cfg.supabaseKey,Authorization:'Bearer '+cfg.supabaseKey,Prefer:'return=minimal'},
      body:JSON.stringify([{name:d.name,email:d.email,phone:d.phone,event_type:d.eventType,event_date:d.eventDate||null,message:d.message}])}).then(ok));
    var res=await Promise.allSettled(sends);
    if(res.some(function(x){return x.status==='fulfilled'})){
      f.reset();msg.textContent="Thank you! We'll be in touch shortly.";
      if(window.gtag)gtag('event','generate_lead',{form_type:d.eventType||'unknown',page_path:location.pathname});
    }else{msg.textContent='Something went wrong. Please try again or call us directly.'}
    btn.disabled=false;btn.textContent='Send Message';
  });
});
