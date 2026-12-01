"""Build a single offline-capable HTML from the editorial files and v8 activities."""
import argparse
import json
import re
from pathlib import Path

here = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument('base', type=Path)
parser.add_argument('--output', type=Path, default=here / 'index.html')
args = parser.parse_args()
source = args.base.read_text(encoding='utf-8-sig')

slides = []
for line in (here / 'slides.txt').read_text(encoding='utf-8').splitlines():
    if not line.strip():
        continue
    section, layout, title, lead, *parts = line.split('|')
    items = [part.split('~') for part in parts if '~' in part]
    footer = [part for part in parts if '~' not in part and part not in ('coast','coffee','culture')]
    photo = next((part for part in parts if part in ('coast','coffee','culture')), None)
    slides.append(dict(m=int(section), title=title, lead=lead, type='editorial',
                       data=dict(layout=layout,items=items,foot=' '.join(footer),photoKey=photo)))
    if layout == 'profiles':
        slides[-1]['data']['kind'] = 'profiles'
assert len(slides) == 28

start = source.index("const modules=")
end = source.index("const pics=",start)
activities = []
for line in source[start:end].splitlines():
    if line.startswith(('sim(', 'quiz(')) or re.search(r"^add\(.*,'(?:territory|compare)',",line):
        line = re.sub(r"('(?:motives|profiles|occupancy)'),'.*?'\);$", r"\1);", line)
        line = re.sub(r"(\},)'(?:Invitá|No hay|No concluir).*?'\);$", r"\1'');", line)
        activities.append(line)

