"""AI Advisor: dari topik -> 3 rekomendasi combo (theme + layout + voice).

Strategi:
  1. Tag topik via keyword detection (~120 keyword)
  2. Score tiap preset by tag overlap dengan topik
  3. Coherence rules: bonus pasangan amplify, penalty pasangan clash
  4. Top-3 dengan layout berbeda
  5. Optional LLM enhancement via kie.ai chat (deepseek-chat), graceful fallback
"""
from __future__ import annotations
import json
import os
from itertools import product

import requests

from themes import THEMES, THEME_KEYS
from layouts import LAYOUTS, LAYOUT_KEYS
from voices import VOICES, VOICE_KEYS

# ---------- Keyword -> tags ----------
KEYWORD_MAP = {
    # FOOD
    'resep': ['food', 'tutorial', 'b2c', 'mass'],
    'kuliner': ['food', 'lifestyle', 'b2c', 'sell'],
    'makanan': ['food', 'lifestyle', 'b2c'],
    'jajanan': ['food', 'casual', 'b2c'],
    'minuman': ['food', 'lifestyle', 'b2c'],
    'kopi': ['food', 'lifestyle', 'b2c'],
    'ayam': ['food', 'b2c'],
    'resto': ['food', 'sell', 'b2c'],
    'cafe': ['food', 'lifestyle', 'b2c'],
    'warung': ['food', 'casual', 'mass'],
    'food': ['food', 'b2c', 'lifestyle'],
    'recipe': ['food', 'tutorial', 'b2c'],
    # TECH / AI
    'ai': ['tech', 'modern', 'b2b'],
    'artificial': ['tech', 'modern'],
    'saas': ['tech', 'b2b', 'professional'],
    'startup': ['tech', 'business', 'modern', 'b2b'],
    'software': ['tech', 'b2b', 'professional'],
    'app': ['tech', 'modern', 'b2c'],
    'aplikasi': ['tech', 'b2c'],
    'coding': ['tech', 'tutorial', 'professional'],
    'programming': ['tech', 'tutorial', 'professional'],
    'developer': ['tech', 'professional', 'b2b'],
    'productivity': ['productivity', 'tech', 'professional'],
    'produktivitas': ['productivity', 'tech', 'professional'],
    'tools': ['tech', 'productivity'],
    'prompt': ['tech', 'tutorial', 'modern'],
    'chatgpt': ['tech', 'modern'],
    'cybersecurity': ['tech', 'serious', 'professional'],
    # FINANCE
    'investasi': ['finance', 'serious', 'educate'],
    'investment': ['finance', 'serious', 'educate'],
    'saham': ['finance', 'serious', 'b2c'],
    'trading': ['finance', 'serious'],
    'emas': ['finance', 'premium'],
    'reksadana': ['finance', 'educate', 'b2c'],
    'crypto': ['tech', 'finance', 'modern', 'gen-z'],
    'bitcoin': ['tech', 'finance', 'modern'],
    'forex': ['finance', 'serious'],
    'keuangan': ['finance', 'serious', 'educate'],
    'uang': ['finance', 'b2c', 'mass'],
    'hemat': ['finance', 'lifestyle', 'mass', 'b2c'],
    'budgeting': ['finance', 'productivity', 'educate'],
    'pajak': ['finance', 'serious', 'b2b'],
    'bank': ['finance', 'b2c'],
    # BUSINESS
    'bisnis': ['business', 'b2b', 'professional'],
    'business': ['business', 'b2b', 'professional'],
    'marketing': ['business', 'sell', 'b2b'],
    'brand': ['business', 'b2b'],
    'branding': ['business', 'b2b', 'fashion'],
    'agency': ['business', 'b2b', 'professional'],
    'konsultan': ['business', 'b2b', 'professional'],
    'klien': ['business', 'b2b'],
    'jasa': ['business', 'sell', 'b2c'],
    'ecommerce': ['business', 'sell', 'b2c'],
    'shopee': ['business', 'sell', 'casual', 'b2c'],
    'tiktok': ['casual', 'gen-z', 'viral', 'sell'],
    'affiliate': ['sell', 'business', 'casual'],
    # FASHION & BEAUTY
    'fashion': ['fashion', 'lifestyle', 'b2c'],
    'baju': ['fashion', 'b2c'],
    'outfit': ['fashion', 'lifestyle', 'b2c', 'gen-z'],
    'ootd': ['fashion', 'gen-z', 'b2c'],
    'beauty': ['beauty', 'lifestyle', 'feminine', 'b2c'],
    'skincare': ['beauty', 'lifestyle', 'feminine', 'b2c'],
    'makeup': ['beauty', 'feminine', 'b2c'],
    'glowing': ['beauty', 'feminine', 'b2c'],
    'parfum': ['beauty', 'premium', 'b2c'],
    'perawatan': ['beauty', 'lifestyle', 'b2c'],
    # LIFESTYLE
    'lifestyle': ['lifestyle', 'b2c', 'mass'],
    'hobby': ['lifestyle', 'casual', 'b2c'],
    'travel': ['travel', 'lifestyle', 'b2c'],
    'liburan': ['travel', 'lifestyle', 'b2c'],
    'jalan': ['travel', 'casual', 'b2c'],
    'destinasi': ['travel', 'lifestyle', 'b2c'],
    'hotel': ['travel', 'premium', 'b2c'],
    'wellness': ['wellness', 'lifestyle', 'soft'],
    'yoga': ['wellness', 'lifestyle', 'soft'],
    'fitness': ['wellness', 'lifestyle', 'b2c'],
    'gym': ['wellness', 'lifestyle', 'b2c'],
    'diet': ['wellness', 'lifestyle', 'b2c'],
    'meditasi': ['wellness', 'soft', 'inspire'],
    'mindful': ['wellness', 'soft', 'inspire'],
    # ROMANCE
    'cinta': ['romance', 'feminine', 'soft', 'b2c'],
    'love': ['romance', 'feminine', 'soft'],
    'pacaran': ['romance', 'casual', 'gen-z'],
    'pernikahan': ['romance', 'feminine', 'premium'],
    'wedding': ['romance', 'feminine', 'premium'],
    'valentine': ['romance', 'feminine', 'b2c'],
    'hubungan': ['romance', 'lifestyle', 'b2c'],
    # GAMING / ENTERTAINMENT
    'game': ['gaming', 'entertainment', 'gen-z', 'b2c'],
    'gaming': ['gaming', 'entertainment', 'gen-z'],
    'esport': ['gaming', 'entertainment', 'gen-z'],
    'film': ['entertainment', 'story', 'b2c'],
    'musik': ['entertainment', 'casual', 'b2c'],
    'music': ['entertainment', 'casual', 'b2c'],
    'konser': ['entertainment', 'casual'],
    'meme': ['humor', 'gen-z', 'viral'],
    'viral': ['viral', 'casual', 'gen-z'],
    'drama': ['entertainment', 'story', 'b2c'],
    # KIDS / PARENTING
    'anak': ['kids', 'soft', 'b2c'],
    'bayi': ['kids', 'soft', 'feminine', 'b2c'],
    'parenting': ['kids', 'soft', 'feminine', 'b2c'],
    'ortu': ['kids', 'feminine', 'b2c'],
    'ibu': ['kids', 'feminine', 'b2c'],
    # EDUCATION / SELF-IMPROVEMENT
    'belajar': ['educate', 'tutorial', 'general'],
    'pelajaran': ['educate', 'tutorial', 'kids'],
    'sekolah': ['educate', 'kids'],
    'kuliah': ['educate', 'professional'],
    'motivasi': ['inspire', 'lifestyle', 'soft', 'mass'],
    'mindset': ['inspire', 'lifestyle', 'soft'],
    'tips': ['tutorial', 'general', 'mass'],
    'trik': ['tutorial', 'general', 'mass'],
    'cara': ['tutorial', 'general'],
    'hack': ['tutorial', 'casual', 'modern'],
    'kebiasaan': ['lifestyle', 'inspire', 'mass'],
    # SUSTAINABILITY / NATURE
    'ramah': ['sustainability', 'soft', 'lifestyle'],
    'organik': ['sustainability', 'soft', 'lifestyle'],
    'hijau': ['sustainability', 'soft'],
    'zero': ['sustainability', 'soft'],
    'alam': ['sustainability', 'soft', 'travel'],
    # NEWS / SERIOUS
    'update': ['news', 'serious', 'general'],
    'resmi': ['news', 'serious'],
    'berita': ['news', 'serious'],
    'laporan': ['news', 'serious', 'business'],
    'rilis': ['news', 'business'],
    'kebijakan': ['news', 'serious', 'b2b'],
    'data': ['news', 'serious', 'business'],
    'riset': ['news', 'serious', 'business'],
    # PROMO / SELL signals
    'promo': ['sell', 'urgent', 'b2c', 'casual'],
    'diskon': ['sell', 'urgent', 'b2c'],
    'sale': ['sell', 'urgent', 'b2c'],
    'beli': ['sell', 'b2c'],
    'harga': ['sell', 'b2c'],
    'flash': ['sell', 'urgent', 'b2c'],
    'cuci': ['sell', 'urgent', 'b2c'],
    # HOOK / VIRAL signals
    'rahasia': ['hook', 'gen-z', 'casual'],
    'fakta': ['hook', 'casual', 'inform'],
    'jangan': ['hook', 'casual'],
    'stop': ['hook', 'casual', 'controversial'],
    'salah': ['controversial', 'casual'],
    'bohong': ['controversial', 'casual'],
    # NOSTALGIC
    'jaman': ['nostalgic', 'casual', 'mass'],
    '90': ['nostalgic', 'casual'],
    '90s': ['nostalgic', 'casual'],
    'throwback': ['nostalgic', 'casual'],
    'kenangan': ['nostalgic', 'soft'],
    'nostalgia': ['nostalgic', 'soft'],
    # DESIGN / MINIMAL
    'desain': ['tech', 'modern', 'professional'],
    'design': ['tech', 'modern', 'professional'],
    'minimalis': ['soft', 'modern', 'serious'],
    # GENERAL TONE / AUDIENCE
    'premium': ['premium', 'professional'],
    'mewah': ['premium', 'professional'],
    'luxury': ['premium', 'professional'],
    'exclusive': ['premium', 'professional'],
    'korporat': ['business', 'b2b', 'professional'],
    'enterprise': ['business', 'b2b', 'professional'],
    'pemula': ['educate', 'mass', 'tutorial'],
    'beginner': ['educate', 'mass', 'tutorial'],
}

