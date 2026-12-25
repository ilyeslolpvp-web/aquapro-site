#!/usr/bin/env python3
"""Prévient Bing et les autres moteurs IndexNow de toutes les pages du plan du site (clé publique, prévue pour être visible)."""
import re,json,urllib.request,pathlib
K='83ee018ef0b1d42b5fffc3509d462065';H='aquapro-express.fr'
U=re.findall(r'<loc>(.*?)</loc>',(pathlib.Path(__file__).resolve().parent.parent/'site/sitemap.xml').read_text())
r=urllib.request.Request('https://api.indexnow.org/indexnow',json.dumps({'host':H,'key':K,'keyLocation':f'https://{H}/{K}.txt','urlList':U}).encode(),{'Content-Type':'application/json; charset=utf-8'})
print(len(U),'pages, réponse',urllib.request.urlopen(r,timeout=30).status)
