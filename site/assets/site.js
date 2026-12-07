/* Shared behaviour: theme toggle, scroll reveals (highlighter strokes, line rises). */
(function () {
  const root = document.documentElement;
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // ---- theme ----
  function label() {
    const dark = root.getAttribute('data-theme') === 'dark';
    document.querySelectorAll('.theme-toggle').forEach(b =>
      b.setAttribute('aria-label', dark ? 'Switch to light mode' : 'Switch to dark mode'));
  }
  function setTheme(t) {
    root.setAttribute('data-theme', t);
    try { localStorage.setItem('wyws-theme', t); } catch (e) {}
    label();
    window.dispatchEvent(new CustomEvent('themechange', { detail: t }));
  }
  document.addEventListener('click', e => {
    const b = e.target.closest('.theme-toggle');
    if (b) setTheme(root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark');
  });
  label();

  // ---- reveals ----
  function play(container) {
    const items = container.querySelectorAll('.reveal-inner, .fade-up, .hl-line, .draw-rule');
    let i = 0;
    items.forEach(el => {
      const drawn = el.classList.contains('hl-line') || el.classList.contains('draw-rule');
      const cls = drawn ? 'is-drawn' : 'is-visible';
      const delay = el.dataset.delay !== undefined ? Number(el.dataset.delay) : (drawn ? 300 + i * 160 : i * 110);
      i++;
      if (reduced) { el.classList.add(cls); return; }
      setTimeout(() => el.classList.add(cls), delay);
    });
  }
  window.wywsPlay = play;

  document.querySelectorAll('[data-play="load"]').forEach(c => requestAnimationFrame(() => play(c)));
  const onScroll = document.querySelectorAll('[data-play="scroll"]');
  if (reduced || !('IntersectionObserver' in window)) {
    onScroll.forEach(play);
  } else {
    const io = new IntersectionObserver(entries => {
      entries.forEach(en => {
        if (!en.isIntersecting) return;
        play(en.target);
        io.unobserve(en.target);
      });
    }, { threshold: 0.12 });
    onScroll.forEach(c => io.observe(c));
  }
  document.querySelectorAll('.home-moon').forEach(m => requestAnimationFrame(() => m.classList.add('is-visible')));
})();
