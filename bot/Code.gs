/**
 * Задача 2 — Telegram-бот → Google Таблица (лист «Задача 2»).
 *
 * Скрипт привязан к Google Таблице (Extensions → Apps Script) и опубликован
 * как веб-приложение (Deploy → New deployment → Web app).
 * Telegram присылает сюда updates через webhook; скрипт находит email в тексте
 * сообщения и добавляет строку на лист «Задача 2».
 *
 * Настройка (Project Settings → Script Properties):
 *   TELEGRAM_BOT_TOKEN  — токен бота от @BotFather
 *   WEBAPP_URL          — URL веб-приложения .../exec (без query-параметров)
 *   WEBHOOK_SECRET      — любая случайная строка для защиты webhook
 *   SPREADSHEET_ID      — нужен только для standalone-скрипта; для привязанного не требуется
 *
 * После настройки запустите функцию setupWebhook() один раз (Run).
 */

var CONFIG = {
  SHEET_NAME: 'Задача 2',
  HEADERS: [
    'Дата и время',
    'Email',
    'Ссылка на отправителя',
    'Username',
    'Имя',
    'Chat ID',
    'ID обновления',
    'ISO timestamp',
    'Исходное сообщение',
    'Источник'
  ],
  PROP_TOKEN: 'TELEGRAM_BOT_TOKEN',
  PROP_WEBAPP_URL: 'WEBAPP_URL',
  PROP_SECRET: 'WEBHOOK_SECRET',
  PROP_SPREADSHEET_ID: 'SPREADSHEET_ID'
};

/** Telegram webhook endpoint. */
function doPost(e) {
  try {
    var props = PropertiesService.getScriptProperties();
    var expectedSecret = props.getProperty(CONFIG.PROP_SECRET);
    if (expectedSecret && (!e || !e.parameter || e.parameter.secret !== expectedSecret)) {
      return text_('forbidden');
    }
    if (!e || !e.postData || !e.postData.contents) return text_('no body');

    var update = JSON.parse(e.postData.contents);
    var message = update.message || update.edited_message || update.channel_post;
    if (!message) return text_('ok');

    var chat = message.chat || {};
    var from = message.from || {};
    var chatId = chat.id;
    var text = String(message.text || message.caption || '');
    var email = extractEmail_(text);

    if (!email) {
      if (chatId) {
        sendMessage_(chatId, 'Пришлите, пожалуйста, любой email — например, name@example.com. Я сохраню его в лист «' + CONFIG.SHEET_NAME + '».');
      }
      return text_('ok');
    }

    var sheet = getOrCreateSheet_();
    var key = String(update.update_id != null ? update.update_id : (chatId + ':' + (message.message_id || '')));
    if (isDuplicate_(sheet, key)) return text_('ok');

    var now = new Date();
    var username = from.username ? '@' + from.username : '';
    var link = from.username ? 'https://t.me/' + from.username : (from.id ? 'tg://user?id=' + from.id : '');
    var fullName = [from.first_name, from.last_name].filter(Boolean).join(' ');

    sheet.appendRow([
      now,
      email,
      link,
      username,
      fullName,
      chatId != null ? String(chatId) : '',
      key,
      now.toISOString(),
      text.slice(0, 2000),
      'Telegram'
    ]);
    sheet.getRange(sheet.getLastRow(), 1).setNumberFormat('dd.MM.yyyy HH:mm:ss');

    sendMessage_(chatId, '✅ Email ' + email + ' сохранён в лист «' + CONFIG.SHEET_NAME + '».');
    return text_('ok');
  } catch (err) {
    console.error(err && err.stack ? err.stack : err);
    return text_('error');
  }
}

/** Health-check в браузере: открыть URL /exec?secret=... */
function doGet(e) {
  return text_('NovaSkill Telegram email bot is running.');
}

