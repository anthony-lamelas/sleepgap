import { describe, expect, it } from 'vitest';
import { esc, md } from '../lib/markdown.js';

describe('markdown-lite', () => {
  it('escapes HTML so model text cannot inject markup', () => {
    const out = md('<img src=x onerror=alert(1)> **bold**');
    expect(out).not.toContain('<img');
    expect(out).toContain('&lt;img');
    expect(out).toContain('<strong>bold</strong>');
  });

  it('only links https URLs', () => {
    expect(md('[ok](https://legiscan.com/CO/bill/HB1401/2022)')).toContain('<a href="https://legiscan.com/CO/bill/HB1401/2022"');
    expect(md('[bad](javascript:alert(1))')).not.toContain('<a ');
  });

  it('does not crash on a table made only of separator lines', () => {
    expect(() => md('|---|---|')).not.toThrow();
    expect(md('|---|---|')).not.toContain('<table');
  });

  it('renders lists and tables', () => {
    expect(md('- one\n- two')).toBe('<ul><li>one</li><li>two</li></ul>');
    expect(md('1. first\n2. second')).toBe('<ol><li>first</li><li>second</li></ol>');
    const t = md('| State | Change |\n|---|---|\n| TX | +3.1 |');
    expect(t).toContain('<th>State</th>');
    expect(t).toContain('<td>+3.1</td>');
  });

  it('esc handles quotes', () => {
    expect(esc(`"'&`)).toBe('&quot;&#39;&amp;');
  });
  it('bold markers cannot end up inside a link href', () => {
    const out = md('[x](https://a.example/**b**)');
    expect(out).not.toMatch(/href="[^"]*<strong>/);
    expect(md('**[site](https://a.example/p)**')).toContain('<strong><a href="https://a.example/p"');
  });
});
