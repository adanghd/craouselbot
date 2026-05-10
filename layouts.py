"""12 preset LAYOUT (struktur + komposisi) — variable slide count.

Setiap layout punya `slide_brief(idx, total, topic) -> str` yang bisa generate
brief untuk slide ke-`idx` dari total `total` slide. Range valid: total = 3..10.

Pattern universal:
  - idx == 0           → cover slide
  - idx == total - 1   → CTA / closing slide
  - else               → middle item (numbered)
"""
from __future__ import annotations

MIN_SLIDES = 3
MAX_SLIDES = 10
DEFAULT_SLIDES = 6


def _ordinal(n: int) -> str:
    words = {1: 'first', 2: 'second', 3: 'third', 4: 'fourth',
             5: 'fifth', 6: 'sixth', 7: 'seventh', 8: 'eighth'}
    return words.get(n, f'#{n}')


# ---------- Per-layout slide_brief functions ----------
def _listicle_brief(idx, total, t):
    items = total - 2
    if idx == 0:
        return (f'COVER: bold headline "Top {items} Tips About {t}" or "{items} Things About {t}", '
                f'subtitle "A quick listicle", small "Swipe ->" hint at bottom right. No numbered badge on cover.')
    if idx == total - 1:
        return (f'Big "{idx:02d}" badge top-left, last list item title about "{t}", '
                f'short closing line, "Save this list ->" CTA at bottom.')
    return (f'Big "{idx:02d}" badge top-left, {_ordinal(idx)} list item title about "{t}", '
            f'1-line elaboration below, supporting small icon on right.')


def _quote_brief(idx, total, t):
    if idx == 0:
        return (f'COVER: oversized quote mark, headline "{t}" in display serif, '
                f'sub-line "in {total - 1} quotes", small "Swipe ->" hint.')
    if idx == total - 1:
        return (f'Centered pull-quote: a closing/inspirational quote (max 15 words) about "{t}". '
                f'Attribution + below it: "Save & share if it hit"')
    flavors = ['evocative', 'contrasting or deepening', 'actionable or surprising',
              'reflective or challenging', 'thought-provoking', 'pragmatic', 'bold', 'tender']
    flavor = flavors[(idx - 1) % len(flavors)]
    return (f'Centered pull-quote: a {flavor} quote (max 15 words) capturing an angle of "{t}". '
            f'Attribution: "— Quote {idx:02d}"')


def _stat_heavy_brief(idx, total, t):
    if idx == 0:
        return (f'COVER: bold headline "{t} by the numbers", subtitle "{total - 1} stats you should know", '
                f'small "Swipe ->" hint. No giant number on cover.')
    if idx == total - 1:
        return (f'One last giant headline number summarizing "{t}", short closing label, '
                f'CTA at bottom: "Save this if useful".')
    samples = ['73%', '2.4x', '$1.2B', '47%', '10 min', '3 in 5', '8/10', '#1', '12k+']
    sample = samples[(idx - 1) % len(samples)]
    return (f'Giant centered statistic (e.g. "{sample}") about "{t}" — short label below + 1-line context. '
            f'Tiny "*illustrative" footnote.')


def _infographic_brief(idx, total, t):
    if idx == 0:
        return (f'COVER: layered diagram of "{t}" concept (hero illustration), title centered below, '
                f'"A {total - 1}-step infographic" subtitle, "Swipe ->" hint.')
    if idx == total - 1:
        return (f'"Step {idx:02d}" badge, hero icon summarizing "{t}", recap of the {total - 2} prior stages '
                f'as a horizontal flow line, CTA "Save this infographic".')
    return (f'"Step {idx:02d}" badge top-right, hero icon for stage {idx} of "{t}", '
            f'3 micro-icons below with one-word labels, short caption explaining the stage.')


def _comparison_brief(idx, total, t):
    if idx == 0:
        return (f'COVER: split title "X vs Y" framed around "{t}", subtitle "{total - 2} honest comparisons", '
                f'"Swipe ->" hint. Both halves preview the contrast.')
    if idx == total - 1:
        return (f'VERDICT: split fades to one side highlighted (the recommended pick) for "{t}", '
                f'1-line reasoning, CTA "Which side are you on? Save & share".')
    axes = ['price vs value', 'speed vs depth', 'risk vs reward', 'simple vs powerful',
            'short term vs long term', 'cost vs ROI', 'breadth vs focus', 'new vs proven']
    axis = axes[(idx - 1) % len(axes)]
    return (f'Split: LEFT vs RIGHT for "{t}", comparison axis #{idx} ({axis}). '
            f'1-line claim each side, contrasting visuals.')


