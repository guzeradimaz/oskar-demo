/* Oskar: the same rules as bot/oskar_bot/engine.py (design price estimate + question matching).
   Used by the bot and Direct emulators; bot/tests/test_js_engine.py checks both give equal results.
   Works in the browser (window.OskarEngine) and in node (module.exports). Data: {config, faq} from data/data.js. */
(function (root) {
  'use strict';
  const MAX_FAQ = 2;

  function norm(text) {
    let t = String(text || '').toLowerCase().replace(/ё/g, 'е');
    t = t.replace(/[^\p{L}\p{N}_\s]/gu, ' ');
    return ' ' + t.replace(/\s+/g, ' ').trim() + ' ';
  }
  const has = (t, keys) => keys.some(k => t.includes(k));
  const result = (kind, o) => Object.assign({kind, faq: [], reason: ''}, o || {});
  const opt = (cfg, group, id) => cfg.calc[group].find(o => o.id === id) || null;

  function analyze(data, text) {
    const cfg = data.config, f = data.faq, t = norm(text);
    if (has(t, cfg.handoff.human_keys)) return result('handoff', {reason: 'human'});
    if (has(t, f.photo_keys)) return result('photo');
    const faq = f.items.filter(it => has(t, it.keys)).map(it => it.id).slice(0, MAX_FAQ);
    if (faq.length) return result('answer', {faq});
    if (has(t, f.price_keys)) return result('price');
    if (has(t, f.greeting_keys)) return result('greeting');
    return result('unknown');
  }

  function cleanParams(data, p) {
    const cfg = data.config;
    if (!opt(cfg, 'length', p.length) || !opt(cfg, 'coating', p.coating)) return null;
    const designs = [];
    for (const d of p.designs || []) {
      if (d.id === 'plain' || !opt(cfg, 'design', d.id)) continue;
      const n = Math.max(0, Math.min(10, parseInt(d.nails, 10) || 0));
      if (n) designs.push({id: d.id, nails: n});
    }
    return {length: p.length, coating: p.coating, designs};
  }

  function estimate(data, params) {
    const cfg = data.config, c = cfg.calc;
    const ln = opt(cfg, 'length', params.length), co = opt(cfg, 'coating', params.coating);
    let lo = c.base.price[0] + ln.price[0] + co.price[0];
    let hi = c.base.price[1] + ln.price[1] + co.price[1];
    let mins = c.base.minutes + ln.minutes + co.minutes;
    params.designs.forEach(d => {
      const o = opt(cfg, 'design', d.id);
      lo += o.per_nail[0] * d.nails; hi += o.per_nail[1] * d.nails; mins += o.minutes_per_nail * d.nails;
    });
    const r = c.round_to, mr = c.minutes_round_to;
    return {price_min: Math.floor(lo / r + 1e-9) * r, price_max: Math.ceil(hi / r - 1e-9) * r,
            minutes: Math.floor(mins / mr + 0.5) * mr, params};
  }

  const api = {norm, analyze, cleanParams, estimate, opt};
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.OskarEngine = api;
})(typeof window !== 'undefined' ? window : globalThis);