# ---------- Coherence rules ----------
AMPLIFY_PAIRS = [
    # Theme x Layout
    ('cinematic', 'timeline'), ('cinematic', 'photo-driven'), ('cinematic', 'magazine-cover'),
    ('editorial', 'magazine-cover'), ('editorial', 'stat-heavy'), ('editorial', 'data-viz'),
    ('kuliner', 'photo-driven'), ('kuliner', 'listicle'),
    ('minimal-mono', 'minimalist'), ('minimal-mono', 'quote'),
    ('neon-dark', 'data-viz'), ('neon-dark', 'stat-heavy'),
    ('comic-pop', 'meme-format'), ('comic-pop', 'comparison'),
    ('retro-90s', 'meme-format'), ('retro-90s', 'illustration-led'),
    ('luxury-gold', 'magazine-cover'), ('luxury-gold', 'photo-driven'), ('luxury-gold', 'minimalist'),
    ('pastel-cute', 'illustration-led'), ('pastel-cute', 'listicle'), ('pastel-cute', 'photo-driven'),
    ('nature-earth', 'illustration-led'), ('nature-earth', 'photo-driven'), ('nature-earth', 'quote'),
    ('gradient-modern', 'listicle'), ('gradient-modern', 'infographic'), ('gradient-modern', 'stat-heavy'),
    ('romantic', 'photo-driven'), ('romantic', 'quote'), ('romantic', 'illustration-led'),
    # Theme x Voice
    ('luxury-gold', 'soft-sell'), ('luxury-gold', 'konsultatif'),
    ('comic-pop', 'hiburan'), ('comic-pop', 'kontroversial'),
    ('retro-90s', 'nostalgic'), ('retro-90s', 'hiburan'),
    ('editorial', 'informatif'), ('editorial', 'konsultatif'), ('editorial', 'persuasif'),
    ('pastel-cute', 'inspiratif'), ('pastel-cute', 'edukatif'), ('pastel-cute', 'soft-sell'),
    ('nature-earth', 'inspiratif'), ('nature-earth', 'edukatif'),
    ('kuliner', 'hard-sell'), ('kuliner', 'soft-sell'),
    ('cinematic', 'storytelling'), ('cinematic', 'inspiratif'),
    ('neon-dark', 'curiosity-gap'), ('neon-dark', 'kontroversial'),
    ('minimal-mono', 'edukatif'), ('minimal-mono', 'inspiratif'),
    ('romantic', 'soft-sell'), ('romantic', 'storytelling'),
    # Layout x Voice
    ('quote', 'inspiratif'), ('quote', 'storytelling'),
    ('stat-heavy', 'informatif'), ('stat-heavy', 'persuasif'), ('stat-heavy', 'kontroversial'),
    ('data-viz', 'informatif'), ('data-viz', 'konsultatif'),
    ('meme-format', 'hiburan'), ('meme-format', 'kontroversial'),
    ('photo-driven', 'soft-sell'), ('photo-driven', 'storytelling'),
    ('listicle', 'edukatif'), ('listicle', 'curiosity-gap'), ('listicle', 'soft-sell'),
    ('comparison', 'persuasif'), ('comparison', 'kontroversial'),
    ('timeline', 'storytelling'), ('timeline', 'informatif'),
    ('magazine-cover', 'konsultatif'), ('magazine-cover', 'informatif'),
    ('minimalist', 'inspiratif'), ('minimalist', 'edukatif'),
    ('infographic', 'edukatif'), ('infographic', 'konsultatif'),
    ('illustration-led', 'storytelling'), ('illustration-led', 'inspiratif'),
]