def _photo_brief(idx, total, t):
    if idx == 0:
        return f'COVER: full-bleed hero photograph evocative of "{t}", title overlaid in bottom band, "Swipe ->" hint top-right.'
    if idx == total - 1:
        return f'Full-bleed photo (final mood / closing image) of "{t}", caption: short closing line + "Save & share".'
    angles = ['different angle/scene', 'close-up / detail', 'wider / context', 'action moment',
              'environment / setting', 'human interaction', 'product detail', 'mood shot']
    angle = angles[(idx - 1) % len(angles)]
    return f'Full-bleed photo ({angle}) of "{t}", short 1-line caption in translucent bottom band.'


def _magazine_brief(idx, total, t):
    if idx == 0:
        return (f'FRONT COVER: masthead "THE TOPIC TIMES — ISSUE {total:02d}", massive feature headline "{t}", '
                f'sub-deck teaser, "Inside ->" badge.')
    if idx == total - 1:
        return (f'BACK COVER: large CTA tagline about "{t}", "Subscribe / Save / Share" prompt, '
                f'masthead repeated small at top, page "p.{total:02d}".')
    if idx == 1:
        return (f"EDITOR'S NOTE page: small headline \"From the editor\", 2-column body intro about why \"{t}\" matters, "
                f"byline \"— Editor\", page \"p.02\".")
    return (f'FEATURE {idx - 1:02d}: bold section header "STORY {idx - 1:02d}", angle on "{t}", '
            f'visual + 2-column text, page number "p.{idx + 1:02d}".')


def _illustration_brief(idx, total, t):
    if idx == 0:
        return (f'COVER: hero illustration introducing the central character/motif of "{t}", '
                f'title "{t}" prominent, "Swipe ->" hint, recurring character visible.')
    if idx == total - 1:
        return f'Closing illustration: character resolved/celebratory pose, closing line about "{t}", CTA "Save & share".'
    return (f'Illustration of the recurring character in scenario {idx} related to "{t}" '
            f'(different action, same character style), short caption explaining the scene.')


def _data_viz_brief(idx, total, t):
    if idx == 0:
        return (f'COVER: stylized abstract chart collage representing "{t}" data, title "{t} — visualized", '
                f'subtitle "{total - 1} charts", "Swipe ->" hint.')
    if idx == total - 1:
        return (f'SUMMARY CHART: small-multiple of {total - 2} prior charts as thumbnails + headline takeaway about "{t}", '
                f'CTA "Save this report".')
    chart_types = ['BAR CHART (vertical, one bar highlighted)', 'LINE / TREND CHART (upward zigzag with milestone dots)',
                   'DONUT / PIE CHART (3-4 segments, one highlighted)', 'HORIZONTAL BAR comparison (ranked categories)',
                   'AREA CHART (stacked, time-based)', 'SCATTER PLOT (clustered points with trendline)',
                   'WATERFALL CHART (gains and losses)', 'RADAR / SPIDER (5-axis comparison)']
    chart = chart_types[(idx - 1) % len(chart_types)]
    return f'{chart} centered: axis labels relevant to "{t}", caption "Insight: …", source footnote.'


def _meme_brief(idx, total, t):
    if idx == 0:
        return f'COVER: classic top-text/bottom-text image macro about "{t}". Top text = setup, bottom text = punchline that previews the carousel.'
    if idx == total - 1:
        return f'Final meme-style CTA about "{t}": "Save this if you felt attacked" or "Tag someone who needs this" — punchy closing.'
    formats = [
        'Drake-style 2-pane: top pane "rejecting" common misconception, bottom pane "approving" the actual truth',
        'Expanding-brain 3-tier ladder: tier 1 basic -> tier 2 better -> tier 3 enlightened, each tier captioned',
        'Two-pane reaction format ("Nobody:" / "Me:") tied to a common behavior, relatable punchline',
        'Distracted-style 3-character meme: protagonist, ignored option, tempting option, captioned',
        'Two buttons sweat-drops dilemma — character must choose between two options',
        'This is fine dog meme — character calmly sitting in chaos',
        'Galaxy brain progression — increasingly absurd takes',
        'Spongebob mocking format — alternating caps text taunting',
    ]
    fmt = formats[(idx - 1) % len(formats)]
    return f'{fmt}, all about "{t}".'


