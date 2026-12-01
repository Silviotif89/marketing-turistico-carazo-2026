/* Editorial slide layouts. Activity rendering stays in the original engine. */
const sectionNames = ['Marketing turístico','El visitante','Marketing de servicios','Las 7P','Soportes físicos','Marketing experiencial','Recorrido del visitante','Aplicación empresarial'];
const references = [
  ['Kotler, Bowen y Baloglu · Marketing for Hospitality and Tourism, 8.ª ed.','https://www.pearson.com/en-us/subject-catalog/p/marketing-for-hospitality-and-tourism/P200000001367/9780137499014'],
  ['Bitner (1992) · Servicescapes','https://journals.sagepub.com/doi/10.1177/002224299205600205'],
  ['Pine y Gilmore (1998) · Welcome to the Experience Economy','https://hbr.org/1998/07/welcome-to-the-experience-economy'],
  ['Schmitt (1999) · Experiential Marketing','https://www.tandfonline.com/doi/10.1362/026725799784870496'],
  ['Booms y Bitner (1981) · Marketing Strategies and Organization Structures for Service Firms','https://books.google.com/books/about/Marketing_Strategies_and_Organization_St.html?id=JD1qMwAACAAJ'],
  ['INTUR · Mapa Nacional de Turismo de Carazo','https://www.mapanicaragua.com/carazo/'],
  ['INTUR · Directorio de atractivos de Carazo','https://www.mapanicaragua.com/atractivos-turisticos-de-carazo/'],
  ['Nonna Live · Italia','https://nonnalive.com/'],
  ['ChocoMuseo · Antigua, Guatemala','https://chocomuseo.com/en/guatemala/antigua/'],
  ['Hang Tueng Farm · Tailandia','https://www.hangtuengfarm.com/private-family-plus/'],
  ['Quinta do Canhoto · Portugal','https://quintadocanhoto.com/en/wine-tourism/picnic/'],
  ['Descubre Medellín · Colombia','https://descubremedellin.co/es/tours/tour-comuna-13-graffiti/'],
  ['Mindo Bird Watching · Ecuador','https://mindobirdwatching.com/es/tours/avistamiento-aves-choco-andino/']
];

function editorialPhoto(key, cover = false) {
  const [url, caption] = pics[key];
  return `<figure class="ed-photo ${cover ? 'ed-hero-art' : ''}">${art()}<img src="${esc(url)}" alt="${esc(caption)}" onerror="this.hidden=true; this.nextElementSibling.textContent='Ilustración del paisaje costero';"><figcaption>${esc(caption)} · INTUR</figcaption></figure>`;
}

function terrace(improved) {
  const chairs = [[105,212],[303,213],[495,211]].map(([x,y],i)=> {
    const tilt = improved ? 0 : [10,-9,13][i];
    return `<g transform="translate(${x} ${y}) rotate(${tilt})"><path d="M-14 29v45m102-45v45M4 0v52m68-52v52" stroke="#614733" stroke-width="10"/><rect width="72" height="15" fill="${improved?'#27655a':'#967859'}"/><path d="M-20 27h115" stroke="#825d43" stroke-width="10"/><path d="M80 12v20m-70-20v20" stroke="#bf9d74" stroke-width="5"/></g>`;
  }).join('');
  return `<svg viewBox="0 0 680 300" role="img" aria-label="${improved?'Terraza ordenada, con señalización y plantas':'Terraza con acceso y menú poco claros'}">
    <path fill="#d9eae3" d="M0 0h680v160H0z"/><path fill="#5c9a97" d="M0 103h680v57H0z"/><path fill="#ddc093" d="M0 147h680v153H0z"/>
    <path fill="#a76d47" d="M0 24h680v28H0z"/><path d="M36 35v220M644 35v220" stroke="#875b44" stroke-width="13"/>
    <path d="M0 166h680M0 188h680M0 221h680M0 257h680" stroke="#ba946d" stroke-width="2"/>
    ${chairs}
    <rect x="260" y="73" width="160" height="52" fill="${improved?'#1d554b':'#8c7e65'}"/>
    <text x="340" y="106" text-anchor="middle" font-size="23" font-family="Segoe UI" font-weight="700" fill="#fffbea">${improved?'ENTRADA →':'M E N Ú'}</text>
    ${improved ? '<path d="M157 171h370" stroke="#f7ecce" stroke-width="12"/><g fill="#286659"><circle cx="62" cy="195" r="24"/><circle cx="612" cy="195" r="24"/><path fill="#b47047" d="M43 211h39l-8 45H50zM592 211h39l-9 45h-22z"/></g><rect x="566" y="71" width="48" height="64" fill="#fff6da"/><path d="M574 85h33m-33 11h33m-33 11h33m-33 11h33" stroke="#286659" stroke-width="3"/>' : '<path d="M55 224l28 10m474 18 22 5m-451 43 16-18" stroke="#835e49" stroke-width="7"/>'}
  </svg>`;
}

