{
  const { lang, albums, people, rows } = window.PHOTOS;
  const T = {
    es: { all: 'Fotos', albums: 'Álbumes', people: 'Personas', fav: 'Favoritas', find: 'Buscar por año, álbum, persona o nombre', today: 'Un día como hoy', undated: 'Sin fecha', n: n => n + (n === 1 ? ' foto' : ' fotos'), ago: n => n === 1 ? 'Hace 1 año' : `Hace ${n} años`, none: 'No hay nada con esa búsqueda.', back: 'Volver', live: 'Ver en movimiento', video: 'Video', prev: 'Anterior', next: 'Siguiente', close: 'Cerrar', cant: 'Tu navegador no puede mostrar este archivo. Está en:' },
    en: { all: 'Photos', albums: 'Albums', people: 'People', fav: 'Favorites', find: 'Search year, album, person or name', today: 'On this day', undated: 'No date', n: n => n + (n === 1 ? ' photo' : ' photos'), ago: n => n === 1 ? '1 year ago' : `${n} years ago`, none: 'Nothing matches that search.', back: 'Back', live: 'Play motion', video: 'Video', prev: 'Previous', next: 'Next', close: 'Close', cant: 'Your browser can’t show this file. It is in:' },
  }[lang];
  const $ = id => document.getElementById(id);
  const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
  const url = p => p.split('/').map(encodeURIComponent).join('/');
  const PATH = 0, THUMB = 1, RATIO = 2, TAKEN = 3, FLAGS = 4, ALB = 5, WHO = 6, TEXT = 7, PREVIEW = 8, CLIP = 9;
  const fmt = (o, d) => new Intl.DateTimeFormat(lang, o).format(d);
  const date = s => new Date(s);
  const cap = s => s[0].toUpperCase() + s.slice(1);
  const plain = s => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
  let list = [], at = 0;

  const fill = (grid, photos, whole) => {
    for (const p of photos) {
      const b = el('button', 'ph');
      b.style.setProperty('--r', Math.min(2.4, Math.max(.55, p[RATIO])));
      const name = p[PATH].split('/').pop();
      b.setAttribute('aria-label', name);
      if (p[THUMB]) { const i = el('img'); i.loading = 'lazy'; i.alt = p[TEXT] || ''; i.src = url(p[THUMB]); b.append(i); }
      else { b.classList.add('none'); b.append(name); }
      if (p[FLAGS] & 1) b.append(el('span', '', T.video));
      if (p[FLAGS] & 2) b.insertAdjacentHTML('beforeend', '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m12 2 3 6.6 7 .8-5.200 4.800 1.400 7L12 17.700 5.800 21.200l1.400-7L2 9.400l7-.8z"/></svg>');
      b.onclick = () => open(whole, whole.indexOf(p));
      grid.append(b);
    }
  };
  const lazy = new IntersectionObserver(es => {
    for (const e of es) if (e.isIntersecting) { lazy.unobserve(e.target); e.target.style.minHeight = ''; e.target.fill(); }
  }, { rootMargin: '1400px' });

  const timeline = (photos, into) => {
    const months = new Map();
    for (const p of photos) { const k = p[TAKEN].slice(0, 7); months.has(k) ? months.get(k).push(p) : months.set(k, [p]); }
    const years = $('years'); let last;
    for (const [k, ps] of months) {
      const h = el('h2', '', k ? cap(fmt({ month: 'long', year: 'numeric' }, date(ps[0][TAKEN]))) + ' ' : T.undated + ' ');
      h.append(el('small', '', T.n(ps.length)));
      const y = k.slice(0, 4);
      if (y !== last && y) { h.id = 'y' + y; const a = el('a', '', y); a.href = '#y' + y; years.append(a); last = y; }
      const g = el('div', 'grid');
      const width = ps.reduce((s, p) => s + p[RATIO] * 210, 0);
      g.style.minHeight = Math.ceil(width / Math.max(300, innerWidth - 100)) * 215 + 'px';
      g.fill = () => fill(g, ps, photos);
      into.append(h, g); lazy.observe(g);
    }
  };

  const show = (view, id) => {
    const m = $('main'); m.textContent = ''; $('years').textContent = ''; scrollTo(0, 0);
    for (const b of $('nav').children) b.dataset.v === view ? b.setAttribute('aria-current', 'page') : b.removeAttribute('aria-current');
    const group = (names, col) => {
      if (id != null) {
        const ps = rows.filter(p => p[col].includes(id));
        const b = el('button', 'back', T.back); b.onclick = () => go(view); m.append(b, el('h1', '', names[id]), el('div', 'sub', T.n(ps.length))); timeline(ps, m); return;
      }
      const box = el('div', 'cards');
      names.map((n, i) => [n, i, rows.filter(p => p[col].includes(i))]).sort((a, b) => col === ALB ? (b[2][0]?.[TAKEN] || '').localeCompare(a[2][0]?.[TAKEN] || '') : b[2].length - a[2].length).forEach(([n, i, ps]) => {
        const c = el('button', 'card'), d = el('div'), t = ps.find(p => p[THUMB]);
        if (t) { const im = el('img'); im.loading = 'lazy'; im.alt = ''; im.src = url(t[THUMB]); d.append(im); }
        c.append(d, el('b', '', n), el('span', '', T.n(ps.length))); c.onclick = () => go(view, i); box.append(c);
      });
      m.append(box);
    };
    if (view === 'albums') return group(albums, ALB);
    if (view === 'people') return group(people, WHO);
    if (view === 'find') {
      const words = plain($('find').value).split(/\s+/).filter(Boolean);
      const ps = rows.filter(p => {
        const d = p[TAKEN] ? fmt({ day: 'numeric', month: 'long', year: 'numeric' }, date(p[TAKEN])) : '';
        const hay = plain([p[PATH].split('/').pop(), p[TEXT], d, ...p[ALB].map(i => albums[i]), ...p[WHO].map(i => people[i])].join(' '));
        return words.every(w => hay.includes(w));
      });
      m.append(el('h1', '', T.n(ps.length))); if (!ps.length) m.append(el('p', 'empty', T.none)); return timeline(ps, m);
    }
    if (view === 'fav') return timeline(rows.filter(p => p[FLAGS] & 2), m);
    const now = new Date(), key = String(now.getMonth() + 1).padStart(2, '0') + '-' + String(now.getDate()).padStart(2, '0');
    const then = rows.filter(p => p[TAKEN].slice(5, 10) === key && +p[TAKEN].slice(0, 4) < now.getFullYear());
    if (then.length) {
      const s = el('section', 'today'), h = el('h2', '', T.today + ' '), g = el('div', 'grid');
      h.append(el('small', '', T.ago(now.getFullYear() - +then[0][TAKEN].slice(0, 4)))); fill(g, then.slice(0, 8), then); s.append(h, g); m.append(s);
    }
    timeline(rows, m);
  };
  const go = (v, i) => { const h = i == null ? v : `${v}-${i}`; location.hash === '#' + h ? route() : location.hash = h; };
  const route = () => {
    const [v, i] = location.hash.slice(1).split('-');
    if (/^y\d{4}$/.test(v)) return;
    show(['albums', 'people', 'fav'].includes(v) ? v : 'all', i === undefined ? null : +i);
  };

  const open = (ps, i) => { list = ps; at = i; paint(); if (!$('box').open) $('box').showModal(); };
  const paint = () => {
    const p = list[at], s = $('stage'), info = $('info'); s.textContent = ''; info.textContent = '';
    const put = (video, src) => {
      s.textContent = '';
      const e = el(video ? 'video' : 'img');
      if (video) { e.controls = true; e.autoplay = true; } else e.alt = p[TEXT] || '';
      e.onerror = () => { s.textContent = ''; s.append(el('p', '', `${T.cant} ${p[PATH]}`)); };
      e.src = url(src); s.append(e);
    };
    put(p[FLAGS] & 1, p[PREVIEW] || p[PATH]);
    info.append(el('b', '', p[TAKEN] ? cap(fmt({ dateStyle: 'full', timeStyle: 'short' }, date(p[TAKEN]))) : T.undated));
    if (p[TEXT]) info.append(el('span', '', p[TEXT]));
    if (p[WHO].length) info.append(el('span', '', p[WHO].map(i => people[i]).join(', ')));
    if (p[ALB].length) info.append(el('span', '', p[ALB].map(i => albums[i]).join(', ')));
    info.append(el('span', '', p[PATH].split('/').pop()));
    if (p[CLIP]) { const b = el('button', '', T.live); b.onclick = () => put(true, p[CLIP]); info.append(b); }
    $('prev').hidden = !at; $('next').hidden = at === list.length - 1;
  };
  const step = d => { if (list[at + d]) { at += d; paint(); } };
  $('prev').onclick = () => step(-1); $('next').onclick = () => step(1); $('close').onclick = () => $('box').close();
  $('box').onclose = () => { $('stage').textContent = ''; };
  $('box').onkeydown = e => { if (e.key === 'ArrowLeft') step(-1); if (e.key === 'ArrowRight') step(1); };
  for (const [id, t] of [['prev', T.prev], ['next', T.next], ['close', T.close]]) $(id).setAttribute('aria-label', t);

  for (const [v, t, has] of [['all', T.all, 1], ['albums', T.albums, albums.length], ['people', T.people, people.length], ['fav', T.fav, rows.some(p => p[FLAGS] & 2)]]) {
    if (!has) continue;
    const b = el('button', '', t); b.dataset.v = v; b.onclick = () => { $('find').value = ''; go(v); }; $('nav').append(b);
  }
  $('find').placeholder = T.find; $('find').setAttribute('aria-label', T.find);
  let wait; $('find').oninput = () => { clearTimeout(wait); wait = setTimeout(() => $('find').value.trim() ? show('find') : route(), 180); };
  addEventListener('hashchange', route); route();
}