CLASH_PAIRS = [
    ('luxury-gold', 'meme-format'), ('luxury-gold', 'hiburan'), ('luxury-gold', 'comic-pop'),
    ('editorial', 'meme-format'), ('editorial', 'hiburan'),
    ('minimal-mono', 'meme-format'), ('minimal-mono', 'comic-pop'),
    ('nature-earth', 'meme-format'), ('nature-earth', 'neon-dark'),
    ('romantic', 'meme-format'), ('romantic', 'hard-sell'),
    ('pastel-cute', 'kontroversial'), ('pastel-cute', 'hard-sell'),
    ('comic-pop', 'edukatif'), ('comic-pop', 'konsultatif'),
    ('neon-dark', 'nostalgic'),
    ('minimalist', 'meme-format'), ('minimalist', 'hard-sell'),
    ('stat-heavy', 'hiburan'), ('data-viz', 'hiburan'),
    ('quote', 'hard-sell'),
]

_COH = {}
for a, b in AMPLIFY_PAIRS:
    _COH[(a, b)] = 3
    _COH[(b, a)] = 3
for a, b in CLASH_PAIRS:
    _COH[(a, b)] = -6
    _COH[(b, a)] = -6


def _coh(a, b):
    return _COH.get((a, b), 0)


def tag_topic(topic: str) -> set:
    t = topic.lower()
    tags = set()
    for kw, kw_tags in KEYWORD_MAP.items():
        if kw in t:
            tags.update(kw_tags)
    if not tags:
        tags.update(['general', 'b2c', 'mass'])
    return tags


