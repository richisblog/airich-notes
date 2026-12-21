"""Builds the site's pages from the documents in src/. Run: python3 src/build.py"""
import html, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'src')
ISSUES = 'github.com/richisblog/airich-notes/issues'

L = {
    'zh': dict(lang='zh-Hans', home='首页', terms='用户协议', privacy='隐私政策', other='EN', otherdir='en', toc='目录',
               kicker={'terms': '法律文件', 'privacy': '你的数据，只属于你'}, foot='在 iPad 上，用手写记下一切。',
               contact='联系我们', top='回到顶部'),
    'en': dict(lang='en', home='Home', terms='Terms', privacy='Privacy', other='中文', otherdir='zh', toc='Contents',
               kicker={'terms': 'Legal', 'privacy': 'Your data stays yours'}, foot='Handwritten notes, on iPad.',
               contact='Contact', top='Back to top'),
}


def inline(text):
    text = html.escape(text, quote=False)
    text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
    return text.replace(ISSUES, f'<a href="https://{ISSUES}">{ISSUES}</a>')


def parse(path):
    title = meta = lede = ''
    sections = []
    for line in open(path, encoding='utf-8').read().split('\n'):
        line = line.rstrip()
        if not line: continue
        if line.startswith('# '): title = line[2:]
        elif line.startswith('@ '): meta = line[2:]
        elif line.startswith('> '): lede = line[2:]
        elif line.startswith('## '):
            m = re.match(r'(\d+)\.\s*(.*)', line[3:])
            sections.append({'n': m.group(1), 'h': m.group(2), 'body': []})
        elif line.startswith('- '): sections[-1]['body'].append(('li', line[2:]))
        else: sections[-1]['body'].append(('p', line))
    return title, meta, lede, sections


def head(lang, title):
    return f'''<!DOCTYPE html>
<html lang="{L[lang]['lang']}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="color-scheme" content="light dark">
<title>{html.escape(title)}</title>
<link rel="icon" href="../assets/favicon.png"><link rel="apple-touch-icon" href="../assets/icon.png">
<link rel="preload" href="../assets/Fraunces.ttf" as="font" type="font/ttf" crossorigin>
<link rel="stylesheet" href="../assets/site.css">
</head><body>
<div class="sky" aria-hidden="true"><i></i><i></i><i></i><i></i></div>
<div class="ruled" aria-hidden="true"></div><canvas id="ink" aria-hidden="true"></canvas><div class="grain" aria-hidden="true"></div><div class="torch" aria-hidden="true"></div>
<div class="progress" aria-hidden="true"></div>
'''


def nav(lang, here):
    t = L[lang]
    on = ' class="on"'
    def a(href, label, key): return f'<a href="{href}"{on if here == key else ""}>{label}</a>'
    return f'''<nav class="nav glass" aria-label="Site">
<a class="brand" href="./"><img src="../assets/icon.png" alt=""><span>Airich Notes</span></a>
<div class="links">{a("./", t["home"], "home")}{a("terms.html", t["terms"], "terms")}{a("privacy.html", t["privacy"], "privacy")}</div>
<a class="lang" href="../{t["otherdir"]}/{"" if here == "home" else here + ".html"}" hreflang="{L[t["otherdir"]]["lang"]}">{t["other"]}</a>
</nav>
'''


def foot(lang):
    t = L[lang]
    return f'''<footer><span class="sig">Airich Notes</span><span>{t["foot"]}</span>
<a href="terms.html">{t["terms"]}</a><a href="privacy.html">{t["privacy"]}</a><a href="https://{ISSUES}">{t["contact"]}</a><span>© 2026</span></footer>
<button class="top glass" aria-label="{t["top"]}">↑</button>
<script src="../assets/site.js" defer></script>
</body></html>
'''


SWASH = '''<svg class="swash" viewBox="0 0 520 34" aria-hidden="true"><defs><linearGradient id="swashGrad" x1="0" x2="1">
<stop offset="0" stop-color="#3E6B4E"/><stop offset=".45" stop-color="#2747B8"/><stop offset=".8" stop-color="#E0715B"/><stop offset="1" stop-color="#F5C842"/></linearGradient></defs>
<path d="M4 22 C 80 6, 150 30, 230 16 S 380 4, 440 18 S 500 26, 516 12"/></svg>'''


