{
  const T = {
    es: {
      steps: ['Elegir la descarga', 'Revisar', 'Copiar', 'Resultado'], safe: 'Tus fotos no salen de esta computadora. Los archivos de Google nunca se modifican ni se borran.', other: 'English',
      h1: 'Trae tus fotos de Google a tu computadora', p1: 'Con sus fechas, sus lugares y sus álbumes. Al final sabrás si falta alguna.',
      found: 'Encontré esta descarga de Google', foundN: 'Encontré estas descargas de Google', parts: n => n === 1 ? '1 archivo ZIP' : `${n} archivos ZIP`, from: 'Pedida el',
      none: 'No encontré ninguna descarga de Google en tu carpeta de Descargas.', noneHow: ['Entra a takeout.google.com con tu cuenta.', 'Pulsa “Desmarcar todo” y marca solo Google Fotos.', 'Crea la exportación en formato ZIP y espera el correo de Google.', 'Descarga todos los archivos ZIP. No hace falta abrirlos.'],
      next: 'Revisar esta descarga', zips: 'Elegir archivos ZIP', dir: 'Elegir una carpeta ya descomprimida', check: 'Revisar una copia que ya hice',
      scanning: 'Mirando qué hay dentro', scanP: 'Todavía no copio nada.', cancel: 'Cancelar',
      has: 'Esto trae tu descarga', photos: 'fotos', videos: 'videos', albums: 'álbumes', size: 'en total',
      notPhotos: 'Esta descarga no trae Google Fotos', notPhotosP: 'Puede ser de otro servicio, como Drive o Gmail. Pide una exportación solo de Google Fotos.',
      badParts: 'Faltan archivos ZIP o están dañados', badPartsP: 'Descárgalos otra vez desde Google antes de seguir. Si continúas, podrás agregarlos después.', damaged: 'dañado o incompleto', absent: 'falta',
      gone: n => n === 1 ? 'Google nombra 1 foto que no vino en la descarga' : `Google nombra ${n} fotos que no vinieron en la descarga`, goneP: 'A veces están en un ZIP que falta. Las verás en el informe.',
      ask: '¿Cuántos archivos ZIP te dio Google?', askP: n => `Aquí hay ${n}. Mira el número en la página de tu descarga. Sirve para saber si olvidaste alguno.`, unknown: 'Si no lo sabes, déjalo vacío.',
      where: '¿Dónde guardo la copia?', change: 'Cambiar', free: 'libres', old: n => `Ya hay una copia de ${n} fotos aquí. Solo agregaré las que falten.`, used: 'Esta carpeta ya tiene otras cosas. Es mejor elegir una vacía.',
      nolink: 'Este disco no permite mostrar una foto en dos carpetas sin copiarla. ¿Qué hago con los álbumes?', copy: 'Copiar las fotos en cada álbum', copyP: 'Ocupa más espacio, pero funciona en cualquier equipo.', list: 'Guardar solo una lista por álbum', listP: 'No ocupa espacio. En la galería verás los álbumes igual.',
      start: 'Copiar mis fotos', back: 'Volver',
      copying: 'Copiando tus fotos', copyingP: 'Puedes seguir usando la computadora. Si cancelas, luego sigue donde se quedó.', phases: { copy: 'Copiar y poner fechas y lugares', albums: 'Armar los álbumes', verify: 'Leer cada foto otra vez para comprobarla', gallery: 'Preparar tu galería' }, left: 'Faltan unos', min: 'min', sec: 'segundos',
      ok: 'No encontré nada que falte', okP: 'Están todos los archivos que Google te dio y cada foto se leyó bien después de copiarla. Antes de borrar algo en Google, abre unas cuantas y guarda una segunda copia.',
      chk: 'No encontré nada que falte, pero no sé si olvidaste un ZIP', chkP: 'No me dijiste cuántos archivos te dio Google. Compruébalo en la página de tu descarga antes de borrar algo.',
      missing: 'Todavía no borres tus fotos de Google', missingP: 'Hay fotos o archivos que no llegaron.', saved: 'guardadas', dates: 'fechas recuperadas', places: 'lugares recuperados', rep: 'repetidas que no ocupan doble',
      gallery: 'Ver mis fotos', folder: 'Abrir la carpeta', report: 'Ver el informe', again: 'Hacer otra cosa', album: 'Álbum', here: 'Están', lost: 'Faltan', what: 'Lo que falta', more: n => `y ${n} más en el informe`, short: (a, b) => `Hay ${a} archivos ZIP y Google te dio ${b}.`, limits: 'Compara tu copia con lo que Google puso en la descarga. No puedo ver tu cuenta.', bad: 'Fotos que no se leyeron bien después de copiarlas',
      verifying: 'Revisando tu copia', verifyingP: 'Leo cada foto y la comparo con el día en que la copiaste.', vok: 'Tu copia está sana', vokP: n => `Las ${n} fotos y videos siguen iguales que el día en que los copiaste.`, vbad: 'Hay fotos dañadas o que ya no están', vbadP: 'Recupéralas de tu segunda copia o de los ZIP de Google. Si las editaste tú, es normal que aparezcan aquí.', changed: 'Cambiaron', gones: 'Ya no están', nocopy: 'Esa carpeta no tiene una copia hecha con AlbumHome', 
      errs: { space: (n, f) => `No hay espacio. Necesito ${n} y quedan ${f}.`, permission: p => `No tengo permiso para escribir en ${p || 'esa carpeta'}. Elige otra.`, other: d => `Algo falló: ${d}` }, err: 'No pude terminar', cancelled: 'Lo detuviste', cancelledP: 'Lo que ya se copió sigue en su sitio. Si empiezas otra vez con la misma carpeta, continúa.', lostApp: 'AlbumHome se cerró', lostAppP: 'Ábrelo otra vez para seguir.', noPick: 'No pude abrir la ventana para elegir. Escribe la ruta completa:',
    },
    en: {
      steps: ['Choose the download', 'Review', 'Copy', 'Result'], safe: 'Your photos never leave this computer. Google’s files are never changed or deleted.', other: 'Español',
      h1: 'Bring your Google photos home', p1: 'With their dates, places and albums. At the end you’ll know if any are missing.',
      found: 'I found this Google download', foundN: 'I found these Google downloads', parts: n => n === 1 ? '1 zip file' : `${n} zip files`, from: 'Requested on',
      none: 'I didn’t find a Google download in your Downloads folder.', noneHow: ['Go to takeout.google.com with your account.', 'Press “Deselect all” and tick only Google Photos.', 'Create the export as ZIP and wait for Google’s email.', 'Download every zip file. You don’t need to open them.'],
      next: 'Review this download', zips: 'Choose zip files', dir: 'Choose an unzipped folder', check: 'Check a copy I already made',
      scanning: 'Looking inside', scanP: 'Nothing is copied yet.', cancel: 'Cancel',
      has: 'What your download contains', photos: 'photos', videos: 'videos', albums: 'albums', size: 'in total',
      notPhotos: 'This download has no Google Photos', notPhotosP: 'It may be from another service, like Drive or Gmail. Ask for an export with only Google Photos.',
      badParts: 'Some zip files are missing or damaged', badPartsP: 'Download them again from Google before you continue. If you go on, you can add them later.', damaged: 'damaged or incomplete', absent: 'missing',
      gone: n => n === 1 ? 'Google lists 1 photo that didn’t come in the download' : `Google lists ${n} photos that didn’t come in the download`, goneP: 'Sometimes they are in a zip you don’t have. They will be in the report.',
      ask: 'How many zip files did Google give you?', askP: n => `There are ${n} here. Look at the number on your download page. It tells me if you forgot one.`, unknown: 'If you don’t know, leave it empty.',
      where: 'Where should the copy go?', change: 'Change', free: 'free', old: n => `There is already a copy of ${n} photos here. I’ll only add what is missing.`, used: 'This folder already has other things in it. An empty one is better.',
      nolink: 'This disk can’t show one photo in two folders without copying it. What should I do with albums?', copy: 'Copy the photos into each album', copyP: 'Takes more space, but works on any device.', list: 'Save only a list for each album', listP: 'Takes no space. The gallery still shows your albums.',
      start: 'Copy my photos', back: 'Back',
      copying: 'Copying your photos', copyingP: 'You can keep using the computer. If you cancel, it continues later from where it stopped.', phases: { copy: 'Copy, and put dates and places back', albums: 'Build the albums', verify: 'Read every photo again to check it', gallery: 'Prepare your gallery' }, left: 'About', min: 'min left', sec: 'seconds left',
      ok: 'I found nothing missing', okP: 'Every file Google gave you is here, and each photo read back fine after copying. Before you delete anything from Google, open a few and keep a second copy.',
      chk: 'I found nothing missing, but I can’t tell if you forgot a zip', chkP: 'You didn’t say how many files Google gave you. Check your download page before you delete anything.',
      missing: 'Don’t delete your Google photos yet', missingP: 'Some photos or files didn’t arrive.', saved: 'saved', dates: 'dates recovered', places: 'places recovered', rep: 'repeats that take no extra space',
      gallery: 'View my photos', folder: 'Open the folder', report: 'See the report', again: 'Do something else', album: 'Album', here: 'Here', lost: 'Missing', what: 'What is missing', more: n => `and ${n} more in the report`, short: (a, b) => `There are ${a} zip files here and Google gave you ${b}.`, limits: 'This compares your copy with what Google put in the download. I can’t see your account.', bad: 'Photos that didn’t read back correctly after copying',
      verifying: 'Checking your copy', verifyingP: 'I read every photo and compare it with the day you copied it.', vok: 'Your copy is healthy', vokP: n => `All ${n} photos and videos are the same as the day you copied them.`, vbad: 'Some photos are damaged or gone', vbadP: 'Get them back from your second copy or from Google’s zips. If you edited them yourself, it’s normal to see them here.', changed: 'Changed', gones: 'Gone', nocopy: 'That folder has no copy made with AlbumHome',
      errs: { space: (n, f) => `There isn’t enough space. I need ${n} and ${f} are left.`, permission: p => `I can’t write to ${p || 'that folder'}. Choose another one.`, other: d => `Something failed: ${d}` }, err: 'I couldn’t finish', cancelled: 'You stopped it', cancelledP: 'What was already copied stays in place. Start again with the same folder and it continues.', lostApp: 'AlbumHome was closed', lostAppP: 'Open it again to continue.', noPick: 'I couldn’t open the window to choose. Type the full path:',
    },
  };
  const token = location.hash.slice(1);
  let lang = (navigator.language || 'es').startsWith('es') ? 'es' : 'en', t = T[lang], redraw, exports_ = [], target = '', found = null, mode = 'link', expected = '';
  const main = document.getElementById('main');
  const h = (tag, props = {}, ...kids) => {
    const e = document.createElement(tag);
    for (const [k, v] of Object.entries(props)) k === 'on' ? e.onclick = v : k in e && k !== 'list' ? e[k] = v : e.setAttribute(k, v);
    e.append(...kids.flat().filter(x => x != null && x !== false)); return e;
  };
  const num = n => new Intl.NumberFormat(lang).format(n);
  const bytes = n => { const u = ['B', 'KB', 'MB', 'GB', 'TB']; let i = 0; while (n >= 1000 && i < 4) { n /= 1000; i++; } return `${new Intl.NumberFormat(lang, { maximumFractionDigits: n < 10 && i > 1 ? 1 : 0 }).format(n)} ${u[i]}`; };
  const api = async (name, body = {}) => {
    let r;
    try { r = await fetch('/api/' + name, { method: 'POST', headers: { 'X-Token': token, 'Content-Type': 'application/json' }, body: JSON.stringify(body) }); }
    catch { page(3, h('h1', {}, t.lostApp), h('p', {}, t.lostAppP)); throw new Error('closed'); }
    const d = await r.json(); if (!r.ok) throw new Error(d.error || r.status); return d;
  };
  const page = (step, ...kids) => {
    main.replaceChildren(...kids.flat().filter(Boolean)); scrollTo(0, 0); main.focus({ preventScroll: true });
    document.getElementById('steps').replaceChildren(...t.steps.map((s, i) => h('li', { className: i < step ? 'past' : i === step ? 'now' : '' }, s)));
    document.getElementById('safe').textContent = t.safe; document.getElementById('lang').textContent = t.other; document.documentElement.lang = lang;
  };
  const btn = (text, on, cls = '') => h('button', { type: 'button', className: 'btn ' + cls, on }, text);
  const link = (text, on) => h('button', { type: 'button', className: 'link', on }, text);
  const pick = async (kind, title) => {
    const r = await api('pick', { kind, title });
    if (r.failed) { const p = prompt(t.noPick); return p ? [p] : []; }
    return r.paths;
  };
  const wait = async (draw) => {
    for (;;) {
      const j = await api('job');
      if (j.state !== 'working') return j;
      draw(j); await new Promise(r => setTimeout(r, 350));
    }
  };
  const failed = (j, back) => {
    const text = j.state === 'cancelled' ? t.cancelledP : j.error === 'space' ? t.errs.space(bytes(j.need), bytes(j.free)) : t.errs[j.error](j.detail);
    redraw = () => failed(j, back);
    page(1, h('h1', {}, j.state === 'cancelled' ? t.cancelled : t.err), h('p', {}, text), h('div', { className: 'acts' }, btn(t.back, back, 'go')));
  };

  const start = async () => { const s = await api('start', { lang }); exports_ = s.exports; target = s.target; home(); };
  const home = () => {
    redraw = async () => { target = (await api('start', { lang })).target; home(); };
    const when = s => new Intl.DateTimeFormat(lang, { dateStyle: 'long' }).format(new Date(+s.slice(0, 4), s.slice(4, 6) - 1, +s.slice(6, 8)));
    const opts = exports_.map((x, i) => h('label', {}, h('input', { type: 'radio', name: 'x', value: i, checked: !i }), h('span', {}, h('b', {}, `${t.from} ${when(x.export)}`), h('small', {}, `${t.parts(x.files.length)}, ${bytes(x.size)}`))));
    const tools = [link(t.zips, async () => { const p = await pick('zips', t.zips); if (p.length) look(p); }), link(t.dir, async () => { const p = await pick('folder', t.dir); if (p.length) look(p); }), link(t.check, async () => { const p = await pick('folder', t.check); if (p.length) recheck(p[0]); })];
    page(0, h('h1', {}, t.h1), h('p', {}, t.p1),
      opts.length ? [h('h2', {}, opts.length > 1 ? t.foundN : t.found), h('div', { className: 'pick' }, opts), h('div', { className: 'acts' }, btn(t.next, () => look(exports_[main.querySelector('[name=x]:checked').value].files), 'go'))]
        : h('div', { className: 'note' }, h('p', {}, h('b', {}, t.none)), h('ol', {}, t.noneHow.map(x => h('li', {}, x)))),
      h('div', { className: 'acts' }, tools));
  };
  const look = async paths => {
    const bar = h('i'); redraw = null;
    page(1, h('h1', {}, t.scanning), h('p', {}, t.scanP), h('div', { className: 'bar' }, bar), h('div', { className: 'acts' }, btn(t.cancel, () => api('cancel'))));
    await api('scan', { paths });
    const j = await wait(j => { bar.style.width = (j.total ? j.done / j.total * 100 : 4) + '%'; });
    if (j.state !== 'done') return failed(j, home);
    found = j.result; mode = 'link'; expected = ''; review();
  };
  const review = async () => {
    redraw = review; const f = found;
    if (!f.is_photos || !f.files) return page(1, h('h1', {}, t.notPhotos), f.parts.some(p => !p.ok) && h('div', { className: 'note bad' }, h('ul', {}, f.parts.filter(p => !p.ok).map(p => h('li', {}, `${p.name}: ${t.damaged}`)))), h('p', {}, t.notPhotosP), h('div', { className: 'acts' }, btn(t.back, home, 'go')));
    const d = await api('target', { path: target }); if (redraw !== review) return;
    if (d.link) mode = 'link'; else if (mode === 'link') mode = 'copy';
    const bad = [...f.parts.filter(p => !p.ok).map(p => `${p.name}: ${t.damaged}`), ...f.missing_parts.map(p => `${p}: ${t.absent}`)];
    const zips = f.parts.filter(p => p.ok && /\.zip$/i.test(p.name)).length;
    const opt = (v, a, b) => h('label', {}, h('input', { type: 'radio', name: 'm', checked: mode === v, on: () => { mode = v; } }), h('span', {}, h('b', {}, a), h('small', {}, b)));
    page(1, h('h1', {}, t.has),
      h('ul', { className: 'nums' }, [[num(f.photos), t.photos], [num(f.videos), t.videos], [num(f.albums.length), t.albums], [bytes(f.size), t.size]].map(([a, b]) => h('li', {}, h('b', {}, a), b))),
      bad.length ? h('div', { className: 'note bad' }, h('p', {}, h('b', {}, t.badParts)), h('p', {}, t.badPartsP), h('ul', {}, bad.map(x => h('li', {}, x)))) : null,
      f.missing_count ? h('div', { className: 'note' }, h('p', {}, h('b', {}, t.gone(f.missing_count))), h('p', {}, t.goneP)) : null,
      f.albums.length ? [h('h2', {}, t.albums[0].toUpperCase() + t.albums.slice(1)), h('ul', { className: 'chips' }, f.albums.slice(0, 40).map(a => h('li', {}, a.title + ' ', h('span', {}, num(a.count)))))] : null,
      zips ? [h('h2', {}, h('label', { htmlFor: 'n' }, t.ask)), h('p', { className: 'mute' }, t.askP(zips) + ' ' + t.unknown), h('input', { id: 'n', type: 'number', min: 1, max: 999, value: expected, oninput: e => { expected = e.target.value; } })] : null,
      h('h2', {}, t.where), h('div', { className: 'place' }, h('span', {}, d.path), h('small', {}, `${bytes(d.free)} ${t.free}`), btn(t.change, async () => { const p = await pick('folder', t.where); if (p.length) { target = p[0]; review(); } })),
      d.copy ? h('div', { className: 'note' }, t.old(num(d.copy))) : d.busy ? h('div', { className: 'note' }, t.used) : null,
      !d.link && f.albums.length ? [h('h2', {}, t.nolink), h('div', { className: 'pick' }, opt('copy', t.copy, t.copyP), opt('list', t.list, t.listP))] : null,
      h('div', { className: 'acts' }, btn(t.start, copy, 'go'), btn(t.back, home)));
  };
  const copy = async () => {
    redraw = null; const bar = h('i'), what = h('p', { className: 'mute' }, '\u00a0'), names = Object.keys(t.phases), rows = names.map(k => h('li', {}, t.phases[k])); let step, t0;
    page(2, h('h1', {}, t.copying), h('p', {}, t.copyingP), h('div', { className: 'bar' }, bar), what, h('ol', { className: 'phases' }, rows), h('div', { className: 'acts' }, btn(t.cancel, () => api('cancel'))));
    await api('build', { target, lang, mode, expected });
    const j = await wait(j => {
      if (j.step !== step) { step = j.step; t0 = Date.now(); }
      const k = j.total ? j.done / j.total : 0, at = names.indexOf(j.step); bar.style.width = k * 100 + '%';
      rows.forEach((r, i) => { r.className = i < at ? 'past' : i === at ? 'now' : ''; });
      const s = (Date.now() - t0) / 1000, left = k > .03 ? s / k - s : 0;
      what.textContent = `${Math.round(k * 100)}%` + (s > 4 && left ? `. ${t.left} ${left > 90 ? Math.round(left / 60) + ' ' + t.min : Math.max(1, Math.round(left)) + ' ' + t.sec}` : '');
    });
    if (j.state !== 'done') return failed(j, () => redoScan());
    done(j.result);
  };
  const redoScan = () => found ? review() : home();
  const done = r => {
    redraw = () => done(r); found = null;
    const [a, b] = { ok: [t.ok, t.okP], check: [t.chk, t.chkP], missing: [t.missing, t.missingP] }[r.verdict], open = k => () => api('open', { path: r.files[k] });
    const parts = [...r.damaged.map(x => `${x}: ${t.damaged}`), ...r.missing_parts.map(x => `${x}: ${t.absent}`)];
    if (r.expected > r.parts && !parts.length) parts.push(t.short(r.parts, r.expected));
    const list = xs => h('ul', {}, xs.slice(0, 12).map(x => h('li', {}, x)), xs.length > 12 ? h('li', {}, t.more(num(xs.length - 12))) : null);
    const names = r.missing.map(m => m.name + (m.albums.length ? ` (${m.albums.join(', ')})` : ''));
    page(3, h('div', { className: 'verdict ' + r.verdict }, h('h1', {}, a), h('p', {}, b)),
      h('ul', { className: 'nums' }, [[r.total, t.saved], [r.dates, t.dates], [r.places, t.places], [r.repeated, t.rep]].map(([n, x]) => h('li', {}, h('b', {}, num(n)), x))),
      h('div', { className: 'acts' }, btn(t.gallery, open('gallery'), 'go'), btn(t.folder, open('folder')), btn(t.report, open('report')), link(t.again, start)),
      parts.length || names.length ? h('div', { className: 'note bad', style: '' }, h('p', {}, h('b', {}, t.what)), list([...parts, ...names])) : null,
      r.bad.length ? h('div', { className: 'note bad' }, h('p', {}, h('b', {}, t.bad)), list(r.bad)) : null,
      r.albums.length ? h('table', {}, h('tr', {}, h('th', {}, t.album), h('th', {}, t.here), h('th', {}, t.lost)), r.albums.map(x => h('tr', {}, h('td', {}, x.title), h('td', {}, num(x.count)), h('td', { className: x.missing ? 'bad' : '' }, num(x.missing))))) : null,
      h('p', { className: 'mute' }, h('small', {}, t.limits)));
  };
  const recheck = async path => {
    redraw = null; const bar = h('i');
    page(2, h('h1', {}, t.verifying), h('p', {}, t.verifyingP), h('div', { className: 'bar' }, bar), h('div', { className: 'acts' }, btn(t.cancel, () => api('cancel'))));
    await api('verify', { path });
    const j = await wait(j => { bar.style.width = (j.total ? j.done / j.total * 100 : 0) + '%'; });
    if (j.state !== 'done') return failed(j, home);
    const r = j.result, show = () => {
      redraw = show;
      if (r.none) return page(3, h('h1', {}, t.nocopy), h('p', {}, path), h('div', { className: 'acts' }, btn(t.back, home, 'go')));
      const ok = r.ok === r.total, box = (a, xs, n) => n ? h('div', { className: 'note bad' }, h('p', {}, h('b', {}, `${a}: ${num(n)}`)), h('ul', {}, xs.map(x => h('li', {}, x)))) : null;
      page(3, h('div', { className: 'verdict ' + (ok ? 'ok' : '') }, h('h1', {}, ok ? t.vok : t.vbad), h('p', {}, ok ? t.vokP(num(r.total)) : t.vbadP)), box(t.changed, r.changed, r.changed_count), box(t.gones, r.missing, r.missing_count), h('div', { className: 'acts' }, btn(t.folder, () => api('open', { path: r.path }), 'go'), btn(t.back, home)));
    };
    show();
  };
  document.getElementById('lang').onclick = () => { if (!redraw) return; lang = lang === 'es' ? 'en' : 'es'; t = T[lang]; redraw(); };
  setInterval(() => api('job').catch(() => {}), 20000);
  start();
}
