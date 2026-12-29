#!/usr/bin/env python3
"""Genera las páginas de cada obra (/arca/, /meis/, ...) y sitemap.xml a partir de index.html.
Correr después de cualquier cambio en index.html:  python3 generar.py
No editar a mano los index.html de las carpetas de obra: se pisan."""
import json, os, re, datetime
OBRAS = {'arca': ('Arca', '175 × 87,5 cm'), 'meis': ('Meis', '165 × 88 cm'), 'fauno': ('Fauno', '150 × 85 cm'),
         'erdos': ('Erdos', '155 × 110 cm'), 'hueso': ('Hueso', '112 × 81 cm'), 'bubbles': ('Bubbles', '110 × 76,5 cm')}
base = open('index.html', encoding='utf-8').read()

def uno(pat, rep, s, flags=0):
    s, n = re.subn(pat, lambda m: rep, s, count=1, flags=flags)
    assert n == 1, pat
    return s

for k, (n, m) in OBRAS.items():
    url, s = f'https://tinker.ar/{k}/', base
    desc = f'{n}, relieve de gran formato de {m}. Tallado con router CNC, pintado y terminado a mano. Probá los colores y miralo en tu pared.'
    s = uno(r'<title>.*?</title>', f'<title>{n}, relieve de {m} | Tinker Estudio</title>', s)
    s = uno(r'<meta name="description"[^>]*>', f'<meta name="description" content="{desc}">', s)
    s = uno(r'<meta property="og:title"[^>]*>', f'<meta property="og:title" content="{n} | Tinker Estudio">', s)
    s = uno(r'<meta property="og:description"[^>]*>', f'<meta property="og:description" content="Relieve de {m}. Tallado con router CNC, pintado y terminado a mano.">', s)
    s = uno(r'<meta property="og:url"[^>]*>', f'<meta property="og:url" content="{url}">', s)
    s = uno(r'https://tinker\.ar/compartir\.jpg', f'https://tinker.ar/compartir/{k}.jpg', s)
    s = uno(r'<link rel="canonical"[^>]*>', f'<link rel="canonical" href="{url}">', s)
    alto, ancho = sorted((float(x.replace(',', '.')) for x in re.findall(r'[\d,]+', m)), reverse=True)
    ld = {'@context': 'https://schema.org', '@type': 'VisualArtwork', 'name': n, 'url': url, 'image': f'https://tinker.ar/f/{k}.jpg',
          'artform': 'Relieve', 'description': desc, 'creator': {'@type': 'Organization', 'name': 'Tinker Estudio', 'url': 'https://tinker.ar/'}}
    s = uno(r'</head>', f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n<style>#coleccion,#wall,.crear,.arq,.est{{display:none}}</style>\n</head>', s)
    s = uno(r'<body>', '<body class="detail">', s)
    s = uno(r'<div class="hero">.*?id="heroPic".*?</a></div>', '', s, re.S)
    s = uno(r'<section id="card" class="in" hidden>', '<section id="card" class="in">', s)
    s = uno(r'<h1 id="titleWork"></h1><p id="material"></p>', f'<h1 id="titleWork">{n}</h1><p id="material">Relieve de gran formato</p>', s)
    s = uno(r'<option id="original"></option>', f'<option id="original">{m}</option>', s)
    os.makedirs(k, exist_ok=True)
    open(f'{k}/index.html', 'w', encoding='utf-8').write(s)

hoy = datetime.date.today().isoformat()
urls = ['', *(f'{k}/' for k in OBRAS), 'parametric/']
open('sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + ''.join(f'<url><loc>https://tinker.ar/{u}</loc><lastmod>{hoy}</lastmod></url>\n' for u in urls) + '</urlset>\n')
print('listo:', ', '.join(OBRAS))
