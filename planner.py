"""Plan generator: dari combo (theme + layout + voice + N) -> N-slide text plan.

Tiap slide = {'title': '...', 'body': '...'}.
N (jumlah slide) variabel 3..10.
"""
from __future__ import annotations
import json
import os

import requests


# ---------- LLM attempt ----------
def _build_system(n: int) -> str:
    return (
        f'You are a carousel content planner. Generate exactly {n} slides as a JSON array. '
        'Each slide: {"title": str (≤8 words), "body": str (≤15 words)}. '
        'Reply with ONLY the JSON array, no markdown fence, no commentary. '
        f'Use Bahasa Indonesia. Slide 1 = cover hook, slides 2 to {n - 1} = main content, slide {n} = CTA.'
    )


def _try_llm_plan(topic, theme, layout, voice, n, timeout_s=12):
    api_key = os.environ.get('KIE_API_KEY')
    if not api_key:
        return None
    user_msg = (
        f'Topic: {topic}\n'
        f"Theme: {theme['label']} ({theme['mood']})\n"
        f"Layout: {layout['label']} — {layout['composition'][:200]}\n"
        f"Voice: {voice['label']} — {voice['tone']}\n"
        f"Voice rule: {voice['rule']}\n"
        f"Voice example title: \"{voice['example']}\"\n\n"
        f'Generate the {n}-slide JSON array now.'
    )
    try:
        r = requests.post(
            'https://api.kie.ai/api/v1/chat/completions',
            headers={'Authorization': f'Bearer {api_key}', 'Content-Type': 'application/json'},
            json={
                'model': 'deepseek-chat',
                'messages': [
                    {'role': 'system', 'content': _build_system(n)},
                    {'role': 'user', 'content': user_msg},
                ],
                'max_tokens': 1200,
                'temperature': 0.7,
            },
            timeout=timeout_s,
        )
        if not r.ok:
            return None
        j = r.json()
        txt = (j.get('choices') or [{}])[0].get('message', {}).get('content', '').strip()
        if not txt:
            return None
        if txt.startswith('```'):
            txt = txt.split('```', 2)[1]
            if txt.startswith('json'):
                txt = txt[4:]
            txt = txt.rsplit('```', 1)[0].strip()
        parsed = json.loads(txt)
        if not isinstance(parsed, list) or len(parsed) != n:
            return None
        out = []
        for s in parsed:
            if not isinstance(s, dict):
                return None
            title = str(s.get('title', '')).strip()[:120]
            body = str(s.get('body', '')).strip()[:240]
            if not title:
                return None
            out.append({'title': title, 'body': body})
        return out
    except Exception:
        return None


# ---------- Template fallback ----------
def _trim(s, n):
    return s if len(s) <= n else s[:n - 1] + '…'


_CTA_BODIES = {
    'edukatif': 'Save buat catatan & share kalau bermanfaat',
    'persuasif': 'Coba sekarang — jangan tunggu',
    'hard-sell': 'ORDER SEKARANG sebelum kehabisan',
    'storytelling': 'Cerita berlanjut — tag yang relate',
    'kontroversial': 'Setuju? Komen di bawah',
    'hiburan': 'Tag temen yang gini, ngakak bareng',
    'konsultatif': 'DM kalau butuh saran lebih lanjut',
    'informatif': 'Selengkapnya di link bio',
    'soft-sell': 'Kalau tertarik, link di bio',
    'inspiratif': 'Save buat hari berat',
    'curiosity-gap': 'Save dulu, baca ulang nanti',
    'nostalgic': 'Tag temen seangkatan yang inget',
}

_COVER_BODIES = {
    'edukatif': 'Pelajari hal penting dalam {n} slide',
    'persuasif': 'Argumen yang akan ubah perspektif kamu',
    'hard-sell': 'Promo terbatas — swipe sekarang',
    'storytelling': 'Sebuah cerita yang perlu diketahui',
    'kontroversial': 'Yang gak ada yang berani omongin',
    'hiburan': 'Swipe kalau butuh ketawa hari ini',
    'konsultatif': 'Saran berdasarkan pengalaman langsung',
    'informatif': 'Update terkini yang harus kamu tahu',
    'soft-sell': 'Tips simpel yang bisa kamu coba',
    'inspiratif': 'Pesan yang mungkin kamu butuhkan hari ini',
    'curiosity-gap': 'Slide ke-{slide} bakal bikin kaget',
    'nostalgic': 'Throwback ke masa-masa itu',
}


