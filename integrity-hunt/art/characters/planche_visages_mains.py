"""Planche de référence : 18 expressions (têtes agrandies) et 10 gestes de mains (presets ARMS)."""
import sys; import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from campus import *
EX=["neutral","smile","grin","laugh","talk","o","surprised","shocked","worried","nervous","sad","angry","sly","thinking","wink","tired","yawn","sleep"]
HD=["relaxed","fist","open","point","shush","thumbsup","hold","pen","palmup","shake"]
ARM_FOR={"relaxed":"down","fist":"hips","open":"wave","point":"point","shush":"shush","thumbsup":"thumbsup","hold":"hold_doc","pen":"write","palmup":"explain","shake":"handshake"}
W,H=1800,1000
o=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',defs(),f'<rect width="{W}" height="{H}" fill="#f4ead8"/><g filter="url(#ink)">']
for i,e in enumerate(EX):
    p=rand_person(900+i, expr=e, arms="down", beard=(i%4==0) or None, age=1 if i in (3,10,15) else 0)
    # tête seule agrandie
    x,y=60+(i%9)*195, 330+(i//9)*0
    o.append(f'<g transform="translate({60+(i%9)*195},{150+(i//9)*250}) scale(4.2) translate(-2,131)">'+p._head(0)+'</g>')
for i,h in enumerate(HD):
    p=rand_person(950+i, arms=ARM_FOR[h], expr="smile", outfit="tshirt", jacket=None)
    o.append(p.render(90+i*170, 960, 1, 2.0))
o.append('</g>'+paper_overlay(W,H)+'</svg>')
txt='font-family="Georgia" font-size="15" fill="#2a211c" text-anchor="middle"'
s=''.join(o).replace('</svg>','')
for i,e in enumerate(EX): s+=f'<text x="{60+(i%9)*195}" y="{235+(i//9)*250}" {txt}>{e}</text>'
for i,h in enumerate(HD): s+=f'<text x="{90+i*170}" y="{985}" {txt}>{h}</text>'
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'planche_visages_mains.svg'),'w').write(s+'</svg>')
