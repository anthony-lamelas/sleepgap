/* Markdown-lite for chat answers: bold, https links, lists, tables. Escapes everything first. */
export function esc(s) {
  return String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}

function inline(s) {
  return esc(s)
    // links first (URL can't contain * or <), so bold markers can't land inside an href
    .replace(/\[([^\]]+)\]\((https:\/\/[^\s)*<]+)\)/g, '<a href="$2" target="_blank" rel="noopener noreferrer">$1</a>')
    .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
}

export function md(text) {
  const lines = String(text || '').replace(/\r/g, '').split('\n');
  let out = '', list = null, table = [];
  const flushList = () => { if (list) { out += `</${list}>`; list = null; } };
  const flushTable = () => {
    if (!table.length) return;
    const rows = table.filter(r => !/^\s*\|?\s*:?-{2,}/.test(r))
      .map(r => r.trim().replace(/^\||\|$/g, '').split('|').map(c => inline(c.trim())));
    if (!rows.length) { table = []; return; }   // only separator lines: nothing to show
    out += '<table><thead><tr>' + rows[0].map(c => `<th>${c}</th>`).join('') + '</tr></thead><tbody>' +
      rows.slice(1).map(r => '<tr>' + r.map(c => `<td>${c}</td>`).join('') + '</tr>').join('') + '</tbody></table>';
    table = [];
  };
  lines.forEach(l => {
    if (/^\s*\|.*\|\s*$/.test(l)) { flushList(); table.push(l); return; }
    flushTable();
    const ul = l.match(/^\s*[-*•]\s+(.*)/), ol = l.match(/^\s*\d+[.)]\s+(.*)/);
    if (ul || ol) {
      const kind = ul ? 'ul' : 'ol';
      if (list !== kind) { flushList(); out += `<${kind}>`; list = kind; }
      out += `<li>${inline((ul || ol)[1])}</li>`;
      return;
    }
    flushList();
    if (l.trim()) out += `<p>${inline(l.replace(/^#+\s*/, ''))}</p>`;
  });
  flushList(); flushTable();
  return out;
}