def document(lang, name):
    title, meta, lede, sections = parse(os.path.join(SRC, f'{name}.{lang}.md'))
    t = L[lang]
    body = []
    for s in sections:
        rows, inlist = [], False
        for kind, text in s['body']:
            if kind == 'li' and not inlist: rows.append('<ul>'); inlist = True
            if kind != 'li' and inlist: rows.append('</ul>'); inlist = False
            rows.append(f'<{kind}>{inline(text)}</{kind}>')
        if inlist: rows.append('</ul>')
        body.append(f'<section id="s{s["n"]}"><h2><span class="n" aria-hidden="true">{s["n"]}</span>{html.escape(s["h"])}</h2>\n' + '\n'.join(rows) + '</section>')
    toc = ''.join(f'<a href="#s{s["n"]}">{s["n"]}. {html.escape(s["h"])}</a>' for s in sections)
    page = head(lang, f'{title} · Airich Notes') + nav(lang, name) + f'''<div class="doc"><main>
<header class="hero"><span class="kicker glass"><b></b>{t["kicker"][name]}</span>
<h1 class="title" data-split>{html.escape(title)}</h1>{SWASH}<p class="meta">{html.escape(meta)}</p></header>
<p class="lede glass">{inline(lede)}</p>
<article>
{chr(10).join(body)}
</article></main>
<aside class="toc glass" aria-label="{t["toc"]}"><h4>{t["toc"]}</h4>{toc}</aside></div>
''' + foot(lang)
    open(os.path.join(ROOT, lang, f'{name}.html'), 'w', encoding='utf-8').write(page)


HOME = {
    'zh': dict(title='Airich Notes · iPad 手写笔记', kicker='为 iPad 与 Apple Pencil 而作', h1='手写，<span class="grad">录下</span>，<br>记住一切。',
               sub='手写笔记、录音与资料集中在一处。录音与笔迹同步回放，转写在本机完成。没有账号，没有服务器，你的内容只在你的设备上。',
               a1='阅读用户协议', a2='隐私政策', promise=['不收集任何数据', '本机转写', '无广告与追踪'],
               marquee=['手写', '录音', 'PDF 批注', '本机转写', '学习卡片', 'iCloud 同步', '笔迹回放', 'AI 由你选择'],
               cards=[('terms', '§', '用户协议', '使用本应用的规则、你的权利，以及我们与第三方服务之间的界限。', '阅读全文'),
                      ('privacy', '◎', '隐私政策', '我们不收集、不存储、不出售你的任何信息。这里说明数据在哪里、由谁处理。', '阅读全文')],
               label=('课堂笔记', 'DEC 2026'), labels=[('物理', 'VOL. 1'), ('高等数学', 'VOL. 2'), ('英语精读', 'VOL. 3')]),
    'en': dict(title='Airich Notes · Handwritten notes for iPad', kicker='Made for iPad and Apple Pencil', h1='Write it, <span class="grad">hear it</span>,<br>keep it all.',
               sub='Handwriting, recordings and documents in one place. Recordings replay in step with your ink and are transcribed on the device. No account, no server: your content stays on your devices.',
               a1='Read the Terms', a2='Privacy Policy', promise=['Collects no data', 'On-device transcription', 'No ads or tracking'],
               marquee=['Handwriting', 'Recordings', 'PDF markup', 'On-device transcripts', 'Study cards', 'iCloud sync', 'Ink replay', 'Your choice of AI'],
               cards=[('terms', '§', 'Terms of Use', 'The rules for using the app, your rights, and where our responsibility ends and third-party services begin.', 'Read in full'),
                      ('privacy', '◎', 'Privacy Policy', 'We collect, store and sell nothing. Here is where your data lives and who handles it.', 'Read in full')],
               label=('Lecture Notes', 'DEC 2026'), labels=[('Physics', 'VOL. 1'), ('Calculus', 'VOL. 2'), ('Literature', 'VOL. 3')]),
}

