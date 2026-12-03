document.addEventListener('DOMContentLoaded',function(){
  var v=document.querySelector('.hero video');
  var vb=document.querySelector('.vidtoggle');
  function vset(){if(vb){var p=v.paused;vb.textContent=p?'Play':'Pause';vb.setAttribute('aria-label',(p?'Play':'Pause')+' background video')}}
  if(v&&window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches){v.removeAttribute('autoplay');v.pause()}
  if(v&&vb){vb.addEventListener('click',function(){v.paused?v.play():v.pause()});v.addEventListener('play',vset);v.addEventListener('pause',vset);vset()}
  var t=document.querySelector('.navtoggle'),m=document.getElementById('menu');
  if(t&&m){t.addEventListener('click',function(){var o=m.classList.toggle('open');t.setAttribute('aria-expanded',o)})}
  var f=document.getElementById('quote-form');if(!f)return;
  var p=new URLSearchParams(location.search).get('type');if(p){var s=f.querySelector('[name=eventType]');if(s)s.value=p}
  f.addEventListener('submit',async function(ev){
    ev.preventDefault();var msg=document.getElementById('formmsg'),btn=f.querySelector('button');
    var d=Object.fromEntries(new FormData(f).entries());
    if(f.dataset.preview==='1'){msg.textContent='Preview only: this form is not connected yet, nothing was sent.';return}
    btn.disabled=true;btn.textContent='Sending...';
    try{
      var cfg=window.FMV_FORM||{};
      if(cfg.supabaseUrl&&cfg.supabaseKey){
        var r=await fetch(cfg.supabaseUrl+'/rest/v1/contact_inquiries',{method:'POST',headers:{'Content-Type':'application/json',apikey:cfg.supabaseKey,Authorization:'Bearer '+cfg.supabaseKey,Prefer:'return=minimal'},
          body:JSON.stringify([{name:d.name,email:d.email,phone:d.phone,event_type:d.eventType,event_date:d.eventDate||null,message:d.message}])});
        if(!r.ok)throw new Error('db');
      }
      await fetch(cfg.webhook,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d)});
      f.reset();msg.textContent="Thank you! We'll be in touch shortly.";
    }catch(err){msg.textContent='Something went wrong. Please try again or call us directly.'}
    btn.disabled=false;btn.textContent='Send Message';
  });
});
