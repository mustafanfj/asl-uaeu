document.documentElement.classList.remove('no-js');
{
  // entrances: each part rises in once, staggered
  const els = [...document.querySelectorAll('[data-r],.hero figure')];
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -6% 0px' });
  els.forEach(el => io.observe(el));
  const sweep = () => els.forEach(el => { if (!el.classList.contains('in') && el.getBoundingClientRect().top < innerHeight) el.classList.add('in'); });
  addEventListener('scroll', sweep, { passive: true });

  // news timeline: the route fills as you read down, and each date's waypoint fills when you reach it
  const tl = document.querySelector('.timeline');
  if (tl) {
    const items = [...tl.children];
    const tick = () => {
      const r = tl.getBoundingClientRect(), mark = innerHeight * 0.45;
      tl.style.setProperty('--p', Math.min(1, Math.max(0, (mark - r.top) / r.height)).toFixed(4));
      items.forEach(li => li.classList.toggle('on', li.getBoundingClientRect().top < mark));
    };
    addEventListener('scroll', tick, { passive: true }); addEventListener('resize', tick); tick();
  }

  // mobile menu: close on outside click or Escape
  const menu = document.querySelector('.menu');
  if (menu) {
    document.addEventListener('click', e => { if (menu.open && !menu.contains(e.target)) menu.open = false; });
    document.addEventListener('keydown', e => { if (e.key === 'Escape' && menu.open) { menu.open = false; menu.querySelector('summary').focus(); } });
  }

  // publications filter
  const bar = document.querySelector('.filters');
  if (bar) {
    const items = [...document.querySelectorAll('[data-track]')], years = [...document.querySelectorAll('.year')], count = document.querySelector('.count');
    const apply = id => {
      bar.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', b.dataset.f === id));
      let n = 0;
      items.forEach(li => { const show = id === 'all' || li.dataset.track === id; li.hidden = !show; if (show) n++; });
      years.forEach(y => { y.hidden = !y.querySelector('[data-track]:not([hidden])'); });
      count.textContent = `${n} paper${n === 1 ? '' : 's'}`;
      history.replaceState(null, '', id === 'all' ? location.pathname : '#' + id);
    };
    bar.addEventListener('click', e => { const b = e.target.closest('button'); if (b) apply(b.dataset.f); });
    const h = location.hash.slice(1);
    apply(bar.querySelector(`[data-f="${h}"]`) ? h : 'all');
  }

  // join form: opens a pre-filled email to the PI
  const f = document.querySelector('#join-form');
  if (f) {
    const err = f.querySelector('.err');
    f.addEventListener('submit', e => {
      e.preventDefault();
      const d = new FormData(f);
      if (!d.get('name') || !/^\S+@\S+\.\S+$/.test(d.get('email') || '')) { err.textContent = 'Add your name and a valid email first.'; (d.get('name') ? f.elements.email : f.elements.name).focus(); return; }
      err.textContent = '';
      const body = `Name: ${d.get('name')}\nEmail: ${d.get('email')}\nInterested in: ${d.get('track')}\n\n${d.get('message') || ''}`;
      location.href = `mailto:${f.dataset.to}?subject=${encodeURIComponent('Joining the Autonomous Systems Lab: ' + d.get('name'))}&body=${encodeURIComponent(body)}`;
    });
    f.querySelectorAll('input').forEach(i => i.addEventListener('input', () => { err.textContent = ''; }));
  }
}
