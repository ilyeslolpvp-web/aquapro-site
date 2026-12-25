#!/usr/bin/env python3
"""Publie le prochain article en attente (le plus petit numéro), daté du jour à Paris."""
import pathlib,datetime,zoneinfo,subprocess,sys
R=pathlib.Path(__file__).resolve().parent.parent
f=sorted((R/'articles-en-attente').glob('*.html'))
if not f: print('Aucun article en attente.'); sys.exit(0)
j=datetime.datetime.now(zoneinfo.ZoneInfo('Europe/Paris')).date().isoformat()
if any(f'\ndate: {j}\n' in p.read_text(encoding='utf-8') for p in (R/'articles-publies').glob('*.html')): print('Déjà un article aujourd\'hui.'); sys.exit(0)
t=f[0].read_text(encoding='utf-8').replace('\n---\n',f'\ndate: {j}\n---\n',1)
(R/'articles-publies').mkdir(exist_ok=True)
(R/'articles-publies'/f[0].name).write_text(t,encoding='utf-8'); f[0].unlink()
subprocess.run([sys.executable,str(R/'outils/construire.py')],check=True); print('Publié :',f[0].name)