def _cta_body(voice_key):
    return _CTA_BODIES.get(voice_key, 'Save & share kalau bermanfaat')


def _cover_body(voice_key, n):
    tpl = _COVER_BODIES.get(voice_key, 'Swipe untuk insights')
    return tpl.format(n=n, slide=min(4, n - 1))


def _generic_template(topic, voice_key, n):
    """Universal cover + N-2 middle items + CTA."""
    short = _trim(topic, 40)
    out = [{'title': short, 'body': _cover_body(voice_key, n)}]
    for i in range(1, n - 1):
        out.append({'title': f'{i:02d}.', 'body': f'Poin ke-{i} tentang {short}'})
    out.append({'title': 'Save & Share', 'body': _cta_body(voice_key)})
    return out


def _template_plan(topic, theme, layout, voice, n):
    short = _trim(topic, 40)
    layout_key = layout['key']
    voice_key = voice['key']
    cover = _cover_body(voice_key, n)
    cta = _cta_body(voice_key)
    items = n - 2  # excluding cover and CTA

    if layout_key == 'listicle':
        plan = [{'title': f'{items} Hal tentang {short}', 'body': cover}]
        for i in range(1, n - 1):
            plan.append({'title': f'{i:02d}.', 'body': f'Poin ke-{i} tentang {short}'})
        plan.append({'title': f'{n - 1:02d}. Save this list', 'body': cta})
        return plan

    if layout_key == 'quote':
        plan = [{'title': f'{short} — in {n - 1} quotes', 'body': cover}]
        flavors = ['menggugah', 'kontras', 'menohok', 'reflektif', 'aksioma', 'bijak', 'tegas', 'lembut']
        for i in range(1, n - 1):
            plan.append({'title': f'"Quote ke-{i} yang {flavors[(i - 1) % len(flavors)]}."',
                        'body': f'— Source {i:02d}'})
        plan.append({'title': '"Penutup yang menggerakkan."', 'body': cta})
        return plan

    if layout_key == 'stat-heavy':
        samples = ['73%', '2.4×', '$1.2B', '47%', '10 min', '3 in 5', '8/10', '12k+']
        plan = [{'title': f'{short} by the numbers', 'body': cover}]
        for i in range(1, n - 1):
            plan.append({'title': samples[(i - 1) % len(samples)],
                        'body': f'Konteks statistik ke-{i} soal {short}'})
        plan.append({'title': '#1', 'body': cta})
        return plan

    if layout_key == 'infographic':
        plan = [{'title': f'{short} — the breakdown', 'body': cover}]
        for i in range(1, n - 1):
            plan.append({'title': f'Step {i:02d}', 'body': f'Tahap {i} dari proses {short}'})
        plan.append({'title': f'Step {n - 1:02d} — Done', 'body': cta})
        return plan

    if layout_key == 'comparison':
        axes = ['Harga', 'Kualitas', 'Kemudahan', 'Value', 'Speed', 'Risk', 'Jangka panjang', 'Fleksibilitas']
        plan = [{'title': f'{short} — A vs B', 'body': cover}]
        for i in range(1, n - 1):
            plan.append({'title': f'Round {i}: {axes[(i - 1) % len(axes)]}',
                        'body': f'A: opsi pertama  vs  B: opsi kedua'})
        plan.append({'title': 'Verdict: Pilih B', 'body': cta})
        return plan

    if layout_key == 'photo-driven':
        plan = [{'title': short, 'body': cover}]
        for i in range(1, n - 1):
            plan.append({'title': '', 'body': f'Momen {i} tentang {short}'})
        plan.append({'title': '', 'body': cta})
        return plan

    if layout_key == 'magazine-cover':
        plan = [{'title': f'ISSUE {n:02d} — {short}', 'body': cover}]
        if n >= 4:
            plan.append({'title': "Editor's note", 'body': f'Kenapa {short} layak dibahas sekarang'})
            for i in range(1, n - 2):
                plan.append({'title': f'Story {i:02d}', 'body': f'Sudut ke-{i} tentang {short}'})
        else:
            # n=3: cover + 1 feature + back cover
            plan.append({'title': 'Story 01', 'body': f'Sudut tentang {short}'})
        plan.append({'title': 'Subscribe', 'body': cta})
        return plan

    if layout_key == 'illustration-led':
        plan = [{'title': f'{short} — a story', 'body': cover}]
        scenes = ['menemukan masalah', 'menghadapi konflik', 'mencoba solusi', 'menghadapi tantangan',
                 'menemukan insight', 'beradaptasi', 'berkembang', 'kembali kuat']
        for i in range(1, n - 1):
            plan.append({'title': f'Scene {i:02d}', 'body': f'Karakter {scenes[(i - 1) % len(scenes)]}'})
        plan.append({'title': 'The end?', 'body': cta})
        return plan

    if layout_key == 'data-viz':
        chart_labels = ['Trend', 'Distribution', 'Comparison', 'Forecast', 'Breakdown', 'Anomaly', 'Cohort', 'Funnel']
        plan = [{'title': f'{short} — visualized', 'body': cover}]
        for i in range(1, n - 1):
            plan.append({'title': chart_labels[(i - 1) % len(chart_labels)],
                        'body': f'Insight {i} dari data {short}'})
        plan.append({'title': 'Key insight', 'body': cta})
        return plan

    if layout_key == 'meme-format':
        meme_titles = ['Drake: NO ❌', 'Galaxy brain (3 tier)', 'Nobody:', 'Two buttons',
                       'This is fine', 'Spongebob mocking', 'Galaxy brain extreme', 'Distracted boyfriend']
        meme_bodies = ['Drake: YES ✅', 'Tier basic → enlightened', 'Me at 3am thinking about it',
                       'Sweat drops dilemma', 'Calmly sitting in chaos', 'AlTeRnAtInG cApS',
                       'Increasingly absurd takes', 'Glance temptation']
        plan = [{'title': f'POV: {short}', 'body': cover}]
        for i in range(1, n - 1):
            j = (i - 1) % len(meme_titles)
            plan.append({'title': meme_titles[j], 'body': meme_bodies[j]})
        plan.append({'title': 'Save if attacked', 'body': cta})
        return plan

    if layout_key == 'timeline':
        plan = [{'title': f'{short} — timeline', 'body': cover}]
        descs = ['Awal mula', 'Periode pertumbuhan', 'Fase transformasi', 'Era dewasa',
                 'Fase ekspansi', 'Era stabilitas', 'Fase inovasi', 'Era baru']
        for i in range(1, n - 1):
            plan.append({'title': f'Stage {i:02d}', 'body': descs[(i - 1) % len(descs)]})
        plan.append({'title': f'Now — Stage {n - 1:02d}', 'body': cta})
        return plan

    if layout_key == 'minimalist':
        flavors = ['Satu pemikiran.', 'Kontras yang menarik.', 'Sebuah pertanyaan.',
                   'Refleksi penting.', 'Pengamatan ringan.', 'Aksioma sederhana.',
                   'Provokasi lembut.', 'Ajakan halus.']
        plan = [{'title': short, 'body': ''}]
        for i in range(1, n - 1):
            plan.append({'title': flavors[(i - 1) % len(flavors)], 'body': ''})
        plan.append({'title': '↓', 'body': cta})
        return plan

    return _generic_template(topic, voice_key, n)


# ---------- Public API ----------
def generate_plan(topic, theme, layout, voice, n=6):
    """Returns dict: {'plan': [N slides], 'source': 'ai'|'template'}."""
    if n < 3:
        n = 3
    if n > 10:
        n = 10
    plan = _try_llm_plan(topic, theme, layout, voice, n)
    if plan and len(plan) == n:
        return {'plan': plan, 'source': 'ai'}
    return {'plan': _template_plan(topic, theme, layout, voice, n), 'source': 'template'}
