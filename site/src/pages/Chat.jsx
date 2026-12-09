import { useEffect, useRef, useState } from 'react';
import Chart from '../components/Chart.jsx';
import { Play, Mask, Hl } from '../components/Reveal.jsx';
import { esc, md } from '../lib/markdown.js';
import { useTitle } from '../lib/useTitle.js';

const PROMPTS = [
  'How did worker short sleep change in Texas vs. California?',
  'Chart short sleep for wage workers vs retirees, 2013–2022',
  'Show me nurse overtime laws that passed',
  'Which states got the worst?',
  'Is this proof labor laws help sleep?',
];
const WELCOME = { who: 'notebook', html: '<p>Hi! I know the CDC sleep survey (2.64 million adults, 2013–2022), each state’s labor laws, and 1.27 million state bills. Try a question below, or ask your own.</p>' };
const FOOT = 'powered by Claude · answers can be wrong, so check the Findings page';

export async function askApi(messages, fetchImpl = fetch) {
  const res = await fetchImpl('/api/chat', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ messages: messages.slice(-12) }),
  });
  let data = {};
  try { data = await res.json(); } catch { /* not JSON */ }
  if (!res.ok) {
    return { error: data.error || (res.status === 429 ? 'We’ve hit today’s limit of 300 questions. Please try again tomorrow.' : 'Something went wrong. Please try again.') };
  }
  return data;
}

export default function Chat() {
  useTitle('Ask the data — SleepGap', 'Ask questions about our sleep and state-policy data.');
  const [msgs, setMsgs] = useState([WELCOME]);
  const [busy, setBusy] = useState(false);
  const [input, setInput] = useState('');
  const [foot, setFoot] = useState(FOOT);
  const history = useRef([]);   // kept only in this tab; never stored
  const box = useRef(null);
  const field = useRef(null);

  useEffect(() => { if (box.current) box.current.scrollTop = box.current.scrollHeight; }, [msgs, busy]);

  async function ask(raw) {
    const q = raw.trim();
    if (!q || busy) return;
    setBusy(true);
    setMsgs(m => [...m, { who: 'you', html: `<p>${esc(q)}</p>`, cls: 'is-user' }]);
    history.current.push({ role: 'user', content: q });
    let reply;
    try {
      const data = await askApi(history.current);
      if (data.error) {
        history.current.pop();
        reply = { who: 'notebook', html: `<p>${esc(data.error)}</p>`, cls: 'is-error' };
      } else {
        history.current.push({ role: 'assistant', content: data.text || '' });
        reply = { who: 'notebook', html: md(data.text || ''), charts: data.charts || [] };
        if (typeof data.remaining === 'number') setFoot(`powered by Claude · ${data.remaining} questions left today · answers can be wrong, so check the Findings page`);
      }
    } catch {
      history.current.pop();
      reply = { who: 'notebook', html: '<p>Couldn’t reach the chat server. Please try again in a moment.</p>', cls: 'is-error' };
    }
    setMsgs(m => [...m, reply]);
    setBusy(false);
    field.current?.focus();
  }

  return (
    <main className="band band-paper chat-page">
      <Play as="aside" mode="load" className="chat-side">
        <h1><Mask><Hl delay="500">Ask the data</Hl></Mask></h1>
        <p className="fade-up">Ask about sleep in any state, the four labor laws, or the bills states passed. Answers come only from this project’s data.</p>
        <ul className="chat-rules fade-up">
          <li>Answers show links, not proof of cause.</li>
          <li>Only questions about this project’s data.</li>
          <li>300 questions a day for the whole site.</li>
          <li>Your conversation isn’t saved.</li>
        </ul>
        <img src="/img/3.webp" alt="" className="fade-up" />
      </Play>

      <section className="chat-main" aria-label="Chat">
        <div className="chat-messages" id="chat-messages" aria-live="polite" ref={box}>
          {msgs.map((m, i) => (
            <div key={i} className={'chat-msg' + (m.cls ? ' ' + m.cls : '')}>
              <span className="chat-msg-label">{m.who}</span>
              <div className="chat-msg-body" dangerouslySetInnerHTML={{ __html: m.html }} />
              {(m.charts || []).map((spec, j) => (
                <div key={j}>
                  {spec.title && <p className="chart-title" style={{ marginTop: 16 }}>{spec.title}</p>}
                  <Chart kind="fromSpec" options={spec} />
                </div>
              ))}
            </div>
          ))}
          {busy && (
            <div className="chat-msg">
              <span className="chat-msg-label">notebook</span>
              <span className="thinking-dots"><span /><span /><span /></span>
            </div>
          )}
        </div>
        <div className="chat-prompts" id="chat-prompts">
          {PROMPTS.map(p => <button key={p} type="button" className="chat-prompt-btn" onClick={() => ask(p)}>{p}</button>)}
        </div>
        <form className="chat-form" id="chat-form" onSubmit={e => { e.preventDefault(); const q = input; setInput(''); ask(q); }}>
          <label htmlFor="chat-input" className="sr-only">Your question</label>
          <input type="text" className="chat-input" id="chat-input" placeholder="Ask a question…" autoComplete="off" maxLength={800}
            value={input} onChange={e => setInput(e.target.value)} ref={field} />
          <button type="submit" className="chat-submit" id="chat-submit" disabled={busy}>Send</button>
        </form>
        <p className="chat-foot" id="chat-foot">{foot}</p>
      </section>
    </main>
  );
}
