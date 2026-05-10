"""Telegram bot — input topic, tap-tap pilih combo, generate 6 slide carousel.

Stack: python-telegram-bot v13 (synchronous), threaded generation.
Flow: /start -> kirim topik -> pilih combo (3 rekomendasi + custom) ->
  (kalau custom) pilih theme -> layout -> voice -> generate -> kirim album.
"""
from __future__ import annotations

import json
import logging
import os
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

import requests
import telegram
from dotenv import load_dotenv
from telegram import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    InputMediaPhoto,
    Update,
    ParseMode,
)
from telegram.ext import (
    CallbackContext,
    CallbackQueryHandler,
    CommandHandler,
    ConversationHandler,
    Filters,
    MessageHandler,
    Updater,
)

from advisor import recommend
from kie import create_image_task, poll_task, generate_image_with_retry
from layouts import LAYOUTS, LAYOUT_KEYS, MIN_SLIDES, MAX_SLIDES, DEFAULT_SLIDES, resolve_layout
from planner import generate_plan
from slides import build_slide_prompts
from themes import THEMES, THEME_KEYS, resolve_theme
from voices import VOICES, VOICE_KEYS, resolve_voice

# ---------- Setup ----------
load_dotenv(Path(__file__).parent / '.env')
logging.basicConfig(
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    level=logging.INFO,
)
logger = logging.getLogger('carousel-bot')
ROOT = Path(__file__).parent
OUT_DIR = ROOT / 'output'
OUT_DIR.mkdir(exist_ok=True)

# Conversation states
(
    TOPIC, CHOICE, ASK_TOPIC_FOR_CUSTOM,
    CUSTOM_THEME, CUSTOM_LAYOUT, CUSTOM_VOICE,
    PICK_COUNT, PLAN_VIEW, SLIDE_VIEW, AWAIT_TITLE, AWAIT_BODY,
) = range(11)


# ---------- Keyboard builders ----------
def kb_recs(recs):
    rows = []
    for i, r in enumerate(recs):
        t = THEMES[r['theme']]['label']
        l = LAYOUTS[r['layout']]['label']
        v = VOICES[r['voice']]['label']
        label = f"{i + 1}. {t} × {l} × {v}"
        if len(label) > 60:
            label = label[:57] + '...'
        rows.append([InlineKeyboardButton(label, callback_data=f'r:{i}')])
    # Big separator + custom button on its own row, super clear label
    rows.append([InlineKeyboardButton('━━━━━━━━━━━━━━━', callback_data='noop')])
    rows.append([InlineKeyboardButton('🎛  CUSTOM — pilih theme/layout/voice manual',
                                      callback_data='r:custom')])
    rows.append([InlineKeyboardButton('✖ Batal', callback_data='cancel')])
    return InlineKeyboardMarkup(rows)


def kb_grid(registry, keys, prefix, cols=3):
    """Numbered grid keyboard for 12 presets (3 cols × 4 rows by default)."""
    buttons = [
        InlineKeyboardButton(f'{i + 1}. {registry[k]["label"]}', callback_data=f'{prefix}:{k}')
        for i, k in enumerate(keys)
    ]
    rows = [buttons[i:i + cols] for i in range(0, len(buttons), cols)]
    rows.append([InlineKeyboardButton('✖ Batal', callback_data='cancel')])
    return InlineKeyboardMarkup(rows)


def kb_count(default=DEFAULT_SLIDES):
    """Count picker: MIN_SLIDES..MAX_SLIDES. Marks default with ⭐."""
    counts = list(range(MIN_SLIDES, MAX_SLIDES + 1))  # 3..10
    buttons = [
        InlineKeyboardButton(f'⭐ {n}' if n == default else str(n), callback_data=f'n:{n}')
        for n in counts
    ]
    # 4 cols × 2 rows fits 8 (3..10)
    rows = [buttons[i:i + 4] for i in range(0, len(buttons), 4)]
    rows.append([InlineKeyboardButton('✖ Batal', callback_data='cancel')])
    return InlineKeyboardMarkup(rows)


def picker_body(header, registry, keys, current=None):
    """Build the message body listing all 12 options with description.

    `current` = dict of already-picked values to show as a header summary.
    """
    lines = []
    if current:
        if 'theme' in current:
            lines.append(f"🎨 Theme: *{THEMES[current['theme']]['label']}*")
        if 'layout' in current:
            lines.append(f"📐 Layout: *{LAYOUTS[current['layout']]['label']}*")
        if 'voice' in current:
            lines.append(f"🗣 Voice: *{VOICES[current['voice']]['label']}*")
        if lines:
            lines.append('')
    lines.append(header)
    lines.append('')
    for i, k in enumerate(keys):
        item = registry[k]
        # Description hint: prefer mood (theme), composition snippet (layout), tone (voice).
        # All have 'suitable'.
        hint = item.get('mood') or item.get('tone') or ''
        # First clause only, kept short
        hint = hint.split(',')[0].strip() if hint else ''
        suitable = item.get('suitable', '')
        if len(suitable) > 48:
            suitable = suitable[:45] + '…'
        lines.append(f"`{i + 1:>2}.` *{item['label']}* — _{hint}_")
        if suitable:
            lines.append(f"      cocok: {suitable}")
    lines.append('')
    lines.append('_Tap nomor di bawah:_')
    return '\n'.join(lines)


