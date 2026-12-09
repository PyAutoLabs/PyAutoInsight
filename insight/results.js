(() => {
  // The Inference Results table: filters show or hide whole problems (one tbody
  // each); nothing is ranked or chosen here. Foldable columns hide while every
  // visible row shares one value, and the caption names the shared values.
  for (const root of document.querySelectorAll('[data-results]')) {
    const filters = [...root.querySelectorAll('select[data-filter]')];
    const bodies = [...root.querySelectorAll('tbody[data-problem]')];
    const tally = root.querySelector('[data-id="tally"]');
    const empty = root.querySelector('[data-id="no-rows"]');
    const caption = root.querySelector('[data-id="constant-caption"]');
    function constants() {
      const rows = bodies.filter(b => !b.hidden).flatMap(b => [...b.querySelectorAll('tr[data-row]')]);
      const parts = [];
      for (const th of root.querySelectorAll('thead th[data-col]')) {
        const key = th.dataset.col;
        const values = new Set(rows.map(row => row.querySelector(`td[data-col="${key}"]`)?.dataset.value));
        const constant = rows.length > 0 && values.size === 1;
        th.hidden = constant;
        for (const td of root.querySelectorAll(`td[data-col="${key}"]`)) td.hidden = constant;
        if (constant) parts.push(th.dataset.phrase.replace('{}', [...values][0]));
      }
      if (caption) {
        caption.textContent = parts.length ? 'All rows: ' + parts.join(' · ') : '';
        caption.hidden = !parts.length;
      }
    }
    function apply() {
      let shown = 0;
      for (const body of bodies) {
        const visible = filters.every(select => !select.value || body.getAttribute('data-' + select.dataset.filter) === select.value);
        body.hidden = !visible;
        if (visible) shown += 1;
      }
      if (tally) tally.textContent = `${shown} problem${shown === 1 ? '' : 's'}`;
      if (empty) empty.hidden = shown > 0;
      constants();
    }
    filters.forEach(select => select.addEventListener('change', apply));
    apply();
  }
  // Per-problem detail pages are hidden, server-rendered articles;
  // ?view=problem&instance=&problem= shows one.
  const pages = document.getElementById('inference-pages');
  const home = document.getElementById('inference-home');
  const status = document.getElementById('setup-route-status');
  const boardTitle = document.title;
  function route() {
    const query = new URLSearchParams(location.search);
    const view = query.get('view');
    const articles = [...document.querySelectorAll('article.detail-page')];
    const selected = view === 'problem'
      ? articles.find(p => p.dataset.instance === query.get('instance') && p.dataset.problem === query.get('problem'))
      : null;
    for (const p of articles) p.hidden = p !== selected;
    const detail = !!selected;
    document.body.classList.toggle('detail-view', detail);
    home.hidden = detail;
    pages.hidden = !detail;
    status.textContent = view && !selected ? 'This problem is not in the captured evidence. Choose a problem from Inference Results.' : '';
    document.title = detail ? selected.dataset.title + ' · PyAutoInsight' : boardTitle;
  }
  function reveal() {
    const id = decodeURIComponent(location.hash.slice(1));
    const target = id && document.getElementById(id);
    if (!target) return;
    for (let p = target; p; p = p.parentElement) if (p.tagName === 'DETAILS') p.open = true;
    target.scrollIntoView({ block: 'start' });
  }
  document.addEventListener('click', event => {
    const link = event.target.closest('a[data-detail-link]');
    if (!link || event.button || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    const back = link.hasAttribute('data-back');
    history.pushState(null, '', back ? location.pathname + link.hash : link.getAttribute('href'));
    route();
    if (back) requestAnimationFrame(reveal);
    else window.scrollTo(0, 0);
  });
  addEventListener('popstate', () => { route(); if (pages.hidden) reveal(); });
  route();
  document.querySelectorAll('[data-candidate-copy]').forEach(button => button.addEventListener('click', async () => {
    const panel = button.closest('[data-candidate]');
    const text = panel.querySelector('textarea');
    const note = panel.querySelector('[role="status"]');
    try {
      if (!navigator.clipboard) throw new Error('Clipboard unavailable');
      await navigator.clipboard.writeText(text.value);
      note.textContent = 'Prompt copied';
    } catch (_) {
      text.closest('details').open = true;
      text.focus(); text.select();
      note.textContent = 'Select and copy the prompt below';
    }
  }));
})();
