// Rejin CK — small progressive enhancements. The site works without this file.
(() => {
  document.documentElement.classList.add('js');
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Reveal sections and draw grease-pencil rings as they scroll into view.
  const watched = document.querySelectorAll('[data-reveal], [data-draw]');
  if ('IntersectionObserver' in window && !reduce) {
    const io = new IntersectionObserver((entries) => {
      entries.forEach((e) => {
        if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
      });
    }, { rootMargin: '0px 0px -12% 0px', threshold: 0.12 });
    watched.forEach((el) => io.observe(el));
  } else {
    watched.forEach((el) => el.classList.add('in'));
  }

  // Highlight the roll you are looking at in the sticky roll bar.
  const rollLinks = document.querySelectorAll('.roll-nav a');
  if (rollLinks.length && 'IntersectionObserver' in window) {
    const byId = new Map([...rollLinks].map((a) => [a.hash.slice(1), a]));
    const spy = new IntersectionObserver((entries) => {
      entries.forEach((e) => {
        if (!e.isIntersecting) return;
        rollLinks.forEach((a) => a.removeAttribute('aria-current'));
        byId.get(e.target.id)?.setAttribute('aria-current', 'true');
      });
    }, { rootMargin: '-45% 0px -50% 0px' });
    byId.forEach((_, id) => { const s = document.getElementById(id); if (s) spy.observe(s); });
  }

  // Light table: open a frame as a print, step through every frame.
  const lb = document.getElementById('lightbox');
  const frames = [...document.querySelectorAll('a.frame')];
  if (lb && frames.length && typeof lb.showModal === 'function') {
    const img = lb.querySelector('img');
    const title = lb.querySelector('[data-lb-title]');
    const num = lb.querySelector('[data-lb-num]');
    const print = lb.querySelector('.lb-print');
    let i = 0;
    let opener = null;

    const show = (idx) => {
      i = (idx + frames.length) % frames.length;
      const f = frames[i];
      img.src = f.href;
      img.alt = f.querySelector('img').alt;
      title.textContent = f.dataset.roll;
      num.textContent = 'frame ' + f.dataset.n;
      // Restart the print-drop and ring animations.
      print.style.animation = 'none';
      print.querySelector('.ring').style.animation = 'none';
      void print.offsetWidth;
      print.style.animation = '';
      print.querySelector('.ring').style.animation = '';
      [frames[i + 1], frames[i - 1]].forEach((n) => { if (n) { const p = new Image(); p.src = n.href; } });
    };

    frames.forEach((f, idx) => f.addEventListener('click', (ev) => {
      if (ev.metaKey || ev.ctrlKey || ev.shiftKey) return;
      ev.preventDefault();
      opener = f;
      show(idx);
      lb.showModal();
    }));
    lb.querySelector('[data-close]').addEventListener('click', () => lb.close());
    lb.querySelectorAll('[data-dir]').forEach((b) => b.addEventListener('click', () => show(i + Number(b.dataset.dir))));
    lb.addEventListener('keydown', (ev) => {
      if (ev.key === 'ArrowRight') show(i + 1);
      if (ev.key === 'ArrowLeft') show(i - 1);
    });
    lb.addEventListener('click', (ev) => { if (ev.target === lb) lb.close(); });
    lb.addEventListener('close', () => { img.removeAttribute('src'); opener?.focus(); });

    // Swipe on touch screens.
    let x0 = null;
    lb.addEventListener('touchstart', (e) => { x0 = e.touches[0].clientX; }, { passive: true });
    lb.addEventListener('touchend', (e) => {
      if (x0 === null) return;
      const dx = e.changedTouches[0].clientX - x0;
      if (Math.abs(dx) > 50) show(i + (dx < 0 ? 1 : -1));
      x0 = null;
    });
  }

  // Reels: load the video player only when asked.
  const player = document.getElementById('player');
  if (player && typeof player.showModal === 'function') {
    const holder = player.querySelector('.player-frame');
    const label = player.querySelector('[data-player-title]');
    let opener = null;
    document.querySelectorAll('[data-embed]').forEach((btn) => btn.addEventListener('click', (ev) => {
      ev.preventDefault();
      opener = btn;
      label.textContent = btn.dataset.title;
      holder.innerHTML = '';
      const f = document.createElement('iframe');
      f.src = btn.dataset.embed;
      f.title = btn.dataset.title;
      f.allow = 'autoplay; fullscreen; picture-in-picture';
      f.allowFullscreen = true;
      holder.appendChild(f);
      player.showModal();
    }));
    player.querySelector('[data-close]').addEventListener('click', () => player.close());
    player.addEventListener('close', () => { holder.innerHTML = ''; opener?.focus(); });
  }
})();
