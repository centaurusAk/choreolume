/* Scroll positions and optical moves for a tabletop rostrum camera.
   Translations use fractions of the stage. Angles are degrees. */
(() => {
  const film = document.querySelector('#film');
  const stage = film.querySelector('.stage');
  const shot = Object.fromEntries([...stage.querySelectorAll('.scene')].map(el => [el.id,el]));
  const copy = film.querySelector('.opening-copy');
  const mount = film.querySelector('.mount-group');
  const rear = film.querySelector('.back-print');
  const room = film.querySelector('.room-image');
  const roomCopy = film.querySelector('.room-copy');
  const portrait = film.querySelector('.profile-plate');
  const intro = film.querySelector('.profile-copy');
  const studioPlate = film.querySelector('.studio .plate-id');
  const chapters = [...film.querySelectorAll('[data-beat]')];
  const latent = film.querySelector('.latent');
  const positions = {sitting:0, studio:.51, photographer:1};
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  const short = matchMedia('(max-height: 515px) and (max-width: 750px)');
  const compact = matchMedia('(max-width: 750px), (max-width: 920px) and (max-aspect-ratio: 1/1)');
  const clamp = n => Math.max(0, Math.min(1,n));
  function ramp(p,from,to) {
    const t=clamp((p-from)/(to-from));
    return t*t*(3-2*t);
  }
  const listeners = new AbortController();
  const {signal} = listeners;
  let active, frame=0, length=1, width=1, previous=-1, chapter='', intersecting=true;
  function render() {
    frame=0;
    if (!active || document.hidden || !intersecting) return;
    const p=clamp(window.scrollY/length);
    if (p===previous) return;
    previous=p;
    const approach=ramp(p,0,.28);
    const pass=ramp(p,.18,.41);
    const turn=compact.matches ? ramp(p,.54,.73) : ramp(p,.62,.87);
    const traverse=ramp(p,.24,.73);
    const land=compact.matches ? ramp(p,.64,.90) : ramp(p,.68,.97);
    const opening=shot.sitting.style, profile=shot.photographer.style;
    // The print leaves through the near plane while the studio tracks laterally behind it.
    const edge=108-118*pass;
    opening.clipPath=pass===0?'none':`polygon(0 0,${edge+4}% 0,${edge-4}% 100%,0 100%)`;
    opening.visibility=pass===1?'hidden':'visible';
    const mountDrop = compact.matches ? -50 : -52;
    mount.style.transform=`translate3d(${-(approach*.065+pass*.74)*width}px,${mountDrop}%,0) rotate(${-approach*3-pass*7}deg) scale(${1+approach*.15+pass*.24})`;
    rear.style.transform=`translate(${9+approach*5}%,-1%) rotate(${10+approach*3}deg)`;
    copy.style.translate=`${-(approach*.028+pass*.5)*width}px 0`;
    copy.style.opacity=1-ramp(p,.14,.29);
    const roomScale=compact.matches ? 1.04+.17*(1-traverse) : 1.14;
    const roomTravel=compact.matches ? 1.5-3*traverse : 4-8*traverse;
    room.style.transform=`scale(${roomScale}) translateX(${roomTravel}%)`;
    roomCopy.style.transform=`translateY(${(1-ramp(p,.33,.49))*23}px)`;
    roomCopy.style.opacity=ramp(p,.32,.46)*(1-ramp(p,.58,.68));
    if(studioPlate) studioPlate.style.opacity=1-ramp(p,.56,.66);
    // Turn from the opposite edge. The hand and camera arrive before the name.
    const pageEdge=-12+125*turn;
    profile.clipPath=turn===1?'none':`polygon(0 0,${pageEdge+4}% 0,${pageEdge-6}% 100%,0 100%)`;
    const developed=compact.matches ? ramp(p,.71,.86) : ramp(p,.735,.865);
    latent.style.visibility=developed===1?'hidden':'visible';
    latent.style.maskImage=`linear-gradient(112deg,transparent ${developed*140-26}%,black ${developed*140-5}%)`;
    intro.style.opacity=compact.matches ? ramp(p,.69,.82) : ramp(p,.83,.91);
    profile.visibility=turn===0?'hidden':'visible';
    portrait.style.transform=`translateX(${-(1-land)*width*(compact.matches ? .035 : .055)}px) rotate(${-2+(1-land)*7}deg)`;
    intro.style.transform=`translateX(${(1-land)*width*.07}px)`;
    const selected=p<.32?'sitting':p<(compact.matches ? .71 : .76)?'studio':'photographer';
    if(chapter!==selected) {
      chapter=selected;
      for (const [id,el] of Object.entries(shot)) {
        el.inert=id!==chapter;
        el.setAttribute('aria-hidden',String(el.inert));
      }
      for(const link of chapters) {
        if(link.dataset.beat===chapter) link.setAttribute('aria-current','step');
        else link.removeAttribute('aria-current');
      }
    }
  }
  function queue() {
    if (active && intersecting && !document.hidden && !frame) frame=requestAnimationFrame(render);
  }
  function measure() {
    length=Math.max(1,film.offsetHeight-film.querySelector('.screen').offsetHeight);
    width=stage.clientWidth;
    previous=-1;
    queue();
  }
  function mode() {
    active=!motion.matches && !short.matches;
    document.documentElement.classList.toggle('directed',active);
    if(!active) {
      cancelAnimationFrame(frame); frame=0;
      for (const el of [...Object.values(shot),copy,mount,rear,room,roomCopy,studioPlate,portrait,intro,latent]) {
        if(el) { el.removeAttribute('style');el.removeAttribute('aria-hidden');el.inert=false; }
      }
      const fallbackBeat=(location.hash||'').slice(1);
      chapters.forEach(link=>{
        if(link.dataset.beat===(fallbackBeat in positions ? fallbackBeat : 'sitting')) link.setAttribute('aria-current','step');
        else link.removeAttribute('aria-current');
      });
    }
    chapter='';measure();
    if(active) render();
  }
  function go(id,focus=false) {
    const el=document.getElementById(id);
    if(!el) return;
    if(active && id in positions) {
      window.scrollTo({top:Math.round(positions[id]*length),behavior:'instant'});
      intersecting=true;render();
    } else {
      el.scrollIntoView({block:'start',behavior:'instant'});
      if(id in positions) chapters.forEach(link=>{
        if(link.dataset.beat===id) link.setAttribute('aria-current','step');
        else link.removeAttribute('aria-current');
      });
    }
    if(focus) {
      if(!el.hasAttribute('tabindex')) el.tabIndex=-1;
      el.focus({preventScroll:true});
    }
  }
  document.addEventListener('click',event=>{
    const link=event.target.closest('a[href^="#"]');
    if(!link || event.defaultPrevented || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    const id=link.hash.slice(1);
    if(!document.getElementById(id)) return;
    event.preventDefault();
    if(location.hash!==link.hash) history.pushState(null,'',link.hash);
    go(id,true);
  },{signal});
  window.addEventListener('popstate',()=>go(location.hash.slice(1)||'sitting'),{signal});
  window.addEventListener('scroll',queue,{passive:true,signal});
  window.addEventListener('resize',measure,{signal});
  document.addEventListener('visibilitychange',()=>{if(!document.hidden) queue();},{signal});
  for(const media of [motion,short,compact]) media.addEventListener('change',mode,{signal});
  const observer=new IntersectionObserver(([entry])=>{intersecting=entry.isIntersecting;if(intersecting) queue();});
  observer.observe(film);
  window.addEventListener('pagehide',event=>{
    if(!event.persisted){observer.disconnect();listeners.abort();cancelAnimationFrame(frame);}
  },{signal});
  window.addEventListener('pageshow',event=>{if(event.persisted) measure();},{signal});
  mode();
  if(location.hash) go(location.hash.slice(1));
})();

