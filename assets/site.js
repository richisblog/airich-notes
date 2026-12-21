(() => {
  const seen = new IntersectionObserver(entries => entries.forEach(e => {
    if (e.isIntersecting) { e.target.classList.add('in'); seen.unobserve(e.target); }
  }), { rootMargin: '0px 0px -8% 0px' });
  document.querySelectorAll('.fade').forEach(el => seen.observe(el));

  const toc = [...document.querySelectorAll('.toc a')];
  if (!toc.length) return;
  const spy = new IntersectionObserver(entries => entries.forEach(e => {
    if (e.isIntersecting) toc.forEach(a => a.classList.toggle('on', a.hash === '#' + e.target.id));
  }), { rootMargin: '-20% 0px -70% 0px' });
  document.querySelectorAll('article section').forEach(s => spy.observe(s));
})();