# ---------- Handlers ----------
def cmd_start(update: Update, context: CallbackContext):
    context.user_data.clear()
    update.message.reply_text(
        '🎨 *Carousel Generator*\n\n'
        'Kirim topik carousel kamu (free text), bot bakal kasih 3 rekomendasi combo terbaik.\n\n'
        'Contoh:\n'
        '• "Resep ayam geprek viral"\n'
        '• "Tips investasi reksadana pemula"\n'
        '• "Promo skincare flash sale 50%"\n\n'
        '_Atau ketik_ /custom _buat skip rekomendasi & pilih theme/layout/voice manual._',
        parse_mode=ParseMode.MARKDOWN,
    )
    return TOPIC


def cmd_custom(update: Update, context: CallbackContext):
    """Direct entry to custom flow — skip advisor entirely."""
    context.user_data.clear()
    context.user_data['custom_mode'] = True
    update.message.reply_text(
        '🎛 *Custom Mode*\n\n'
        'Kirim topik carousel kamu dulu. Setelah itu kamu bakal pilih sendiri:\n'
        '1️⃣ Theme (12 opsi)\n'
        '2️⃣ Layout (12 opsi)\n'
        '3️⃣ Voice (12 opsi)\n\n'
        '_Tanpa rekomendasi, full kontrol._',
        parse_mode=ParseMode.MARKDOWN,
    )
    return ASK_TOPIC_FOR_CUSTOM


def on_topic_for_custom(update: Update, context: CallbackContext):
    topic = (update.message.text or '').strip()
    if not topic:
        update.message.reply_text('Topik kosong. Kirim teks lagi.')
        return ASK_TOPIC_FOR_CUSTOM
    if len(topic) > 200:
        update.message.reply_text('Topik kepanjangan (max 200 char).')
        return ASK_TOPIC_FOR_CUSTOM

    context.user_data['topic'] = topic
    update.message.reply_text(
        picker_body('🎨 *Pilih TEMA visual* — palette + font + mood:',
                    THEMES, THEME_KEYS, current={}),
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=kb_grid(THEMES, THEME_KEYS, 't'),
    )
    return CUSTOM_THEME


def cmd_cancel(update: Update, context: CallbackContext):
    context.user_data.clear()
    if update.message:
        update.message.reply_text('Dibatalkan. Ketik /start untuk mulai lagi.')
    elif update.callback_query:
        update.callback_query.answer()
        update.callback_query.edit_message_text('Dibatalkan. Ketik /start untuk mulai lagi.')
    return ConversationHandler.END


def on_topic(update: Update, context: CallbackContext):
    topic = (update.message.text or '').strip()
    if not topic:
        update.message.reply_text('Topik kosong. Kirim teks lagi.')
        return TOPIC
    if len(topic) > 200:
        update.message.reply_text('Topik kepanjangan (max 200 char). Pendek aja.')
        return TOPIC

    context.user_data['topic'] = topic
    loading = update.message.reply_text('🤖 Lagi cari kombinasi terbaik…')

    try:
        recs = recommend(topic)
    except Exception as e:
        logger.exception('recommend failed')
        loading.edit_text(f'Gagal nyari rekomendasi: {e}')
        return ConversationHandler.END

    context.user_data['recs'] = recs
    src_tag = '🤖 AI' if recs[0].get('source') == 'ai' else '⚙ heuristic'
    body = f'*Topik:* {topic}\n*Rekomendasi:* {src_tag}\n\n'
    for i, r in enumerate(recs):
        t = THEMES[r['theme']]
        l = LAYOUTS[r['layout']]
        v = VOICES[r['voice']]
        body += (
            f"*{i + 1}.* {t['label']} × {l['label']} × {v['label']}\n"
            f"   _{r['why']}_\n\n"
        )
    body += '👇 Tap nomor 1/2/3 atau tap *🎛 CUSTOM* di bawah buat pilih manual.'

    loading.edit_text(body, parse_mode=ParseMode.MARKDOWN, reply_markup=kb_recs(recs))
    return CHOICE


