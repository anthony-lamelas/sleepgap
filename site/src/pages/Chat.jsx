import { useCallback, useEffect, useLayoutEffect, useRef, useState } from 'react';
import Chart from '../components/Chart.jsx';
import { Play } from '../components/Reveal.jsx';
import { esc, md } from '../lib/markdown.js';
import { useTitle } from '../lib/useTitle.js';

const PROMPTS = [
  'How did worker short sleep change in Texas vs. California?',
  'Chart short sleep for wage workers vs retirees, 2013–2022',
  'Show me nurse overtime laws that passed',
  'Which states got the worst?',
  'Is this proof labor laws help sleep?',
];
// Shown (cycling) while the answer is being worked out. Kept general so they're always true.
const STATUS = ['Thinking…', 'Looking through the data…', 'Checking the numbers…', 'Putting the answer together…'];
const DAILY_CAP = 300;

const reducedMotion = () => typeof window !== 'undefined' && !!window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
const finePointer = () => typeof window !== 'undefined' && !!window.matchMedia?.('(pointer: fine)').matches;

export async function askApi(messages, fetchImpl = fetch, signal) {
  const res = await fetchImpl('/api/chat', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ messages: messages.slice(-6) }), signal,
  });
  let data = {};
  try { data = await res.json(); } catch { /* not JSON */ }
  if (!res.ok) {
    return { error: data.error || (res.status === 429 ? `We’ve hit today’s limit of ${DAILY_CAP} questions. Please try again tomorrow.` : 'Something went wrong. Please try again.') };
  }
  return data;
}

/** Put a blinking caret inside the last block of rendered HTML, so it sits right after the last word. */
function withCaret(html) {
  const i = html.lastIndexOf('</');
  return i === -1 ? html + '<span class="caret"></span>' : html.slice(0, i) + '<span class="caret"></span>' + html.slice(i);
}

/** While typing, show table rows only once they're complete, so tables don't flicker as broken text. */
function wholeTableRows(full, cut) {
  if (cut >= full.length) return cut;
  const lineStart = full.lastIndexOf('\n', cut - 1) + 1;
  return full[lineStart] === '|' && full.indexOf('\n', lineStart) >= cut ? lineStart : cut;
}

/** Cycling status line with a shimmer while we wait for the server. */
function Status() {
  const [i, setI] = useState(0);
  useEffect(() => {
    const t = setInterval(() => setI(n => Math.min(n + 1, STATUS.length - 1)), 2400);
    return () => clearInterval(t);
  }, []);
  return (
    <div className="chat-status" role="status">
      <span key={i} className="chat-status-text">{STATUS[i]}</span>
    </div>
  );
}

