/* Brand data for the Direct emulator (insta/index.html). Prices come from ../data/data.js
   (generated from bot/config.json), so the emulator calculates exactly like the Telegram bot.
   Sample photos are stock images from Wikimedia Commons (see img/CREDITS.txt), not the studio's works.
   In the real bot the parameters come from Claude vision; here they are preset per sample. */
window.BRAND = {
  name: 'Oskar',
  handle: 'oskar.nails',
  initials: 'O',
  category: 'Ногтевая студия',
  rating: '97 отзывов на Яндекс.Картах',
  address: 'Минск, ул. Короля 88',
  phoneTel: '+375298893314',
  links: { back: '../', site: '../site/', bot: '../bot/' },
  demo: {
    start: '21:37',
    client: { name: 'Клиентка (демо)', handle: 'client.demo', initials: 'К' }
  },
  samples: [
    { id: 'french', img: '../img/french-glitter.jpg', label: 'Френч со стразами', ask: 'Хочу такой, сколько будет?', confidence: 0.86,
      params: { length: 'medium', coating: 'gel', designs: [{ id: 'french', nails: 10 }, { id: 'rhinestones', nails: 2 }] } },
    { id: 'paint', img: '../img/painting-flowers.jpg', label: 'Роспись, цветы', ask: 'А такой сколько?', confidence: 0.78,
      params: { length: 'short', coating: 'gel', designs: [{ id: 'painting', nails: 4 }] } },
    { id: 'hard', img: '../img/stones-dark.jpg', label: 'Сложный дизайн', ask: 'Сделаете такое?', confidence: 0.45,
      params: { length: 'long', coating: 'ext', designs: [{ id: 'rhinestones', nails: 4 }] } }
  ],
  quick: ['Где вы находитесь?', 'Сколько держится покрытие?', 'Сколько стоит маникюр?'],
  replies: ['Сделаем! Будет около 85-95 BYN, ~3 ч. Записать вас?', 'Пришлите, пожалуйста, фото ногтей сейчас - подскажу точнее.'],
  stats: { answered: 14, handed: 1 }
};
