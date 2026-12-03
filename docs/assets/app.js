(() => {
  'use strict';
  const $ = (q, root = document) => root.querySelector(q);
  const $$ = (q, root = document) => [...root.querySelectorAll(q)];
  const clamp = (n, lo = 0, hi = 1) => Math.max(lo, Math.min(hi, n));
  const ease = 'cubic-bezier(.22,1,.36,1)';
  const root = document.documentElement;
  const media = matchMedia('(prefers-reduced-motion: reduce)');
  const header = $('.site-header'), scenes = $$('.story-scene');
  const menu = $('#chapter-menu'), menuButton = $('#open-chapters');
  const choices = $$('.chapter-choice'), closeMenuButton = $('#close-chapters');
  const toggle = $('#motion-toggle'), viewer = $('#evidence-viewer');
  const chronology = $('.chronology'), moments = $$('.timeline-moment');
  const art = $$('.hero-art,.scene-exclusion .archive,.scene-lives .archive,.quote-sheet');
  const stories = $$('.story-motion').map(el => ({
    el, type: el.dataset.motion,
    anchor: el.dataset.motion === 'repeal' ? $('.quota-visual', el) : el,
    dots: $$('.quota-dot', el), door: $('.door-panel', el), handle: $('.door-handle', el), last: -1
  }));
  const animations = new Set();
  const textItems = [];
  let reduced = media.matches, observer, frame = 0, current = '', currentLabel = '', opener;
  let menuState = 'closed', menuVersion = 0, closingViewer = false;
  let previousOverflow = '', scrollValue = scrollY;
  try {
    const stored = localStorage.getItem('archive-reduced-motion');
    if (stored !== null) reduced = stored === 'true';
  } catch {}
  if ('scrollRestoration' in history) history.scrollRestoration = 'manual';
  root.classList.add('js');
  toggle.hidden = false;
  menuButton.hidden = false;

  function tween(el, keyframes, duration = 650, delay = 0, hold = false) {
    if (reduced || !el?.animate) return Promise.resolve();
    const animation = el.animate(keyframes, { duration, delay, easing: ease, fill: 'both' });
    animations.add(animation);
    return animation.finished.catch(() => {}).then(() => {
      if (!hold) { animation.cancel(); animations.delete(animation); }
    });
  }
  function cancelAnimations(el) {
    el.getAnimations().forEach(animation => { animation.cancel(); animations.delete(animation); });
  }
  function menuOrigin() {
    const rect = $('.plus-icon', menuButton).getBoundingClientRect();
    return { x: rect.left + rect.width / 2, y: rect.top + rect.height / 2 };
  }
  function placeCloseButton() {
    const rect = menuButton.getBoundingClientRect();
    Object.assign(closeMenuButton.style, { left: rect.left + 'px', top: rect.top + 'px', width: rect.width + 'px', height: rect.height + 'px', justifyContent: 'flex-end' });
  }
  async function openMenu() {
    if (menuState !== 'closed') return;
    const version = ++menuVersion;
    menuState = 'opening';
    choices.forEach(link => {
      if (link.hash === '#' + current) link.setAttribute('aria-current', 'location');
      else link.removeAttribute('aria-current');
    });
    previousOverflow = document.body.style.overflow;
    menu.showModal();
    placeCloseButton();
    const origin = menuOrigin();
    const bounds = choices.map(el => el.getBoundingClientRect());
    document.body.classList.add('menu-open');
    document.body.style.overflow = 'hidden';
    menuButton.setAttribute('aria-expanded', 'true');
    closeMenuButton.focus({ preventScroll: true });
    tween($('.plus-icon', closeMenuButton), [{ transform: 'rotate(0deg)' }, { transform: 'rotate(135deg)' }], 680);
    tween($('.menu-close-label'), [{ opacity: 0 }, { opacity: 1 }], 350, 120);
    tween($('.menu-foot'), [{ opacity: 0, transform: 'translateY(10px)' }, { opacity: 1, transform: 'translateY(0)' }], 500, 250);
    await Promise.all(choices.map((el, i) => {
      const r = bounds[i];
      const x = origin.x - r.left, y = origin.y - r.top - r.height / 2;
      return tween(el, [
        { transform: `translate(${x}px,${y}px) scale(.025) rotate(-7deg)`, opacity: 0, transformOrigin: '0 50%' },
        { transform: 'translate(0,0) scale(1) rotate(0deg)', opacity: 1, transformOrigin: '0 50%' }
      ], 760, i * 36);
    }));
    if (version === menuVersion) menuState = 'open';
  }
  async function closeMenu(hash = null) {
    if (menuState === 'closed' || menuState === 'closing') return;
    ++menuVersion;
    menuState = 'closing';
    const origin = menuOrigin();
    // Capture an interrupted entrance before replacing it with the return tween.
    const starts = choices.map(el => ({ transform: getComputedStyle(el).transform, opacity: getComputedStyle(el).opacity }));
    choices.forEach(cancelAnimations);
    const bounds = choices.map(el => el.getBoundingClientRect());
    const tasks = choices.map((el, i) => {
      const r = bounds[i];
      const x = origin.x - r.left, y = origin.y - r.top - r.height / 2;
      return tween(el, [
        { ...starts[i], transformOrigin: '0 50%' },
        { transform: `translate(${x}px,${y}px) scale(.025) rotate(7deg)`, opacity: 0, transformOrigin: '0 50%' }
      ], 440, (choices.length - 1 - i) * 24, true);
    });
    cancelAnimations($('.menu-foot'));
    tasks.push(tween($('.menu-foot'), [{ opacity: 1 }, { opacity: 0 }], 180, 0, true));
    cancelAnimations($('.plus-icon', closeMenuButton));
    tasks.push(tween($('.plus-icon', closeMenuButton), [{ transform: 'rotate(135deg)' }, { transform: 'rotate(0deg)' }], 600, 0, true));
    await Promise.all(tasks);
    menu.close();
    $$('.chapter-choice,.menu-foot,.plus-icon,.menu-close-label', menu).forEach(cancelAnimations);
    document.body.classList.remove('menu-open');
    document.body.style.overflow = previousOverflow;
    menuButton.setAttribute('aria-expanded', 'false');
    menuState = 'closed';
    if (hash) go(hash);
    else menuButton.focus({ preventScroll: true });
    requestUpdate();
  }
  menuButton.addEventListener('click', openMenu);
  closeMenuButton.addEventListener('click', () => closeMenu());
  menu.addEventListener('cancel', event => { event.preventDefault(); closeMenu(); });
  menu.addEventListener('click', event => { if (event.target === menu) closeMenu(); });
  choices.forEach(link => link.addEventListener('click', event => { event.preventDefault(); closeMenu(link.hash); }));
  menu.addEventListener('keydown', event => {
    if (!['ArrowDown', 'ArrowUp', 'ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(event.key)) return;
    event.preventDefault();
    let index = choices.indexOf(document.activeElement);
    if (event.key === 'Home') index = 0;
    else if (event.key === 'End') index = choices.length - 1;
    else index = (index + (['ArrowDown', 'ArrowRight'].includes(event.key) ? 1 : -1) + choices.length) % choices.length;
    choices[index].focus({ preventScroll: true });
  });

  // Wrap the existing text in place. Links, emphasis, whitespace, and reading order stay intact.
  function prepareText() {
    const selector = 'h1,h2,h3,h4,p,figcaption,cite,blockquote,.eyebrow,.byline,.moment-year,.moment-detail,.period-line,.route-places>span,.route-caption>span,.birthright-paths span,.source-id,.sheet-foot,.text-link,.button,summary,.big-number>span,.inspect,footer>span,footer>a';
    const groups = new Map();
    [$('#main'), $('footer')].forEach(scope => {
      const walker = document.createTreeWalker(scope, NodeFilter.SHOW_TEXT);
      let node;
      while ((node = walker.nextNode())) {
        if (!node.textContent.trim()) continue;
        const el = node.parentElement.closest(selector);
        if (!el || !scope.contains(el)) continue;
        if (!groups.has(el)) groups.set(el, []);
        groups.get(el).push(node);
      }
    });
    groups.forEach((nodes, el) => {
      el.classList.add('text-motion');
      el.dataset.textMotion = el.matches('h1,h2,h3,h4') ? 'heading' : 'words';
      // Long source URLs and formal citations retain their original line breaking.
      if (el.matches('.source-url,.bib-citation')) {
        el.dataset.textMotion = 'surface';
      } else {
        const words = [];
        nodes.forEach(node => {
          const fragment = document.createDocumentFragment();
          node.textContent.split(/(\s+)/).forEach(part => {
            if (!part) return;
            if (/^\s+$/.test(part)) { fragment.append(document.createTextNode(part)); return; }
            const word = document.createElement('span');
            word.className = 'text-word'; word.textContent = part;
            fragment.append(word); words.push(word);
          });
          node.replaceWith(fragment);
        });
        words.forEach((word, i) => word.style.setProperty('--word-delay', (i / Math.max(1, words.length - 1) * .34).toFixed(4)));
      }
      textItems.push({ el, last: -1 });
    });
  }

  // Scroll is native. Only the presentation interpolates between scroll positions.
  function update() {
    frame = 0;
    const vh = innerHeight;
    const distance = scrollY - scrollValue;
    scrollValue = reduced ? scrollY : Math.abs(distance) < .15 ? scrollY : scrollValue + distance * .18;
    const lag = scrollY - scrollValue;
    const bounds = scenes.map(scene => scene.getBoundingClientRect());
    const chronologyRect = chronology.getBoundingClientRect();
    const momentRects = moments.map(el => el.getBoundingClientRect());
    const artRects = art.map(el => el.getBoundingClientRect());
    const storyRects = stories.map(story => story.anchor.getBoundingClientRect());
    const textRects = textItems.map(item => item.el.getBoundingClientRect());
    let active = scenes[0];
    bounds.forEach((rect, i) => {
      const top = rect.top + lag;
      if (rect.top <= vh * .38) active = scenes[i];
      scenes[i].style.setProperty('--scene-progress', clamp((vh - top) / (vh + rect.height)).toFixed(4));
      scenes[i].style.setProperty('--scene-enter', clamp((vh - top) / (vh * .6)).toFixed(4));
    });
    const railHeight = chronologyRect.height - 64;
    const railProgress = reduced ? 1 : clamp((vh * .38 - chronologyRect.top - lag - 48) / railHeight);
    chronology.style.setProperty('--chronology-progress', railProgress.toFixed(5));
    let activeMoment = null;
    momentRects.forEach((rect, i) => {
      const reached = rect.top + lag <= vh * .38;
      moments[i].classList.toggle('is-reached', reduced || reached);
      if (reached) activeMoment = moments[i];
    });
    moments.forEach(el => el.classList.toggle('is-current', el === activeMoment));
    art.forEach((el, i) => {
      const r = artRects[i];
      const t = clamp((vh - r.top - lag) / (vh + r.height));
      const target = el.matches('.quote-sheet') ? $('.statement', el) : $('.image-link', el);
      if (!target) return;
      if (reduced) { target.style.transform = ''; return; }
      if (el.matches('.hero-art')) target.style.transform = `translateY(${(t * -24).toFixed(2)}px) rotate(${(-2 + t * 4).toFixed(2)}deg)`;
      else if (el.matches('.quote-sheet')) target.style.transform = `translateX(${((1-t) * 16).toFixed(2)}px)`;
      else if (el.matches('.portrait')) {
        const img = $('img', target);
        img.style.transform = `scale(1.08) translateY(${(12 - t * 24).toFixed(2)}px)`;
      } else target.style.transform = `translateY(${(14 - t * 28).toFixed(2)}px)`;
    });
    stories.forEach((story, index) => {
      const rect = storyRects[index];
      const isGateway = story.el.dataset.illustration === 'gateway';
      const raw = reduced ? 1 : isGateway
        ? clamp((vh * .6 - rect.top - lag) / (vh * .8 + rect.height * .35))
        : clamp((vh * .86 - rect.top - lag) / (vh * .6));
      const t = Math.round(raw * 1000) / 1000;
      if (t === story.last) return;
      story.last = t;
      const set = (name, value) => story.el.style.setProperty(name, value.toFixed(4));
      set('--motion-progress', t);
      if (story.type === 'illustration') {
        set('--illustration-progress', t);
      } else if (story.type === 'repeal') {
        const gate = clamp(t * 1.25);
        set('--gate-progress', gate);
        // Keep the hinged panel and its path inside the drawing at every scroll position.
        story.door.setAttribute('points', `60,14 ${168 - 54 * gate},${14 + 14 * gate} ${168 - 54 * gate},${158 - 14 * gate} 60,158`);
        story.handle.setAttribute('cx', 154 - 50 * gate);
        story.dots.forEach((dot, i) => dot.style.setProperty('--dot-progress', (reduced ? 1 : clamp((t * 1.2 - i / 105 * .85) / .35)).toFixed(4)));
      } else if (story.type === 'return') {
        const second = reduced ? 1 : clamp((t - .48) / .52);
        set('--first-progress', reduced ? 1 : clamp(t / .38));
        set('--second-progress', second);
        set('--bar-lift', reduced ? 1 : clamp((second - .45) / .3));
      } else if (story.type === 'birthright') {
        set('--first-progress', clamp(t * 1.4));
        set('--second-progress', clamp(t * 1.4));
      } else if (story.type === 'purpose') {
        set('--first-progress', clamp(t * 2));
        set('--second-progress', reduced ? 1 : clamp((t - .3) / .7));
      } else if (story.type === 'law') {
        set('--claim-progress', t);
      }
    });
    textItems.forEach((item, i) => {
      const rect = textRects[i];
      // Finish near the lower third of the screen, before the reader reaches the text.
      const travel = Math.min(vh * .28, Math.max(110, rect.height * .55 + vh * .16));
      const raw = reduced ? 1 : clamp((vh * .96 - rect.top - lag) / travel);
      const progress = Math.round(raw * 1000) / 1000;
      if (progress === item.last) return;
      item.last = progress;
      item.el.style.setProperty('--text-progress', progress.toFixed(3));
    });
    current = active.id;
    const nextLabel = current === 'opening' ? '1875 — 1965' : current === 'sources' ? 'Sources' : activeMoment?.dataset.label || active.getAttribute('aria-label');
    if (nextLabel !== currentLabel) {
      currentLabel = nextLabel;
      const label = $('.header-current');
      label.textContent = nextLabel;
      cancelAnimations(label);
      tween(label, [{ opacity: 0, transform: 'translateY(7px)' }, { opacity: 1, transform: 'translateY(0)' }], 350);
    }
    $$('.site-header nav a').forEach(link => {
      if (link.hash === '#' + current) link.setAttribute('aria-current', 'location');
      else link.removeAttribute('aria-current');
    });
    const full = root.scrollHeight - vh;
    $('.reading-progress').style.transform = `scaleX(${full > 0 ? clamp(scrollValue / full) : 0})`;
    if (Math.abs(scrollY - scrollValue) > .15) requestUpdate();
  }
  function requestUpdate() { if (!frame) frame = requestAnimationFrame(update); }
  function observe() {
    observer?.disconnect();
    const images = $$('.archive .image-link');
    if (reduced || !('IntersectionObserver' in window)) { images.forEach(el => el.classList.add('is-seen')); return; }
    observer = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (!entry.isIntersecting) return;
        const el = entry.target;
        if (!el.classList.contains('is-seen')) {
          el.classList.add('is-seen');
          tween(el, [{ clipPath: 'inset(12% 7% 12% 7%)' }, { clipPath: 'inset(0)' }], 1100);
        }
        observer.unobserve(el);
      });
    }, { threshold: .12, rootMargin: '0px 0px -12% 0px' });
    images.forEach(el => observer.observe(el));
  }
  function motion() {
    root.classList.toggle('no-motion', reduced);
    toggle.setAttribute('aria-pressed', String(reduced));
    if (reduced) {
      animations.forEach(animation => animation.cancel()); animations.clear();
      $$('.portrait img').forEach(img => { img.style.transform = ''; });
    }
    observe(); requestUpdate();
  }
  function targetFor(hash) { try { return document.getElementById(decodeURIComponent(hash.slice(1))); } catch { return null; } }
  function go(hash, push = true, instant = false) {
    const target = targetFor(hash); if (!target) return;
    const detail = target.matches('.source-entry') ? $('details',target) : null; if (detail) detail.open = true;
    $$('.source-entry.is-referenced').forEach(entry => entry.classList.remove('is-referenced'));
    if (target.matches('.source-entry')) target.classList.add('is-referenced');
    if (push && location.hash !== hash) history.pushState({}, '', hash);
    target.scrollIntoView({ behavior: reduced || instant ? 'instant' : 'smooth', block: 'start' });
    const focus = $('h1,h2',target) || target;
    if (!focus.hasAttribute('tabindex')) focus.setAttribute('tabindex','-1');
    focus.focus({ preventScroll: true });
    requestUpdate();
  }
  function evidence(link) {
    const entry = targetFor(link.hash), body = entry && $('.evidence-body',entry);
    if (!body || viewer.open) return false;
    opener = link;
    const content = $('#viewer-content');
    content.replaceChildren($('.bib-citation',entry).cloneNode(true),body.cloneNode(true));
    // The modal has its own entrance; its copied evidence must always be readable.
    $$('[data-text-motion]',content).forEach(el => el.style.setProperty('--text-progress','1'));
    $('#viewer-title').textContent = 'Evidence ' + entry.id.toUpperCase();
    $('#zoom').value = '1'; content.style.width = '100%';
    $('.zoom-controls').hidden = !$('img',body);
    viewer.classList.remove('viewer-closing');
    viewer.showModal(); $('#close-viewer').focus();
    tween(viewer, [{ opacity: 0, transform: 'translateY(35px) scale(.94)' }, { opacity: 1, transform: 'translateY(0) scale(1)' }], 650);
    return true;
  }
  async function closeEvidence() {
    if (closingViewer || !viewer.open) return;
    closingViewer = true;
    viewer.classList.add('viewer-closing');
    cancelAnimations(viewer);
    await tween(viewer, [{ opacity: 1, transform: 'translateY(0) scale(1)' }, { opacity: 0, transform: 'translateY(20px) scale(.96)' }], 300, 0, true);
    viewer.close(); cancelAnimations(viewer); viewer.classList.remove('viewer-closing'); closingViewer = false;
    if (opener?.isConnected) opener.focus({ preventScroll: true });
  }
  document.addEventListener('click', event => {
    const link = event.target.closest('a');
    if (!link || event.defaultPrevented || event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || link.target || link.download) return;
    const url = new URL(link.href,location.href);
    if (url.origin !== location.origin || url.pathname !== location.pathname || !url.hash) return;
    if (link.dataset.evidence && evidence(link)) { event.preventDefault(); return; }
    if (targetFor(url.hash)) { event.preventDefault(); go(url.hash); }
  });
  $('#close-viewer').addEventListener('click', closeEvidence);
  viewer.addEventListener('cancel', event => { event.preventDefault(); closeEvidence(); });
  viewer.addEventListener('click', event => {
    if (event.target !== viewer) return;
    const r = viewer.getBoundingClientRect();
    if (event.clientX < r.left || event.clientX > r.right || event.clientY < r.top || event.clientY > r.bottom) closeEvidence();
  });
  $('#zoom').addEventListener('change', event => { $('#viewer-content').style.width = Number(event.target.value) * 100 + '%'; });

  // Animate the native evidence disclosures in both directions, including rapid reversals.
  const disclosureRuns = new WeakMap();
  $$('.evidence-detail').forEach(detail => {
    detail.addEventListener('toggle', requestUpdate);
    $('summary',detail).addEventListener('click', async event => {
      event.preventDefault();
      const previous = disclosureRuns.get(detail);
      const expanding = previous ? !previous.expanding : !detail.open;
      const height = detail.getBoundingClientRect().height;
      previous?.animation?.cancel();
      detail.style.height = '';
      detail.open = true;
      const end = expanding ? detail.getBoundingClientRect().height : $('summary',detail).getBoundingClientRect().height + 14;
      if (reduced) { detail.open = expanding; detail.style.overflow = ''; disclosureRuns.delete(detail); return; }
      detail.style.overflow = 'hidden';
      const animation = detail.animate([{ height: height + 'px' }, { height: end + 'px' }], { duration: 500, easing: ease, fill: 'both' });
      animations.add(animation);
      const run = { animation, expanding }; disclosureRuns.set(detail,run);
      await animation.finished.catch(() => {});
      animations.delete(animation);
      if (disclosureRuns.get(detail) !== run) return;
      detail.open = expanding;
      animation.cancel(); animations.delete(animation);
      detail.style.overflow = ''; disclosureRuns.delete(detail); requestUpdate();
    });
  });
  toggle.addEventListener('click', () => {
    reduced = !reduced;
    try { localStorage.setItem('archive-reduced-motion',String(reduced)); } catch {}
    motion();
  });
  media.addEventListener('change', event => { reduced = event.matches; motion(); });
  function resize() {
    root.style.setProperty('--header-height',header.getBoundingClientRect().height + 'px');
    if (menu.open) placeCloseButton();
    requestUpdate();
  }
  addEventListener('scroll', requestUpdate, { passive: true });
  addEventListener('resize', resize);
  addEventListener('popstate', () => go(location.hash || '#opening',false));
  prepareText();
  resize(); motion();
  const alignInitialAnchor = () => {
    if (location.hash) requestAnimationFrame(() => { go(location.hash,false,true); scrollValue = scrollY; requestUpdate(); });
  };
  if (document.readyState === 'complete') alignInitialAnchor();
  else addEventListener('load', alignInitialAnchor, { once: true });

})();
