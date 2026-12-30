(() => {
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const clamp = v => Math.max(0, Math.min(1, v));

  // Motion can be paused with the footer button. The choice is remembered.
  const button = document.getElementById('motion');
  const stored = { get() { try { return localStorage.getItem('motion'); } catch { return null; } }, set(v) { try { localStorage.setItem('motion', v); } catch {} } };
  let moving = stored.get() ? stored.get() === 'on' : !reduced.matches;

  // Background: a fine dot grid with a slow wave passing through it.
  const canvas = document.getElementById('bg'), ctx = canvas.getContext('2d');
  const pin = document.querySelector('.pin'), home = !!pin;
  const css = getComputedStyle(document.documentElement);
  const grey = css.getPropertyValue('--dot'), hot = css.getPropertyValue('--dot-hot');
  let w = 0, h = 0, dots = [], time = 0, p = 0, alpha = 0;

  function draw() {
    ctx.clearRect(0, 0, w, h);
    for (const lit of [false, true]) {
      ctx.fillStyle = lit ? hot : grey;
      ctx.beginPath();
      for (const [x, y] of dots) {
        const v = Math.sin(x * .0062 + time * .55) + Math.sin(y * .0085 - time * .42 + x * .003) + Math.sin((x + y) * .0045 + time * .3);
        if (v > 1.75 !== lit) continue;
        const r = lit ? 1.5 + (v - 1.75) * 1.5 : 1 + .35 * Math.max(0, v + .6), cy = y + v * 2.2;
        ctx.moveTo(x + r, cy);
        ctx.arc(x, cy, r, 0, 7);
      }
      ctx.fill();
    }
    clearBehindText();
  }

  // Keeps the space behind the opening text empty until it scrolls away.
  function clearBehindText() {
    const k = home ? 1 - clamp((p - .12) / .3) : 1;
    if (!k) return;
    ctx.save();
    ctx.globalCompositeOperation = 'destination-out';
    let g;
    if (home) {
      ctx.translate(w / 2, h * .66);
      ctx.scale(Math.min(w * .62, 620), h * .3);
      g = ctx.createRadialGradient(0, 0, 0, 0, 0, 1);
      g.addColorStop(0, `rgba(0,0,0,${k})`);
      g.addColorStop(.72, `rgba(0,0,0,${k * .94})`);
      g.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.fillStyle = g;
      ctx.fillRect(-1, -1, 2, 2);
    } else {
      g = ctx.createLinearGradient(0, 0, 0, Math.min(h, 420));
      g.addColorStop(0, 'rgba(0,0,0,0)');
      g.addColorStop(1, '#000');
      ctx.fillStyle = g;
      ctx.fillRect(0, 0, w, h);
      g = ctx.createLinearGradient(0, 0, w, 0);
      g.addColorStop(w < 700 ? 0 : .25, 'rgba(0,0,0,.7)');
      g.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.fillStyle = g;
      ctx.fillRect(0, 0, w, h);
    }
    ctx.restore();
  }

  // Home: the background grows clearer while the opening leaves, then fades as
  // the projects arrive, and returns softly at the end. Other pages: top only.
  function onScroll() {
    p = scrollY / innerHeight;
    const left = (document.documentElement.scrollHeight - innerHeight - scrollY) / innerHeight;
    if (!home) alpha = .9 * (1 - clamp(p / .35));
    else if (reduced.matches) alpha = .45 * (1 - clamp((p - .4) / .4));
    else alpha = p < .45 ? .45 + .55 * clamp(p / .45) : 1 - clamp((p - .6) / .6);
    if (home && p > 1) alpha = Math.max(alpha, .35 * (1 - clamp(left / .5)));
    canvas.style.opacity = alpha.toFixed(3);
    if (!home) return;
    if (reduced.matches || innerHeight <= 620) { pin.style.cssText = ''; return; }
    const f = clamp((p - .18) / .4);
    pin.style.opacity = 1 - f;
    pin.style.transform = f ? `translateY(${-50 * f}px) scale(${1 - .05 * f})` : '';
    pin.style.pointerEvents = f > .8 ? 'none' : '';
  }

  function resize() {
    if (canvas.clientWidth === w && canvas.clientHeight === h) return;
    w = canvas.clientWidth; h = canvas.clientHeight;
    const d = Math.min(1.5, devicePixelRatio || 1), gap = w < 700 ? 24 : 28;
    canvas.width = w * d; canvas.height = h * d;
    ctx.setTransform(d, 0, 0, d, 0, 0);
    dots = [];
    const bottom = home ? h + gap : Math.min(h, 440);
    for (let y = gap / 2; y < bottom; y += gap) for (let x = (w % gap) / 2; x <= w; x += gap) dots.push([x, y]);
    onScroll();
    draw();
  }

  let frame = 0, last = 0;
  function tick(now) {
    frame = 0;
    if (!moving || document.hidden) return;
    const dt = Math.min(.04, (now - last) / 1000);
    last = now;
    if (alpha > .005) { time += dt; draw(); }
    frame = requestAnimationFrame(tick);
  }
  const start = () => { if (!frame && moving) { last = performance.now(); frame = requestAnimationFrame(tick); } };

  // Short project clips play only while on screen.
  const clips = [...document.querySelectorAll('video.pic[loop]')], onScreen = new Set();
  const syncClips = () => clips.forEach(v => { moving && onScreen.has(v) && !document.hidden ? v.play().catch(() => {}) : v.pause(); });
  const clipWatch = new IntersectionObserver(es => { es.forEach(e => e.isIntersecting ? onScreen.add(e.target) : onScreen.delete(e.target)); syncClips(); }, { threshold: .25 });
  clips.forEach(v => clipWatch.observe(v));

  function setMotion(on) {
    moving = on;
    button.textContent = on ? 'Pause motion' : 'Play motion';
    start();
    syncClips();
  }
  button.hidden = false;
  button.addEventListener('click', () => { setMotion(!moving); stored.set(moving ? 'on' : 'off'); });
  reduced.addEventListener('change', () => { setMotion(!reduced.matches); onScroll(); });
  document.addEventListener('visibilitychange', () => { start(); syncClips(); });
  addEventListener('scroll', () => { onScroll(); if (!moving && home) draw(); }, { passive: true });
  new ResizeObserver(resize).observe(canvas);
  if (pin) pin.addEventListener('focusin', e => { if (e.target.matches(':focus-visible') && p > .2) scrollTo(0, 0); });
  resize();
  setMotion(moving);

  // Sections fade in once.
  const reveal = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); reveal.unobserve(e.target); } }), { rootMargin: '0px 0px -8% 0px' });
  document.querySelectorAll('.reveal').forEach(e => reveal.observe(e));

  // Projects page: filter by area.
  const filters = document.querySelectorAll('[data-filter]');
  filters.forEach(b => b.addEventListener('click', () => {
    let shown = 0;
    filters.forEach(o => o.setAttribute('aria-pressed', o === b));
    document.querySelectorAll('.row').forEach(r => {
      r.hidden = !!b.dataset.filter && !r.dataset.areas.split(' ').includes(b.dataset.filter);
      if (!r.hidden) shown++;
    });
    document.getElementById('count').textContent = shown + (shown === 1 ? ' project' : ' projects');
  }));

  // Project page: click a picture to see all of it.
  const zooms = document.querySelectorAll('.zoom');
  if (zooms.length && window.HTMLDialogElement) {
    const box = document.createElement('dialog'), img = new Image(), close = document.createElement('button');
    close.textContent = 'Close';
    box.append(img, close);
    document.body.append(box);
    box.addEventListener('click', () => box.close());
    zooms.forEach(a => a.addEventListener('click', e => {
      if (e.metaKey || e.ctrlKey || e.shiftKey) return;
      e.preventDefault();
      img.src = a.href;
      img.alt = a.querySelector('img').alt;
      box.setAttribute('aria-label', img.alt);
      box.showModal();
    }));
  }
})();
