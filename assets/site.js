(() => {
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const root = document.documentElement;

  // Split display titles into letters that rise one after another.
  document.querySelectorAll('[data-split]').forEach(el => {
    let i = 0;
    const walk = node => {
      [...node.childNodes].forEach(child => {
        if (child.nodeType === 3) {
          const frag = document.createDocumentFragment();
          for (const c of child.textContent) {
            if (c === ' ') { frag.append(' '); continue; }
            const s = document.createElement('span');
            s.className = 'ch'; s.style.setProperty('--i', i++); s.textContent = c;
            frag.append(s);
          }
          child.replaceWith(frag);
        } else if (child.nodeType === 1) {
          if (child.classList.contains('grad')) {
            const text = child.textContent; child.textContent = '';
            for (const c of text) {
              if (c === ' ') { child.before(' '); continue; }
              const s = document.createElement('span');
              s.className = 'ch grad'; s.style.setProperty('--i', i++); s.textContent = c;
              child.before(s);
            }
            child.remove();
          } else walk(child);
        }
      });
    };
    walk(el);
  });

  // Reading progress and the way back up.
  const top = document.querySelector('.top');
  const onScroll = () => {
    const max = root.scrollHeight - innerHeight;
    root.style.setProperty('--p', max > 0 ? (scrollY / max).toFixed(4) : 0);
    top && top.classList.toggle('show', scrollY > 600);
  };
  addEventListener('scroll', onScroll, { passive: true }); onScroll();
  top && top.addEventListener('click', () => scrollTo({ top: 0, behavior: calm ? 'auto' : 'smooth' }));

  // A soft light that follows the pointer.
  addEventListener('pointermove', e => {
    root.style.setProperty('--mx', e.clientX + 'px');
    root.style.setProperty('--my', e.clientY + 'px');
  }, { passive: true });

  // The glass pill slides under the current page in the nav.
  const links = document.querySelector('.nav .links');
  if (links) {
    const pill = document.createElement('i'); pill.className = 'pill'; links.prepend(pill);
    const place = a => { if (!a) { pill.style.width = 0; return; } pill.style.left = a.offsetLeft + 'px'; pill.style.width = a.offsetWidth + 'px'; };
    const on = links.querySelector('a.on'); place(on);
    links.querySelectorAll('a').forEach(a => {
      a.addEventListener('pointerenter', () => { place(a); links.querySelectorAll('a').forEach(x => x.classList.toggle('on', x === a)); });
    });
    links.addEventListener('pointerleave', () => { place(on); links.querySelectorAll('a').forEach(x => x.classList.toggle('on', x === on)); });
    addEventListener('resize', () => place(links.querySelector('a.on')));
    document.fonts && document.fonts.ready.then(() => place(on));
  }

  // Sections and cards arrive as they scroll in.
  const reveal = new IntersectionObserver(entries => entries.forEach(e => {
    if (e.isIntersecting) { e.target.classList.add('in'); reveal.unobserve(e.target); }
  }), { rootMargin: '0px 0px -12% 0px', threshold: .08 });
  document.querySelectorAll('article section, .card').forEach(el => reveal.observe(el));
  document.querySelectorAll('article section').forEach(s => s.querySelectorAll('li').forEach((li, i) => li.style.setProperty('--i', i)));

  // Contents follow the section being read.
  const toc = [...document.querySelectorAll('.toc a')];
  if (toc.length) {
    const spy = new IntersectionObserver(entries => entries.forEach(e => {
      if (!e.isIntersecting) return;
      toc.forEach(a => a.classList.toggle('on', a.hash === '#' + e.target.id));
    }), { rootMargin: '-30% 0px -60% 0px' });
    document.querySelectorAll('article section').forEach(s => spy.observe(s));
  }

  if (calm) return;

  // Cards lean toward the pointer, lit where it is.
  document.querySelectorAll('.card').forEach(card => {
    card.addEventListener('pointermove', e => {
      const r = card.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height;
      card.style.setProperty('--gx', x * 100 + '%'); card.style.setProperty('--gy', y * 100 + '%');
      card.style.transform = `perspective(900px) rotateX(${(.5 - y) * 10}deg) rotateY(${(x - .5) * 12}deg) translateY(-6px)`;
    });
    card.addEventListener('pointerleave', () => { card.style.transform = ''; });
  });

  // The fanned notebooks turn with the pointer.
  const deck = document.querySelector('.deck');
  if (deck) addEventListener('pointermove', e => {
    const x = e.clientX / innerWidth - .5, y = e.clientY / innerHeight - .5;
    deck.style.transform = `rotateY(${x * 16}deg) rotateX(${-y * 12}deg)`;
  }, { passive: true });

  // Ink drops that drift up the page and trail the pointer.
  const canvas = document.getElementById('ink');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  const colors = ['39,71,184', '62,107,78', '224,113,91', '245,200,66'];
  let w, h, dpr, drops = [];
  const size = () => { dpr = Math.min(devicePixelRatio || 1, 2); w = canvas.width = innerWidth * dpr; h = canvas.height = innerHeight * dpr; canvas.style.width = innerWidth + 'px'; canvas.style.height = innerHeight + 'px'; };
  size(); addEventListener('resize', size);
  const make = (x, y, burst) => ({
    x: x ?? Math.random() * w, y: y ?? h + 20 * dpr, r: (burst ? 1.5 + Math.random() * 3 : 1 + Math.random() * 2.6) * dpr,
    vx: (Math.random() - .5) * (burst ? 1.6 : .3) * dpr, vy: -(burst ? .4 + Math.random() * 1.2 : .15 + Math.random() * .45) * dpr,
    life: burst ? 70 + Math.random() * 40 : Infinity, a: .25 + Math.random() * .4, c: colors[Math.random() * colors.length | 0], t: Math.random() * 6.28
  });
  for (let i = 0; i < 46; i++) { const d = make(); d.y = Math.random() * h; drops.push(d); }
  let last = 0;
  addEventListener('pointermove', e => {
    const now = performance.now(); if (now - last < 28) return; last = now;
    if (drops.length < 140) drops.push(make(e.clientX * dpr, e.clientY * dpr, true));
  }, { passive: true });
  let running = true;
  document.addEventListener('visibilitychange', () => { running = !document.hidden; if (running) requestAnimationFrame(tick); });
  function tick() {
    if (!running) return;
    ctx.clearRect(0, 0, w, h);
    drops = drops.filter(d => d.life > 0 && d.y > -30 * dpr);
    for (const d of drops) {
      d.t += .02; d.x += d.vx + Math.sin(d.t) * .25 * dpr; d.y += d.vy; d.life -= 1;
      const fade = d.life === Infinity ? 1 : Math.min(1, d.life / 40);
      const g = ctx.createRadialGradient(d.x, d.y, 0, d.x, d.y, d.r * 3);
      g.addColorStop(0, `rgba(${d.c},${d.a * fade})`); g.addColorStop(1, `rgba(${d.c},0)`);
      ctx.fillStyle = g; ctx.beginPath(); ctx.arc(d.x, d.y, d.r * 3, 0, 6.283); ctx.fill();
    }
    while (drops.filter(d => d.life === Infinity).length < 46) drops.push(make());
    requestAnimationFrame(tick);
  }
  requestAnimationFrame(tick);
})();
