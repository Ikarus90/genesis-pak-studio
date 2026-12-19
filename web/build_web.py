"""Gera o site estático (versão que roda no navegador) em uma pasta.
usage: python3 web/build_web.py [pasta_de_saida=docs]"""
import os, re, shutil, sys, zipfile
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
out = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'docs'))
os.makedirs(out, exist_ok=True)

html = open(os.path.join(ROOT, 'app', 'genesispak', 'static', 'index.html'), encoding='utf-8').read()
import time
ver = str(int(time.time()))
html = html.replace('<head>', '<head>\n<meta http-equiv="Cache-Control" content="no-cache, must-revalidate">', 1)
html = html.replace('</head>', '<script>window.GPS_VER="%s"</script>\n<script src="web.js?v=%s"></script>\n</head>' % (ver, ver), 1)
note = ('<div style="background:#1c2330;color:#cfd6e4;font:13px system-ui,sans-serif;padding:6px 14px;text-align:center">'
        'Versão no navegador: seus jogos e imagens ficam no seu computador, nada é enviado a nenhum servidor. '
        '<a style="color:#8fb4ff" href="https://github.com/Ikarus90/genesis-pak-studio">código-fonte</a> · versão ' + ver + '</div>')
html = re.sub(r'(<body[^>]*>)', lambda m: m.group(1) + '\n' + note, html, count=1)
open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(html)
open(os.path.join(out, 'version.txt'), 'w').write(ver)
shutil.copy(os.path.join(ROOT, 'web', 'web.js'), os.path.join(out, 'web.js'))

src = os.path.join(ROOT, 'app', 'genesispak')
with zipfile.ZipFile(os.path.join(out, 'genesispak.zip'), 'w', zipfile.ZIP_DEFLATED) as z:
    for d, dirs, files in os.walk(src):
        dirs[:] = [x for x in dirs if x not in ('__pycache__', 'static', 'presets')]
        for f in sorted(files):
            if f.endswith('.pyc'): continue
            full = os.path.join(d, f); z.write(full, os.path.join('genesispak', os.path.relpath(full, src)))
open(os.path.join(out, '.nojekyll'), 'w').close()
# indexacao no Google: arquivo de verificacao do Search Console, robots e sitemap
import glob
for f in glob.glob(os.path.join(ROOT, 'web', 'google*.html')):
    shutil.copy(f, os.path.join(out, os.path.basename(f)))
SITE = 'https://ikarus90.github.io/genesis-pak-studio/'
open(os.path.join(out, 'robots.txt'), 'w').write('User-agent: *\nAllow: /\nSitemap: ' + SITE + 'sitemap.xml\n')
open(os.path.join(out, 'sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>' + SITE + '</loc><lastmod>' + time.strftime('%Y-%m-%d') + '</lastmod><changefreq>weekly</changefreq><priority>1.0</priority></url></urlset>\n')
# imagem de compartilhamento 1200x630 (a cidade em pixel art)
from PIL import Image
_c = Image.open(os.path.join(ROOT, 'app', 'genesispak', 'static', 'cidade-320x180.png')).convert('RGB').resize((1280, 720), Image.NEAREST)
_c.crop((40, 45, 1240, 675)).save(os.path.join(out, 'social.png'), optimize=True)
print('site em', out, '| genesispak.zip', os.path.getsize(os.path.join(out, 'genesispak.zip')), 'bytes')