PEN = '''<svg class="pen" viewBox="0 0 26 300" aria-hidden="true"><defs><linearGradient id="pb" x1="0" x2="1"><stop offset="0" stop-color="#E4B63A"/><stop offset=".5" stop-color="#FFD866"/><stop offset="1" stop-color="#C49421"/></linearGradient></defs>
<rect x="1" y="0" width="24" height="26" rx="8" fill="#E0715B"/><rect x="1" y="22" width="24" height="10" fill="#C9C3B7"/><rect x="1" y="32" width="24" height="210" fill="url(#pb)"/>
<path d="M1 242 L13 296 L25 242 Z" fill="#F3D9A8"/><path d="M9 278 L13 298 L17 278 Z" fill="#1B2230"/></svg>'''


def home(lang):
    d, t = HOME[lang], L[lang]
    colors = {'terms': '#2747B8', 'privacy': '#3E6B4E'}
    books = ''.join(f'<div class="book b{i+1}" style="--i:{i}"><div class="label"><b>{a}</b><small>{b}</small></div></div>'
                    for i, (a, b) in enumerate(d['labels'] + [d['label']]))
    sparkles = ''.join(f'<i class="sparkle" style="left:{x}%;top:{y}%;--d:{dl}s"></i>' for x, y, dl in [(12, 18, 0), (84, 12, .8), (90, 70, 1.6), (8, 78, 2.2), (55, 4, 1.1)])
    cards = ''.join(f'''<a class="card glass" href="{k}.html" style="--c:{colors[k]}"><span class="glow"></span><span class="ico">{ico}</span>
<h3>{h}</h3><p>{p}</p><span class="go">{go} <span>→</span></span></a>''' for k, ico, h, p, go in d['cards'])
    words = ''.join(f'<span>{w}</span><em>✦</em>' for w in d['marquee']) * 2
    page = head(lang, d['title']) + nav(lang, 'home') + f'''<main>
<section class="home"><div>
<span class="kicker glass"><b></b>{d["kicker"]}</span>
<h1 data-split>{d["h1"]}</h1>
<p class="sub">{d["sub"]}</p>
<div class="cta"><a class="btn primary" href="terms.html">{d["a1"]} <span class="arr">→</span></a><a class="btn ghost glass" href="privacy.html">{d["a2"]}</a></div>
<div class="promise">{"".join(f'<span class="glass"><i>✓</i>{p}</span>' for p in d["promise"])}</div>
</div>
<div class="stage" aria-hidden="true"><div class="deck">{books}
<div class="page-scribble glass"><svg viewBox="0 0 268 168"><path class="h" d="M20 52 H 200"/><path d="M18 40 C 40 20, 60 60, 82 38 S 120 22, 140 42 S 180 58, 210 34"/><path d="M18 90 C 50 74, 90 104, 130 86 S 190 76, 240 92"/><path d="M18 134 C 44 122, 70 146, 100 130 S 140 122, 160 136"/></svg></div>
{PEN}</div>{sparkles}</div>
</section>
<div class="marquee" aria-hidden="true"><div>{words}</div></div>
<section class="docs">{cards}</section>
</main>
''' + foot(lang)
    open(os.path.join(ROOT, lang, 'index.html'), 'w', encoding='utf-8').write(page)


for lang in L:
    os.makedirs(os.path.join(ROOT, lang), exist_ok=True)
    home(lang)
    for name in ('terms', 'privacy'):
        document(lang, name)

open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write('''<!DOCTYPE html>
<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Airich Notes</title>
<link rel="icon" href="assets/favicon.png">
<script>location.replace((navigator.language||'').toLowerCase().startsWith('zh')?'zh/':'en/')</script>
<style>body{margin:0;min-height:100vh;display:grid;place-items:center;background:#F1EDE4;font:17px -apple-system,sans-serif}a{color:#2747B8;margin:0 10px}</style></head>
<body><p><a href="zh/">中文</a><a href="en/">English</a></p></body></html>
''')
print('built')