def on_choice(update: Update, context: CallbackContext):
    q = update.callback_query
    q.answer()
    data = q.data

    if data == 'cancel':
        return cmd_cancel(update, context)
    if data == 'noop':
        return CHOICE

    if data == 'r:custom':
        q.edit_message_text(
            picker_body('🎨 *Pilih TEMA visual* — palette + font + mood:',
                        THEMES, THEME_KEYS, current={}),
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=kb_grid(THEMES, THEME_KEYS, 't'),
        )
        return CUSTOM_THEME

    m = re.match(r'^r:(\d+)$', data)
    if m:
        idx = int(m.group(1))
        recs = context.user_data.get('recs') or []
        if 0 <= idx < len(recs):
            r = recs[idx]
            context.user_data['theme'] = r['theme']
            context.user_data['layout'] = r['layout']
            context.user_data['voice'] = r['voice']
            return enter_pick_count(update, context, q)

    q.edit_message_text('Pilihan invalid. /start lagi.')
    return ConversationHandler.END


def on_custom_theme(update: Update, context: CallbackContext):
    q = update.callback_query
    q.answer()
    if q.data == 'cancel':
        return cmd_cancel(update, context)
    if q.data == 'noop':
        return CUSTOM_THEME
    m = re.match(r'^t:(.+)$', q.data)
    if not m or m.group(1) not in THEMES:
        q.edit_message_text('Theme invalid. /start lagi.')
        return ConversationHandler.END
    context.user_data['theme'] = m.group(1)
    q.edit_message_text(
        picker_body('📐 *Pilih LAYOUT* — struktur + komposisi:',
                    LAYOUTS, LAYOUT_KEYS, current={'theme': m.group(1)}),
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=kb_grid(LAYOUTS, LAYOUT_KEYS, 'l'),
    )
    return CUSTOM_LAYOUT


def on_custom_layout(update: Update, context: CallbackContext):
    q = update.callback_query
    q.answer()
    if q.data == 'cancel':
        return cmd_cancel(update, context)
    if q.data == 'noop':
        return CUSTOM_LAYOUT
    m = re.match(r'^l:(.+)$', q.data)
    if not m or m.group(1) not in LAYOUTS:
        q.edit_message_text('Layout invalid. /start lagi.')
        return ConversationHandler.END
    context.user_data['layout'] = m.group(1)
    q.edit_message_text(
        picker_body('🗣 *Pilih VOICE* — gaya bahasa konten:',
                    VOICES, VOICE_KEYS,
                    current={'theme': context.user_data['theme'], 'layout': m.group(1)}),
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=kb_grid(VOICES, VOICE_KEYS, 'v'),
    )
    return CUSTOM_VOICE


def on_custom_voice(update: Update, context: CallbackContext):
    q = update.callback_query
    q.answer()
    if q.data == 'cancel':
        return cmd_cancel(update, context)
    if q.data == 'noop':
        return CUSTOM_VOICE
    m = re.match(r'^v:(.+)$', q.data)
    if not m or m.group(1) not in VOICES:
        q.edit_message_text('Voice invalid. /start lagi.')
        return ConversationHandler.END
    context.user_data['voice'] = m.group(1)
    return enter_pick_count(update, context, q)


# ---------- Count picker ----------
def enter_pick_count(update, context, q):
    topic = context.user_data['topic']
    theme = THEMES[context.user_data['theme']]['label']
    layout = LAYOUTS[context.user_data['layout']]['label']
    voice = VOICES[context.user_data['voice']]['label']
    q.edit_message_text(
        f'🔢 *Berapa slide?*\n\n'
        f'📌 *Topik:* {topic}\n'
        f'🎨 {theme} · 📐 {layout} · 🗣 {voice}\n\n'
        f'_Pilih jumlah slide ({MIN_SLIDES}–{MAX_SLIDES}). Default {DEFAULT_SLIDES}._',
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=kb_count(default=DEFAULT_SLIDES),
    )
    return PICK_COUNT


def on_pick_count(update, context):
    q = update.callback_query
    q.answer()
    if q.data == 'cancel':
        return cmd_cancel(update, context)
    if q.data == 'noop':
        return PICK_COUNT
    m = re.match(r'^n:(\d+)$', q.data)
    if not m:
        q.edit_message_text('Pilihan invalid. /start lagi.')
        return ConversationHandler.END
    n = int(m.group(1))
    if n < MIN_SLIDES or n > MAX_SLIDES:
        q.edit_message_text(f'Jumlah slide harus {MIN_SLIDES}–{MAX_SLIDES}.')
        return ConversationHandler.END
    context.user_data['n_slides'] = n
    return enter_plan_view(update, context, q)


