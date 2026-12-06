NAV = ['Стихи','Песни','Проза','О себе']
SECTIONS = [('Слава Богу за всё и всегда!','духовная лирика'),('Встречайте весну!','времена года'),('Лета щедрого дары','времена года'),('В осенних ритмах','времена года'),('Белой птицею зима...','времена года'),('Какая разная людская любовь','о любви'),('Это всё Россия...','гражданская лирика'),('Малая родина','о родных местах'),('Мечтательно-философское','размышления'),('Для детей','детям'),('С позитивом по жизни','светлое'),('Помним','память')]
RECENT = [('Свинцовое небо...','16.10.2026'),('Покуда существует зло...','11.08.2026'),('Не умеем...','04.06.2026'),('Если хочешь спастись...','11.04.2026'),('Когда всё будет хорошо...','26.03.2026')]
POEM_T = 'Когда восторженной душой...'
POEM = ['Когда восторженной душой','ты ощутишь прикосновенье','от благодати. И покой','дарует сердцу вдохновенье.','','И запоёт душа в тот час,','почувствует любовь и счастье,','и слёзы радости из глаз.','Очистит, осветит в ненастье.']
EPI = ['Стихи спасают от невзгод.','А, может, ими душу лечишь!?']
WELCOME = 'Друзья! Рада приветствовать Вас на своей поэтической страничке! Пишу — когда требует душа, или когда есть что сказать. Искренне делюсь с читателями пережитым, наболевшим, или тем, что глубоко затронуло сердце и душу.'
SONGS = ['Рябина на ветру','Чудеса','Покров Пресвятой Богородицы']

nav = ''.join(f'<a href="#">{n}</a>' for n in NAV)
secs = ''.join(f'<a class="sec" href="#"><span class="k">{k}</span><span class="t">{t}</span></a>' for t,k in SECTIONS)
rec = ''.join(f'<li><a href="#">{t}</a><time>{d}</time></li>' for t,d in RECENT)
poem = '<br>'.join(POEM)
epi = '<br>'.join(EPI)
songs = ''.join(f'<li><button aria-label="Слушать">▶</button><span>{s}</span></li>' for s in SONGS)

BASE = '''*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;color:var(--ink);background:var(--bg);font-family:var(--body);font-size:19px;line-height:1.65}
a{color:inherit;text-decoration:none}.wrap{max-width:1120px;margin:0 auto;padding:0 28px}
header.top{display:flex;align-items:center;justify-content:space-between;padding:22px 0}
.logo{font-family:var(--head);font-size:26px;letter-spacing:.02em}
nav{display:flex;gap:30px;align-items:center;font-size:17px}nav a:hover{color:var(--accent)}
.search{border:1px solid var(--line);border-radius:999px;padding:7px 16px;color:var(--mute);font-size:15px;min-width:170px;background:var(--card)}
h1{font-family:var(--head);font-weight:500;font-size:clamp(44px,6vw,78px);line-height:1.05;margin:0 0 14px}
h2{font-family:var(--head);font-weight:500;font-size:36px;margin:0 0 26px}
.sub{color:var(--mute);font-size:21px;margin:0 0 26px}
.epi{font-family:var(--head);font-style:italic;font-size:25px;line-height:1.45;margin:0 0 30px}
.btn{display:inline-block;padding:13px 28px;border-radius:var(--r);background:var(--accent);color:#fff;font-size:17px;margin-right:12px}
.btn.ghost{background:transparent;color:var(--accent);border:1px solid var(--accent)}
section{padding:64px 0}
.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:16px}
.sec{display:flex;flex-direction:column;gap:6px;padding:20px 22px;background:var(--card);border:1px solid var(--line);border-radius:var(--r);min-height:112px;transition:.2s}
.sec:hover{border-color:var(--accent);transform:translateY(-2px)}
.sec .k{font-size:13px;letter-spacing:.09em;text-transform:uppercase;color:var(--accent)}
.sec .t{font-family:var(--head);font-size:23px;line-height:1.2}
.two{display:grid;grid-template-columns:1.1fr .9fr;gap:56px;align-items:start}
.poem{background:var(--card);border:1px solid var(--line);border-radius:var(--r);padding:40px 46px}
.poem h3{font-family:var(--head);font-weight:500;font-size:29px;margin:0 0 18px}
.poem p{margin:0 0 22px;font-size:21px;line-height:1.7}
.more{color:var(--accent);border-bottom:1px solid currentColor}
ul{list-style:none;margin:0;padding:0}
.rec li{display:flex;justify-content:space-between;gap:16px;padding:13px 0;border-bottom:1px solid var(--line)}
.rec time{color:var(--mute);font-size:15px;white-space:nowrap}
.songs li{display:flex;align-items:center;gap:14px;padding:10px 0}
.songs button{width:40px;height:40px;border-radius:50%;border:1px solid var(--accent);background:transparent;color:var(--accent);font-size:13px;cursor:pointer}
h4{font-family:var(--head);font-weight:500;font-size:25px;margin:34px 0 8px}
footer{border-top:1px solid var(--line);padding:30px 0 44px;color:var(--mute);font-size:15px;text-align:center}
@media(max-width:820px){nav a{display:none}.grid{grid-template-columns:1fr 1fr}.two{grid-template-columns:1fr;gap:32px}.poem{padding:26px 22px}section{padding:44px 0}}
@media(max-width:480px){.grid{grid-template-columns:1fr}}'''