def _score_preset(preset_tags, topic_tags):
    return sum(2 for tag in (preset_tags or []) if tag in topic_tags)


def _ranked(registry, keys, topic_tags):
    items = [(k, _score_preset(registry[k]['tags'], topic_tags)) for k in keys]
    return sorted(items, key=lambda x: x[1], reverse=True)


def _top_combos(topic_tags, keep_top=6, results=3):
    tr = _ranked(THEMES, THEME_KEYS, topic_tags)[:keep_top]
    lr = _ranked(LAYOUTS, LAYOUT_KEYS, topic_tags)[:keep_top]
    vr = _ranked(VOICES, VOICE_KEYS, topic_tags)[:keep_top]

    combos = []
    for (th, ts), (ly, ls), (vo, vs) in product(tr, lr, vr):
        base = ts + ls + vs
        bonus = _coh(th, ly) + _coh(th, vo) + _coh(ly, vo)
        combos.append({'theme': th, 'layout': ly, 'voice': vo, 'score': base + bonus})
    combos.sort(key=lambda c: c['score'], reverse=True)

    picked = []
    used_layouts = set()
    for c in combos:
        if c['layout'] in used_layouts:
            continue
        picked.append(c)
        used_layouts.add(c['layout'])
        if len(picked) >= results:
            break
    if len(picked) < results:
        for c in combos:
            if c not in picked:
                picked.append(c)
                if len(picked) >= results:
                    break
    return picked


