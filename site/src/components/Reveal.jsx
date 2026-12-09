import { usePlay } from '../lib/reveal.js';

/* Small markup helpers for the site's reveal animations. */
export function Mask({ children, delay }) {
  return <span className="reveal-mask"><span className="reveal-inner" data-delay={delay}>{children}</span></span>;
}

export function Hl({ children, delay }) {
  return <span className="hl-line" data-delay={delay}>{children}</span>;
}

/** Any element whose children reveal on load or when scrolled into view. */
export function Play({ as: Tag = 'div', mode = 'scroll', children, ...rest }) {
  const ref = usePlay(mode);
  return <Tag ref={ref} {...rest}>{children}</Tag>;
}
