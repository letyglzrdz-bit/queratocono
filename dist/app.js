const whatsappURL = 'https://api.whatsapp.com/send?phone=5215547125479&text=' + encodeURIComponent('Hola, me gustaría agendar una valoración de queratocono en Enlace Visual.');
document.querySelectorAll('[data-whatsapp]').forEach(link => { link.href = whatsappURL; link.target = '_blank'; link.rel = 'noopener noreferrer'; });
const menuButton = document.querySelector('.menu-toggle');
const nav = document.querySelector('.nav');
menuButton.addEventListener('click', () => {
  const open = menuButton.getAttribute('aria-expanded') !== 'true';
  menuButton.setAttribute('aria-expanded', String(open));
  menuButton.setAttribute('aria-label', open ? 'Cerrar menú' : 'Abrir menú');
  nav.classList.toggle('is-open', open);
});
nav.querySelectorAll('a').forEach(link => link.addEventListener('click', () => {
  nav.classList.remove('is-open'); menuButton.setAttribute('aria-expanded', 'false'); menuButton.setAttribute('aria-label', 'Abrir menú');
}));
const treatments = {
  cxl: { title: 'Crosslinking corneal', goal: 'AYUDAR A FRENAR LA PROGRESIÓN', description: 'Combina riboflavina y luz UVA para aumentar la resistencia de la córnea. Su objetivo principal es estabilizar el queratocono.', points: ['Se considera cuando existe progresión.', 'Requiere estudios para valorar su indicación.', 'El seguimiento permite vigilar la evolución.'], note: 'No garantiza recuperar la visión perdida ni elimina siempre la necesidad de lentes.', images: [
    { src: 'assets/crosslinking-procedimiento.webp', alt: 'Ilustración 3D del crosslinking con riboflavina, luz UVA y blefaróstato', width: 1536, height: 1024 },
    { src: 'assets/crosslinking.webp', alt: 'Ilustración del crosslinking con riboflavina y luz UVA', width: 1024, height: 1536 }
  ] },
  scleral: { title: 'Lentes esclerales', goal: 'MEJORAR LA CALIDAD DE VISIÓN', description: 'Lentes personalizados que mantienen una capa de solución salina sobre la córnea. Crean una superficie óptica regular para compensar sus irregularidades.', points: ['Se adaptan a las características de cada ojo.', 'Mantienen un reservorio salino sobre la córnea.', 'Su adaptación y cuidado requieren seguimiento.'], note: 'Mejoran la visión, pero no sustituyen el tratamiento indicado para frenar la progresión.', images: [
    { src: 'assets/escleral-ojo.webp', alt: 'Ilustración 3D de un lente escleral sobre el ojo', width: 1536, height: 1024 },
    { src: 'assets/esclerales.webp', alt: 'Corte 3D del lente escleral, el reservorio salino y su apoyo sobre la conjuntiva', width: 1536, height: 1024 }
  ] },
  transplant: { title: 'Trasplante de córnea', goal: 'UNA OPCIÓN PARA CASOS SELECCIONADOS', description: 'Puede considerarse en etapas avanzadas, especialmente si hay cicatrices o si otras alternativas no permiten una visión funcional.', points: ['Reemplaza parte o todo el tejido corneal afectado.', 'La técnica depende del estado de la córnea.', 'Requiere controles y recuperación individualizados.'], note: 'No todas las personas con queratocono necesitan un trasplante. La indicación se decide tras una valoración completa.', images: [
    { src: 'assets/trasplante.webp', alt: 'Ilustración de un injerto corneal con suturas periféricas finas', width: 1536, height: 1024 }
  ] }
};
const tabs = [...document.querySelectorAll('[data-treatment]')];
const galleryPrev = document.querySelector('#gallery-prev');
const galleryNext = document.querySelector('#gallery-next');
const galleryPosition = document.querySelector('#gallery-position');
const galleryDots = document.querySelector('#gallery-dots');
const galleryControls = document.querySelector('.gallery-controls');
const galleryImages = Object.entries(treatments).flatMap(([treatment, data]) => data.images.map((image, imageIndex) => ({ treatment, image, imageIndex })));
let galleryIndex = 0;
function renderGallery() {
  const { treatment, image } = galleryImages[galleryIndex];
  const data = treatments[treatment];
  renderTreatment(treatment);
  const img = document.querySelector('#treatment-image');
  img.src = image.src; img.alt = image.alt; img.width = image.width; img.height = image.height;
  const imageButton = document.querySelector('#treatment-image-button');
  imageButton.dataset.image = image.src; imageButton.dataset.alt = image.alt;
  imageButton.setAttribute('aria-label', `Ampliar imagen ${galleryIndex + 1} de ${galleryImages.length}: ${data.title}`);
  [galleryControls, galleryPrev, galleryNext, galleryPosition, galleryDots].forEach(control => { if(control) control.hidden = false; });
  if(galleryPrev) { galleryPrev.disabled = false; galleryPrev.setAttribute('aria-label', 'Imagen anterior'); }
  if(galleryNext) { galleryNext.disabled = false; galleryNext.setAttribute('aria-label', 'Imagen siguiente'); }
  if(galleryPosition) galleryPosition.textContent = `Imagen ${galleryIndex + 1} de ${galleryImages.length} · ${data.title}`;
  if(galleryDots) {
    if(galleryDots.children.length !== galleryImages.length) {
      galleryDots.replaceChildren(...galleryImages.map((_, index) => {
        const button = document.createElement('button');
        button.type = 'button'; button.dataset.galleryIndex = String(index);
        return button;
      }));
    }
    [...galleryDots.children].forEach((button, index) => {
      const current = index === galleryIndex;
      const item = galleryImages[index];
      button.setAttribute('aria-label', `Ver imagen ${index + 1} de ${galleryImages.length}: ${treatments[item.treatment].title}, imagen ${item.imageIndex + 1}`);
      button.setAttribute('aria-current', current ? 'true' : 'false');
      button.classList.toggle('is-active', current);
    });
  }
}
function moveGallery(step) {
  const total = galleryImages.length;
  galleryIndex = (galleryIndex + step + total) % total;
  renderGallery();
}
galleryPrev?.addEventListener('click', () => moveGallery(-1));
galleryNext?.addEventListener('click', () => moveGallery(1));
[galleryPrev, galleryNext].forEach(button => button?.addEventListener('keydown', event => {
  if(event.key !== 'ArrowLeft' && event.key !== 'ArrowRight') return;
  event.preventDefault(); moveGallery(event.key === 'ArrowRight' ? 1 : -1);
}));
galleryDots?.addEventListener('click', event => {
  const button = event.target.closest('button[data-gallery-index]');
  if(!button || !galleryDots.contains(button)) return;
  galleryIndex = Number(button.dataset.galleryIndex); renderGallery();
});
galleryDots?.addEventListener('keydown', event => {
  if(event.key !== 'ArrowLeft' && event.key !== 'ArrowRight') return;
  event.preventDefault(); moveGallery(event.key === 'ArrowRight' ? 1 : -1);
  galleryDots.children[galleryIndex]?.focus();
});
function renderTreatment(treatment) {
  const tab = tabs.find(button => button.dataset.treatment === treatment);
  const data = treatments[treatment];
  tabs.forEach(button => { const active = button === tab; button.setAttribute('aria-selected', String(active)); button.tabIndex = active ? 0 : -1; });
  document.querySelector('#treatment-panel').setAttribute('aria-labelledby', tab.id);
  document.querySelector('#treatment-title').textContent = data.title;
  document.querySelector('#treatment-goal').textContent = data.goal;
  document.querySelector('#treatment-description').textContent = data.description;
  document.querySelector('#treatment-note').textContent = data.note;
  document.querySelector('#treatment-points').replaceChildren(...data.points.map(text => {
    const p = document.createElement('p');
    p.innerHTML = '<svg aria-hidden="true"><use href="#i-check"/></svg>';
    p.append(document.createTextNode(text)); return p;
  }));
}
function selectTreatment(tab) {
  galleryIndex = galleryImages.findIndex(item => item.treatment === tab.dataset.treatment);
  renderGallery();
}
tabs.forEach((tab, index) => {
  tab.addEventListener('click', () => selectTreatment(tab));
  tab.addEventListener('keydown', e => {
    let next;
    if(e.key === 'ArrowRight') next = (index + 1) % tabs.length;
    if(e.key === 'ArrowLeft') next = (index + tabs.length - 1) % tabs.length;
    if(e.key === 'Home') next = 0;
    if(e.key === 'End') next = tabs.length - 1;
    if(next !== undefined) { e.preventDefault(); selectTreatment(tabs[next]); tabs[next].focus(); }
  });
});
const dialog = document.querySelector('#image-dialog');
const dialogImage = document.querySelector('#dialog-image');
document.querySelectorAll('[data-image]').forEach(button => button.addEventListener('click', () => {
  dialogImage.src = button.dataset.image; dialogImage.alt = button.dataset.alt || '';
  dialog.showModal(); document.body.classList.add('modal-open');
}));
document.querySelector('#close-dialog').addEventListener('click', () => dialog.close());
dialog.addEventListener('close', () => document.body.classList.remove('modal-open'));
dialog.addEventListener('click', e => { if(e.target === dialog) { const r = dialog.getBoundingClientRect(); if(e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) dialog.close(); } });
selectTreatment(tabs[0]);