# ---------- Plan view + edit flow ----------
def _plan_summary(topic, theme_key, layout_key, voice_key, plan, source):
    src = '🤖 AI' if source == 'ai' else '📝 template'
    n = len(plan)
    head = (
        f'📋 *Plan untuk:* {topic}\n'
        f"🎨 {THEMES[theme_key]['label']} · 📐 {LAYOUTS[layout_key]['label']} · 🗣 {VOICES[voice_key]['label']}\n"
        f'🔢 {n} slide · _Plan source:_ {src}\n'
        '━━━━━━━━━━━━━━━\n\n'
    )
    body = ''
    for i, s in enumerate(plan):
        title = s.get('title', '').strip() or '_(kosong)_'
        bd = s.get('body', '').strip() or '_(kosong)_'
        # Escape underscores/asterisks lightly for markdown safety
        title_md = title.replace('*', '∗').replace('_', '\\_')
        body_md = bd.replace('*', '∗').replace('_', '\\_')
        body += (
            f'*Slide {i + 1}*\n'
            f'  *T:* {title_md}\n'
            f'  *B:* {body_md}\n\n'
        )
    foot = '_Tap nomor slide buat edit, atau ✅ GENERATE kalau udah oke._'
    return head + body + foot


def kb_plan_view(n):
    """Dynamic plan-view keyboard with N slide buttons (3 cols)."""
    slide_btns = [
        InlineKeyboardButton(f'✏ Slide {i + 1}', callback_data=f's:{i}')
        for i in range(n)
    ]
    rows = [slide_btns[i:i + 3] for i in range(0, n, 3)]
    rows.append([InlineKeyboardButton('━━━━━━━━━━━━━━━', callback_data='noop')])
    rows.append([InlineKeyboardButton(f'✅  GENERATE {n} GAMBAR', callback_data='gen')])
    rows.append([InlineKeyboardButton('🔄 Regenerate plan', callback_data='replan')])
    rows.append([InlineKeyboardButton('✖ Batal', callback_data='cancel')])
    return InlineKeyboardMarkup(rows)


def kb_slide_view(idx):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton('✏ Edit Title', callback_data=f'e:{idx}:t'),
         InlineKeyboardButton('✏ Edit Body', callback_data=f'e:{idx}:b')],
        [InlineKeyboardButton('◀ Back ke plan', callback_data='back')],
        [InlineKeyboardButton('✖ Batal', callback_data='cancel')],
    ])


def enter_plan_view(update, context, q):
    """Generate plan (LLM or template), then show plan view."""
    topic = context.user_data['topic']
    theme = resolve_theme(context.user_data['theme'])
    layout = resolve_layout(context.user_data['layout'])
    voice = resolve_voice(context.user_data['voice'])
    n = context.user_data.get('n_slides', DEFAULT_SLIDES)

    q.edit_message_text(
        f'📝 *Bikin plan teks {n} slide…*\n\n'
        f'📌 {topic}\n'
        f"🎨 {theme['label']} · 📐 {layout['label']} · 🗣 {voice['label']}\n\n"
        f'_Tunggu sebentar…_',
        parse_mode=ParseMode.MARKDOWN,
    )

    try:
        result = generate_plan(topic, theme, layout, voice, n=n)
    except Exception as e:
        logger.exception('plan failed')
        q.edit_message_text(f'Gagal generate plan: {e}\n\n/start lagi.')
        return ConversationHandler.END

    context.user_data['plan'] = result['plan']
    context.user_data['plan_source'] = result['source']

    summary = _plan_summary(
        topic, context.user_data['theme'], context.user_data['layout'],
        context.user_data['voice'], result['plan'], result['source'],
    )
    q.edit_message_text(summary, parse_mode=ParseMode.MARKDOWN, reply_markup=kb_plan_view(len(result['plan'])))
    return PLAN_VIEW


def on_plan_view(update, context):
    q = update.callback_query
    q.answer()
    data = q.data

    if data == 'cancel':
        return cmd_cancel(update, context)
    if data == 'noop':
        return PLAN_VIEW
    if data == 'gen':
        return start_generation(update, context, q)
    if data == 'replan':
        return enter_plan_view(update, context, q)

    m = re.match(r'^s:(\d+)$', data)
    if m:
        idx = int(m.group(1))
        if 0 <= idx < 6:
            context.user_data['edit_idx'] = idx
            return _show_slide_view(q, context, idx)

    q.edit_message_text('Pilihan invalid. /start lagi.')
    return ConversationHandler.END


def _show_slide_view(q, context, idx):
    plan = context.user_data['plan']
    s = plan[idx]
    title = (s.get('title', '') or '_(kosong)_').replace('*', '∗').replace('_', '\\_')
    body = (s.get('body', '') or '_(kosong)_').replace('*', '∗').replace('_', '\\_')
    txt = (
        f'*Slide {idx + 1}*\n\n'
        f'*Title:*\n{title}\n\n'
        f'*Body:*\n{body}\n\n'
        f'_Pilih mau edit yang mana:_'
    )
    q.edit_message_text(txt, parse_mode=ParseMode.MARKDOWN, reply_markup=kb_slide_view(idx))
    return SLIDE_VIEW