def _explain(c):
    th = THEMES[c['theme']]
    ly = LAYOUTS[c['layout']]
    vo = VOICES[c['voice']]
    th_mood = th['mood'].split(',')[0].strip()
    vo_tone = vo['tone'].split(',')[0].strip()
    return f"{th['label']} ({th_mood}) × {ly['label']} × {vo['label']} ({vo_tone})"


def _try_llm_refine(topic, candidates, timeout_s=6):
    api_key = os.environ.get('KIE_API_KEY')
    if not api_key:
        return None
    sys_msg = (
        'You re-rank carousel design combos for a given topic. Reply ONLY with valid minified JSON: '
        '{"picks":[{"theme":"...","layout":"...","voice":"...","why":"..."}]}. '
        'Provide exactly 3 picks. Use only the candidate combos provided. '
        '"why" must be ONE short Bahasa Indonesia sentence (≤20 kata) menjelaskan kenapa cocok.'
    )
    usr_msg = json.dumps({'topic': topic, 'candidates': candidates}, ensure_ascii=False)
    try:
        r = requests.post(
            'https://api.kie.ai/api/v1/chat/completions',
            headers={'Authorization': f'Bearer {api_key}', 'Content-Type': 'application/json'},
            json={
                'model': 'deepseek-chat',
                'messages': [
                    {'role': 'system', 'content': sys_msg},
                    {'role': 'user', 'content': usr_msg},
                ],
                'max_tokens': 600,
                'temperature': 0.3,
            },
            timeout=timeout_s,
        )
        if not r.ok:
            return None
        j = r.json()
        txt = (j.get('choices') or [{}])[0].get('message', {}).get('content')
        if not txt:
            return None
        cleaned = txt.strip()
        if cleaned.startswith('```'):
            cleaned = cleaned.split('```', 2)[1]
            if cleaned.startswith('json'):
                cleaned = cleaned[4:]
            cleaned = cleaned.rsplit('```', 1)[0].strip()
        parsed = json.loads(cleaned)
        picks = parsed.get('picks', [])
        if not picks:
            return None
        valid = []
        for p in picks[:3]:
            if p.get('theme') in THEMES and p.get('layout') in LAYOUTS and p.get('voice') in VOICES:
                valid.append({
                    'theme': p['theme'],
                    'layout': p['layout'],
                    'voice': p['voice'],
                    'why': str(p.get('why', ''))[:200],
                })
        return valid if valid else None
    except Exception:
        return None


def recommend(topic: str):
    """Return list of 3 dicts: {theme, layout, voice, why, source}."""
    topic_tags = tag_topic(topic)
    candidates = _top_combos(topic_tags, keep_top=6, results=6)
    baseline = _top_combos(topic_tags, keep_top=6, results=3)

    llm_picks = _try_llm_refine(
        topic,
        [{'theme': c['theme'], 'layout': c['layout'], 'voice': c['voice']} for c in candidates],
    )

    final = llm_picks if (llm_picks and len(llm_picks) == 3) else baseline
    out = []
    for p in final:
        out.append({
            'theme': p['theme'],
            'layout': p['layout'],
            'voice': p['voice'],
            'why': p.get('why') or _explain(p),
            'source': 'ai' if llm_picks else 'rule',
        })
    return out
