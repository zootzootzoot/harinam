/* Harinam Radio concept page. The page is still until you listen. */
'use strict';
{
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const calm = matchMedia('(prefers-reduced-motion: reduce)');
const MANTRA = 'Hare Krishna Hare Krishna Krishna Krishna Hare Hare Hare Rama Hare Rama Rama Rama Hare Hare'.split(' ');

/* ---------- the dial: sixteen names on a ring, 108 beads inside it ---------- */
const ring = $('#ring'), told = $('#told'), brass = $('#brass'), R = 68;
const words = MANTRA.map(w => { const s = document.createElement('span'); s.textContent = w; ring.append(s); return s; });
let angle = [], turned = 0, word = -1, beads = 0;

function layRing() {
  const em = parseFloat(getComputedStyle(ring).fontSize);
  const w = words.map(s => s.offsetWidth / em), sum = w.reduce((a, b) => a + b, 0);
  const gap = (2 * Math.PI * R - sum) / words.length;
  let at = 0;
  angle = w.map(x => { const a = (at + x / 2) / R; at += x + gap; return a * 180 / Math.PI; });
  const first = angle[0];
  angle = angle.map(a => a - first);
  words.forEach((s, i) => { s.style.transform = `translate(-50%,-50%) rotate(${angle[i]}deg) translateY(${-R * em}px)`; });
  aim(Math.max(word, 0), true);
}
function aim(i, still) {
  if (calm.matches) { ring.style.transform = ''; return; }
  let d = (-angle[i] - turned) % 360;
  if (d > 1) d -= 360;                       // the ring only ever turns one way
  if (still && d < -180) d += 360;
  turned += d;
  if (still) ring.style.transition = 'none';
  ring.style.transform = `rotate(${turned}deg)`;
  if (still) { ring.offsetWidth; ring.style.transition = ''; }
}
function setBeads(n) {
  beads = n;
  told.style.strokeDasharray = '.01 .99 '.repeat(Math.max(n - 1, 0)) + '.01 300';
  told.style.visibility = n ? 'visible' : 'hidden';
  $('#p-bead').textContent = n;
}

/* ---------- sound: tanpura, harmonium, kartal and mridanga, made here ---------- */
const SA = 146.83, hz = s => SA * 2 ** (s / 12);
// one phrase per name, two syllables each, in a five-note scale (Sa Re Ga Pa Dha)
const TUNE = [[0, 2], [4, 4], [7, 4], [2, null], [2, 4], [7, 9], [7, 4], [7, null], [12, 9], [7, 7], [9, 7], [4, null], [4, 7], [4, 2], [0, 2], [0, null]];
const FORMS = {
  kirtan: { beat: .74, reed: .15, drone: .5, drum: 1, bell: 1, click: 0 },
  japa:   { beat: .34, reed: 0, drone: .62, drum: 0, bell: 0, click: 1 },
  bhajan: { beat: 1.16, reed: .17, drone: .72, drum: 0, bell: .55, click: 0 },
};
let ctx, out, room, bus, bank, nap, stale = false, timer, raf, playing = false, form = 'kirtan', next = 0, step = 0, dronAt = 0, dronI = 0, queue = [];

const SR = 44100;                              // fixed, so sounds can be made before there is a context
function buffer(sec, fn) {
  const n = Math.floor(SR * sec), b = new AudioBuffer({ length: n, sampleRate: SR }), d = b.getChannelData(0);
  fn(d, SR, n); return b;
}
// add one decaying sine to d; both the sine and the decay are stepped, which is far cheaper than calling sin and exp
function partial(d, sr, f, amp, dec, phase, bloom) {
  const w = 6.28318 * f / sr, c = 2 * Math.cos(w), k = Math.exp(-1 / (sr * dec)), m = bloom ? Math.exp(-1 / (sr * bloom)) : 0;
  let a = Math.sin(phase - w), b = Math.sin(phase), e = amp, o = 1;
  for (let i = 0, n = d.length; i < n; i++) { d[i] += e * (bloom ? 1 - o : 1) * b; const s = c * b - a; a = b; b = s; e *= k; o *= m; if (e < 1e-5) break; }
}
function normal(d, to) { let m = 0; for (const x of d) m = Math.max(m, Math.abs(x)); for (let i = 0; i < d.length; i++) d[i] *= to / m; }
function string(f) {                          // plucked string with the tanpura's buzzing bridge
  return buffer(5.2, (d, sr, n) => {
    for (let h = 1; h <= 26; h++) {
      const fh = f * h * Math.sqrt(1 + .00006 * h * h); if (fh > 7000) break;
      const bloom = .05 + h * .045, dec = 2.6 / (1 + h * .055), amp = (h === 1 ? .7 : 1) / h ** .62, p = h * 1.7;
      partial(d, sr, fh, amp, dec, p, bloom);
    }
    for (let i = 0; i < n; i++) d[i] *= Math.min(1, i / (sr * .004)) * Math.min(1, (n - i) / (sr * .3));
    normal(d, .5);
  });
}
function bell(dec, len, bright) {             // a small thick cymbal: inharmonic, slightly beating
  const parts = [[2210, 1], [2222, .8], [3480, .7], [3497, .5], [5120, .55], [6890, .4], [8740, .28], [10950, .16]];
  return buffer(len, (d, sr, n) => {
    parts.forEach(([f, a], k) => { partial(d, sr, f, a * (k > 3 ? bright : 1), dec / (1 + k * .32), k); });
    for (let i = 0; i < sr * .004; i++) d[i] += (Math.random() * 2 - 1) * .5 * (1 - i / (sr * .004));
    for (let i = 0; i < n; i++) d[i] *= Math.min(1, (n - i) / (sr * .05));
    normal(d, .5);
  });
}
function skin(f0, f1, dec, slap) {            // drum head: pitch falls as the skin relaxes
  return buffer(dec * 6, (d, sr, n) => {
    let ph = 0;
    for (let i = 0; i < n; i++) {
      const t = i / sr; ph += 6.28318 * (f1 + (f0 - f1) * Math.exp(-t / .045)) / sr;
      d[i] = Math.exp(-t / dec) * (Math.sin(ph) + .32 * Math.sin(ph * 1.59) * Math.exp(-t / (dec * .4)) + .2 * Math.sin(ph * 2.14) * Math.exp(-t / (dec * .3)))
        + slap * (Math.random() * 2 - 1) * Math.exp(-t / .006);
    }
    normal(d, .7);
  });
}
const KIT = {
  pa: () => string(hz(-5)), sa: () => string(hz(0)), low: () => string(hz(-12)), tik: () => bell(.05, .3, .8), ting: () => bell(.62, 2.6, 1),
  ghe: () => skin(150, 78, .17, .12), na: () => skin(430, 372, .075, .35), tok: () => skin(980, 900, .016, .25),
};
const made = {}, make = k => made[k] ||= KIT[k]();
function stone() {                            // the echo of a small stone room; an echo must match the device's own rate
  const len = Math.floor(ctx.sampleRate * 1.9), ir = ctx.createBuffer(2, len, ctx.sampleRate);
  for (let c = 0; c < 2; c++) { const d = ir.getChannelData(c); let lp = 0; for (let i = 0; i < len; i++) { const t = i / len, u = 1 - t; lp += ((Math.random() * 2 - 1) - lp) * (.55 - .42 * t); d[i] = lp * u * u * u; } }
  return ir;
}
// tune up one sound at a time while the page is idle, so the first tap answers at once
const rest = window.requestIdleCallback || (f => setTimeout(f, 60));
function warm() { const k = Object.keys(KIT).find(k => !made[k]); if (k) rest(() => { make(k); warm(); }); }
addEventListener('load', () => setTimeout(warm, 400));

// every start plays into its own channel, and the last one fades out under it
function freshBus() {
  const old = bus;
  if (old) { old.gain.setTargetAtTime(0, ctx.currentTime, .05); setTimeout(() => old.disconnect(), 600); }
  bus = ctx.createGain(); bus.connect(out); bus.connect(room);
}
const napIn = ms => { clearTimeout(nap); nap = setTimeout(() => { if (!playing) ctx.suspend(); }, ms); };
function boot() {
  if (navigator.audioSession) navigator.audioSession.type = 'playback';
  ctx = new (window.AudioContext || window.webkitAudioContext)();
  out = ctx.createGain(); out.gain.value = 0;
  const comp = ctx.createDynamicsCompressor(); comp.threshold.value = -16; comp.ratio.value = 3; comp.attack.value = .01; comp.release.value = .25;
  out.connect(comp).connect(ctx.destination);
  room = ctx.createConvolver(); const wet = ctx.createGain(); wet.gain.value = .22;
  room.buffer = stone(); room.connect(wet).connect(out);
  freshBus();
  bank = Object.fromEntries(Object.keys(KIT).map(k => [k, make(k)]));
}
function hit(b, t, g, pan = 0, rate = 1, to = bus) {
  const s = ctx.createBufferSource(), a = ctx.createGain(); s.buffer = b; s.playbackRate.value = rate; a.gain.value = g; s.connect(a);
  if (pan && ctx.createStereoPanner) { const p = ctx.createStereoPanner(); p.pan.value = pan; a.connect(p).connect(to); } else a.connect(to);
  s.start(t); return s;
}
let reedWave;
function reed(semi, t, dur, g, to = bus) {    // harmonium: two reeds a hair apart, breathed by the bellows
  if (!reedWave) { const n = 18, im = new Float32Array(n); for (let k = 1; k < n; k++) im[k] = (k % 2 ? 1 : .72) / k ** 1.05; reedWave = ctx.createPeriodicWave(new Float32Array(n), im); }
  const a = ctx.createGain(), lp = ctx.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 2300; lp.Q.value = .4;
  a.gain.setValueAtTime(0, t); a.gain.linearRampToValueAtTime(g, t + .05); a.gain.linearRampToValueAtTime(g * .82, t + dur * .7); a.gain.linearRampToValueAtTime(0, t + dur + .06);
  a.connect(lp).connect(to);
  for (const c of [-4, 4]) { const o = ctx.createOscillator(); o.setPeriodicWave(reedWave); o.frequency.value = hz(semi); o.detune.value = c; o.connect(a); o.start(t); o.stop(t + dur + .1); }
}
function schedule() {
  const now = ctx.currentTime, ahead = now + (document.hidden ? 1.6 : .2), F = FORMS[form];
  if (next < now - .3) next = now + .05;      // the browser put us to sleep: carry on, don't catch up
  if (dronAt < now - .3) dronAt = now + .05;
  while (dronAt < ahead) {                    // Pa, Sa, Sa, low Sa, never stopping
    hit([bank.pa, bank.sa, bank.sa, bank.low][dronI % 4], dronAt, F.drone * (dronI % 4 === 3 ? .95 : .7), [-.3, .1, .25, 0][dronI % 4], 1 + (dronI % 4 === 2 ? .0008 : 0));
    dronAt += [1.02, .82, .82, 1.5][dronI++ % 4];
  }
  while (next < ahead) {
    const i = step % 16, b = F.beat, reply = form === 'kirtan' && Math.floor(step / 16) % 2, t = next;
    if (F.reed) {
      const [p, q] = TUNE[i], g = F.reed * (reply ? .8 : 1);
      const say = (s, at, d) => { reed(s, at, d, g); if (reply) { reed(s + 12, at, d, g * .45); reed(s - 12, at, d, g * .7); } };
      if (q === null) say(p, t, b * .96); else { say(p, t, b * .48); say(q, t + b / 2, b * .48); }
      if (i % 4 === 0) { reed(0, t, b * 3.9, .035); reed(7, t, b * 3.9, .028); }
    }
    if (F.bell) {
      if (form === 'kirtan') { if (i % 2 === 0) { hit(bank.tik, t, .13, .3); hit(bank.tik, t + b / 2, .11, .3); } else hit(bank.ting, t, .13, .3); }
      else if (i % 4 === 0) hit(bank.ting, t, .07, .3);
    }
    if (F.drum) {
      const e = b / 4, on = [[[0, 1], [2, 0]], [[0, 0], [1, 0], [2, 1]], [[0, 0], [2, 1], [3, 1]], [[0, 0], [2, 0], [3, 0]]][i % 4];
      for (const [k, low] of on) hit(low ? bank.ghe : bank.na, t + k * e, (low ? .46 : .15) * (reply ? 1.1 : .85), low ? -.12 : .14, 1 + (k % 2) * .02);
    }
    if (F.click && i === 15) hit(bank.tok, t + b * .5, .3, -.1, .96 + Math.random() * .08);
    queue.push({ t, i, strong: F.bell && (form === 'kirtan' ? i % 2 : i % 4 === 0), reply, end: i === 15 });
    next += b; step++;
  }
}
function look() {
  raf = requestAnimationFrame(look);
  let e; while (queue.length && queue[0].t <= ctx.currentTime - (ctx.outputLatency || 0)) e = show(queue.shift());
}
let sway = 0;
function show(e) {
  if (word >= 0) words[word].classList.remove('on');
  word = e.i; words[word].classList.add('on'); aim(word);
  $('#p-word').textContent = MANTRA[word];
  if (e.strong && !calm.matches) { sway = sway > 0 ? -9 : 9; brass.style.transform = `rotate(${sway}deg)`; }
  tick(e);
  if (e.end) setBeads(beads % 108 + 1);
}

/* ---------- play, pause, live ---------- */
const listen = $$('[data-listen]'), player = $('#player'), air = $('#on-air');
function start() {
  if (!ctx) boot();
  ctx.resume(); freshBus(); stale = false;
  playing = true; clearInterval(timer);
  next = dronAt = ctx.currentTime + .12; next += form === 'japa' ? .3 : .9; queue = [];
  step -= step % 16;
  out.gain.cancelScheduledValues(ctx.currentTime); out.gain.setValueAtTime(out.gain.value, ctx.currentTime); out.gain.linearRampToValueAtTime(1, ctx.currentTime + .25);
  schedule(); timer = setInterval(schedule, 60); cancelAnimationFrame(raf); look();
  paint();
}
function stop() {
  playing = false; clearInterval(timer); cancelAnimationFrame(raf); queue = [];
  const t = ctx.currentTime; out.gain.cancelScheduledValues(t); out.gain.setValueAtTime(out.gain.value, t); out.gain.linearRampToValueAtTime(0, t + .35);
  napIn(420); stale = true;              // what was still ringing must not come back with the next sound
  brass.style.transform = ''; paint();
}
// the small player steps in only when no other Listen button is on screen
let begun = false;
const seen = new Set();
const dock = () => { player.hidden = !begun || seen.size > 0; };
const eye = new IntersectionObserver(es => { for (const e of es) e.isIntersecting ? seen.add(e.target) : seen.delete(e.target); dock(); }, { threshold: .6 });
listen.filter(b => !player.contains(b)).forEach(b => eye.observe(b));
const isLive = () => air.dataset.live === 'true';
function paint() {
  document.documentElement.classList.toggle('playing', playing);
  for (const b of listen) { const s = $('span', b); if (s) s.textContent = playing ? 'Pause' : 'Listen now'; else b.setAttribute('aria-label', playing ? 'Pause' : 'Listen now'); }
  if (playing) begun = true;
  dock();
  $('#p-what').textContent = !playing ? 'Paused' : isLive() ? 'Preview of a live session' : { kirtan: 'Kirtan', japa: 'Japa', bhajan: 'Bhajan' }[form] + ', from the playlist';
  $$('#forms li').forEach(li => { const on = playing && li.dataset.form === form; li.classList.toggle('now-on', on); $('button', li).setAttribute('aria-pressed', on); });
}
document.addEventListener('visibilitychange', () => { if (!document.hidden && playing) ctx.resume(); });
listen.forEach(b => b.addEventListener('click', () => playing ? stop() : start()));
$('#disc').addEventListener('click', () => { if (playing) stop(); else { start(); hit(bank.ting, ctx.currentTime + .02, .3, 0, 1, out); } });
// nobody is live yet, so the lamp doubles as a preview of what it will look like
const lamp = [$('#light'), $('#light2')];
lamp.forEach(b => b.addEventListener('click', () => {
  const on = !isLive(); air.dataset.live = on;
  lamp[0].setAttribute('aria-pressed', on); lamp[1].textContent = on ? 'Put it out' : 'Light it to see';
  paint();
}));

/* ---------- three printed notations ---------- */
const NS = 'http://www.w3.org/2000/svg', marks = {};
const mk = (n, a) => { const e = document.createElementNS(NS, n); for (const k in a) e.setAttribute(k, a[k]); return e; };
$$('#forms li').forEach(li => {
  const svg = $('.strip', li), f = li.dataset.form, W = 480, H = 44, list = marks[f] = [];
  svg.setAttribute('viewBox', `0 0 ${W} ${H}`); svg.setAttribute('preserveAspectRatio', 'xMinYMid meet');
  const petal = (x, y, s, r = 0) => { const e = mk('use', { href: '#petal', transform: `translate(${x} ${y}) rotate(${r}) scale(${s}) translate(0 4.2)` }); svg.append(e); return e; };
  if (f === 'kirtan') for (let i = 0; i < 16; i++) {          // a single petal calls, a cluster answers
    const x = 15 + i * 30, call = Math.floor(i / 4) % 2 === 0;
    list.push(call ? [petal(x, 22, 6.4)] : [petal(x - 8, 24, 4.6, -22), petal(x, 20, 5.2), petal(x + 8, 24, 4.6, 22)]);
  }
  if (f === 'japa') for (let i = 0; i < 108; i++) { const c = mk('circle', { cx: 5 + (i % 36) * 13.43, cy: 7 + Math.floor(i / 36) * 15, r: 4 }); svg.append(c); list.push([c]); }
  if (f === 'bhajan') for (let i = 0; i < 32; i++) list.push([petal(9 + i * 14.9, 22 + 11 * Math.sin(i * Math.PI / 8), 3.6, 90 + 40 * Math.cos(i * Math.PI / 8))]);
});
let lit = 0;
function tick(e) {
  const list = marks[form], n = form === 'japa' ? 108 : form === 'bhajan' ? 32 : 16;
  const per = form === 'bhajan' ? 2 : 1;
  if (form !== 'japa' && e.i === 0 && lit >= n) lit = 0;
  if (form === 'japa' && lit >= n) lit = 0;
  if (lit === 0) list.flat().forEach(m => m.classList.remove('t'));
  for (let k = 0; k < per; k++) (list[lit++] || []).forEach(m => m.classList.add('t'));
}
$$('#forms button').forEach(b => b.addEventListener('click', () => {
  const f = b.parentElement.dataset.form;
  if (playing && f === form) return stop();
  marks[form].flat().forEach(m => m.classList.remove('t'));
  form = f; lit = 0; step = 0;
  start();
}));

/* ---------- tap an instrument ---------- */
$$('[data-hear]').forEach(b => b.addEventListener('click', () => {
  if (!ctx) boot();
  ctx.resume(); out.gain.cancelScheduledValues(ctx.currentTime); out.gain.setValueAtTime(1, ctx.currentTime);
  if (!playing) { if (stale) freshBus(); stale = false; napIn(7000); }
  const t = ctx.currentTime + .03;
  b.classList.remove('rung'); b.offsetWidth; b.classList.add('rung');
  ({ tanpura() { [bank.pa, bank.sa, bank.sa, bank.low].forEach((s, i) => hit(s, t + i * .55, .85)); },
     mridanga() { [[0, 1], [.2, 0], [.4, 0], [.6, 1], [.8, 1], [1, 0], [1.2, 0]].forEach(([d, l]) => hit(l ? bank.ghe : bank.na, t + d, l ? .7 : .28)); },
     harmonium() { [[0, 0], [.3, 4], [.6, 7]].forEach(([d, s]) => reed(s, t + d, 1.9 - d, .13)); },
     kartal() { hit(bank.tik, t, .2); hit(bank.tik, t + .3, .2); hit(bank.ting, t + .6, .24); } })[b.dataset.hear]();
}));

/* ---------- turn the earring ---------- */
const spin = $('#spin'), sprite = $('#sprite'), stage = $('#stage');
const VIEWS = ['Front', 'Front and carved side', 'Carved side', 'Back and carved side', 'Back, with the clip', 'Back and carved side', 'Carved side', 'Front and carved side'];
const frame = n => { n = (Math.round(n) % 36 + 36) % 36; sprite.style.backgroundPosition = `${n % 6 * 20}% ${Math.floor(n / 6) * 20}%`; spin.setAttribute('aria-valuetext', VIEWS[Math.round(n / 4.5) % 8]); return n; };
let from = null;
stage.addEventListener('pointerdown', e => { from = { x: e.clientX, n: +spin.value }; stage.setPointerCapture(e.pointerId); });
stage.addEventListener('pointermove', e => { if (from) spin.value = frame(from.n + (e.clientX - from.x) / 11); });
for (const k of ['pointerup', 'pointercancel']) stage.addEventListener(k, () => { from = null; });
spin.addEventListener('input', () => frame(+spin.value));
frame(+spin.value);
// its 36 pictures load only as you get near
new IntersectionObserver((es, o) => { if (es.some(e => e.isIntersecting)) { sprite.classList.add('near'); o.disconnect(); } }, { rootMargin: '2000px' }).observe(stage);

setBeads(0); layRing();
document.fonts?.ready.then(layRing);
new ResizeObserver(layRing).observe($('#dial'));
calm.addEventListener('change', layRing);
}