function editorialItem(item, layout) {
  const [name, first, second] = item;
  return `<article class="ed-item"><h3>${esc(name)}</h3>${layout==='matrix' ? `<small>${esc(first)}</small><p>${esc(second)}</p>` : `<p>${esc(first)}</p>${second ? `<p>${esc(second)}</p>` : ''}`}</article>`;
}

function renderEditorial(slide, slideNumber) {
  const {m, title, lead, data} = slide;
  const {layout, items, foot, photoKey} = data;
  const head = `<div class="ed-head"><span>INTUR · Carazo 2026</span><span>${esc(sectionNames[m-1] || 'Referencias')}</span></div>`;
  if (layout === 'cover' || layout === 'closing') {
    return editorialPhoto(photoKey, true) + `<div class="ed-hero-content"><p class="ed-kicker">Instituto Nicaragüense de Turismo · Carazo 2026</p><h1 tabindex="-1">${esc(title)}</h1><p class="ed-lead">${esc(lead)}</p><p class="ed-credit">${esc(foot)}</p></div>`;
  }
  const itemsHtml = items.map(item=>editorialItem(item,layout)).join('');
  let body;
  if (photoKey) {
    body = `<div class="ed-split">${editorialPhoto(photoKey)}<div class="ed-copy">${itemsHtml}</div></div>`;
  } else if (layout === 'scene') {
    body = `<div class="ed-scenes">${items.map((item,i)=>'<div>'+terrace(i===1)+editorialItem(item,layout)+'</div>').join('')}</div>`;
  } else if (layout === 'service') {
    body = `<div class="ed-service"><div>${itemsHtml}</div><div class="ed-impact">${esc(foot)}</div></div>`;
  } else if (layout === 'profiles') {
    body = simHTML('profiles');
  } else {
    body = `<div class="ed-${layout}">${itemsHtml}</div>`;
  }
  const shortcuts = {
    10: [['persona','Construir cliente ideal']],
    13: [['seven','Abrir diagnóstico']],
    30: [['profiles','Explorar los seis referentes']],
    31: [['territory','Explorar municipios']],
    37: [['chat','Practicar la atención por WhatsApp']],
    39: [['plan','Abrir el plan editable']]
  };
  const buttons = (shortcuts[slideNumber] || []).map(([key,label]) => {
    const dest = S.findIndex((candidate,i)=>i>=CORE && (candidate.data.kind===key || candidate.type===key));
    return `<button data-activity="${dest}">${esc(label)} ↗</button>`;
  }).join('');
  return head + `<h2 class="ed-title" tabindex="-1">${esc(title)}</h2><p class="ed-lead">${esc(lead)}</p><div class="ed-main">${body}${foot && layout!=='service' ? `<p class="ed-foot">${esc(foot)}</p>` : ''}${buttons ? `<div class="ed-actions">${buttons}</div>` : ''}</div>`;
}

function sourceDialog() {
  openDialog('Fuentes consultadas', `<div class="ed-sources">${references.map(([name,url]) => `<p><a href="${esc(url)}" target="_blank" rel="noopener noreferrer">${esc(name)} ↗</a></p>`).join('')}</div>`);
}
