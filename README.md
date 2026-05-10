# Carousel Bot (Telegram)

Telegram bot — input topik, **tap-tap pilih combo**, generate 6 slide carousel via kie.ai (gpt-image-2-text-to-image), kirim langsung sebagai album.

Stack: **python-telegram-bot v13.15** (sync), threaded image generation (6 paralel).

## Setup

```bash
cd "D:/CLAUDE PROJECT/carousel-bot"
python -m pip install -r requirements.txt
```

`.env` sudah berisi `KIE_API_KEY` dan `TELEGRAM_BOT_TOKEN`.

## Run

```bash
python bot.py
```

Bot mulai polling. Buka Telegram → cari **@carouselig2bot** → kirim `/start`.

## Flow (semua tap-tap, kecuali topik & edit teks)

```
1. /start  (atau /custom buat skip rekomendasi)
   → bot minta topik (free text)

2. User kirim topik
   → bot kasih 3 rekomendasi combo + tombol [🎛 CUSTOM]

3. Tap rekomendasi 1/2/3 atau Custom:
   - Custom: 3 menu inline keyboard (theme → layout → voice)
   - Recommendation: langsung skip ke step 4

4. PICK COUNT — bot tanya jumlah slide:
   [3] [4] [5] [⭐ 6]
   [7] [8] [9] [10]

5. PLAN VIEW — bot tampilin teks rancangan N slide:
   📋 Slide 1  T: …  B: …
   📋 Slide 2  T: …  B: …
   …
   [✏ Slide 1] [✏ Slide 2] [✏ Slide 3]
   [✏ Slide 4] [✏ Slide 5] …
   [✅ GENERATE N GAMBAR]
   [🔄 Regenerate plan]

6. (opsional) Tap [✏ Slide N] untuk edit:
   → bot tampilin slide N + [Edit Title] [Edit Body] [Back]
   → user kirim teks baru → kembali ke plan view

7. Tap [GENERATE] → bot edit progress 0/N → 1/N → … → N/N
   → kirim N foto sebagai media group (split otomatis kalau N>10)
   → edit progress jadi "✅ Done"
```

`/cancel` di tengah flow buat batal. `/skip` waktu lagi nunggu input teks edit buat skip edit itu doang.

## Arsitektur

| File | Isi |
|---|---|
| [bot.py](bot.py) | ConversationHandler + 10 state + inline keyboards |
| [advisor.py](advisor.py) | Recommendation engine (rule-based + optional LLM) |
| [planner.py](planner.py) | Plan generator (LLM + per-layout template fallback) |
| [themes.py](themes.py) | 12 preset visual identity |
| [layouts.py](layouts.py) | 12 preset composition rules |
| [voices.py](voices.py) | 12 preset content voice |
| [slides.py](slides.py) | Compose prompt; inject TEXT LOCK kalau plan ada |
| [kie.py](kie.py) | kie.ai client (createTask + poll) |

## Cara Advisor Kerja

[advisor.py](advisor.py):
1. Tag topik via 120+ keyword (food/tech/finance/beauty/travel/dll)
2. Score tiap preset by tag overlap dengan topik
3. Coherence rules: amplify pasangan cocok (mis. `cinematic × storytelling`), penalty pasangan clash (mis. `luxury-gold × meme-format`)
4. Top-3 dengan layout berbeda → variasi struktur
5. Optional LLM enhancement via kie.ai chat (`deepseek-chat`) untuk re-rank + alasan natural language. Kalau API maintenance/error, fallback senyap ke rule-based.

Tag `🤖 AI` muncul di header rekomendasi kalau LLM jalan, `⚙ heuristic` kalau pakai fallback.

## State Machine (ConversationHandler)

```
TOPIC                 ── user text ──→     CHOICE
ASK_TOPIC_FOR_CUSTOM  ── user text ──→     CUSTOM_THEME
CHOICE                ── tap r:0/1/2 ──→   PICK_COUNT
CHOICE                ── tap r:custom ──→  CUSTOM_THEME
CUSTOM_THEME          ── tap t:* ──→       CUSTOM_LAYOUT
CUSTOM_LAYOUT         ── tap l:* ──→       CUSTOM_VOICE
CUSTOM_VOICE          ── tap v:* ──→       PICK_COUNT
PICK_COUNT            ── tap n:3..10 ──→   PLAN_VIEW
PLAN_VIEW             ── tap s:N ──→       SLIDE_VIEW
PLAN_VIEW             ── tap gen ──→       [GENERATE]
PLAN_VIEW             ── tap replan ──→    PLAN_VIEW (regenerate)
SLIDE_VIEW            ── tap e:N:t ──→     AWAIT_TITLE
SLIDE_VIEW            ── tap e:N:b ──→     AWAIT_BODY
SLIDE_VIEW            ── tap back ──→      PLAN_VIEW
AWAIT_TITLE/BODY      ── user text ──→     PLAN_VIEW
AWAIT_TITLE/BODY      ── /skip ──→         PLAN_VIEW
ANY                   ── /cancel ──→       END
```

Generation dijalankan di thread terpisah (daemon), pakai ThreadPoolExecutor 6 worker untuk submit + poll 6 task kie.ai paralel. Pesan progress di-edit setiap slide selesai.

## Plan & Text Lock

Antara pilih combo dan generate gambar, bot bikin **rancangan teks 6 slide** dulu (title + body per slide). User bisa edit teks slide manapun sebelum generate. Saat generate, teks user dikunci ke prompt gpt-image-2 lewat `TEXT LOCK` block — model harus render teks itu **persis** di gambar slide, bukan invent sendiri.

Plan source:
- 🤖 *AI* — kalau kie.ai chat (`deepseek-chat`) responsive
- 📝 *template* — fallback ke template per-layout yang nyesuain voice CTA

## Output

Setiap run nyimpen `output/<timestamp>_<theme>_<layout>_<voice>_<topic>/`:
- `prompts.json` — prompt 6 slide + metadata
- `slide-01.png` … `slide-06.png` — gambar lokal
- + dikirim ke Telegram sebagai album (media group)

## Konfigurasi

`.env`:
- `KIE_API_KEY` — kie.ai API key
- `TELEGRAM_BOT_TOKEN` — bot token
- `ASPECT_RATIO` — `1:1`/`9:16`/`16:9`/`4:3`/`3:4`/`auto` (default `3:4`)
- `RESOLUTION` — `1K`/`2K`/`4K` (default `2K`)

## Deploy

Bot pake polling — gak perlu webhook/server. Tinggal jalanin `python bot.py` di mana aja (VPS, Raspberry Pi, dll). Untuk auto-restart pakai `systemd` / `pm2` / `supervisor`.

## Catatan

- Bot multi-user: state per-user via `context.user_data`. Beberapa user bisa generate barengan.
- Image gen typical 1–3 menit untuk 6 slide (paralel).
- Kalau kie.ai chat (`deepseek-chat`) lagi maintenance, advisor otomatis fallback ke rule-based — gak ada error visible ke user.
