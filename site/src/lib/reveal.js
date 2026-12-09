import { useEffect, useRef } from 'react';

const reduced = () => window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;

/** Staggered reveal of .reveal-inner / .fade-up / .hl-line / .draw-rule inside a container. */
export function play(container) {
  const items = container.querySelectorAll('.reveal-inner, .fade-up, .hl-line, .draw-rule');
  const timers = [];
  let i = 0;
  items.forEach(el => {
    const drawn = el.classList.contains('hl-line') || el.classList.contains('draw-rule');
    const cls = drawn ? 'is-drawn' : 'is-visible';
    const delay = el.dataset.delay !== undefined ? Number(el.dataset.delay) : (drawn ? 300 + i * 160 : i * 110);
    i++;
    if (reduced()) { el.classList.add(cls); return; }
    timers.push(setTimeout(() => el.classList.add(cls), delay));
  });
  return () => timers.forEach(clearTimeout);
}

/** Returns a ref. mode 'load' plays on mount; 'scroll' plays when the element scrolls into view. */
export function usePlay(mode = 'scroll') {
  const ref = useRef(null);
  useEffect(() => {
    const node = ref.current;
    if (!node) return undefined;
    let cancel = () => {};
    if (mode === 'load' || reduced() || !('IntersectionObserver' in window)) {
      const raf = requestAnimationFrame(() => { cancel = play(node); });
      return () => { cancelAnimationFrame(raf); cancel(); };
    }
    const io = new IntersectionObserver(entries => {
      entries.forEach(en => {
        if (!en.isIntersecting) return;
        cancel = play(node);
        io.disconnect();
      });
    }, { threshold: 0.12 });
    io.observe(node);
    return () => { io.disconnect(); cancel(); };
  }, [mode]);
  return ref;
}

/** Plays every [data-play="load"|"scroll"] element inside the returned ref (like the old site.js). */
export function usePlayAll() {
  const ref = useRef(null);
  useEffect(() => {
    const root = ref.current;
    if (!root) return undefined;
    const cancels = [];
    const raf = requestAnimationFrame(() => root.querySelectorAll('[data-play="load"]').forEach(c => cancels.push(play(c))));
    const onScroll = root.querySelectorAll('[data-play="scroll"]');
    let io;
    if (reduced() || !('IntersectionObserver' in window)) {
      onScroll.forEach(c => cancels.push(play(c)));
    } else {
      io = new IntersectionObserver(entries => entries.forEach(en => {
        if (!en.isIntersecting) return;
        cancels.push(play(en.target));
        io.unobserve(en.target);
      }), { threshold: 0.12 });
      onScroll.forEach(c => io.observe(c));
    }
    return () => { cancelAnimationFrame(raf); io?.disconnect(); cancels.forEach(c => c()); };
  }, []);
  return ref;
}