def _timeline_brief(idx, total, t):
    if idx == 0:
        return (f'COVER: full horizontal timeline rail across lower third with {total - 1} evenly spaced markers, '
                f'headline "{t} — a {total - 1}-step timeline", "Swipe ->" hint.')
    if idx == total - 1:
        return (f'Marker #{idx} highlighted (NOW), "Stage {idx:02d}", short title + 1-line description '
                f'of the final step in "{t}", CTA "Save this roadmap".')
    return (f'Marker #{idx} highlighted on rail, date/stage label "Stage {idx:02d}", '
            f'short title + 1-line description of step {idx} in "{t}", small icon above.')


def _minimalist_brief(idx, total, t):
    if idx == 0:
        return f'COVER: ONE short phrase about "{t}" (max 6 words) centered, tiny "01 / {total:02d}" footer, vast whitespace.'
    if idx == total - 1:
        return f'One closing word or short phrase about "{t}" with subtle "↓" arrow, "{idx + 1:02d} / {total:02d}" footer.'
    flavors = ['short statement', 'contrasting line', 'actionable line', 'reflective line',
               'pragmatic line', 'aspirational line', 'observational line']
    flavor = flavors[(idx - 1) % len(flavors)]
    return f'One {flavor} about "{t}" (max 8 words), centered, "{idx + 1:02d} / {total:02d}" footer.'


