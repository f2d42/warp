(() => {
  'use strict';

  const byId = id => document.getElementById(id);
  const motion = window.matchMedia('(prefers-reduced-motion: reduce)');
  const toggle = byId('theme-toggle');
  toggle.addEventListener('click', () => {
    const night = document.body.dataset.theme !== 'night';
    document.body.dataset.theme = night ? 'night' : 'day';
    toggle.setAttribute('aria-pressed', String(night));
    byId('theme-label').textContent = night ? 'On' : 'Off';
  });

  const wishes = new Map([
    ['bakery', ['Fresh from the oven', 'The baker slips a cinnamon star into your mitten. May your kitchen always smell like someone is coming home.']],
    ['post', ['A letter for you', 'A robin delivers a tiny envelope sealed with holly. Inside: a wish that good news finds its way to your door.']],
    ['inn', ['One more mug', 'The innkeeper sets cocoa by the fire, with a marshmallow shaped like the moon. There is always a chair for you here.']],
    ['peppermint', ['A peppermint chime', 'Your candy cane rings like a little sleigh bell. May there be music in the quiet corners of your holiday.']],
    ['candy', ['Follow the stripes', 'A ribbon of red and white curls into an arrow in the snow. May every winter walk lead you to a sweet surprise.']]
  ]);
  const dialog = byId('wish');
  const burst = dialog.querySelector('.burst');
  let opener;
  let sparkle;
  document.querySelectorAll('button[data-wish]').forEach(button => {
    button.addEventListener('click', () => {
      const wish = wishes.get(button.dataset.wish);
      if (!wish || dialog.open) return;
      opener = button;
      byId('wish-title').textContent = wish[0];
      byId('wish-message').textContent = wish[1];
      dialog.showModal();
      byId('wish-close').focus();
      if (!motion.matches && burst && burst.animate) {
        sparkle = burst.animate([
          { opacity: 0.2, transform: 'scale(.35) rotate(-65deg)' },
          { opacity: 1, transform: 'scale(1.35) rotate(12deg)', offset: 0.65 },
          { opacity: 1, transform: 'scale(1) rotate(0)' }
        ], { duration: 650, easing: 'ease-out' });
      }
    });
  });
  byId('wish-close').addEventListener('click', () => dialog.close());
  // Escape uses the dialog's native cancel action.
  dialog.addEventListener('click', event => {
    if (event.target !== dialog) return;
    const box = dialog.getBoundingClientRect();
    if (event.clientX < box.left || event.clientX > box.right ||
        event.clientY < box.top || event.clientY > box.bottom) dialog.close();
  });
  dialog.addEventListener('close', () => {
    if (dialog.open) return;
    if (sparkle) sparkle.cancel();
    if (opener) opener.focus();
  });

  const canvas = byId('snow');
  const ctx = canvas.getContext('2d');
  if (!ctx) return;
  let width, height, flakes, frame, lastTime;
  function paint(time) {
    const seconds = Math.min((time - (lastTime ?? time)) / 1000, 0.08);
    lastTime = time;
    ctx.clearRect(0, 0, width, height);
    ctx.fillStyle = 'rgba(255, 255, 255, .85)';
    for (const flake of flakes) {
      flake.y = (flake.y + seconds * flake.speed) % height;
      flake.x = (flake.x + width + seconds * (4 + Math.sin(time / 1600 + flake.phase) * 8)) % width;
      ctx.beginPath();
      ctx.arc(flake.x, flake.y, flake.radius, 0, Math.PI * 2);
      ctx.fill();
    }
    if (!motion.matches && !document.hidden) frame = requestAnimationFrame(paint);
  }
  function reset() {
    cancelAnimationFrame(frame);
    lastTime = undefined;
    const rect = canvas.getBoundingClientRect();
    width = rect.width;
    height = rect.height;
    if (!width || !height) return;
    const dpr = window.devicePixelRatio || 1;
    canvas.width = Math.round(width * dpr);
    canvas.height = Math.round(height * dpr);
    ctx.setTransform(canvas.width / width, 0, 0, canvas.height / height, 0, 0);
    flakes = Array.from({ length: Math.min(120, Math.ceil(width * height / 4800)) }, () => ({
      x: Math.random() * width, y: Math.random() * height, radius: 0.7 + Math.random() * 1.7,
      speed: 14 + Math.random() * 24, phase: Math.random() * 2 * Math.PI
    }));
    paint(performance.now());
  }
  window.addEventListener('resize', reset);
  if (window.ResizeObserver) new ResizeObserver(reset).observe(canvas);
  motion.addEventListener('change', () => {
    if (motion.matches && sparkle) sparkle.cancel();
    reset();
  });
  document.addEventListener('visibilitychange', reset);
  reset();
})();
