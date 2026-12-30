'use strict';

/* Match a measured flange width to a clamp size. Within 2 mm counts as a match. */
function matchClamp(mm, sizes) {
  const near = sizes.reduce((a, b) => (Math.abs(b.od - mm) < Math.abs(a.od - mm) ? b : a));
  if (Math.abs(near.od - mm) <= 2) return { hit: near };
  return { hit: null, below: sizes.filter(s => s.od < mm).pop(), above: sizes.find(s => s.od > mm), near };
}
if (typeof module !== 'undefined') module.exports = { matchClamp };

if (typeof document !== 'undefined') {
  if (location.protocol === 'file:') document.querySelectorAll('a[href="./"]').forEach(a => { a.href = 'index.html'; });

  /* mobile menu */
  const menu = document.querySelector('.menu'), nav = document.getElementById('nav');
  const setMenu = open => { menu.setAttribute('aria-expanded', open); nav.classList.toggle('open', open); };
  menu.addEventListener('click', () => setMenu(menu.getAttribute('aria-expanded') !== 'true'));
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && nav.classList.contains('open')) { setMenu(false); menu.focus(); } });

  /* TC gasket finder */
  const box = document.querySelector('[data-finder]');
  if (box) {
    const sizes = JSON.parse(box.querySelector('.sizes').textContent);
    const num = box.querySelector('#mm'), range = box.querySelector('#mm-range');
    const say = box.querySelector('.fr'), fits = box.querySelector('.fits'), ask = box.querySelector('.fa .btn');
    const svg = document.querySelector('.gasket'), $ = s => svg.querySelector(s);
    const ghosts = [...svg.querySelectorAll('.ghosts circle')], art = svg.parentElement;
    const calm = matchMedia('(prefers-reduced-motion: reduce)');
    const R = 215, REST = -.5;                       // radians the 3D part leans back at rest
    let now = { od: 64, bore: 47.5 }, from = now, to = now, began = 0, last = 0, frame = 0;
    let tilt = [0, 0], speed = [0, 0], aim = [0, 0];

    const canvas = document.createElement('canvas');
    const flat = () => { solid = null; tilt = [0, 0]; aim = [0, 0]; art.classList.remove('solid'); art.classList.add('flat'); canvas.remove(); run(); };
    canvas.setAttribute('aria-hidden', 'true');
    let solid = typeof gasket3d === 'function' ? gasket3d(canvas, flat) : null;

    const circle = r => `M${-r} 0a${r} ${r} 0 1 0 ${2 * r} 0a${r} ${r} 0 1 0 ${-2 * r} 0Z`;
    const draw = ({ od, bore }) => {
      const s = R / (od / 2), inner = bore / 2 * s, band = R - inner, t = inner + band * .76;
      $('.sil').setAttribute('d', circle(R) + circle(inner));
      $('.bead').setAttribute('r', inner + band * .4);
      $('.bead').setAttribute('stroke-width', band * .3);
      $('.shine').setAttribute('r', inner + band * .4);
      $('#arc').setAttribute('d', `M0 ${t}a${t} ${t} 0 1 1 .1 0`);
      $('.mould').setAttribute('font-size', Math.min(band * .24, 19));
      $('.mould').style.visibility = band > 30 ? '' : 'hidden';
      $('.mid').setAttribute('transform', `scale(${Math.min(1, inner / 105)})`); // keeps the label inside small bores
      ghosts.forEach((g, i) => g.setAttribute('r', sizes[i].od > od ? sizes[i].od / 2 * s : 0));
      /* the same tilt, as a flat matrix, keeps the size rings and the moulded text on the 3D part */
      const ca = Math.cos(tilt[0]), sa = Math.sin(tilt[0]), cb = Math.cos(tilt[1]), sb = Math.sin(tilt[1]), T = solid ? .046 * R : 0;
      $('.ghosts').setAttribute('transform', `matrix(${cb} 0 ${-sa * sb} ${ca} 0 0)`);
      $('.mould').setAttribute('transform', `matrix(${cb} 0 ${-sa * sb} ${ca} ${T * ca * sb} ${T * sa})`);
      if (solid) solid(bore / od, tilt[0], tilt[1]);
    };
    /* one loop for both movements: the size eases, the tilt is a soft spring. It stops when both settle. */
    const tick = t => {
      const k = Math.min(Math.max(t - began, 0) / 420, 1), e = 1 - (1 - k) ** 3, dt = Math.min((t - last) / 1000, .032);
      last = t;
      now = { od: from.od + (to.od - from.od) * e, bore: from.bore + (to.bore - from.bore) * e };
      let busy = k < 1;
      for (const i of [0, 1]) {
        speed[i] += ((aim[i] - tilt[i]) * 60 - speed[i] * 8) * dt;
        tilt[i] += speed[i] * dt;
        if (Math.abs(speed[i]) > .003 || Math.abs(aim[i] - tilt[i]) > .001) busy = true;
      }
      draw(now);
      frame = busy ? requestAnimationFrame(tick) : 0;
    };
    const run = () => {
      if (calm.matches) { now = to; tilt = [...aim]; draw(now); }
      else if (!frame) { last = performance.now(); frame = requestAnimationFrame(tick); }
    };
    const moveTo = size => { from = now; to = size; began = performance.now(); run(); };

    if (solid) {
      art.prepend(canvas);
      art.classList.add('solid');
      aim = [REST, 0];                               // the flat drawing lifts off the page once, on load
      if (matchMedia('(hover: hover)').matches && !calm.matches) {
        const hero = art.closest('.hero');
        hero.addEventListener('pointermove', e => {
          const b = art.getBoundingClientRect();
          aim = [REST - Math.max(-1, Math.min(1, (e.clientY - b.top - b.height / 2) / innerHeight)) * .28, Math.max(-1, Math.min(1, (e.clientX - b.left - b.width / 2) / innerWidth)) * .4];
          run();
        });
        hero.addEventListener('pointerleave', () => { aim = [REST, 0]; run(); });
      }
    } else art.classList.add('flat');
    const label = (name, sub, od) => { $('.nm').textContent = name; $('.br').textContent = sub; $('.od text').textContent = od + ' mm'; };
    const quote = need => { ask.href = 'contact.html?' + new URLSearchParams({ product: 'tc-gaskets', need }); };

    const pick = (group, fit) => {
      [...fits.children].forEach(b => b.setAttribute('aria-pressed', b.dataset.n === fit.n));
      label(fit.n, fit.b + ' mm bore', group.od);
      $('textPath').textContent = `Gayatri silicone TC ${fit.n}`;
      ask.textContent = `Get a quote for ${fit.n}`;
      quote(`${fit.n} TC gasket, ${group.od} mm flange`);
      svg.classList.remove('none');
      if (solid && to.bore !== fit.b) speed[0] -= 1.6;                            // a new size makes the part wobble
      moveTo({ od: group.od, bore: fit.b });
    };
    const update = mm => {
      if (!(mm >= 15 && mm <= 230)) {
        say.textContent = 'Enter a width between 15 and 230 mm.'; fits.replaceChildren();
        ask.textContent = 'Ask for help with sizes'; quote('Help me find my TC gasket size'); return;
      }
      const m = matchClamp(mm, sizes);
      if (m.hit) {
        const names = m.hit.fits.map(f => f.n);
        const list = names.length > 1 ? names.slice(0, -1).join(', ') + ' or ' + names.at(-1) : names[0];
        say.textContent = `A ${m.hit.od} mm face fits ${list}.` + (names.length > 1 ? ' Match your bore.' : '');
        fits.replaceChildren(...m.hit.fits.map(f => {
          const b = document.createElement('button'), sm = document.createElement('small');
          b.type = 'button'; b.dataset.n = f.n; sm.textContent = 'bore ' + f.b;
          b.append(f.n + ' ', sm); b.addEventListener('click', () => pick(m.hit, f));
          return b;
        }));
        pick(m.hit, m.hit.fits[0]);
      } else {
        const by = [m.below, m.above].filter(Boolean).map(s => s.od).join(' and ');
        say.textContent = `${mm} mm is not standard. The nearest ${m.below && m.above ? 'are' : 'is'} ${by} mm. We can make yours to size.`;
        fits.replaceChildren();
        label('Special', 'made to your size', mm);
        $('textPath').textContent = 'Gayatri silicone';
        ask.textContent = 'Get a quote for this size';
        quote(`Special TC gasket, ${mm} mm flange`);
        svg.classList.add('none');
        moveTo({ od: mm, bore: mm * m.near.fits[0].b / m.near.od });
      }
    };
    const fill = () => range.style.setProperty('--at', (range.value - 15) / 215);
    range.addEventListener('input', () => { num.value = range.value; fill(); update(+range.value); });
    num.addEventListener('input', () => { range.value = num.value; fill(); update(+num.value); });
    box.addEventListener('submit', e => e.preventDefault());
    update(64);
  }

  /* enquiry form */
  const form = document.querySelector('.qf');
  if (form) {
    const label = () => (form.elements.type.value === 'Order' ? 'Send order' : 'Send enquiry');
    const q = new URLSearchParams(location.search), file = form.querySelector('[type=file]');
    if (q.get('product')) { const o = form.querySelector(`option[data-slug="${CSS.escape(q.get('product'))}"]`); if (o) o.selected = true; }
    if (q.get('need')) form.querySelector('textarea').value = q.get('need') + '\nQuantity: ';
    if (q.has('sent')) { const d = form.querySelector('.done'); d.hidden = false; d.focus(); }
    if (location.protocol !== 'file:') form.elements._next.value = new URL('contact.html?sent=1', location.href).href;
    file.addEventListener('change', () => file.setCustomValidity(file.files[0] && file.files[0].size > 5 * 1024 * 1024 ? 'This file is over 5 MB. Choose a smaller one, or email it to us.' : ''));
    form.addEventListener('change', () => { form.querySelector('[type=submit]').textContent = label(); });
    /* WhatsApp carries over whatever is already filled in. Files cannot go in a link, so the chat asks for them. */
    form.querySelector('.wa').addEventListener('click', e => {
      const v = n => form.elements[n].value.trim();
      const lines = [['Product', v('product')], ['Details', v('requirement')], ['Name', v('name')], ['Company', v('company')], ['Phone', v('phone')], ['Email', v('email')]].filter(l => l[1]).map(l => l.join(': '));
      if (!v('requirement')) lines.push('Size: ', 'Quantity: ');
      if (file.files[0]) lines.push(`I will attach ${file.files[0].name} here.`);
      e.currentTarget.href = e.currentTarget.href.split('?')[0] + '?text=' + encodeURIComponent([`Hello Gayatri Industries, I want to ${v('type') === 'Order' ? 'place an order' : 'ask for a price'}.`, ...lines].join('\n'));
    });
    form.addEventListener('submit', e => {
      if (location.protocol === 'file:') { e.preventDefault(); alert('The form sends once the site is online. Until then, please call or email.'); return; }
      form.elements._subject.value = `Silicone ${form.elements.type.value.toLowerCase()} from the website`;
      const b = form.querySelector('[type=submit]'); b.disabled = true; b.textContent = 'Sending…';
    });
    addEventListener('pageshow', () => { const b = form.querySelector('[type=submit]'); b.disabled = false; b.textContent = label(); });
  }
}