# ---------- LAYOUTS registry ----------
LAYOUTS = {
    'listicle': {
        'label': 'Listicle',
        'composition': (
            'Layout grid: each slide centers a single big numbered badge (top-left or top-center) + short list item title + 1-2 line description. '
            'Consistent badge size and position across all slides. Left-aligned text block. Bottom-right page indicator. '
            'No long paragraphs - each slide is one self-contained list item.'
        ),
        'slide_brief': _listicle_brief,
        'suitable': 'tips, top 5, listicle, do/don\'t, checklist',
        'tags': ['tutorial', 'tips', 'general', 'mass', 'casual', 'sell', 'b2c'],
    },
    'quote': {
        'label': 'Quote',
        'composition': (
            'Each slide is dominated by a single large pull-quote in italic display serif, opening quotation mark oversized at top-left, '
            'attribution line below quote (small caps, thin underline). Lots of whitespace around the quote. '
            'Consistent quote-mark anchor and attribution position on every slide.'
        ),
        'slide_brief': _quote_brief,
        'suitable': 'inspirasi, kutipan, refleksi, kepemimpinan, mindset',
        'tags': ['inspire', 'story', 'serious', 'b2b', 'mass', 'lifestyle'],
    },
    'stat-heavy': {
        'label': 'Stat-Heavy',
        'composition': (
            'Each slide centers ONE giant number (>=40% of canvas) - bold display weight, with small unit/% suffix. '
            'Below the number: short label (1 line) + supporting context (1 line). '
            'Source citation in tiny text at bottom. Identical number-anchor position and font scale across all slides.'
        ),
        'slide_brief': _stat_heavy_brief,
        'suitable': 'data, riset, market insight, performa, business reporting',
        'tags': ['business', 'finance', 'tech', 'serious', 'b2b', 'professional', 'news'],
    },
    'infographic': {
        'label': 'Infographic',
        'composition': (
            'Each slide is a small self-contained infographic: hero icon/diagram top-center (~40% canvas), title below, '
            '2-3 supporting micro-icons in a row, brief caption per micro-icon. '
            'Consistent icon style across all slides. Numbered step indicator in top-right corner.'
        ),
        'slide_brief': _infographic_brief,
        'suitable': 'how-to, proses, alur kerja, tutorial bertahap',
        'tags': ['tutorial', 'tech', 'business', 'general', 'b2b', 'b2c', 'productivity'],
    },
    'comparison': {
        'label': 'Comparison',
        'composition': (
            'Vertical split-screen layout on every slide: left half vs right half, divided by a thin vertical rule. '
            'Top of each half: short label. Below: visual + 1-line description. '
            'Same split ratio (50/50) and divider style on every slide.'
        ),
        'slide_brief': _comparison_brief,
        'suitable': 'review, A vs B, before/after, opsi, decision-making',
        'tags': ['sell', 'tech', 'lifestyle', 'general', 'b2c', 'tutorial'],
    },
    'photo-driven': {
        'label': 'Photo-Driven',
        'composition': (
            'Each slide is dominated by a full-bleed photograph (>=80% canvas). Text overlay is minimal: 1 short caption '
            'in a translucent bottom band or top corner. Consistent caption position across all slides.'
        ),
        'slide_brief': _photo_brief,
        'suitable': 'travel, lifestyle, fashion, foto produk, mood board',
        'tags': ['lifestyle', 'travel', 'fashion', 'food', 'beauty', 'sell', 'b2c'],
    },
    'magazine-cover': {
        'label': 'Magazine Cover',
        'composition': (
            'Every slide styled like a real editorial magazine page: top-left masthead, date stamp top-right, '
            'large feature headline, sub-deck below, byline, page-number footer. '
            'Consistent masthead, footer, and column grid across all slides.'
        ),
        'slide_brief': _magazine_brief,
        'suitable': 'editorial, brand storytelling, longform, fashion, premium',
        'tags': ['premium', 'business', 'fashion', 'serious', 'professional', 'b2b', 'story'],
    },
    'illustration-led': {
        'label': 'Illustration-Led',
        'composition': (
            'Every slide hero is a custom hand-drawn / vector illustration (~60% canvas) - character or scene-based, consistent character style. '
            'The same recurring character or visual motif appears throughout to tie the album together.'
        ),
        'slide_brief': _illustration_brief,
        'suitable': 'storytelling, edukasi anak, brand mascot, awareness',
        'tags': ['kids', 'story', 'soft', 'lifestyle', 'casual', 'b2c', 'mass'],
    },
    'data-viz': {
        'label': 'Data Viz',
        'composition': (
            'Every slide centers a different chart type. '
            'Chart occupies ~55% of canvas, title above, short insight caption below. Consistent chart styling across all slides.'
        ),
        'slide_brief': _data_viz_brief,
        'suitable': 'riset, market data, analytics, BI, finance',
        'tags': ['business', 'finance', 'tech', 'serious', 'b2b', 'professional', 'news'],
    },
    'meme-format': {
        'label': 'Meme Format',
        'composition': (
            'Each slide uses a recognizable meme template. '
            'Bold heavy meme typography (Impact-style or chunky display), high contrast outline. Tone is irreverent but topic-relevant.'
        ),
        'slide_brief': _meme_brief,
        'suitable': 'gen-z, viral content, relatable, humor, playful',
        'tags': ['humor', 'gen-z', 'casual', 'entertainment', 'viral', 'b2c', 'mass'],
    },
    'timeline': {
        'label': 'Timeline',
        'composition': (
            'A horizontal timeline rail spans every slide in the same position (across the lower third). '
            'Slide 1 shows the full timeline overview; subsequent slides zoom into each marker sequentially. '
            'Active marker on the rail is highlighted on each slide.'
        ),
        'slide_brief': _timeline_brief,
        'suitable': 'roadmap, sejarah, journey, plan, evolution',
        'tags': ['business', 'story', 'tech', 'b2b', 'serious', 'professional'],
    },
    'minimalist': {
        'label': 'Minimalist',
        'composition': (
            'EXTREME whitespace (>=70% canvas empty). One short text fragment per slide (max 8 words), centered. '
            'No icons, no decorations, no gradients. Tiny page-number indicator at bottom.'
        ),
        'slide_brief': _minimalist_brief,
        'suitable': 'mindfulness, design, philosophy, reminder, mantra',
        'tags': ['inspire', 'serious', 'soft', 'mass', 'lifestyle', 'general'],
    },
}

LAYOUT_KEYS = list(LAYOUTS.keys())
DEFAULT_LAYOUT = 'listicle'


def resolve_layout(name):
    if not name:
        return {'key': DEFAULT_LAYOUT, **LAYOUTS[DEFAULT_LAYOUT]}
    k = name.lower().strip()
    if k in LAYOUTS:
        return {'key': k, **LAYOUTS[k]}
    for t in LAYOUT_KEYS:
        if t == k or t.startswith(k) or k in t:
            return {'key': t, **LAYOUTS[t]}
    raise ValueError(f'Layout "{name}" tidak dikenal. Pilihan: {", ".join(LAYOUT_KEYS)}')


def layout_guide(layout):
    return ' '.join([
        f"LAYOUT — {layout['label']} (apply identically to every slide for compositional consistency):",
        layout['composition'],
        'Every slide must follow this composition logic. Do not deviate in alignment, anchor positions, or content density.',
    ])


def slide_briefs_for(layout, topic, total):
    """Generate `total` slide briefs for the given layout."""
    fn = layout['slide_brief']
    return [fn(i, total, topic) for i in range(total)]