def on_slide_view(update, context):
    q = update.callback_query
    q.answer()
    data = q.data

    if data == 'cancel':
        return cmd_cancel(update, context)
    if data == 'back':
        # Back to plan view
        plan = context.user_data['plan']
        summary = _plan_summary(
            context.user_data['topic'], context.user_data['theme'],
            context.user_data['layout'], context.user_data['voice'],
            plan, context.user_data.get('plan_source', 'template'),
        )
        q.edit_message_text(summary, parse_mode=ParseMode.MARKDOWN, reply_markup=kb_plan_view(len(plan)))
        return PLAN_VIEW

    m = re.match(r'^e:(\d+):(t|b)$', data)
    if m:
        idx = int(m.group(1))
        kind = m.group(2)
        context.user_data['edit_idx'] = idx
        context.user_data['edit_kind'] = kind
        cur = context.user_data['plan'][idx].get('title' if kind == 't' else 'body', '') or '_(kosong)_'
        cur_md = cur.replace('*', '∗').replace('_', '\\_')
        kind_label = 'TITLE' if kind == 't' else 'BODY'
        q.edit_message_text(
            f'✏ *Edit {kind_label} — Slide {idx + 1}*\n\n'
            f'*Sekarang:*\n{cur_md}\n\n'
            f'_Kirim teks baru sebagai pesan biasa. Atau ketik_ /skip _untuk batal edit ini._',
            parse_mode=ParseMode.MARKDOWN,
        )
        return AWAIT_TITLE if kind == 't' else AWAIT_BODY

    q.edit_message_text('Pilihan invalid. /start lagi.')
    return ConversationHandler.END


def on_edit_title_input(update, context):
    return _on_edit_input(update, context, kind='t')


def on_edit_body_input(update, context):
    return _on_edit_input(update, context, kind='b')


def _on_edit_input(update, context, kind):
    text = (update.message.text or '').strip()
    if not text:
        update.message.reply_text('Teks kosong. Kirim ulang atau /skip.')
        return AWAIT_TITLE if kind == 't' else AWAIT_BODY
    max_len = 120 if kind == 't' else 240
    if len(text) > max_len:
        update.message.reply_text(f'Kepanjangan (max {max_len} char). Pendekin dulu.')
        return AWAIT_TITLE if kind == 't' else AWAIT_BODY

    idx = context.user_data['edit_idx']
    field = 'title' if kind == 't' else 'body'
    context.user_data['plan'][idx][field] = text

    # Confirm + return to plan view
    update.message.reply_text(f'✓ Slide {idx + 1} {field} updated.')
    plan = context.user_data['plan']
    summary = _plan_summary(
        context.user_data['topic'], context.user_data['theme'],
        context.user_data['layout'], context.user_data['voice'],
        plan, context.user_data.get('plan_source', 'template'),
    )
    update.message.reply_text(summary, parse_mode=ParseMode.MARKDOWN, reply_markup=kb_plan_view(len(plan)))
    return PLAN_VIEW


def cmd_skip(update, context):
    """Skip current edit, return to plan view."""
    plan = context.user_data['plan']
    summary = _plan_summary(
        context.user_data['topic'], context.user_data['theme'],
        context.user_data['layout'], context.user_data['voice'],
        plan, context.user_data.get('plan_source', 'template'),
    )
    update.message.reply_text(summary, parse_mode=ParseMode.MARKDOWN, reply_markup=kb_plan_view(len(plan)))
    return PLAN_VIEW


# ---------- Generation pipeline ----------
def start_generation(update: Update, context: CallbackContext, q):
    topic = context.user_data['topic']
    theme = context.user_data['theme']
    layout = context.user_data['layout']
    voice = context.user_data['voice']
    plan = context.user_data.get('plan')
    n = len(plan) if plan else context.user_data.get('n_slides', DEFAULT_SLIDES)

    progress = q.edit_message_text(
        f'⚙ *Generating {n} slide…*\n\n'
        f'📌 *Topik:* {topic}\n'
        f"🎨 Theme: {THEMES[theme]['label']}\n"
        f"📐 Layout: {LAYOUTS[layout]['label']}\n"
        f"🗣 Voice: {VOICES[voice]['label']}\n\n"
        f'_status: 0/{n} done — biasanya 1–3 menit_',
        parse_mode=ParseMode.MARKDOWN,
    )

    chat_id = q.message.chat_id
    msg_id = progress.message_id
    bot = context.bot

    th = threading.Thread(
        target=_run_generation,
        args=(bot, chat_id, msg_id, topic, theme, layout, voice, plan, n),
        daemon=True,
    )
    th.start()
    return ConversationHandler.END


def _edit_progress(bot, chat_id, msg_id, topic, theme, layout, voice, done, total, extra='', retrying=0):
    try:
        retry_line = f'\n_↻ {retrying} slide lagi retry…_' if retrying else ''
        bot.edit_message_text(
            chat_id=chat_id,
            message_id=msg_id,
            text=(
                f'⚙ *Generating {total} slide…*\n\n'
                f'📌 *Topik:* {topic}\n'
                f"🎨 Theme: {THEMES[theme]['label']}\n"
                f"📐 Layout: {LAYOUTS[layout]['label']}\n"
                f"🗣 Voice: {VOICES[voice]['label']}\n\n"
                f'_status: {done}/{total} done {extra}_'
                f'{retry_line}'
            ),
            parse_mode=ParseMode.MARKDOWN,
        )
    except Exception as e:
        logger.warning('edit progress failed: %s', e)


