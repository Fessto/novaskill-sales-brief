# Задача 2 — Telegram-бот, пишущий email в Google Таблицу

Бот создаётся в Telegram через [@BotFather](https://t.me/BotFather) с именем, начинающимся на **iloyou** (например, `iloyou_novaskill_bot`). Когда пользователь отправляет боту любое сообщение с email, Apps Script находит адрес, добавляет строку на лист **«Задача 2»** той же Google Таблицы и отвечает подтверждением в чат.

## 1. Создать бота

1. Открыть Telegram → **@BotFather** → `/newbot`.
2. Имя: например, `iloyou novaskill`.
3. Username: например, `iloyou_novaskill_bot` (обязательно начинается с `iloyou`, заканчивается на `bot`; если занят — добавить цифры/буквы).
4. Скопировать токен вида `123456789:AA...`.

## 2. Подключить скрипт к Google Таблице

1. Открыть Google Таблицу с листами «Задание №1» и «Задача 2».
2. **Расширения → Apps Script**.
3. Удалить шаблон `myFunction` и вставить содержимое [`Code.gs`](Code.gs), сохранить (Ctrl+S).
4. Слева **Project Settings (⚙)** → **Script Properties** → добавить свойства:

   | Свойство | Значение |
   |---|---|
   | `TELEGRAM_BOT_TOKEN` | токен от BotFather |
   | `WEBHOOK_SECRET` | любая случайная строка (например, `novaskill-2026`) |
   | `WEBAPP_URL` | появится после шага 3 (URL вида `https://script.google.com/macros/s/.../exec`) |

5. Если скрипт создан не из таблицы (**Extensions → Apps Script**), а отдельно, добавить ещё `SPREADSHEET_ID` — ID таблицы из её URL.

## 3. Опубликовать веб-приложение

1. **Deploy → New deployment → ⚙ → Web app**.
2. Description: `NovaSkill email bot`.
3. **Execute as:** `Me`.
4. **Who has access:** `Anyone` (именно «Anyone», иначе Telegram не сможет доставлять сообщения).
5. **Deploy** → пройти авторизацию (Google может показать «Advanced → Go to project (unsafe)» — это нормально для личного скрипта).
6. Скопировать **Web app URL** (`.../exec`) и вставить его в свойство `WEBAPP_URL`.

## 4. Установить webhook

В редакторе Apps Script выбрать функцию `setupWebhook` и нажать **Run**. В логе будет ответ Telegram, например:

```json
{"ok":true,"result":true,"description":"Webhook was set"}
```

Проверка: запустить `webhookInfo` — должно быть `"url": "https://script.google.com/macros/s/.../exec?secret=..."`, `"pending_update_count": 0`.

Альтернатива без Apps Script — вручную из терминала:

```bash
curl "https://api.telegram.org/bot<TOKEN>/setWebhook?url=<WEBAPP_URL>%3Fsecret%3D<WEBHOOK_SECRET>"
curl "https://api.telegram.org/bot<TOKEN>/getWebhookInfo"
```

## 5. Проверить

1. Открыть бота в Telegram: `https://t.me/iloyou_novaskill_bot` → **Start**.
2. Отправить сообщение с email, например: `Иван, ivan.petrov@example.com`.
3. Бот ответит: «✅ Email ivan.petrov@example.com сохранён в лист «Задача 2»».
4. В Google Таблице на листе **«Задача 2»** появится строка: дата/время, email, ссылка на отправителя, username, имя, chat_id, ID обновления, ISO-время, исходный текст, источник.

Повторные доставки одного и того же обновления Telegram игнорируются (проверка по ID обновления). Если в сообщении нет email, бот подскажет, что прислать.

## Проверка webhook вручную (без Telegram)

```bash
curl -X POST "<WEBAPP_URL>?secret=<WEBHOOK_SECRET>" \
  -H "Content-Type: application/json" \
  -d '{"update_id":900001,"message":{"message_id":1,"from":{"id":1,"username":"tester","first_name":"Test"},"chat":{"id":1,"type":"private"},"date":0,"text":"test@example.com"}}'
```

В таблице появится тестовая строка — после проверки её можно удалить.

## Как это работает

- `doPost(e)` — принимает POST от Telegram, проверяет `secret` в query-параметре, разбирает `update.message`.
- `extractEmail_(text)` — ищет email регулярным выражением `[A-Z0-9._%+'-]+@[A-Z0-9.-]+\.[A-Z]{2,}`.
- `getOrCreateSheet_()` — открывает лист **«Задача 2»** (или создаёт его с оформленной шапкой).
- `isDuplicate_(sheet, key)` — не даёт добавить одно обновление дважды.
- `sendMessage_(chatId, text)` — ответ пользователю через `sendMessage` Bot API.
- `setupWebhook()` / `webhookInfo()` — установка и диагностика webhook.

Токен бота хранится только в Script Properties Google-аккаунта и не попадает в репозиторий.
