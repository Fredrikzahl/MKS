(function(){
  var mks = window.mks || {};
  var vid = document.getElementById('reel'), filmEl = document.getElementById('film');

  /* video i bakgrunnen: spiller av seg selv, ingen scrolling nødvendig.
     Stillbildet under er nøyaktig første bilde i filmen, så overgangen fra bilde til film ikke hopper.
     Filmen er klippet som en sømløs loop (ingen svart blink mellom rundene). */
  var play = function(){};
  if (vid){
    vid.muted = true; vid.defaultMuted = true; vid.setAttribute('muted', '');
    var still = document.querySelector('.film .still'), anim = false, blocked = false;
    var portrait = window.matchMedia('(max-width:700px) and (orientation:portrait)').matches;
    function fallback(){
      /* bare når nettleseren nekter å spille (f.eks. iPhone i strømsparing): bytt til en animert versjon */
      if (anim || mks.reduce || !still) return; anim = true;
      var a = new Image(); a.onload = function(){ still.src = a.src; var src = still.parentNode.querySelector('source'); if (src) src.srcset = a.src; vid.classList.add('off'); };
      a.src = portrait ? 'img/reel2-anim-m.webp' : 'img/reel2-anim.webp';
    }
    var paused0 = function(){ return btn && btn.dataset.stopped === '1'; };
    var user = false, btn = document.getElementById('reel-btn');
    play = function(){
      if (mks.reduce && !user) return;
      var p = vid.play();
      if (p && p.catch) p.catch(function(e){ if (e && e.name === 'NotAllowedError'){ blocked = true; fallback(); } });
    };
    if (mks.reduce){ vid.removeAttribute('autoplay'); vid.preload = 'none'; vid.pause(); }
    else { play(); document.addEventListener('visibilitychange', function(){ if (!document.hidden && window.scrollY < filmEl.offsetHeight) play(); }); }
    /* vis filmen først når den faktisk går, og tone den inn over stillbildet */
    vid.addEventListener('playing', function(){ vid.classList.add('on'); });
    /* knapp for pause/spill av: kreves for film som går av seg selv, og lar folk med «reduser bevegelse» starte den selv */
    function sync(){ if (!btn) return; btn.hidden = false; var en = document.documentElement.lang === 'en';
      btn.classList.toggle('paused', vid.paused);
      btn.querySelector('.t').textContent = vid.paused ? (en ? 'Play film' : 'Spill av film') : '';
      btn.setAttribute('aria-label', vid.paused ? (en ? 'Play film' : 'Spill av filmen') : (en ? 'Pause film' : 'Pause filmen')); }
    ['play','playing','pause'].forEach(function(ev){ vid.addEventListener(ev, sync); });
    if (btn) btn.addEventListener('click', function(){ if (vid.paused){ user = true; btn.dataset.stopped = ''; vid.preload = 'auto'; play(); } else { user = false; btn.dataset.stopped = '1'; vid.pause(); } });
    sync();
    /* noen nettlesere (bl.a. Safari) ignorerer autoplay til filmen er lastet: start den så snart den kan spilles */
    ['loadeddata','canplay'].forEach(function(ev){ vid.addEventListener(ev, function(){ if (vid.paused && !paused0() && window.scrollY < filmEl.offsetHeight) play(); }); });
    /* står den fortsatt på pause etter noen sekunder (ikke bare buffrer), bruk animert reserve */
    /* Safari kan si at filmen «spiller» uten at den går fremover (f.eks. i strømsparing). Sjekk at tiden faktisk
       går; står den stille, vis den animerte reserven i stedet. Dette var rettet før (648eaaf) og er tatt inn igjen. */
    var t0 = -1;
    [2000, 4500].forEach(function(ms){ setTimeout(function(){
      if (mks.reduce || paused0() || window.scrollY > filmEl.offsetHeight) return;
      if (vid.paused || vid.readyState < 3 || vid.currentTime === t0) fallback();
      t0 = vid.currentTime;
    }, ms); });
    /* kommer filmen i gang likevel, ta den tilbake */
    var last = 0; vid.addEventListener('timeupdate', function(){ if (anim && vid.currentTime > last + 0.5){ vid.classList.remove('off'); } last = vid.currentTime; });
    /* noen mobiler slipper autoplay først ved første berøring */
    var kick = function(){ if (vid.paused && !mks.reduce && !paused0() && window.scrollY < filmEl.offsetHeight) play(); };
    ['touchstart','pointerdown','scroll','keydown'].forEach(function(ev){ window.addEventListener(ev, kick, {passive:true, once:true}); });
  }

  if (mks.reduce || !window.gsap){
    if (mks.finish) mks.finish(); else window.__ready = true;
    return;
  }

  /* snø */
  var cv = document.getElementById('snow'), cx = cv.getContext('2d'), flakes = [], W = 0, H = 0, dpr = Math.min(window.devicePixelRatio || 1, 2), visible = true;
  function size(){ W = cv.clientWidth; H = cv.clientHeight; cv.width = W*dpr; cv.height = H*dpr; cx.setTransform(dpr,0,0,dpr,0,0); }
  size(); window.addEventListener('resize', size);
  var N = Math.round(Math.min(140, Math.max(50, W/9)));
  for (var i=0;i<N;i++) flakes.push({x:Math.random()*W, y:Math.random()*H, r:Math.random()*2+.4, v:Math.random()*1+.5, d:Math.random()*Math.PI*2});
  function draw(){
    if (visible){
      cx.clearRect(0,0,W,H);
      cx.fillStyle = 'rgba(243,241,234,.85)';
      for (var i=0;i<flakes.length;i++){ var f = flakes[i]; f.d += .01; f.y += f.v; f.x += -.35 * f.v + Math.sin(f.d) * .3;
        if (f.y > H+4){ f.y = -4; f.x = Math.random()*W; } if (f.x < -4) f.x = W+4; if (f.x > W+4) f.x = -4;
        cx.globalAlpha = .3 + f.r/4; cx.beginPath(); cx.arc(f.x,f.y,f.r,0,Math.PI*2); cx.fill(); }
      cx.globalAlpha = 1;
    }
    requestAnimationFrame(draw);
  }
  requestAnimationFrame(draw);
  /* pause bare når man faktisk har scrollet forbi toppen (ikke stol på synlighetsmåling i innebygde vinduer) */
  function vis(){ var nv = window.scrollY < filmEl.offsetHeight; if (nv !== visible){ visible = nv; if (vid && !paused0()){ if (visible) play(); else vid.pause(); } } }
  window.addEventListener('scroll', vis, {passive:true}); if (window.mks.lenis) window.mks.lenis.on('scroll', vis);

  /* tittel: tegn for tegn */
  document.querySelectorAll('.split').forEach(function(el){
    var txt = el.textContent; el.textContent = '';
    txt.split(' ').forEach(function(w, wi, arr){
      var ws = document.createElement('span'); ws.style.whiteSpace = 'nowrap'; ws.setAttribute('aria-hidden','true');
      w.split('').forEach(function(c){ var s = document.createElement('span'); s.className = 'char'; s.textContent = c; ws.appendChild(s); });
      el.appendChild(ws); if (wi < arr.length-1) el.appendChild(document.createTextNode(' '));
    });
  });
  gsap.from('.c1 .char', {yPercent:110, opacity:0, duration:.9, ease:'power4.out', stagger:.02, delay:.15});
  gsap.from('.c1 .eyebrow, .c1 .lede, .c1 .chips, .c1 .ctas, .badge30, .hud', {opacity:0, y:14, duration:.9, delay:.45, stagger:.08});

  /* HUD følger filmen: natt til blåtime */
  var hT = document.getElementById('h-time'), hTe = document.getElementById('h-temp'), hS = document.querySelectorAll('.h-snow'), hB = document.getElementById('h-bar');
  function hud(p){
    var m = Math.round(220 + p * (450 - 220));
    hT.textContent = String(Math.floor(m/60)).padStart(2,'0') + ':' + String(m%60).padStart(2,'0');
    hTe.textContent = '−' + Math.round(9 - p*3);
    var snow = Math.max(0, Math.round(34 * (1 - p*1.08)));
    hS.forEach(function(e){ e.textContent = snow; });
    hB.style.width = (p*100).toFixed(1) + '%';
  }
  hud(0);
  if (vid) vid.addEventListener('timeupdate', function(){ if (vid.duration) hud(vid.currentTime / vid.duration); });

  /* litt parallakse når man scroller forbi */
  if (window.ScrollTrigger) gsap.to('.film .c1', {yPercent:-12, opacity:.2, ease:'none', scrollTrigger:{trigger:'#film', start:'top top', end:'bottom top', scrub:true}});

  mks.ambient();
  mks.finish();
})();