def _open_media(file_path, caption):
    """Build InputMediaPhoto from a LOCAL file (not URL).

    Sending bytes/file means Telegram doesn't have to fetch from external CDN
    — much more reliable than sending kie.ai URLs through Telegram.
    """
    with open(file_path, 'rb') as f:
        data = f.read()
    return InputMediaPhoto(media=data, caption=caption)


def _send_media_group_chunked(bot, chat_id, file_paths, caption, timeout=120):
    """Send local files as media groups. Retries once on TimedOut, then
    falls back to one-by-one sendPhoto. Telegram caps at 10 photos per group."""
    chunks = [file_paths[i:i + 10] for i in range(0, len(file_paths), 10)]
    for ci, chunk in enumerate(chunks):
        sent = False
        for attempt in range(2):
            try:
                media = [
                    _open_media(fp, caption if (ci == 0 and i == 0) else None)
                    for i, fp in enumerate(chunk)
                ]
                bot.send_media_group(chat_id=chat_id, media=media, timeout=timeout)
                sent = True
                break
            except telegram.error.TimedOut as e:
                logger.warning('send_media_group attempt %d timed out: %s', attempt + 1, e)
                time.sleep(3)
            except Exception as e:
                logger.warning('send_media_group attempt %d error: %s', attempt + 1, e)
                time.sleep(3)
        if sent:
            continue
        # Fallback: send one by one
        logger.info('falling back to single sendPhoto for chunk %d', ci)
        for i, fp in enumerate(chunk):
            cap = caption if (ci == 0 and i == 0) else None
            for attempt in range(2):
                try:
                    with open(fp, 'rb') as f:
                        bot.send_photo(chat_id=chat_id, photo=f.read(),
                                       caption=cap, timeout=timeout)
                    break
                except Exception as ie:
                    logger.warning('send_photo slide %d attempt %d failed: %s',
                                   i + 1, attempt + 1, ie)
                    time.sleep(2)


def _safe_edit(bot, chat_id, msg_id, text, parse_mode=ParseMode.MARKDOWN):
    """Edit message but never raise — best effort."""
    try:
        bot.edit_message_text(chat_id=chat_id, message_id=msg_id,
                              text=text, parse_mode=parse_mode, timeout=30)
        return True
    except Exception as e:
        logger.warning('edit_message_text failed: %s', e)
        return False


def _safe_send_text(bot, chat_id, text, parse_mode=ParseMode.MARKDOWN):
    try:
        bot.send_message(chat_id=chat_id, text=text, parse_mode=parse_mode,
                         timeout=30, disable_web_page_preview=True)
        return True
    except Exception as e:
        logger.warning('send_message failed: %s', e)
        return False