new = '''const S = [];
function add(m,title,lead,type,data={}) { S.push({m,title,lead,type,data}); }
function sim(m,title,lead,kind) { add(m,title,lead,'sim',{kind}); }
function quiz(m,title,lead,qs) { add(m,title,lead,'quiz',{qs}); }
''' + '\n'.join(activities) + '\n'
new += 'const extras = S.slice();\n'
new += 'const lectureSlides = '+json.dumps(slides,ensure_ascii=False,indent=2)+';\n'
new += 'const CORE = lectureSlides.length;\nS.unshift(...lectureSlides);\n'
s = source[:start] + new + source[end:]
s = s.replace('<body><main id="frame"', '<body><div class="deck-viewport"><main id="frame"').replace('class="frame" aria-label','class="frame deck-stage" aria-label',1)
s = s.replace('</main><div id="printPlan">','</main></div><div id="printPlan">')
s = s.replace('☰ Temas','Índice').replace('✦ Actividades','Actividades').replace('◷ Tiempo','Tiempo')
s = s.replace('<span class="brand">INTUR / CARAZO 2026</span>','<span class="brand">INTUR · CARAZO</span>')
s = s.replace('<button data-action="teams">★ Equipos</button><button data-action="notes">Notas</button>', '<button data-action="returnCore" hidden>← Volver a la diapositiva</button>')
s = s.replace('role="dialog" aria-modal="true"','role="dialog" aria-modal="true" aria-labelledby="dialog-title"')
s = s.replace('class="count" id="count"', 'class="count" id="count" aria-live="polite"')
s = s.replace('<h2>${esc(title)}</h2><button data-action="close">','<h2 id="dialog-title">${esc(title)}</h2><button data-action="close">')
s = re.sub(r"case'notes':.*?break;", '', s, count=1)
s = s.replace(".noteBox{white-space:pre-wrap;font-size:22px;line-height:1.5}","")
s = re.sub(r"const head=`.*?;\n", '''const head=`<div class="topline"><span>INTUR · Carazo</span><span>Actividades</span></div><h2 tabindex="-1">${esc(s.title)}</h2><p class="lead">${esc(s.lead)}</p>`;
if (s.type === 'editorial') { el.className = 'slide ed active ed-'+s.data.layout+'-page'; content = renderEditorial(s, idx+1); }
''', s, count=1)
start = s.index("if(s.type==='hero')")
end = s.index("else{let b='';",start)
s = s[:start] + s[end:]
start = s.index("else{let b='';")
end = s.index('el.innerHTML=content',start)
old = s[start:end]
compare = re.search(r"else if\(s.type==='compare'\)b=.*?;\n",old).group()
territory = re.search(r"else if\(s.type==='territory'\)b=.*?;\n",old).group()
s = s[:start] + "else {const d=s.data;let b='';\n" + compare.replace('else if','if',1) + territory + """else if(s.type==='quiz') b='<div id="quizBox"></div>';
else if(s.type==='sim') b=simHTML(d.kind);
content=head+`<div class="body">${b}</div>`;}
""" + s[end:]
s = s.replace("storage.set('last',idx);","if (inCore) storage.set('editorial-last',idx); $('[data-action=returnCore]').hidden=inCore;")
s = s.replace("if(s.type==='sim')initSim(s.data.kind);", "if(s.type==='sim' || s.data.layout==='profiles')initSim(s.data.kind);")
s = s.replace('const w=innerWidth,h=innerHeight,f=Math.min(w/1440,h/810)','const w=innerWidth,h=innerHeight,f=Math.min(w/1920,h/1080)').replace('(w-1440*f)/2','(w-1920*f)/2').replace('(h-810*f)/2','(h-1080*f)/2')
s = s.replace("activityMode=true;go(Number(d.activity))", "if (idx<CORE) lastCore=idx;activityMode=true;go(Number(d.activity))")
s = s.replace("closeDialog();show()}function toast","closeDialog();show();$('#slide h1,#slide h2')?.focus({preventScroll:true})}function toast")
s = s.replace("function openDialog(title,body){","let opener=null;function openDialog(title,body){if(!$('#overlay').classList.contains('open')) opener=document.activeElement;")
s = s.replace("$('#overlay').classList.add('open')}function closeDialog(){$('#overlay').classList.remove('open')}", "$('#overlay').classList.add('open');$('#slide').inert=true;$('.footer').inert=true;$('#dialog').querySelector('button').focus()}function closeDialog(){if(!$('#overlay').classList.contains('open'))return;$('#overlay').classList.remove('open');$('#slide').inert=false;$('.footer').inert=false;opener?.focus();opener=null}")
start = s.index('function activities()')
end = s.index('function teams()',start)
s = s[:start] + '''function activities() {
  const choices = extras.map((slide,index)=>`<button data-activity="${CORE+index}">${esc(slide.title)}</button>`).join('');
  openDialog('Actividades',`<div class="menu">${choices}<button data-action="teams">Marcador de equipos</button><button data-action="timer">Cronómetro</button></div>`);
}
let lastCore=0, activityMode=false;
function menu() {
  const links=sectionNames.map((name,i)=>`<button data-jump="${lectureSlides.findIndex(slide=>slide.m===i+1)}">${esc(name)}</button>`).join('');
  const previous=storage.get('resume-tourism-2027',0);
  const resume=previous>0 ? `<button data-jump="${previous}">Continuar desde la diapositiva ${previous+1}</button>` : '';
  openDialog('Índice',`<div class="menu">${links}${resume}<button data-action="sources">Fuentes consultadas</button></div><p class="micro">Flechas o espacio para avanzar · F para pantalla completa · Esc para cerrar.</p>`);
}
''' + s[end:]
s = s.replace("case'menu':menu();break;","case'menu':menu();break;case'sources':sourceDialog();break;")
s = s.replace("case'plan':go(S.findIndex(x=>x.type==='sim'&&x.data.kind==='plan'));break;","")
s = s.replace("'Meta y acciones en 30 días'];","'Meta y acciones en 30 días','Responsable','Fecha límite','Indicador','Fecha de revisión'];")
s = s.replace('https://chocomuseo.com/eng/guatemala/antigua/antigua-bean-to-bar/','https://chocomuseo.com/en/guatemala/antigua/').replace('https://nonnalive.com/pages/italy','https://nonnalive.com/')
s = s.replace("s.m?esc(modules[s.m-1])","s.m?esc(sectionNames[s.m-1])")
s = s.replace("storage.set('editorial-last',idx)", "idx>0 && storage.set('resume-tourism-2027',idx)")
s = re.sub(r"document.addEventListener\('keydown'.*?fit\(\);show\(\);",'''document.addEventListener('keydown', (event) => {
  const overlay = $('#overlay');
  if (overlay.classList.contains('open')) {
    if (event.key === 'Escape') { event.preventDefault(); closeDialog(); }
    if (event.key === 'Tab') {
      const stops = [...$('#dialog').querySelectorAll('button:not(:disabled),a[href],select,input')];
      const first = stops[0], last = stops.at(-1);
      if (event.shiftKey && document.activeElement===first) { event.preventDefault();last.focus(); }
      else if (!event.shiftKey && document.activeElement===last) { event.preventDefault();first.focus(); }
    }
    return;
  }
  if (event.altKey || event.ctrlKey || event.metaKey || /^(INPUT|SELECT|TEXTAREA)$/.test(document.activeElement?.tagName)) return;
  if (event.key === 'Escape' && activityMode) { activityMode=false;go(lastCore);return; }
  if (['ArrowRight','PageDown'].includes(event.key) || (event.key === ' ' && !event.target.closest('button,a'))) {
    event.preventDefault();advance(1);
  } else if (['ArrowLeft','PageUp'].includes(event.key)) {
    event.preventDefault();advance(-1);
  } else if (event.key.toLowerCase()==='f') full();
  else if (event.key==='Home' && !activityMode) go(0);
  else if (event.key==='End' && !activityMode) go(CORE-1);
});
$('#overlay').addEventListener('click', event=>{if(event.target===$('#overlay')) closeDialog();});
fit();show();''', s, count=1)

css = (here/'viewport-base.css').read_text(encoding='utf-8') + '\n' + (here/'editorial.css').read_text(encoding='utf-8')
s = s.replace('</style></head>', '\n'+css+'\n</style></head>',1)
s = s.replace('</script></body>', '\n</script></body>',1)
s = s.replace("'use strict';","'use strict';\n"+(here/'editorial.js').read_text(encoding='utf-8'),1)
assert 'Notas del facilitador' not in s
assert "$('#slide').inert=true" in s
args.output.parent.mkdir(parents=True,exist_ok=True)
args.output.write_text(s,encoding='utf-8')
print(f'{len(slides)} slides, {len(activities)} activities, {args.output}')
