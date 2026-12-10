import { describe, expect, it } from 'vitest';
import { draw } from '../lib/charts.js';

const box = () => document.body.appendChild(document.createElement('div'));
const axisTitles = node => [...node.querySelectorAll('text.axis-title')].map(t => t.textContent);

describe('chart kit', () => {
  it('huge values with a tiny spread do not hang the axis', () => {
    const n = box();
    draw(n, 'line', { xLabel: 'Year', yLabel: 'Value', series: [{ name: 'x', color: 'red', points: [[2013, 1e17], [2022, 1e17 + 8]] }] });
    expect(n.querySelector('svg')).not.toBeNull();
  });

  it('line charts label both axes', () => {
    const n = box();
    draw(n, 'line', { xLabel: 'Year', yLabel: 'Percent', series: [{ name: 'US', color: 'red', points: [[2013, 35], [2022, 36]] }] });
    expect(n.querySelector('svg')).not.toBeNull();
    expect(axisTitles(n)).toEqual(expect.arrayContaining(['Year', 'Percent']));
    expect(n.querySelectorAll('circle')).toHaveLength(2);
  });

  it('bar charts draw one rect per value and a legend for 2+ series', () => {
    const n = box();
    draw(n, 'bars', { xLabel: 'Topic', yLabel: 'Share', categories: ['a', 'b'],
      series: [{ name: 'Blue', color: 'blue', values: [1, 2] }, { name: 'Red', color: 'red', values: [3, 4] }] });
    expect(n.querySelectorAll('rect')).toHaveLength(4);
    expect(n.querySelector('.chart-legend').textContent).toContain('Blue');
  });

  it('dot charts draw whiskers', () => {
    const n = box();
    draw(n, 'dots', { xLabel: 'Change', yLabel: 'Group', rows: [{ label: 'A', value: -0.8, lo: -1.2, hi: -0.4 }] });
    expect(n.querySelectorAll('line').length).toBeGreaterThan(1);
    expect(n.textContent).toContain('A');
    expect(axisTitles(n)).toEqual(expect.arrayContaining(['Change', 'Group']));
  });

  it('dot charts say which side of zero is less short sleep', () => {
    const n = box();
    draw(n, 'dots', { xLabel: 'Change', yLabel: 'Group', xMin: -3, xMax: 1, rows: [{ label: 'A', value: -0.8, lo: -1.2, hi: -0.4 }] });
    expect(axisTitles(n)).toEqual(expect.arrayContaining(['← less short sleep']));
  });

  it('fromSpec (chat charts) handles bar, line, scatter and empty specs', () => {
    for (const type of ['bar', 'line', 'scatter']) {
      const n = box();
      draw(n, 'fromSpec', { type, x_label: 'X', y_label: 'Y', series: [{ name: 's', points: [[1, 2], [2, 3]] }] });
      expect(n.querySelector('svg'), type).not.toBeNull();
    }
    const empty = box();
    draw(empty, 'fromSpec', { type: 'bar', x_label: 'X', y_label: 'Y', series: [] });
    expect(empty.textContent).toBe('(no data to chart)');
  });

  it('rejects unknown kinds', () => {
    expect(() => draw(box(), 'pie', {})).toThrow(/unknown chart kind/);
  });
});
