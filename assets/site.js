(function () {
  var root = document.body.dataset.root || '';
  var doc = document.documentElement;

  var theme = document.getElementById('theme');
  if (theme) {
    theme.value = doc.dataset.themeChoice || 'auto';
    theme.parentElement.hidden = false;
    theme.addEventListener('change', function () {
      var choice = theme.value;
      doc.dataset.theme = choice === 'auto' ? doc.dataset.season : choice;
      try {
        if (choice === 'auto') localStorage.removeItem('site-theme');
        else localStorage.setItem('site-theme', choice);
      } catch (err) {}
    });
  }

  document.addEventListener('play', function (ev) {
    document.querySelectorAll('audio').forEach(function (a) { if (a !== ev.target) a.pause(); });
  }, true);

  var up = document.querySelector('.up');
  if (up) {
    var far = function () { up.hidden = window.scrollY < window.innerHeight * 2; };
    window.addEventListener('scroll', far, { passive: true });
    up.addEventListener('click', function () { window.scrollTo(0, 0);
      var first = document.querySelector('header.top a');
      if (first) first.focus({ preventScroll: true });
    });
    far();
  }

  document.addEventListener('copy', function (ev) {
    if (!ev.clipboardData || (ev.target instanceof Element && ev.target.closest('input, textarea, [contenteditable]'))) return;
    var selection = window.getSelection();
    if (!selection || !selection.rangeCount || selection.isCollapsed) return;
    var poem = document.querySelector('.verse[data-copy-url]');
    var text = selection.toString();
    if (!poem || !text.trim()) return;

    var ranges = [];
    for (var i = 0; i < selection.rangeCount; i++) ranges.push(selection.getRangeAt(i));
    if (!ranges.some(function (range) { return range.intersectsNode(poem); })) return;
    var html = document.createElement('div');
    ranges.forEach(function (range) {
      var fragment = range.cloneContents();
      if (ranges.length === 1) {
        html.append(fragment);
      } else {
        var block = document.createElement('div');
        block.append(fragment);
        html.append(block);
      }
    });
    html.querySelectorAll('.l').forEach(function (line) { line.style.display = 'block'; });
    html.querySelectorAll('.st').forEach(function (stanza) { stanza.style.marginBottom = '1em'; });
    var credit = document.createElement('p');
    var author = 'Автор: ' + poem.dataset.copyAuthor;
    credit.textContent = author;
    text += '\n\n' + author;
    function addLink(label, url) {
      var link = document.createElement('a');
      link.href = url;
      link.textContent = url;
      credit.append(document.createElement('br'), label, link);
      text += '\n' + label + url;
    }
    addLink('Стихотворение на сайте автора: ', poem.dataset.copyUrl);
    if (poem.dataset.copySource) addLink('Публикация на Стихи.ру: ', poem.dataset.copySource);
    html.append(credit);
    ev.clipboardData.setData('text/plain', text);
    ev.clipboardData.setData('text/html', html.innerHTML);
    ev.preventDefault();
  });

  // размер шрифта стихотворения
  var fs = 1;
  try { fs = parseFloat(localStorage.getItem('fs')) || 1; } catch (err) {}
  doc.style.setProperty('--fs', fs);
  document.querySelectorAll('[data-fs]').forEach(function (b) {
    b.addEventListener('click', function () {
      fs = Math.min(1.6, Math.max(0.85, fs + 0.1 * b.dataset.fs));
      doc.style.setProperty('--fs', fs);
      try { localStorage.setItem('fs', fs); } catch (err) {}
    });
  });

  // вечерний режим
  document.querySelectorAll('[data-toggle="mode"]').forEach(function (b) {
    function label() {
      var dark = doc.dataset.mode === 'dark';
      b.textContent = dark ? 'День' : 'Вечер';
      b.setAttribute('aria-label', dark ? 'Дневной режим: светлый фон' : 'Вечерний режим: тёмный фон');
    }
    label();
    b.hidden = false;
    b.addEventListener('click', function () {
      doc.dataset.mode = doc.dataset.mode === 'dark' ? 'light' : 'dark';
      try { localStorage.setItem('site-mode', doc.dataset.mode); } catch (err) {}
      label();
    });
  });

  // только текст: без меню и подвала
  document.querySelectorAll('[data-toggle="focus"]').forEach(function (b) {
    function label() {
      b.textContent = 'focus' in doc.dataset ? 'Показать всё' : 'Только текст';
    }
    label();
    b.hidden = false;
    b.addEventListener('click', function () {
      var on = !('focus' in doc.dataset);
      if (on) doc.dataset.focus = ''; else delete doc.dataset.focus;
      try {
        if (on) sessionStorage.setItem('site-focus', '1'); else sessionStorage.removeItem('site-focus');
      } catch (err) {}
      label();
    });
  });

  // листание стихотворений стрелками и свайпом
  var pager = document.querySelector('.read .pager');
  if (pager) {
    var turn = function (next) {
      var a = pager.querySelector(next ? 'a.pn.r' : 'a.pn:not(.r)');
      if (a) location.href = a.href;
    };
    document.addEventListener('keydown', function (ev) {
      if (ev.altKey || ev.ctrlKey || ev.metaKey || ev.shiftKey || String(getSelection())) return;
      if (ev.target instanceof Element && ev.target.closest('input, textarea, select, audio, video, [contenteditable]')) return;
      if (ev.key === 'ArrowRight') turn(true);
      else if (ev.key === 'ArrowLeft') turn(false);
    });
    var start = null;
    document.addEventListener('touchstart', function (ev) {
      var t = ev.touches[0];
      var edge = t.clientX < 30 || t.clientX > innerWidth - 30;
      start = ev.touches.length === 1 && !edge ? { x: t.clientX, y: t.clientY } : null;
    }, { passive: true });
    document.addEventListener('touchend', function (ev) {
      if (!start) return;
      var t = ev.changedTouches[0], dx = t.clientX - start.x, dy = t.clientY - start.y;
      start = null;
      var selection = window.getSelection();
      if (selection && !selection.isCollapsed) return;
      if (Math.abs(dx) > 90 && Math.abs(dx) > 3 * Math.abs(dy)) turn(dx < 0);
    }, { passive: true });
  }

  // поделиться стихотворением
  document.querySelectorAll('[data-share]').forEach(function (b) {
    var poem = document.querySelector('.verse[data-copy-url]');
    if (!poem) return;
    var url = poem.dataset.copyUrl, status = b.parentNode.querySelector("[role=status]");
    var say = function (text) { status.textContent = text; };
    b.parentElement.hidden = false;
    b.addEventListener('click', function () {
      say('');
      if (navigator.share) {
        navigator.share({ title: document.title, url: url }).catch(function () {});
      } else if (navigator.clipboard) {
        navigator.clipboard.writeText(url).then(function () { say('Ссылка скопирована'); }, function () { say(url); });
      } else {
        say(url);
      }
    });
  });

  // избранное: хранится в браузере читателя
  // Прочитанное хранится на устройстве читателя: seen — адреса открытых страниц, last — где остановились в архиве и в книге.
  function stored(key, value) {
    try {
      if (value !== undefined) localStorage.setItem(key, JSON.stringify(value));
      return JSON.parse(localStorage.getItem(key));
    } catch (err) { return value || null; }
  }
  var opened = document.querySelector('.read .verse[data-path]');
  function remember() {
    if (!opened) return;
    var here = opened.dataset.path, seen = stored('seen');
    if (!Array.isArray(seen)) seen = [];
    if (seen.indexOf(here) < 0) stored('seen', seen.concat(here));
    var last = stored('last') || {}, book = here.indexOf('knigi/') === 0 && document.querySelector('.crumb a');
    last[book ? 'book' : 'poem'] = { path: here, title: document.querySelector('h1').textContent, book: book ? book.textContent : '' };
    stored('last', last);
  }
  function markSeen() {
    var seen = stored('seen'), base = new URL(root || './', location.href).pathname;
    seen = Array.isArray(seen) ? seen : [];
    document.querySelectorAll('.rec a').forEach(function (a) {
      var path = a.pathname.indexOf(base) === 0 ? a.pathname.slice(base.length) : '';
      a.classList.toggle('seen', seen.indexOf(path) >= 0 && !a.closest('#favs, #resume'));
    });
  }
  var resume = document.getElementById('resume');
  function showResume() {
    if (!resume) return;
    var last = stored('last') || {}, list = resume.querySelector('ul');
    list.textContent = '';
    [last.poem, last.book].forEach(function (item) {
      if (!item || typeof item.path !== 'string' || !/^(stihi|knigi)\/[A-Za-z0-9\/-]+\/$/.test(item.path)) return;
      var li = document.createElement('li'), a = document.createElement('a'), note = document.createElement('small');
      a.href = root + item.path;
      a.textContent = item.title || 'Открыть';
      note.textContent = item.book ? 'книга «' + item.book + '»' : 'стихи';
      li.append(a, note);
      list.append(li);
    });
    resume.hidden = !list.children.length;
  }
  if (resume) resume.querySelector('.forget').addEventListener('click', function () {
    try { localStorage.removeItem('seen'); localStorage.removeItem('last'); } catch (err) {}
    showResume();
    markSeen();
  });
  window.addEventListener('pageshow', function () { remember(); showResume(); markSeen(); });

  function favs(save) {
    try {
      if (save) localStorage.setItem('favorites', JSON.stringify(save));
      var list = JSON.parse(localStorage.getItem('favorites'));
      return Array.isArray(list) ? list : [];
    } catch (err) { return save || []; }
  }
  document.querySelectorAll('[data-fav]').forEach(function (b) {
    var poem = document.querySelector('.verse[data-path]');
    if (!poem) return;
    var path = poem.dataset.path, status = b.parentNode.querySelector("[role=status]");
    var has = function () { return favs().some(function (f) { return f.path === path; }); };
    function label() {
      var on = has();
      b.textContent = on ? '♥ В избранном' : '♡ В избранное';
      b.setAttribute('aria-pressed', on);
    }
    label();
    b.addEventListener('click', function () {
      var on = has();
      var list = favs().filter(function (f) { return f.path !== path; });
      if (!on) list.unshift({ path: path, title: document.querySelector('h1').textContent });
      favs(list);
      label();
      status.textContent = '';
      if (!on) {
        var link = document.createElement('a');
        link.href = root + 'izbrannoe/';
        link.textContent = 'Открыть избранное';
        link.className = 'more';
        status.append(link);
      }
    });
  });
  var favList = document.getElementById('favs');
  if (favList) {
    var showFavs = function () {
      favList.textContent = '';
      favs().forEach(function (f) {
        if (!f || typeof f.path !== 'string' || !/^(stihi|knigi)\/[\w\/-]+\/$/.test(f.path)) return;
        var li = document.createElement('li'), a = document.createElement('a'), del = document.createElement('button');
        a.href = root + f.path;
        a.textContent = f.title || 'Стихотворение';
        del.type = 'button';
        del.textContent = 'Убрать';
        del.setAttribute('aria-label', 'Убрать из избранного: ' + a.textContent);
        del.addEventListener('click', function () {
          favs(favs().filter(function (x) { return x.path !== f.path; }));
          showFavs();
        });
        li.append(a, del);
        favList.append(li);
      });
      document.getElementById('favs-empty').hidden = !!favList.children.length;
    };
    showFavs();
  }

  // случайное стихотворение
  document.querySelectorAll('[data-random]').forEach(function (a) {
    var fallback = document.getElementById('random-fallback');
    function openRandom(ev) {
      ev.preventDefault();
      var newTab = ev.button === 1 || ev.ctrlKey || ev.metaKey || ev.shiftKey;
      var tab = newTab ? window.open('', '_blank') : null;
      if (tab) tab.opener = null;
      fallback.hidden = true;
      fetch(root + 'assets/ids.json').then(readJson).then(function (ids) {
        if (!Array.isArray(ids) || !ids.length) throw new Error('Empty poem index');
        var url = root + 'stihi/' + ids[Math.floor(Math.random() * ids.length)] + '/';
        if (tab) tab.location.replace(new URL(url, location.href).href);
        else location.href = url;
      }).catch(function () {
        if (tab) tab.close();
        fallback.hidden = false;
      });
    }
    a.addEventListener('click', openRandom);
    a.addEventListener('auxclick', function (ev) {
      if (ev.button === 1) openRandom(ev);
    });
  });

  // стихотворение дня
  var data = document.getElementById('daily-data');
  if (data) {
    var pools = JSON.parse(data.textContent);
    var now = new Date();
    var day = Math.floor(Date.UTC(now.getFullYear(), now.getMonth(), now.getDate()) / 864e5);
    var cycle = Math.floor(day / 3);
    var slot = day % 3;
    var seasonal = pools[doc.dataset.season];
    var useSeason = slot < 2 && seasonal && seasonal.length;
    var list = useSeason ? seasonal : pools.recent;
    if (list.length) {
      var p = list[(useSeason ? cycle * 2 + slot : cycle) % list.length];
      var box = document.getElementById('daily');
      box.querySelector('h3').textContent = p.title;
      var verse = box.querySelector('.verse');
      verse.dataset.copyUrl = p.url;
      verse.dataset.copySource = p.source;
      verse.dataset.copyAuthor = p.author;
      var isYear = function (l) { return /^(?:19|20)\d\d(?:, (?:19|20)\d\d)*\.?$/.test(l.trim()); };
      var sts = p.text.split('\n\n').map(function (st) {
        return st.split('\n').filter(function (l) { return l.trim(); });
      }).filter(function (st) { return st.length; });
      var last = sts[sts.length - 1];
      if (last && last.length > 1 && isYear(last[last.length - 1])) sts.push([last.pop()]);
      last = sts[sts.length - 1];
      var year = sts.length > 1 && last.length === 1 && isYear(last[0]) ? sts.length - 1 : -1;
      verse.innerHTML = sts.map(function (st, i) {
        return '<div class="st' + (i === year ? ' yr' : '') + '">' + st.map(function (l) { return '<span class="l">' + l.replace(/[&<>]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]; }) + '</span>'; }).join('') + '</div>';
      }).join('');
      box.querySelector('a').href = 'stihi/' + p.id + '/';
    }
  }

  function readJson(response) {
    if (!response.ok) throw new Error('HTTP ' + response.status);
    return response.json();
  }

  // поиск
  var q = document.getElementById('q');
  if (q) {
    var res = document.getElementById('res'), qn = document.getElementById('qn'), items = null;
    var more = document.getElementById('more'), retry = document.getElementById('retry-search');
    var loading = false;
    var norm = function (s) { return s.toLowerCase().replace(/ё/g, 'е').replace(/\u00a0/g, ' ').replace(/[–—]/g, '-').replace(/[«»„“”]/g, '"'); };
    var esc = function (s) { return s.replace(/[&<>]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]; }); };
    var run = function () {
      var s = norm(q.value.trim()).replace(/ +- +/g, ' - ');
      res.innerHTML = ''; qn.textContent = '';
      more.hidden = true; more.onclick = null;
      if (!items || s.length < 2) return;
      var found = [];
      items.forEach(function (p) {
        var it = p.nt.indexOf(s), ix = p.nx.indexOf(s);
        if (it < 0 && ix < 0) return;
        var snip = '';
        if (ix >= 0) {
          var a = p.x.lastIndexOf('\n', ix) + 1, z = p.x.indexOf('\n', ix + s.length);
          if (z < 0) z = p.x.length;
          // у прозы строка — целый абзац: оставляем около 150 знаков вокруг найденного, по границам слов
          var from = a, to = z, cut;
          if (ix - a > 60 && (cut = p.x.indexOf(' ', ix - 60)) >= 0 && cut < ix) from = cut + 1;
          if (z - ix - s.length > 90 && (cut = p.x.lastIndexOf(' ', ix + s.length + 90)) > ix + s.length) to = cut;
          snip = (from > a ? '…' : '') + esc(p.x.slice(from, ix)) + '<mark>' + esc(p.x.slice(ix, ix + s.length)) + '</mark>' + esc(p.x.slice(ix + s.length, to)) + (to < z ? '…' : '');
        }
        found.push({ w: (it >= 0 ? 0 : 3) + (p.u.indexOf('stihi/') === 0 ? 0 : p.u.indexOf('knigi/') === 0 ? 1 : 2), h: '<li><a href="' + root + p.u + '">' + esc(p.t) + (p.k ? ' <em>' + esc(p.k) + '</em>' : '') + (snip ? '<small>' + snip + '</small>' : '') + '</a></li>' });
      });
      found.sort(function (a, b) { return a.w - b.w; });
      if (found.length) qn.textContent = 'Найдено: ' + found.length;
      else qn.innerHTML = 'Ничего не найдено. Попробуйте другое слово или откройте <a href="' + root + 'stihi/alfavit/">указатель по алфавиту</a>.';
      var shown = 0;
      var show = function () {
        res.insertAdjacentHTML('beforeend', found.slice(shown, shown + 50).map(function (f) { return f.h; }).join(''));
        shown = Math.min(found.length, shown + 50);
        more.hidden = shown >= found.length;
        more.textContent = 'Показать ещё (показано ' + shown + ' из ' + found.length + ')';
      };
      more.onclick = show;
      show();
    };
    var load = function (reloading) {
      if (loading) return;
      loading = true;
      retry.hidden = true;
      qn.textContent = 'Загружаем поиск…';
      fetch(root + 'assets/search-index.json', reloading ? { cache: 'reload' } : undefined).then(readJson).then(function (data) {
        data.forEach(function (p) { p.nt = norm(p.t); p.nx = norm(p.x); });
        items = data;
        loading = false;
        run();
      }).catch(function () {
        loading = false;
        qn.textContent = 'Не удалось загрузить поиск. Проверьте подключение к интернету и попробуйте ещё раз.';
        retry.hidden = false;
      });
    };
    var search = function () {
      if (items) run();
      else if (q.value.trim().length >= 2 && retry.hidden) load();
    };
    retry.addEventListener('click', function () {
      q.focus();
      load(true);
    });
    var pre = new URLSearchParams(location.search).get('q');
    if (pre) q.value = pre;
    q.addEventListener('input', search);
    search();
  }
})();
