import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import App from '../App.jsx';
import { askApi } from '../pages/Chat.jsx';

afterEach(cleanup);

const at = path => render(<MemoryRouter initialEntries={[path]}><App /></MemoryRouter>);
const h1 = () => screen.getByRole('heading', { level: 1 }).textContent.replace(/\s+/g, ' ');

describe('pages', () => {
  it.each([
    ['/', 'Does state policy affect sleep?'],
    ['/findings', 'What does the data say?'],
    ['/methodology', 'How we did it'],
    ['/glossary', 'Glossary'],
    ['/sources', 'Sources'],
    ['/chat', 'What do you want to know about sleep?'],
  ])('%s renders its heading', (path, heading) => {
    at(path);
    expect(h1()).toContain(heading);
  });

  it('a malformed link hash does not crash the page', () => {
    at('/glossary#%');
    expect(h1()).toContain('Glossary');
  });

  it('findings draws all nine charts', () => {
    const { container } = at('/findings');
    expect(container.querySelectorAll('.chart svg')).toHaveLength(9);
  });

  it('every page has the nav and the current page is marked', () => {
    at('/sources');
    const current = screen.getByRole('navigation', { name: 'Primary navigation' }).querySelector('[aria-current="page"]');
    expect(current.textContent).toContain('Sources');
  });

  it('old .html URLs redirect', () => {
    at('/methodology.html');
    expect(h1()).toContain('How we did it');
  });

  it('glossary search filters terms and shows an empty note', () => {
    const { container } = at('/glossary');
    const visible = () => [...container.querySelectorAll('.glossary-row')].filter(r => r.style.display !== 'none').length;
    const all = visible();
    expect(all).toBeGreaterThan(30);
    fireEvent.change(screen.getByRole('searchbox'), { target: { value: 'survey weight' } });
    expect(visible()).toBeLessThan(all);
    expect(visible()).toBeGreaterThan(0);
    fireEvent.change(screen.getByRole('searchbox'), { target: { value: 'zzzz' } });
    expect(visible()).toBe(0);
    expect(container.querySelector('#g-empty').style.display).toBe('block');
  });

  it('theme toggle flips data-theme', () => {
    document.documentElement.setAttribute('data-theme', 'light');
    at('/');
    fireEvent.click(screen.getByRole('button', { name: /switch to dark mode/i }));
    expect(document.documentElement.getAttribute('data-theme')).toBe('dark');
  });
});

describe('chat', () => {
  const reply = (status, body) => vi.fn().mockResolvedValue({ ok: status < 400, status, json: async () => body });

  it('askApi sends at most the last 6 messages', async () => {
    const f = reply(200, { text: 'hi' });
    const msgs = Array.from({ length: 20 }, (_, i) => ({ role: i % 2 ? 'assistant' : 'user', content: String(i) }));
    await askApi(msgs, f);
    expect(JSON.parse(f.mock.calls[0][1].body).messages).toHaveLength(6);
  });

  it('askApi explains the daily cap', async () => {
    expect((await askApi([{ role: 'user', content: 'q' }], reply(429, {}))).error).toMatch(/300 questions/);
  });

  it('shows the answer and a chart', async () => {
    globalThis.fetch = reply(200, {
      text: 'Short sleep **rose**.', remaining: 299,
      charts: [{ type: 'line', title: 'US', x_label: 'Year', y_label: '%', series: [{ name: 'US', points: [[2013, 35], [2022, 36]] }] }],
    });
    const { container } = at('/chat');
    fireEvent.change(screen.getByLabelText('Your question'), { target: { value: 'How did US sleep change?' } });
    fireEvent.click(screen.getByRole('button', { name: 'Send' }));
    await waitFor(() => expect(container.querySelector('.chat-answer strong')?.textContent).toBe('rose'));
    expect(container.querySelector('.chat-chart svg')).not.toBeNull();
    expect(screen.getByText('How did US sleep change?')).toBeTruthy();
    expect(screen.getByRole('button', { name: /New chat/ })).toBeTruthy();
  });

  it('sends the server signature back with earlier answers', async () => {
    globalThis.fetch = reply(200, { text: 'First answer.', sig: 'abc123' });
    at('/chat');
    fireEvent.click(screen.getAllByRole('button', { name: /Which states got the worst/ })[0]);
    await waitFor(() => expect(screen.getByText('First answer.')).toBeTruthy());
    fireEvent.change(screen.getByLabelText('Your question'), { target: { value: 'And the best?' } });
    fireEvent.click(screen.getByRole('button', { name: 'Send' }));
    await waitFor(() => expect(globalThis.fetch).toHaveBeenCalledTimes(2));
    const sent = JSON.parse(globalThis.fetch.mock.calls[1][1].body).messages;
    expect(sent[1]).toEqual({ role: 'assistant', content: 'First answer.', sig: 'abc123' });
  });

  it('shows server errors in the thread', async () => {
    globalThis.fetch = reply(503, { error: "The chat isn't switched on yet (no API key configured)." });
    at('/chat');
    fireEvent.click(screen.getAllByRole('button', { name: /Which states got the worst/ })[0]);
    await waitFor(() => expect(screen.getByText(/isn't switched on yet/)).toBeTruthy());
    expect(screen.getByRole('button', { name: 'Try again' })).toBeTruthy();
  });

  it('new chat goes back to the start screen', async () => {
    globalThis.fetch = reply(200, { text: 'Hello.' });
    at('/chat');
    fireEvent.click(screen.getAllByRole('button', { name: /Which states got the worst/ })[0]);
    await waitFor(() => expect(screen.getByRole('button', { name: /New chat/ })).toBeTruthy());
    fireEvent.click(screen.getByRole('button', { name: /New chat/ }));
    expect(h1()).toContain('What do you want to know about sleep?');
  });
});
