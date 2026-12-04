# Oskar: proposal, demos and the "How much is my design?" bot

A commercial proposal with live demos, made for Oskar, a nail studio in Minsk (88 Karalia St). Clients send design photos to Instagram Direct asking "how much will this be?" and the masters answer by hand between clients. The studio already takes online bookings in DIKIDI, so the bot never books by itself: every answer carries a "Записаться" button to their DIKIDI page. The demos are concepts made without the business's involvement.

Live: https://guzerchuk.site/demo/oskar/

| Path | What it is |
| --- | --- |
| `public/index.html` | Commercial proposal (КП): pains, offer, embedded demos, price, plan |
| `public/bot/` | Web emulator of the Telegram bot (client and master views): design photo -> price range and time, questionnaire without a photo, unsure photo -> master, "visit done" -> correction reminder with a "fast-forward 3 weeks" demo button. Works without a token |
| `public/insta/` | "How it looks in Instagram Direct": the same flow in a Direct-style chat. Data in `insta/brand.js` |
| `public/site/` | One-page site: price list, design calculator, gallery placeholders ("сюда - из Instagram") with a style filter, address, DIKIDI and bot buttons, "Демо-версия" badge |
| `public/shared/` | `engine.js` (the bot's price rules ported to JS) and `texts.js`, used by the emulators and the site |
| `public/data/data.js` | Generated from `bot/config.json` and `bot/faq.json` |
| `public/tokens.css` | Shared design tokens (porcelain + nude, red-lacquer accent, Prata + Onest) |
| `public/img/` | Stock photos from Wikimedia Commons, see `img/CREDITS.txt`. Not the studio's work |
| `bot/` | The real Telegram bot: Python 3.11+, aiogram 3, SQLite, Claude vision (optional), HTTP API on port 8821, pytest suite, Docker |
| `DEMO_SCRIPT.md` | 2-minute phone demo script and questions for the owner (Russian) |

## Where to change prices

Everything is in **`bot/config.json`** (all values are placeholders, marked "примерно"):

* `calc.base` - base manicure with gel polish: price range in BYN and minutes;
* `calc.length`, `calc.coating`, `calc.design` - add-ons; designs are priced per nail (`per_nail`, `minutes_per_nail`);
* `calc.confidence_min` - below this Claude confidence the photo goes to a master instead of an automatic price;
* `services` + `categories` - the price list shown in the bot and on the site;
* `visits[].remind_days` - when "Пора на коррекцию" is sent (21 days for manicure);
* `booking.url` - the DIKIDI link behind every "Записаться" button.

FAQ answers (address, how long the coating lasts, contacts) are in `bot/faq.json`. After editing either file run

```bash
cd bot && python -m oskar_bot.sync_public   # rewrites public/data/data.js and the price block in public/site/index.html
```

## Run the bot

```bash
cd bot
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
cp .env.example .env            # BOT_TOKEN from @BotFather, ADMIN_IDS, optional ANTHROPIC_API_KEY
.venv/bin/python -m oskar_bot.main --check   # dry run without a token
.venv/bin/python -m oskar_bot.main
.venv/bin/python -m pytest -q                # 30 tests, Telegram and Claude are faked
```

* Client sends a photo -> the bot downloads it and asks Claude (`claude-sonnet-5`, official `anthropic` SDK) to classify length, coating, design types and the number of nails. Claude only picks ids from `config.json`; the price is always computed by `engine.estimate`, so the model cannot quote its own price.
* No `ANTHROPIC_API_KEY` or an API error -> the same parameters are asked with 4 button questions.
* Not a manicure photo or low confidence -> "Передаю мастеру", every admin gets the photo with the bot's guess and buttons "Ответить", "Визит проведён".
* Admin presses "Визит проведён" -> the reminder is sent after `remind_days` (checked every minute).
* Demo commands (`DEMO_MODE=1`): `/demo_admin` (become a master), `/demo_remind` (get the reminder now), `/demo_reset`.

HTTP API (`127.0.0.1:8821`): `GET /api/health`, `POST /api/estimate` (JSON params), `POST /api/photo` (raw image body), `POST /api/answer` (`{"text": ...}`).

## Docker and deploy

```bash
cd bot
cp .env.example .env && nano .env
docker compose up -d --build     # SQLite in the oskar-state volume, port 8821 bound to localhost only
docker compose logs -f
```

The image runs `--check` at build time. Updating prices: edit `config.json`, `docker compose restart` (the file is mounted read-only). Without Docker use a systemd unit running `.venv/bin/python -m oskar_bot.main` from `bot/`.

The static pages deploy with `cd .. && ./deploy.sh oskar`. For a real launch copy `public/site/` with `tokens.css`, `img/`, `data/` and `shared/`, set `BOOKING_URL` and `BOT_URL` at the top of `site/index.html`, remove the "Демо-версия" badge, the demo bar and the `noindex` meta.

## Connecting Instagram Direct (Instagram Messaging API)

The demo only simulates Direct (`public/insta/`). To answer real Direct messages:

1. **Account.** Switch @oskar.nails to an Instagram **Business** (or Creator) account and link it to a Facebook Page owned by the studio. In the Instagram app enable *Settings -> Messages -> Allow access to messages* for connected tools.
2. **Meta app.** At developers.facebook.com create an app (type Business), add the **Instagram** product (Instagram API with Instagram Login, or the Messenger API for Instagram via the Page), and add the studio's account as a tester while in development.
3. **Permissions.** `instagram_business_basic` and `instagram_business_manage_messages` (Instagram Login), or `instagram_basic`, `instagram_manage_messages`, `pages_manage_metadata`, `pages_messaging` (Facebook Login). For use beyond testers, submit them for **App Review** with a screencast of the flow and complete Business Verification.
4. **Webhook.** Add an HTTPS endpoint, e.g. `https://<domain>/ig/webhook`: answer the `GET` verification (`hub.mode`, `hub.verify_token`, return `hub.challenge`), check `X-Hub-Signature-256` with the app secret on every `POST`, subscribe the account to the `messages` field.
5. **Handler.** For an incoming message with an image attachment, download `attachments[0].payload.url`, `POST` the bytes to `http://127.0.0.1:8821/api/photo`, and send the returned `text` back with `POST /{ig-user-id}/messages` (Graph API), plus a button template / link to DIKIDI. Text messages go to `/api/answer`. `kind: "handoff"` -> leave the thread for a master and notify them in Telegram.
6. **Rules.** Replies are allowed within 24 hours after the client's last message; outside that window (e.g. the 3-week correction reminder) Instagram requires the `HUMAN_AGENT` tag or a message the client initiated, so the reminder stays in Telegram/Viber. Respect rate limits and keep a "talk to a person" path.

Author: Dmitry Guzerchuk, [guzerchuk.site](https://guzerchuk.site), [@guzerchuk](https://t.me/guzerchuk)