/** One assistant answer: types itself out word by word, then shows its charts and a copy button. */
function Answer({ msg, onTyped, onDone }) {
  const full = msg.text || '';
  const [shown, setShown] = useState(msg.typed || reducedMotion() ? full.length : 0);
  const [copied, setCopied] = useState(false);
  const done = shown >= full.length;

  useEffect(() => {
    if (msg.skip) { setShown(full.length); return undefined; }   // "stop" pressed while typing: show the rest now
    if (shown >= full.length) return undefined;
    // finish in ~0.8–4 s whatever the length, revealing whole words
    const perMs = full.length / Math.min(4000, Math.max(800, full.length * 4.5));
    let raf, last = performance.now(), pos = shown;
    const tick = now => {
      pos = Math.min(full.length, pos + (now - last) * perMs);
      last = now;
      let cut = Math.floor(pos);
      if (cut < full.length) { const sp = full.indexOf(' ', cut); cut = sp === -1 ? full.length : sp; }
      setShown(wholeTableRows(full, cut));
      onTyped?.();
      if (cut < full.length) raf = requestAnimationFrame(tick);
    };
    raf = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(raf);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [full, msg.skip]);

  useEffect(() => { if (done) onDone?.(); }, [done, onDone]);

  const html = md(full.slice(0, shown));
  const copy = async () => {
    try { await navigator.clipboard.writeText(full); setCopied(true); setTimeout(() => setCopied(false), 1500); } catch { /* blocked */ }
  };
  return (
    <>
      <div className="chat-answer" dangerouslySetInnerHTML={{ __html: done ? html : withCaret(html) }} />
      {done && (msg.charts || []).map((spec, j) => (
        <figure key={j} className="chat-chart">
          {spec.title && <figcaption className="chart-title">{spec.title}</figcaption>}
          <Chart kind="fromSpec" options={spec} />
        </figure>
      ))}
      {done && (
        <div className="chat-actions">
          <button type="button" onClick={copy} aria-label="Copy answer">
            <svg viewBox="0 0 24 24" aria-hidden="true"><rect x="9" y="9" width="11" height="11" rx="2" /><path d="M5 15V6a2 2 0 0 1 2-2h9" /></svg>
            {copied ? 'Copied' : 'Copy'}
          </button>
        </div>
      )}
    </>
  );
}

export default function Chat() {
  useTitle('SleepGap', 'Ask questions about our sleep and state-policy data.');
  // each message: {id, role: 'user'|'assistant', text, charts, status: 'pending'|'typing'|'done'|'error'}
  const [msgs, setMsgs] = useState([]);
  const [input, setInput] = useState('');
  const [pinned, setPinned] = useState(true);    // follow new text unless the reader scrolled up
  const history = useRef([]);                    // kept only in this tab; never stored
  const abort = useRef(null);
  const field = useRef(null);
  const nextId = useRef(1);
  const started = msgs.length > 0;
  const busy = msgs.some(m => m.status === 'pending' || m.status === 'typing');
  const typing = msgs.find(m => m.status === 'typing');

  const update = (id, patch) => setMsgs(list => list.map(m => (m.id === id ? { ...m, ...patch } : m)));

  // keep the newest text in view while it arrives, unless the reader scrolled away
  const follow = useCallback(() => {
    if (pinned) window.scrollTo({ top: document.documentElement.scrollHeight, behavior: 'instant' });
  }, [pinned]);
  useLayoutEffect(() => { follow(); }, [msgs.length, follow]);
  useEffect(() => { const r = requestAnimationFrame(follow); return () => cancelAnimationFrame(r); }, [msgs, follow]);   // charts appearing
  useEffect(() => {
    const onScroll = () => setPinned(document.documentElement.scrollHeight - window.innerHeight - window.scrollY < 120);
    window.addEventListener('scroll', onScroll, { passive: true });
    return () => window.removeEventListener('scroll', onScroll);
  }, []);

  // claude.ai-style: on this page the site header and the "New chat" row stay pinned at the top
  useEffect(() => {
    const root = document.documentElement, hdr = document.querySelector('.site-header');
    root.classList.add('chat-route');
    const measure = () => root.style.setProperty('--hdr', (hdr ? hdr.offsetHeight : 50) + 'px');
    measure();
    const ro = typeof ResizeObserver !== 'undefined' && hdr ? new ResizeObserver(measure) : null;
    ro?.observe(hdr);
    return () => { ro?.disconnect(); root.classList.remove('chat-route'); root.style.removeProperty('--hdr'); };
  }, []);

  // grow the input with its text (up to ~8 lines)
  useLayoutEffect(() => {
    const el = field.current;
    if (!el) return;
    el.style.height = 'auto';
    el.style.height = Math.min(el.scrollHeight, 200) + 'px';
  }, [input, started]);

  // focus the box on load and when the layout switches (not on touch screens, so the keyboard doesn't pop up)
  useEffect(() => { if (finePointer()) field.current?.focus(); }, [started]);

  async function ask(raw) {
    const q = raw.trim();
    if (!q || busy) return;
    setPinned(true);
    const uid = nextId.current++, aid = nextId.current++;
    setMsgs(list => [...list, { id: uid, role: 'user', text: q }, { id: aid, role: 'assistant', status: 'pending' }]);
    history.current.push({ role: 'user', content: q });
    const ctrl = new AbortController();
    abort.current = ctrl;
    try {
      const data = await askApi(history.current, fetch, ctrl.signal);
      if (data.error) {
        history.current.pop();
        update(aid, { status: 'error', text: data.error, retry: q });
      } else {
        history.current.push({ role: 'assistant', content: data.text || '', sig: data.sig });   // server checks sig
        update(aid, { status: 'typing', text: data.text || '', charts: data.charts || [] });
      }
    } catch (e) {
      history.current.pop();
      if (e?.name === 'AbortError') {
        setMsgs(list => list.filter(m => m.id !== aid).map(m => (m.id === uid ? { ...m, stopped: true } : m)));
      } else {
        update(aid, { status: 'error', text: 'Couldn’t reach the chat server. Check your connection and try again.', retry: q });
      }
    } finally {
      abort.current = null;
    }
  }

  function send(e) {
    e?.preventDefault();
    if (busy) return;
    const q = input;
    setInput('');
    ask(q);
  }

  function stop() {
    if (abort.current) abort.current.abort();
    else if (typing) update(typing.id, { skip: true });
  }

  function retry(m) {
    // drop the failed answer and the question before it, then ask again
    setMsgs(list => { const i = list.findIndex(x => x.id === m.id); return list.filter((_, k) => k !== i && k !== i - 1); });
    ask(m.retry);
  }

  function newChat() {
    if (abort.current) abort.current.abort();
    history.current = [];
    setMsgs([]);
    setInput('');
    window.scrollTo({ top: 0, behavior: 'instant' });
  }

  const composer = (
    <form className="composer" onSubmit={send}>
      <label htmlFor="chat-input" className="sr-only">Your question</label>
      <textarea
        id="chat-input" ref={field} rows={1} maxLength={800} value={input}
        placeholder={started ? 'Ask a follow-up…' : 'Ask about sleep or state laws…'}
        onChange={e => setInput(e.target.value)}
        onKeyDown={e => { if (e.key === 'Enter' && !e.shiftKey && !e.nativeEvent.isComposing) send(e); }}
      />
      {busy ? (
        <button type="button" className="composer-btn is-stop" onClick={stop} aria-label="Stop">
          <svg viewBox="0 0 24 24" aria-hidden="true"><rect x="7" y="7" width="10" height="10" rx="2" /></svg>
        </button>
      ) : (
        <button type="submit" className="composer-btn" disabled={!input.trim()} aria-label="Send">
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 19V5M5 12l7-7 7 7" /></svg>
        </button>
      )}
    </form>
  );

  if (!started) {
    return (
      <main className="band band-paper chat-page is-empty">
        <Play mode="load" className="chat-hello">
          <img src="/img/3.webp" alt="" className="chat-hello-moon fade-up" />
          <h1 className="chat-hello-title fade-up" data-delay="120">What do you want to know about sleep?</h1>
          <div className="chat-hello-box fade-up" data-delay="260">{composer}</div>
          <div className="chat-chips fade-up" data-delay="420">
            {PROMPTS.map(p => <button key={p} type="button" className="chat-chip" onClick={() => ask(p)}>{p}</button>)}
          </div>
        </Play>
      </main>
    );
  }

  return (
    <main className="band band-paper chat-page is-started">
      <div className="chat-thread" aria-live="polite">
        <div className="chat-thread-top">
          <button type="button" className="chat-new" onClick={newChat}>
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5v14M5 12h14" /></svg>New chat
          </button>
        </div>
        {msgs.map(m => (m.role === 'user' ? (
          <div key={m.id} className="msg msg-user">
            <div className="bubble">{m.text}</div>
            {m.stopped && <span className="msg-stopped">stopped</span>}
          </div>
        ) : (
          <div key={m.id} className={`msg msg-ai${m.status === 'error' ? ' is-error' : ''}`}>
            <span className="msg-avatar" aria-hidden="true" />
            <div className="msg-body">
              {m.status === 'pending' && <Status />}
              {m.status === 'error' && (
                <>
                  <p className="chat-error" dangerouslySetInnerHTML={{ __html: esc(m.text) }} />
                  <button type="button" className="chat-retry" onClick={() => retry(m)}>Try again</button>
                </>
              )}
              {(m.status === 'typing' || m.status === 'done') && (
                <Answer msg={m} onTyped={follow} onDone={() => { if (m.status !== 'done') update(m.id, { status: 'done', typed: true }); }} />
              )}
            </div>
          </div>
        )))}
      </div>

      <div className="chat-dock">
        {!pinned && (
          <button type="button" className="chat-jump" aria-label="Jump to latest"
            onClick={() => { setPinned(true); window.scrollTo({ top: document.documentElement.scrollHeight, behavior: 'smooth' }); }}>
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5v14M5 12l7 7 7-7" /></svg>
          </button>
        )}
        <div className="chat-dock-inner">
          {composer}
        </div>
      </div>
    </main>
  );
}
