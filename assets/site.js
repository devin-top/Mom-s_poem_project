(function () {
  var root = document.body.dataset.root || '';
  var doc = document.documentElement;

  document.addEventListener('copy', function (ev) {
    if (!ev.clipboardData || (ev.target instanceof Element && ev.target.closest('input, textarea, [contenteditable]'))) return;
    var selection = window.getSelection();
    if (!selection || !selection.rangeCount || selection.isCollapsed) return;
    var range = selection.getRangeAt(0);
    var poem = document.querySelector('.verse[data-copy-url]');
    var text = selection.toString();
    if (!poem || !range.intersectsNode(poem) || !text.trim()) return;

    var html = document.createElement('div');
    html.append(range.cloneContents());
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
  var fs = parseFloat(localStorage.getItem('fs')) || 1;
  doc.style.setProperty('--fs', fs);
  document.querySelectorAll('[data-fs]').forEach(function (b) {
    b.addEventListener('click', function () {
      fs = Math.min(1.6, Math.max(0.85, fs + 0.1 * b.dataset.fs));
      doc.style.setProperty('--fs', fs);
      localStorage.setItem('fs', fs);
    });
  });

  // случайное стихотворение
  document.querySelectorAll('[data-random]').forEach(function (a) {
    a.addEventListener('click', function (ev) {
      ev.preventDefault();
      fetch(root + 'assets/ids.json').then(function (r) { return r.json(); }).then(function (ids) {
        location.href = root + 'stihi/' + ids[Math.floor(Math.random() * ids.length)] + '/';
      });
    });
  });

  // стихотворение дня
  var data = document.getElementById('daily-data');
  if (data) {
    var list = JSON.parse(data.textContent);
    if (list.length) {
      var p = list[Math.floor(Date.now() / 864e5) % list.length];
      var box = document.getElementById('daily');
      box.querySelector('h3').textContent = p.title;
      var verse = box.querySelector('.verse');
      verse.dataset.copyUrl = p.url;
      verse.dataset.copySource = p.source;
      verse.dataset.copyAuthor = p.author;
      verse.innerHTML = p.text.split('\n\n').map(function (st) {
        return '<div class="st">' + st.split('\n').map(function (l) { return '<span class="l">' + l.replace(/[&<>]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]; }) + '</span>'; }).join('') + '</div>';
      }).join('');
      box.querySelector('a').href = 'stihi/' + p.id + '/';
    }
  }

  // поиск
  var q = document.getElementById('q');
  if (q) {
    var res = document.getElementById('res'), qn = document.getElementById('qn'), items = null;
    var norm = function (s) { return s.toLowerCase().replace(/ё/g, 'е'); };
    var esc = function (s) { return s.replace(/[&<>]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]; }); };
    var run = function () {
      var s = norm(q.value.trim());
      var more = document.getElementById('more');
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
          var line = p.x.slice(a, z < 0 ? undefined : z), k = ix - a;
          snip = esc(line.slice(0, k)) + '<mark>' + esc(line.slice(k, k + s.length)) + '</mark>' + esc(line.slice(k + s.length));
        }
        found.push({ w: it >= 0 ? 0 : 1, h: '<li><a href="' + root + 'stihi/' + p.i + '/">' + esc(p.t) + (snip ? '<small>' + snip + '</small>' : '') + '</a></li>' });
      });
      found.sort(function (a, b) { return a.w - b.w; });
      qn.textContent = found.length ? 'Найдено: ' + found.length : 'Ничего не найдено';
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
    var pre = new URLSearchParams(location.search).get('q');
    if (pre) q.value = pre;
    fetch(root + 'assets/search.json').then(function (r) { return r.json(); }).then(function (d) {
      items = d; d.forEach(function (p) { p.nt = norm(p.t); p.nx = norm(p.x); }); run();
    });
    q.addEventListener('input', run);
  }
})();
