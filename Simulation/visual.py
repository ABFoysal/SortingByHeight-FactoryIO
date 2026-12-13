from pathlib import Path
import csv
import json
from itertools import groupby

root = Path(__file__).resolve().parents[1]
results = root / 'Results'
with (results / 'scans.csv').open(encoding='utf8') as stream:
    rows = list(csv.DictReader(stream))

sorting = 'LeftCount' in rows[0]
title = 'Height sorting' if sorting else 'Tank batch'
states = ({10: 'Feed', 15: 'Sample', 20: 'Short / left', 30: 'Tall / right', 40: 'Clear'}
          if sorting else {10: 'Fill', 20: 'Hold', 30: 'Drain', 0: 'Complete'})
navy, teal, amber, blue = '#102d44', '#087f76', '#ad5419', '#2863aa'
colors = {10: teal, 15: navy, 20: amber, 30: blue, 40: '#9daebb', 0: navy}
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="438" viewBox="0 0 960 438" font-family="Arial,sans-serif">',
       '<rect width="960" height="438" fill="#f5f8fa"/>']


def label(x, y, text, size=16, color=navy, anchor="start"):
    svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}">{text}</text>')


def box(x, y, w, h, color, radius=0):
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{color}"/>')


def path(points, color, width=3):
    svg.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="{width}"/>')


label(35, 42, title, 26)
label(925, 40, 'OFFLINE SIMULATION    /    50 ms scans', 15, teal, 'end')
blocks = (['Infeed', 'Height beams', 'Chain transfer', 'Left or right exit'] if sorting
          else ['Fill valve', 'Tank level', 'Dwell at 80%', 'Drain to 10%'])
for i, name in enumerate(blocks):
    x = 35 + i * 235
    box(x, 68, 185, 54, navy, 7)
    label(x + 92, 101, name, 18, 'white', 'middle')
    if i < 3:
        path(f'{x+192},95 {x+225},95 {x+217},88 {x+225},95 {x+217},102', teal)
label(35, 165, 'Actuator commands' if sorting else 'Level  /  %', 19)
x0, x1 = 145, 915
end = len(rows) - 1


def pos(k):
    return round(x0 + (x1 - x0) * k / end, 2)


for j in range(6):
    x = pos(end * j / 5)
    box(x, 185, 1, 176, '#d0dfe5')
    label(x, 388, f'{float(rows[-1]["Time_s"]) * j / 5:.2f}', 15, navy, 'middle')
label(915, 418, 'Time / s', 15, navy, 'end')
if sorting:
    for j, (key, name, color) in enumerate([('Feed', 'Infeed', teal), ('LeftDrive', 'Left', amber), ('RightDrive', 'Right', blue)]):
        y = 198 + 55 * j
        label(36, y+21, name, 17, color)
        box(x0, y, x1-x0, 28, '#e6edf2')
        for on, group in groupby(range(end), lambda k: rows[k][key] == 'True'):
            ids = list(group)
            if on:
                box(pos(ids[0]), y, pos(ids[-1]+1)-pos(ids[0]), 28, color, 2)
else:
    for level in (10, 45, 80):
        y = 344 - 1.85 * level
        box(x0, y, x1-x0, 1, '#bbccd5')
        label(124, y+5, str(level), 16, navy, 'end')
    for state, group in groupby(range(end), lambda k: int(rows[k]['StepNo'])):
        ids = list(group)
        path(' '.join(f'{pos(k)},{344-1.85*float(rows[k]["LevelPct"]):.2f}' for k in ids+[ids[-1]+1]), colors[state], 4)
        box(pos(ids[0]), 346, pos(ids[-1]+1)-pos(ids[0]), 12, colors[state])
    for j, code in enumerate((10, 20, 30)):
        label(615+100*j, 165, states[code], 17, colors[code])
svg.append('</svg>')
picture = '\n'.join(svg)
(results / 'sequence.svg').write_bytes(picture.encode())
readings = []
for row in rows:
    values = (f'Left {row["LeftCount"]}   /   Right {row["RightCount"]}' if sorting
              else f'Level {float(row["LevelPct"]):.2f}%   /   Batches {row["Batches"]}')
    readings.append([row['Time_s'], states[int(row['StepNo'])], values])
html = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>PROJECT | Offline replay</title>
<style>
body{background:#e4edf1;color:#102d44;font:17px system-ui;margin:5vw auto;padding:0 3vw;max-width:960px}
main{background:white;border-radius:16px;overflow:hidden;box-shadow:0 8px 30px #15375112}
svg{width:100%;height:auto;display:block}
section{display:flex;align-items:center;gap:18px;flex-wrap:wrap;padding:18px 25px}
button{background:#087f76;color:white;border:none;padding:11px 20px;border-radius:8px;font:inherit;cursor:pointer}
input{flex:1;accent-color:#087f76}strong{font-size:22px}small{display:block;padding:16px 0}
</style><main>FIGURE
<section><strong id="clock"></strong><strong id="mode"></strong><span id="meters"></span></section>
<section><button id="play">Play</button><input aria-label="Scan" type="range" id="scan" min="0" value="0"><button id="next">Step</button><button id="reset">Restart</button></section></main>
<small>Synthetic scan replay · Scrub the timeline or step one scan at a time. No connection to machinery.</small>
<script>
const rows=DATA;
const get=id=>document.getElementById(id);
const slider=get('scan'),play=get('play');
slider.max=rows.length-1;
let timer=null;
function pause(){clearInterval(timer);timer=null;play.textContent='Play'}
function draw(k){
  slider.value=k;
  get('clock').textContent=Number(rows[k][0]).toFixed(2)+' s';
  get('mode').textContent=rows[k][1];
  get('meters').textContent=rows[k][2];
  get('cursor').setAttribute('x',145+770*k/(rows.length-1));
  if(k===rows.length-1)pause();
}
function advance(){draw(Math.min(rows.length-1,Number(slider.value)+1))}
slider.oninput=()=>{pause();draw(Number(slider.value))};
get('next').onclick=()=>{pause();advance()};
get('reset').onclick=()=>{pause();draw(0)};
play.onclick=()=>{if(timer!==null){pause();return}
 if(Number(slider.value)===rows.length-1)draw(0);
 play.textContent='Pause';timer=setInterval(advance,50)};
draw(0);
</script></html>"""
picture = picture.replace('</svg>', '<rect id="cursor" x="145" y="180" width="2" height="184" fill="#102d44"/></svg>')
html = html.replace('PROJECT', title).replace('FIGURE', picture).replace('DATA', json.dumps(readings))
(results / 'replay.html').write_bytes(html.encode())