/** Находит первый email в тексте сообщения. */
function extractEmail_(text) {
  if (!text) return '';
  var m = String(text).match(/[A-Z0-9._%+'-]+@[A-Z0-9.-]+\.[A-Z]{2,}/i);
  return m ? m[0].replace(/[.,;:]+$/, '') : '';
}

/** Возвращает лист «Задача 2», создаёт его и шапку при необходимости. */
function getOrCreateSheet_() {
  var props = PropertiesService.getScriptProperties();
  var id = props.getProperty(CONFIG.PROP_SPREADSHEET_ID);
  var ss = id ? SpreadsheetApp.openById(id) : SpreadsheetApp.getActiveSpreadsheet();
  if (!ss) throw new Error('Нет таблицы: привяжите скрипт к Google Таблице или задайте SPREADSHEET_ID.');

  var sheet = ss.getSheetByName(CONFIG.SHEET_NAME);
  if (!sheet) sheet = ss.insertSheet(CONFIG.SHEET_NAME);

  if (sheet.getLastRow() === 0) {
    sheet.appendRow(CONFIG.HEADERS);
    var head = sheet.getRange(1, 1, 1, CONFIG.HEADERS.length);
    head.setFontWeight('bold').setBackground('#0B1220').setFontColor('#FFFFFF').setVerticalAlignment('middle');
    sheet.setFrozenRows(1);
    sheet.setRowHeight(1, 30);
    var widths = [165, 230, 190, 150, 180, 110, 130, 190, 320, 100];
    for (var i = 0; i < widths.length; i++) sheet.setColumnWidth(i + 1, widths[i]);
  }
  return sheet;
}

/** Защита от повторного добавления одного и того же update (retries Telegram). */
function isDuplicate_(sheet, key) {
  if (!key) return false;
  var last = sheet.getLastRow();
  if (last < 2) return false;
  var ids = sheet.getRange(2, 7, last - 1, 1).getValues();
  for (var i = 0; i < ids.length; i++) {
    if (String(ids[i][0]) === key) return true;
  }
  return false;
}

/** Отправляет ответ в чат Telegram. */
function sendMessage_(chatId, text) {
  var token = PropertiesService.getScriptProperties().getProperty(CONFIG.PROP_TOKEN);
  if (!token || !chatId) return;
  UrlFetchApp.fetch('https://api.telegram.org/bot' + token + '/sendMessage', {
    method: 'post',
    contentType: 'application/json',
    payload: JSON.stringify({ chat_id: chatId, text: text, disable_web_page_preview: true }),
    muteHttpExceptions: true
  });
}

/** Запустить один раз после заполнения Script Properties. */
function setupWebhook() {
  var props = PropertiesService.getScriptProperties();
  var token = props.getProperty(CONFIG.PROP_TOKEN);
  var webAppUrl = props.getProperty(CONFIG.PROP_WEBAPP_URL);
  var secret = props.getProperty(CONFIG.PROP_SECRET) || '';
  if (!token) throw new Error('Не задан TELEGRAM_BOT_TOKEN в Script Properties.');
  if (!webAppUrl) throw new Error('Не задан WEBAPP_URL в Script Properties.');

  var url = webAppUrl;
  if (secret) url += (url.indexOf('?') === -1 ? '?' : '&') + 'secret=' + encodeURIComponent(secret);

  var res = UrlFetchApp.fetch('https://api.telegram.org/bot' + token + '/setWebhook', {
    method: 'post',
    contentType: 'application/json',
    payload: JSON.stringify({ url: url, allowed_updates: ['message', 'edited_message', 'channel_post'] }),
    muteHttpExceptions: true
  });
  Logger.log(res.getContentText());
  return res.getContentText();
}

/** Диагностика: статус webhook и последняя ошибка доставки. */
function webhookInfo() {
  var token = PropertiesService.getScriptProperties().getProperty(CONFIG.PROP_TOKEN);
  if (!token) throw new Error('Не задан TELEGRAM_BOT_TOKEN в Script Properties.');
  var res = UrlFetchApp.fetch('https://api.telegram.org/bot' + token + '/getWebhookInfo', { muteHttpExceptions: true });
  Logger.log(res.getContentText());
  return res.getContentText();
}

function text_(msg) {
  return ContentService.createTextOutput(msg).setMimeType(ContentService.MimeType.TEXT);
}
