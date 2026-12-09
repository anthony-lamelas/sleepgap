import { useEffect, useRef } from 'react';
import { draw, hideTip } from '../lib/charts.js';

/** Mounts one SVG chart and redraws it when the window width changes. */
export default function Chart({ kind, options, id }) {
  const ref = useRef(null);
  useEffect(() => {
    const node = ref.current;
    draw(node, kind, options);
    let lastW = window.innerWidth, t;
    const onResize = () => {
      if (Math.abs(window.innerWidth - lastW) < 20) return;
      lastW = window.innerWidth;
      clearTimeout(t);
      t = setTimeout(() => draw(node, kind, options), 150);
    };
    window.addEventListener('resize', onResize);
    window.addEventListener('themechange', hideTip);
    return () => {
      clearTimeout(t);
      window.removeEventListener('resize', onResize);
      window.removeEventListener('themechange', hideTip);
      hideTip();
    };
  }, [kind, options]);
  return <div className="chart" id={id} ref={ref} />;
}
