/* Oskar: message texts for the web emulators, same wording as bot/oskar_bot/texts.py. Needs data/data.js + engine.js. */
(function (root) {
  'use strict';
  const D = root.OSKAR, C = D.config, E = root.OskarEngine;
  const esc = s => String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  const dur = m => { const h = Math.floor(m / 60), r = m % 60; return h && r ? h + ' ч ' + r + ' мин' : h ? h + ' ч' : r + ' мин'; };
  const num = x => String(x).replace('.', ',');
  const rng = p => p[0] === p[1] ? num(p[0]) : num(p[0]) + '-' + num(p[1]);
  const faqItem = id => D.faq.items.find(f => f.id === id);

  function paramsLine(p){
    const parts = [E.opt(C, 'length', p.length).name, E.opt(C, 'coating', p.coating).name.toLowerCase()];
    if (p.designs.length) p.designs.forEach(d => parts.push(E.opt(C, 'design', d.id).name.toLowerCase() + ' ×' + d.nails));
    else parts.push('однотон');
    return parts.join(', ');
  }

  const T = {
    esc, dur, rng, paramsLine, faqItem,
    greeting: () => 'Здравствуйте! Это бот студии <b>' + esc(C.business.name) + '</b> 💅<br>Пришлите фото дизайна - посчитаю цену и время.<br>Или выберите кнопку ниже.',
    menu: () => 'Пришлите фото дизайна или выберите кнопку 👇',
    estimate: (e, fromPhoto) => (fromPhoto ? 'Вижу на фото' : 'Ваш вариант') + ': ' + esc(paramsLine(e.params)) +
      '<br><b>≈ ' + e.price_min + '-' + e.price_max + ' BYN, ~' + dur(e.minutes) + '</b><br><i class="muted">Цена примерная, точно скажет мастер.</i>',
    quizQ: step => '<b>Расчёт без фото</b> · ' + (step + 1) + '/4<br>' + ['Какая длина?', 'Какое покрытие?', 'Какой дизайн?', 'На скольких ногтях дизайн?'][step],
    photoHint: () => 'Пришлите фото дизайна сюда в чат 📸<br>Посчитаю цену и время за пару секунд.',
    unsureClient: () => 'Тут нужен взгляд мастера 🙂 Передаю фото - ответ придёт сюда.',
    handoffClient: () => 'Передаю мастеру - ответ придёт сюда.',
    priceList(){
      let h = '<b>Прайс</b> <span class="muted">(примерно, демо)</span>';
      C.categories.forEach(c => {
        h += '<br><br><b>' + esc(c.name) + '</b>';
        C.services.filter(s => s.category === c.id).forEach(s => {
          h += '<br>• ' + esc(s.name) + ' - ' + rng(s.price) + ' BYN' + (c.id === 'design' ? '' : ', ~' + dur(s.minutes));
        });
      });
      return h + '<br><br><i class="muted">' + esc(C.price_note) + '</i>';
    },
    faq: id => esc(faqItem(id).answer),
    answer: r => r.faq.map(id => esc(faqItem(id).answer)).join('<br>'),
    unknown: () => 'Не поняла вопрос 🙈 Пришлите фото дизайна или выберите кнопку.',
    reminder: v => 'Пора на коррекцию 💅<br>После визита прошло ' + v.remind_days + ' дн. - ' + esc(v.name.toLowerCase()) + ' уже отрастает.<br>Выберите время:',
    adminReply: t => '💬 <b>Мастер:</b><br>' + esc(t)
  };
  root.OskarTexts = T;
})(window);