// All galleries share a 2.5-second interval and an explicit pause control.
function autoCarousel(root, controls, advance, label, existingButton=null) {
  const motion=window.matchMedia('(prefers-reduced-motion: reduce)');
  const button=existingButton || document.createElement('button');
  if(!existingButton){button.className='round autoplay-toggle';button.type='button';controls.append(button);}
  let stopped=motion.matches, timer=null;
  const rect=root.getBoundingClientRect();
  let visible=rect.bottom>0 && rect.top<window.innerHeight;
  root.dataset.interval='2500';
  function schedule(){
    clearInterval(timer);timer=null;
    root.dataset.playing=String(!stopped&&visible&&!document.hidden);
    button.setAttribute('aria-pressed',String(stopped));
    button.setAttribute('aria-label',(stopped?'Reproducir ':'Pausar ')+label);
    button.textContent=stopped?'▷':'Ⅱ';
    if(!stopped&&visible&&!document.hidden)timer=setInterval(()=>{if(!document.querySelector('dialog[open]'))advance();},2500);
  }
  button.addEventListener('click',()=>{stopped=!stopped;schedule();});
  root.addEventListener('pointerdown',schedule,{passive:true});
  root.addEventListener('keydown',schedule);
  const observer=new IntersectionObserver(entries=>{visible=entries[0].isIntersecting;schedule();});
  observer.observe(root);
  document.addEventListener('visibilitychange',schedule);
  motion.addEventListener('change',event=>{if(event.matches){stopped=true;schedule();}});
  schedule();
}

autoCarousel(document.querySelector('#treatment-panel'),galleryControls,()=>moveGallery(1),'tratamientos de queratocono');
