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
<link rel="stylesheet" href="../assets/site.css">
</head><body>
'''


def nav(lang, here):
    t = L[lang]
    on = ' class="on"'
    def a(href, label, key): return f'<a href="{href}"{on if here == key else ""}>{label}</a>'
    return f'''<header class="bar"><div class="wrap">
<a class="brand" href="./"><img src="../assets/icon.png" alt=""><span>Airich Notes</span></a>
<nav>{a("./", t["home"], "home")}{a("terms.html", t["terms"], "terms")}{a("privacy.html", t["privacy"], "privacy")}</nav>
<a class="lang" href="../{t["otherdir"]}/{"" if here == "home" else here + ".html"}" hreflang="{L[t["otherdir"]]["lang"]}">{t["other"]}</a>
</div></header>
'''


def foot(lang):
    t = L[lang]
    return f'''<footer><div class="wrap"><span>Airich Notes</span>
<a href="terms.html">{t["terms"]}</a><a href="privacy.html">{t["privacy"]}</a><a href="https://{ISSUES}">{t["contact"]}</a><span class="end">© 2026</span></div></footer>
<script src="../assets/site.js" defer></script>
</body></html>
'''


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
        body.append(f'<section id="s{s["n"]}"><span class="n">{s["n"].zfill(2)}</span><div><h2>{html.escape(s["h"])}</h2>\n' + '\n'.join(rows) + '</div></section>')
    toc = ''.join(f'<a href="#s{s["n"]}"><span>{s["n"]}</span>{html.escape(s["h"])}</a>' for s in sections)
    page = head(lang, f'{title} · Airich Notes') + nav(lang, name) + f'''<main class="wrap">
<div class="doc-head"><div class="eyebrow">Airich Notes · {t["kicker"][name]}</div>
<h1>{html.escape(title)}</h1><div class="meta">{html.escape(meta)}</div>
<p class="lede">{inline(lede)}</p></div>
<div class="doc"><aside class="toc" aria-label="{t["toc"]}"><h4>{t["toc"]}</h4>{toc}</aside>
<article>
{chr(10).join(body)}
</article></div></main>
''' + foot(lang)
    open(os.path.join(ROOT, lang, f'{name}.html'), 'w', encoding='utf-8').write(page)


HOME = {
    'zh': dict(title='Airich Notes · iPad 手写笔记', kicker='iPad 手写笔记', h1='手写、录音与资料，<br>集中在一处。',
               sub='录音与笔迹同步回放，转写在本机完成。没有账号，没有服务器，你的内容只保存在你的设备上。',
               a1='用户协议', a2='隐私政策', beta='公测中', join='加入 TestFlight 公测', note='在 iPad 上安装 TestFlight 后打开链接即可加入。',
               facts=[('不收集数据', '无账号、无统计、无广告'), ('本机转写', '录音不离开设备'), ('iCloud 同步', '存于你自己的账户'), ('AI 由你选择', '直接连接你选的服务商')],
               cards=[('terms', '法律文件', '用户协议', '使用本应用的规则、你的权利，以及开发者与第三方服务之间的责任界限。', '阅读全文'),
                      ('privacy', '隐私', '隐私政策', '我们不收集、不存储、不出售你的任何信息。这里说明数据保存在哪里、由谁处理。', '阅读全文')]),
    'en': dict(title='Airich Notes · Handwritten notes for iPad', kicker='Handwritten notes for iPad', h1='Handwriting, recordings<br>and documents, together.',
               sub='Recordings replay in step with your ink and are transcribed on the device. No account, no server: your content stays on your devices.',
               a1='Terms of Use', a2='Privacy Policy', beta='Public beta', join='Join the TestFlight beta', note='Install TestFlight on your iPad, then open the link to join.',
               facts=[('Collects no data', 'No account, analytics or ads'), ('On-device transcription', 'Recordings stay on the device'), ('iCloud sync', 'Kept in your own account'), ('Your choice of AI', 'Straight to the provider you pick')],
               cards=[('terms', 'Legal', 'Terms of Use', 'The rules for using the app, your rights, and where the developer\'s responsibility ends and third-party services begin.', 'Read in full'),
                      ('privacy', 'Privacy', 'Privacy Policy', 'We collect, store and sell nothing. Here is where your data lives and who handles it.', 'Read in full')]),
}


def home(lang):
    d = HOME[lang]
    facts = ''.join(f'<div><b>{a}</b><span>{b}</span></div>' for a, b in d['facts'])
    cards = ''.join(f'''<a class="card fade" href="{k}.html"><span class="eyebrow">{e}</span><h3>{h}</h3><p>{p}</p><span class="go">{go} →</span></a>'''
                    for k, e, h, p, go in d['cards'])
    page = head(lang, d['title']) + nav(lang, 'home') + f'''<main class="wrap">
<section class="intro"><div><div class="eyebrow"><span class="beta">{d["beta"]}</span>{d["kicker"]}</div><h1>{d["h1"]}</h1><p>{d["sub"]}</p>
<div class="actions"><a class="btn primary" href="https://testflight.apple.com/join/neSY9XPS">{d["join"]}</a><a class="btn" href="terms.html">{d["a1"]}</a><a class="btn" href="privacy.html">{d["a2"]}</a></div>
<p class="note">{d["note"]}</p></div>
<div class="shot"><img src="../assets/icon.png" alt="Airich Notes"></div></section>
<section class="facts">{facts}</section>
<section class="cards">{cards}</section>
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