def _run_generation(bot, chat_id, msg_id, topic, theme_key, layout_key, voice_key, plan=None, n=None):
    try:
        theme = resolve_theme(theme_key)
        layout = resolve_layout(layout_key)
        voice = resolve_voice(voice_key)
        prompts = build_slide_prompts(topic, theme, layout, voice, plan=plan, total=n)
        total = len(prompts)

        # save run dir (prompts.json written later with full metadata)
        stamp = datetime.now().strftime('%Y-%m-%dT%H-%M-%S')
        slug = re.sub(r'\W+', '-', topic[:40]).strip('-')
        run_dir = OUT_DIR / f'{stamp}_{theme_key}_{layout_key}_{voice_key}_n{total}_{slug}'
        run_dir.mkdir(parents=True, exist_ok=True)

        aspect = os.environ.get('ASPECT_RATIO', '3:4')
        resolution = os.environ.get('RESOLUTION', '2K')
        urls = [None] * total
        errors = [None] * total
        attempts_per_slide = [0] * total
        done_count = [0]
        retry_count = [0]
        lock = threading.Lock()

        def gen_one(idx):
            def on_retry(attempt, err):
                with lock:
                    retry_count[0] += 1
                    logger.info('slide %d retry %d after error: %s', idx + 1, attempt, err)
                    _edit_progress(bot, chat_id, msg_id, topic, theme_key, layout_key, voice_key,
                                   done_count[0], total, retrying=retry_count[0])
            try:
                result = generate_image_with_retry(prompts[idx], aspect, resolution,
                                                   max_retries=3, on_retry=on_retry)
                with lock:
                    # decrement retry count when this slide finally settles
                    if attempts_per_slide[idx] == 0 and result['attempts'] > 1:
                        retry_count[0] = max(0, retry_count[0] - (result['attempts'] - 1))
                return idx, result['url'], None, result['attempts']
            except Exception as e:
                with lock:
                    retry_count[0] = max(0, retry_count[0] - 2)  # roll back retry counter
                return idx, None, str(e), 3

        # Submit `total` tasks in parallel (cap workers to avoid overloading kie.ai)
        with ThreadPoolExecutor(max_workers=min(total, 6)) as ex:
            futures = [ex.submit(gen_one, i) for i in range(total)]
            for fut in as_completed(futures):
                idx, url, err, attempts = fut.result()
                attempts_per_slide[idx] = attempts
                if url:
                    urls[idx] = url
                else:
                    errors[idx] = err
                with lock:
                    done_count[0] += 1
                    _edit_progress(bot, chat_id, msg_id, topic, theme_key, layout_key, voice_key,
                                   done_count[0], total, retrying=retry_count[0])

        # Tally
        success_idx = [i for i, u in enumerate(urls) if u]
        failed_idx = [i for i, u in enumerate(urls) if u is None]
        total_retries = sum(max(0, a - 1) for a in attempts_per_slide)
        logger.info('generation complete: %d/%d success, %d retries used',
                    len(success_idx), total, total_retries)

        # Save run metadata
        (run_dir / 'prompts.json').write_text(
            json.dumps({
                'topic': topic, 'theme': theme_key, 'layout': layout_key, 'voice': voice_key,
                'n_slides': total, 'plan': plan, 'prompts': prompts,
                'attempts_per_slide': attempts_per_slide,
                'failed_slides': [i + 1 for i in failed_idx],
                'failure_reasons': {f'slide-{i + 1:02d}': errors[i] for i in failed_idx},
                'urls': {f'slide-{i + 1:02d}': urls[i] for i in success_idx},
            }, indent=2, ensure_ascii=False),
            encoding='utf-8',
        )

        # Download successful slides locally — track which actually saved
        # so we can send local files (more reliable than telegram fetching URLs)
        downloaded = {}  # idx -> local path
        for i in success_idx:
            fp = run_dir / f'slide-{i + 1:02d}.png'
            for attempt in range(3):
                try:
                    r = requests.get(urls[i], timeout=90)
                    if r.ok and r.content:
                        fp.write_bytes(r.content)
                        downloaded[i] = str(fp)
                        break
                except Exception as e:
                    logger.warning('download slide %d attempt %d: %s', i + 1, attempt + 1, e)
                    time.sleep(2)
        download_failed = [i for i in success_idx if i not in downloaded]
        if download_failed:
            logger.warning('download failed for slides: %s', download_failed)

        sendable_paths = [downloaded[i] for i in success_idx if i in downloaded]

        # Helper: text-only fallback when Telegram sending fails
        def _send_url_fallback(label):
            url_lines = '\n'.join(
                f'{i + 1}. {urls[i]}' for i in success_idx
            )
            _safe_edit(bot, chat_id, msg_id,
                f'⚠️ *{label}*\n\n'
                f'Generate sukses tapi gagal upload ke Telegram. URL gambar:\n\n'
                f'{url_lines}\n\n'
                f'_File lokal udah ke-save di:_ `{run_dir.name}`\n'
                f'Klik link di atas atau ambil dari folder lokal.'
            )

        # Send results based on success/partial/all-failed
        if not failed_idx:
            # All generation success — try send
            caption = (
                f'📌 {topic}\n'
                f"🎨 {theme['label']} · 📐 {layout['label']} · 🗣 {voice['label']} · 🔢 {total} slide"
                + (f'\n🔁 {total_retries} retry kepake' if total_retries else '')
            )
            try:
                if sendable_paths:
                    _send_media_group_chunked(bot, chat_id, sendable_paths, caption)
                _safe_edit(bot, chat_id, msg_id,
                    f'✅ *Done!* ({total} slide)\n\n'
                    f'📌 *Topik:* {topic}\n'
                    f"🎨 {theme['label']} · 📐 {layout['label']} · 🗣 {voice['label']}\n"
                    + (f'🔁 {total_retries} retry kepake\n' if total_retries else '')
                    + f'\n_File lokal: `{run_dir.name}`_\n'
                    f'Ketik /start buat bikin lagi.'
                )
                logger.info('done: %s', run_dir.name)
            except Exception as send_err:
                logger.exception('telegram send completely failed')
                _send_url_fallback(f'Telegram timeout: {send_err}')
        elif success_idx:
            # PARTIAL: send what we have
            failed_str = ', '.join(f'#{i + 1}' for i in failed_idx)
            success_str = ', '.join(f'#{i + 1}' for i in success_idx)
            sample_err = errors[failed_idx[0]] if failed_idx else ''
            sample_err_short = (sample_err[:120] + '…') if len(sample_err) > 120 else sample_err

            caption = (
                f'📌 {topic}\n'
                f'⚠️ {len(failed_idx)}/{total} slide gagal — kirim {len(success_idx)} yang sukses'
            )
            try:
                if sendable_paths:
                    _send_media_group_chunked(bot, chat_id, sendable_paths, caption)
                _safe_edit(bot, chat_id, msg_id,
                    f'⚠️ *Sebagian gagal* ({len(success_idx)}/{total} sukses setelah 3× retry)\n\n'
                    f'✅ Sukses: {success_str}\n'
                    f'❌ Gagal: {failed_str}\n\n'
                    f'_Error sample:_ `{sample_err_short}`\n\n'
                    f'_File lokal: `{run_dir.name}`_'
                )
                logger.warning('partial fail: %s — failed slides: %s', run_dir.name, failed_idx)
            except Exception as send_err:
                logger.exception('telegram partial send failed')
                _send_url_fallback(f'Partial fail + send error: {send_err}')
        else:
            # ALL failed at generation
            sample_err = errors[0] if errors[0] else 'unknown'
            sample_err_short = (sample_err[:200] + '…') if len(sample_err) > 200 else sample_err
            _safe_edit(bot, chat_id, msg_id,
                f'❌ *Semua {total} slide gagal* setelah 3× retry per slide\n\n'
                f'_Error:_ `{sample_err_short}`\n\n'
                f'kie.ai upstream lagi error berat. Coba lagi 5–10 menit lagi via `/start`.'
            )
            logger.error('all failed: %s', run_dir.name)
    except Exception as e:
        logger.exception('generation crashed')
        # Even on outer crash, try to give user something useful
        urls_have = [u for u in (urls if 'urls' in dir() else []) if u]
        if urls_have:
            try:
                _safe_send_text(bot, chat_id,
                    f'❌ *Crash setelah generate:* `{e}`\n\n'
                    f'URL gambar yang udah jadi:\n' +
                    '\n'.join(f'{i+1}. {u}' for i, u in enumerate(urls_have))
                )
            except Exception:
                pass
        _safe_edit(bot, chat_id, msg_id,
            f'❌ *Crash:* `{e}`\n\nKetik /start buat coba lagi.'
        )


