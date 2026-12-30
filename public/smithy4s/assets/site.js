(() => {
  'use strict';
document.querySelectorAll('pre').forEach(function(p){p.tabIndex=0;});

  const root = document.documentElement;
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const themeBtn = document.querySelector('.theme-toggle');
  const setTheme = (t) => { root.dataset.theme = t; try { localStorage.setItem('theme', t); } catch {} };
  if (themeBtn) themeBtn.addEventListener('click', () => setTheme(root.dataset.theme === 'dark' ? 'light' : 'dark'));
  const sidebar = document.getElementById('sidebar');
  const navToggle = document.querySelector('.nav-toggle');
  if (navToggle && sidebar) navToggle.addEventListener('click', () => { const open = sidebar.classList.toggle('open'); navToggle.setAttribute('aria-expanded', String(open)); });

  const normalize = (p) => p.replace(/\/index\.html$/, '/').replace(/^(.*)$/, (m) => m.endsWith('/') || m.endsWith('.html') ? m : m + '/');
  const current = normalize(location.pathname);
  const navRoot = document.getElementById('docs-nav');
  function renderItems(items) {
    return `<ul class="menu">${items.map((it) => {
      if (it.type === 'category') return `<li class="menu-cat"><span>${esc(it.label)}</span>${renderItems(it.items)}</li>`;
      const active = normalize(it.url) === current;
      return `<li><a href="${esc(it.url)}"${active ? ' aria-current="page"' : ''}>${esc(it.title)}</a></li>`;
    }).join('')}</ul>`;
  }
  if (navRoot) fetch(navRoot.dataset.sidebarUrl).then((r) => r.json()).then((tree) => {
    navRoot.innerHTML = renderItems(tree);
    const active = navRoot.querySelector('[aria-current="page"]'); if (active) active.scrollIntoView({ block: 'nearest' });
  }).catch(() => {});

  document.querySelectorAll('.tabs-container').forEach((box) => {
    const group = box.dataset.tabGroup || 'tabs';
    const btns = Array.from(box.querySelectorAll('.tab-btn'));
    const panels = Array.from(box.querySelectorAll('.tab-panel'));
    const select = (idx, persist) => {
      btns.forEach((b, i) => { b.classList.toggle('active', i === idx); b.setAttribute('aria-selected', String(i === idx)); });
      panels.forEach((p, i) => { p.classList.toggle('active', i === idx); p.hidden = i !== idx; });
      if (persist) { try { localStorage.setItem('docusaurus.tab.' + group, String(idx)); } catch {} }
    };
    btns.forEach((b, i) => b.addEventListener('click', () => select(i, true)));
    try { const saved = localStorage.getItem('docusaurus.tab.' + group); if (saved !== null && btns[Number(saved)]) select(Number(saved), false); } catch {}
  });

  document.querySelectorAll('.prose .highlight').forEach((block) => {
    const pre = block.querySelector('pre'); if (!pre) return;
    const btn = document.createElement('button'); btn.type = 'button'; btn.className = 'copy-btn'; btn.textContent = 'Copy';
    btn.addEventListener('click', async () => { try { await navigator.clipboard.writeText(pre.innerText); btn.textContent = 'Copied'; setTimeout(() => { btn.textContent = 'Copy'; }, 1200); } catch { btn.textContent = 'Failed'; } });
    block.appendChild(btn);
  });

  const dialog = document.getElementById('search-dialog');
  const input = document.getElementById('search-input');
  const results = document.getElementById('search-results');
  const status = document.getElementById('search-status');
  let idx = null;
  const load = () => idx || (idx = fetch('/smithy4s/search-index.json').then((r) => r.json()).then((d) => d.docs || []));
  const hl = (text, terms) => { let out = esc(text); for (const t of terms) out = out.replace(new RegExp(`(${t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')})`, 'ig'), '<mark>$1</mark>'); return out; };
  const run = (q) => {
    const terms = q.trim().toLowerCase().split(/\s+/).filter(Boolean);
    if (!terms.length) { results.innerHTML = ''; status.textContent = ''; return; }
    load().then((docs) => {
      const hits = [];
      for (const d of docs) {
        const hay = `${d.t} ${d.h.join(' ')} ${d.x}`.toLowerCase();
        let score = 0;
        for (const t of terms) { if (!hay.includes(t)) { score = -1; break; } if (d.t.toLowerCase().includes(t)) score += 8; if (d.h.some((h) => h.toLowerCase().includes(t))) score += 3; score += Math.min(5, hay.split(t).length - 1); }
        if (score >= 0) hits.push({ d, score });
      }
      hits.sort((a, b) => b.score - a.score || a.d.t.localeCompare(b.d.t));
      results.innerHTML = hits.slice(0, 25).map(({ d }) => {
        const at = d.x.toLowerCase().indexOf(terms[0]);
        const snip = at >= 0 ? d.x.slice(Math.max(0, at - 50), at + 150) : (d.h[0] || '');
        return `<a class="search-result" href="${esc(d.u)}"><strong>${hl(d.t, terms)}</strong><small>${hl(snip, terms)}</small></a>`;
      }).join('');
      status.textContent = hits.length ? `${hits.length} page${hits.length === 1 ? '' : 's'}` : 'No matches';
    }).catch(() => { status.textContent = 'Search index unavailable'; });
  };
  const openSearch = () => { if (!dialog) return; if (dialog.showModal) dialog.showModal(); else dialog.setAttribute('open', ''); input.focus(); input.select(); load(); };
  const closeSearch = () => { if (!dialog) return; if (dialog.close) dialog.close(); else dialog.removeAttribute('open'); };
  document.querySelectorAll('.search-open').forEach((b) => b.addEventListener('click', openSearch));
  const closeBtn = document.querySelector('.search-close'); if (closeBtn) closeBtn.addEventListener('click', closeSearch);
  if (dialog) dialog.addEventListener('click', (e) => { if (e.target === dialog) closeSearch(); });
  let timer = 0;
  if (input) input.addEventListener('input', () => { clearTimeout(timer); timer = setTimeout(() => run(input.value), 80); });
  if (input) input.addEventListener('keydown', (e) => { if (e.key === 'Enter') { const a = results.querySelector('a'); if (a) location.href = a.href; } });
  document.addEventListener('keydown', (e) => {
    if ((e.key === 'k' && (e.ctrlKey || e.metaKey)) || (e.key === '/' && !/input|textarea|select/i.test(document.activeElement.tagName))) { e.preventDefault(); openSearch(); }
    else if (e.key === 'Escape') closeSearch();
  });
})();
