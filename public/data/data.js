/* Сгенерировано из bot/config.json и bot/faq.json: python -m oskar_bot.sync_public. Не править руками. */
window.OSKAR = {
 "config": {
  "_note": "Все цены, длительности и интервалы - ПРИМЕРНЫЕ (демо). Реальный прайс студии сюда. После правки: python -m oskar_bot.sync_public",
  "timezone": "Europe/Minsk",
  "business": {
   "name": "Oskar",
   "niche": "Ногтевая студия",
   "address": "Минск, ул. Короля 88",
   "phone": "+375 29 889-33-14",
   "phone_tel": "+375298893314",
   "messengers": "Telegram / Viber / WhatsApp",
   "instagram": "oskar.nails",
   "maps": {
    "yandex": "https://yandex.by/maps/?text=%D0%9E%D1%81%D0%BA%D0%B0%D1%80%20%D0%BD%D0%BE%D0%B3%D1%82%D0%B8%20%D0%9C%D0%B8%D0%BD%D1%81%D0%BA%20%D0%9A%D0%BE%D1%80%D0%BE%D0%BB%D1%8F%2088"
   },
   "rating": "97 отзывов на Яндекс.Картах"
  },
  "booking": {
   "url": "https://dikidi.ru/1990833",
   "name": "DIKIDI"
  },
  "price_note": "Цены примерные (демо). Точную стоимость назовёт мастер.",
  "calc": {
   "base": {
    "name": "Маникюр с покрытием гель-лак",
    "price": [
     45,
     50
    ],
    "minutes": 90
   },
   "round_to": 5,
   "minutes_round_to": 15,
   "confidence_min": 0.6,
   "length": [
    {
     "id": "short",
     "name": "Короткие",
     "price": [
      0,
      0
     ],
     "minutes": 0
    },
    {
     "id": "medium",
     "name": "Средние",
     "price": [
      0,
      5
     ],
     "minutes": 0
    },
    {
     "id": "long",
     "name": "Длинные",
     "price": [
      5,
      10
     ],
     "minutes": 15
    }
   ],
   "coating": [
    {
     "id": "gel",
     "name": "Гель-лак",
     "price": [
      0,
      0
     ],
     "minutes": 0
    },
    {
     "id": "strong",
     "name": "Гель-лак + укрепление",
     "price": [
      10,
      15
     ],
     "minutes": 15
    },
    {
     "id": "ext",
     "name": "Наращивание",
     "price": [
      35,
      45
     ],
     "minutes": 60
    }
   ],
   "design": [
    {
     "id": "plain",
     "name": "Однотон",
     "per_nail": [
      0,
      0
     ],
     "minutes_per_nail": 0
    },
    {
     "id": "french",
     "name": "Френч",
     "per_nail": [
      1,
      1.5
     ],
     "minutes_per_nail": 2
    },
    {
     "id": "rhinestones",
     "name": "Стразы",
     "per_nail": [
      1.5,
      2.5
     ],
     "minutes_per_nail": 5
    },
    {
     "id": "sliders",
     "name": "Слайдеры",
     "per_nail": [
      1,
      1.5
     ],
     "minutes_per_nail": 3
    },
    {
     "id": "painting",
     "name": "Ручная роспись",
     "per_nail": [
      3,
      6
     ],
     "minutes_per_nail": 10
    }
   ],
   "nails_options": [
    2,
    4,
    10
   ]
  },
  "categories": [
   {
    "id": "mani",
    "name": "Маникюр"
   },
   {
    "id": "pedi",
    "name": "Педикюр"
   },
   {
    "id": "design",
    "name": "Дизайн (за ноготь)"
   }
  ],
  "services": [
   {
    "id": "mani_clean",
    "category": "mani",
    "name": "Маникюр без покрытия",
    "price": [
     25,
     30
    ],
    "minutes": 45
   },
   {
    "id": "mani_gel",
    "category": "mani",
    "name": "Маникюр + гель-лак",
    "price": [
     45,
     50
    ],
    "minutes": 90
   },
   {
    "id": "mani_strong",
    "category": "mani",
    "name": "Гель-лак с укреплением",
    "price": [
     55,
     65
    ],
    "minutes": 105
   },
   {
    "id": "mani_ext",
    "category": "mani",
    "name": "Наращивание",
    "price": [
     80,
     95
    ],
    "minutes": 150
   },
   {
    "id": "mani_corr",
    "category": "mani",
    "name": "Коррекция наращивания",
    "price": [
     65,
     75
    ],
    "minutes": 120
   },
   {
    "id": "pedi_gel",
    "category": "pedi",
    "name": "Педикюр + гель-лак",
    "price": [
     55,
     65
    ],
    "minutes": 90
   },
   {
    "id": "pedi_clean",
    "category": "pedi",
    "name": "Педикюр без покрытия",
    "price": [
     40,
     45
    ],
    "minutes": 60
   },
   {
    "id": "d_french",
    "category": "design",
    "name": "Френч",
    "price": [
     1,
     1.5
    ],
    "minutes": 2
   },
   {
    "id": "d_stones",
    "category": "design",
    "name": "Стразы",
    "price": [
     1.5,
     2.5
    ],
    "minutes": 5
   },
   {
    "id": "d_sliders",
    "category": "design",
    "name": "Слайдеры",
    "price": [
     1,
     1.5
    ],
    "minutes": 3
   },
   {
    "id": "d_paint",
    "category": "design",
    "name": "Ручная роспись",
    "price": [
     3,
     6
    ],
    "minutes": 10
   }
  ],
  "visits": [
   {
    "id": "mani",
    "name": "Маникюр с покрытием",
    "remind_days": 21
   },
   {
    "id": "ext",
    "name": "Наращивание",
    "remind_days": 21
   },
   {
    "id": "pedi",
    "name": "Педикюр",
    "remind_days": 30
   }
  ],
  "handoff": {
   "history_messages": 8,
   "human_keys": [
    "мастер",
    "администратор",
    "человек",
    "живой",
    "позвать",
    "жалоб",
    "переделать",
    "сломал",
    "отслоил",
    "аллерг",
    "больно",
    "воспал"
   ]
  },
  "ai": {
   "model": "claude-sonnet-5",
   "max_tokens": 400
  }
 },
 "faq": {
  "_note": "Ответы бота на частые вопросы. Тексты - демо, уточнить у студии.",
  "price_keys": [
   "сколько стоит",
   "сколько будет",
   "цена",
   "цены",
   "стоимост",
   "прайс",
   "почем"
  ],
  "photo_keys": [
   "такой",
   "такую",
   "такое",
   "как на фото",
   "дизайн",
   "рисунок",
   "хочу так"
  ],
  "greeting_keys": [
   " привет",
   " здравств",
   " добрый",
   " доброе",
   " hello",
   " hi "
  ],
  "items": [
   {
    "id": "address",
    "title": "📍 Адрес",
    "keys": [
     "адрес",
     "где вы",
     "где наход",
     "куда идти",
     "как добрат",
     "как пройти",
     "как доехать",
     "короля"
    ],
    "answer": "Минск, ул. Короля 88. Маршрут - по кнопке Яндекс.Карт ниже."
   },
   {
    "id": "wear",
    "title": "⏳ Сколько держится",
    "keys": [
     "держит",
     "носит",
     "сколько ход",
     "отрастает",
     "продержится",
     "как долго"
    ],
    "answer": "Гель-лак носится примерно 3-4 недели, дальше нужна коррекция. Напомним, когда подойдёт срок."
   },
   {
    "id": "booking",
    "title": "🗓 Как записаться",
    "keys": [
     "запис",
     "окно",
     "окошк",
     "свободн",
     "время",
     "когда можно"
    ],
    "answer": "Свободное время видно в онлайн-записи DIKIDI - выберите мастера и время."
   },
   {
    "id": "contacts",
    "title": "📞 Связаться",
    "keys": [
     "телефон",
     "номер",
     "позвонить",
     "вайбер",
     "viber",
     "whatsapp",
     "ватсап"
    ],
    "answer": "+375 29 889-33-14 - Telegram, Viber, WhatsApp."
   }
  ]
 }
};