# ---------- Main ----------
def main():
    token = os.environ.get('TELEGRAM_BOT_TOKEN')
    if not token:
        raise SystemExit('TELEGRAM_BOT_TOKEN tidak ada di .env')

    # Bigger timeouts: Telegram needs to fetch image URLs from kie.ai CDN
    # which can be slow. Default read_timeout=5s is way too tight for media.
    updater = Updater(
        token=token,
        use_context=True,
        request_kwargs={
            'read_timeout': 60,
            'connect_timeout': 20,
        },
    )
    dp = updater.dispatcher

    conv = ConversationHandler(
        entry_points=[
            CommandHandler('start', cmd_start),
            CommandHandler('custom', cmd_custom),
        ],
        states={
            TOPIC: [MessageHandler(Filters.text & ~Filters.command, on_topic)],
            ASK_TOPIC_FOR_CUSTOM: [MessageHandler(Filters.text & ~Filters.command, on_topic_for_custom)],
            CHOICE: [CallbackQueryHandler(on_choice, pattern=r'^(r:.+|cancel|noop)$')],
            CUSTOM_THEME: [CallbackQueryHandler(on_custom_theme, pattern=r'^(t:.+|cancel|noop)$')],
            CUSTOM_LAYOUT: [CallbackQueryHandler(on_custom_layout, pattern=r'^(l:.+|cancel|noop)$')],
            CUSTOM_VOICE: [CallbackQueryHandler(on_custom_voice, pattern=r'^(v:.+|cancel|noop)$')],
            PICK_COUNT: [CallbackQueryHandler(on_pick_count, pattern=r'^(n:\d+|cancel|noop)$')],
            PLAN_VIEW: [CallbackQueryHandler(on_plan_view, pattern=r'^(s:\d+|gen|replan|cancel|noop)$')],
            SLIDE_VIEW: [CallbackQueryHandler(on_slide_view, pattern=r'^(e:\d+:[tb]|back|cancel)$')],
            AWAIT_TITLE: [
                CommandHandler('skip', cmd_skip),
                MessageHandler(Filters.text & ~Filters.command, on_edit_title_input),
            ],
            AWAIT_BODY: [
                CommandHandler('skip', cmd_skip),
                MessageHandler(Filters.text & ~Filters.command, on_edit_body_input),
            ],
        },
        fallbacks=[
            CommandHandler('cancel', cmd_cancel),
            CommandHandler('start', cmd_start),
            CommandHandler('custom', cmd_custom),
        ],
        allow_reentry=True,
    )
    dp.add_handler(conv)
    dp.add_handler(CommandHandler('cancel', cmd_cancel))

    logger.info('Bot starting…')
    updater.start_polling(drop_pending_updates=True)
    updater.idle()


if __name__ == '__main__':
    main()