def page(title, fonts, css, hero):
    return f'''<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Татьяна Давыдова — {title}</title>
<link href="https://fonts.googleapis.com/css2?{fonts}&display=swap" rel="stylesheet"><style>{BASE}{css}</style></head><body>
{hero}
<section><div class="wrap"><h2>Разделы</h2><div class="grid">{secs}</div></div></section>
<section class="alt"><div class="wrap two"><div><h2>Стихотворение дня</h2><article class="poem"><h3>{POEM_T}</h3><p>{poem}</p><a class="more" href="#">Читать полностью</a></article></div>
<div><h2>Новое</h2><ul class="rec">{rec}</ul><h4>Песни на стихи</h4><ul class="songs">{songs}</ul></div></div></section>
<section><div class="wrap two"><div><h2>Слово автора</h2><p>{WELCOME}</p><p><a class="more" href="#">О себе</a></p></div><div class="orn"></div></div></section>
<footer><div class="wrap">© Татьяна Сергеевна Давыдова. Все права на произведения принадлежат автору.</div></footer></body></html>'''

head = lambda: f'<header class="top"><a class="logo" href="#">Татьяна Давыдова</a><nav>{nav}<span class="search">Поиск по стихам…</span></nav></header>'
cta = '<a class="btn" href="#">Читать стихи</a><a class="btn ghost" href="#">Случайное стихотворение</a>'

A = page('Акварельный сад','family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500&family=Lora:ital@0;1',
''':root{--bg:#f8f2e4;--card:#fffaf0;--ink:#3b342b;--mute:#857a69;--accent:#7b8f5e;--line:#e6dcc6;--r:14px;--head:'Cormorant Garamond',serif;--body:'Lora',serif}
.hero{background:linear-gradient(180deg,#f9f1dcf2 0,#f9f1dcf2 70px,#f9f1dc00 150px),#f9f1dc url(img/a-hero.jpg) right center/cover no-repeat}.hero .in{padding:70px 0 110px;max-width:560px}
.alt{background:#f2ead6}.btn{background:#b9727a}.btn.ghost{color:#b9727a;border-color:#b9727a}
.orn{height:300px;border-radius:14px;background:url(img/a-hero.jpg) 82% 30%/190% no-repeat}
@media(max-width:820px){.hero{background-position:72% center}.hero .in{background:linear-gradient(90deg,#f9f1dcee 60%,#f9f1dc00);padding:40px 0 70px}}''',
f'<div class="hero"><div class="wrap">{head()}<div class="in"><h1>Стихи<br>разных лет</h1><p class="sub">Лирика, песни и проза Татьяны Давыдовой</p><p class="epi">{epi}</p>{cta}</div></div></div>')

B = page('Книга','family=Playfair+Display:ital,wght@0,400;0,500;1,400&family=PT+Serif:ital@0;1',
''':root{--bg:#fdf9ed;--card:#fdf9ed;--ink:#26332b;--mute:#7c8179;--accent:#2f4a3a;--line:#d9d2bd;--r:2px;--head:'Playfair Display',serif;--body:'PT Serif',serif}
header.top{border-bottom:1px solid var(--line)}.logo{font-style:italic}
.hero{text-align:center}.hero .in{padding:20px 0 30px}.hero .o{height:300px;margin:26px auto 0;background:url(img/b-ornament.jpg) center/760px no-repeat}
h1{letter-spacing:.01em}.sub{letter-spacing:.22em;text-transform:uppercase;font-size:14px;color:#b08d4a}
h2{text-align:center;font-style:italic}h2:after{content:"";display:block;width:60px;height:1px;background:#b08d4a;margin:16px auto 0}
.two h2{text-align:left}.two h2:after{margin-left:0}
.alt{border-top:1px solid var(--line);border-bottom:1px solid var(--line)}.sec{background:transparent}
.sec .k{color:#b08d4a}.poem{border:0;border-left:2px solid #b08d4a;padding:6px 0 6px 34px}
.orn{height:260px;background:url(img/b-ornament.jpg) center/150% no-repeat}''',
f'<div class="hero"><div class="wrap">{head()}<div class="o"></div><div class="in"><p class="sub">Стихи · Песни · Проза</p><h1>Татьяна Давыдова</h1><p class="epi">{epi}</p>{cta}</div></div></div>')

C = page('Небо','family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500&family=Source+Serif+4:ital@0;1',
''':root{--bg:#f6f9fb;--card:#fff;--ink:#2c3b4a;--mute:#74889a;--accent:#4f7fa8;--line:#dbe6ee;--r:18px;--head:'Cormorant Garamond',serif;--body:'Source Serif 4',serif}
.hero{background:linear-gradient(180deg,#f3f8fc 0,#f3f8fcf5 30%,#f3f8fc00 58%),#eef5fa url(img/c-hero.jpg) center bottom/cover no-repeat;min-height:960px}.hero .in{text-align:center;padding:26px 0 0;max-width:760px;margin:0 auto}
.hero .epi{margin-bottom:24px}.btn{background:#c79a3c}.btn.ghost{color:#2c3b4a;border-color:#2c3b4a55;background:#ffffffcc}
.alt{background:#eaf2f7}.sec{box-shadow:0 6px 22px #4f7fa814;border-color:transparent}.poem{box-shadow:0 10px 34px #4f7fa81a;border-color:transparent}
.sec .k{color:#c79a3c}.orn{height:300px;border-radius:18px;background:url(img/c-hero.jpg) 80% 60%/170% no-repeat}
@media(max-width:820px){.hero{min-height:620px;background-position:72% bottom}}''',
f'<div class="hero"><div class="wrap">{head()}<div class="in"><h1>Татьяна Давыдова</h1><p class="sub">Стихи, песни и проза</p><p class="epi">{epi}</p>{cta}</div></div></div>')

for n,h in [('variant-a-akvarel',A),('variant-b-kniga',B),('variant-c-nebo',C)]:
    open(n+'.html','w').write(h)
