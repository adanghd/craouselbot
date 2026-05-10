"""Compose final prompts for gpt-image-2.

Format: designer-brief style — explicit lowercase section headers, narrative flow,
concrete visual direction. AVOID:
  - aggressive ALL CAPS commands ("IDENTICAL", "EXACTLY", "DO NOT")
  - contradictions (telling illustration-led to "not look like digital painting")
  - meta-directives that bleed into rendered text
  - abstract photo briefs ("hero photograph evocative of X")
"""
from __future__ import annotations
import os

from themes import style_guide as _unused_style  # kept for backwards compat
from layouts import slide_briefs_for
from voices import voice_guide as _unused_voice  # kept for backwards compat


_ASPECT_LABELS = {
    '3:4': '3:4 portrait',
    '9:16': '9:16 vertical',
    '1:1': '1:1 square',
    '16:9': '16:9 landscape',
    '4:3': '4:3 landscape',
    'auto': '3:4 portrait',
}


def _aspect_label(ar):
    return _ASPECT_LABELS.get(ar, ar)


def _escape(s):
    """Sanitize a string for safe inclusion inside double-quoted prompt fragments."""
    return (s or '').replace('"', "'").replace('\n', ' ').strip()


# Per-layout "realism hint" — tells the model whether to render as photo,
# illustration, editorial design, etc. AVOIDS contradicting layout intent.
_REALISM = {
    'listicle': 'designed editorial slide with crisp icons and clean typography',
    'quote': 'designed quote card with refined typography and minimal supporting elements',
    'stat-heavy': 'designed data card with bold typography and minimal supporting graphics',
    'infographic': 'designed infographic with clean line/flat icons and clear hierarchy',
    'comparison': 'designed split-screen comparison card with clear visual contrast between sides',
    'photo-driven': 'real lifestyle/commercial photograph (not a digital painting), realistic lighting, real props',
    'magazine-cover': 'editorial magazine page with print-quality typography and refined layout',
    'illustration-led': 'hand-drawn or vector illustration with consistent character/scene style',
    'data-viz': 'clean data visualization with chart, axes, and labels',
    'meme-format': 'recognizable meme-format image with bold meme typography (Impact-style outline)',
    'timeline': 'designed timeline graphic with rail and markers',
    'minimalist': 'extremely minimal designed slide with vast whitespace',
}


# Per-layout concrete text placement — tells model WHERE to put title/body
_TEXT_PLACEMENT = {
    'listicle': 'numbered badge top-left, title and body left-aligned next to it, page indicator bottom-right',
    'quote': 'quote centered in italic display serif, attribution below in small caps',
    'stat-heavy': 'giant number centered (40%+ of canvas), label and context line below it',
    'infographic': 'hero icon top-center, title below icon, step badge top-right corner',
    'comparison': 'left half shows option A label + visual + claim, right half shows option B, thin vertical divider between them',
    'photo-driven': 'title and body both inside a translucent rounded band anchored at the bottom of the photo, title is the main line (large), body is smaller below',
    'magazine-cover': 'masthead small at top, large feature headline center, sub-deck below, byline and page number at the bottom',
    'illustration-led': 'hero illustration occupies ~60% canvas centered, title above or beside, caption below',
    'data-viz': 'chart centered, title above the chart, insight caption below, source line tiny at the very bottom',
    'meme-format': 'top text and bottom text in heavy meme typography per the meme template',
    'timeline': 'timeline rail across the lower third with active marker highlighted, stage label and short description above the rail',
    'minimalist': 'one short text fragment centered (rule of thirds), tiny page number at bottom, vast whitespace around',
}


def _photo_direction_for(theme: dict, voice: dict, topic: str) -> str:
    """Concrete photo style hint based on theme mood + voice + topic — used by photo-driven layout."""
    mood = theme.get('mood', '')
    treat = theme.get('treatment', '')
    return (
        f'realistic commercial photography style, {mood}, {treat}. '
        f'Real props relevant to "{topic}", clean composition, natural soft lighting, no AI-painting artifacts.'
    )


def build_slide_prompts(topic: str, theme: dict, layout: dict, voice: dict,
                        plan: list | None = None, total: int | None = None) -> list:
    if plan is not None:
        total = len(plan)
    if not total:
        total = 6

    aspect = os.environ.get('ASPECT_RATIO', '3:4')
    aspect_label = _aspect_label(aspect)
    layout_key = layout.get('key', '')
    realism = _REALISM.get(layout_key, 'designed marketing slide')
    placement = _TEXT_PLACEMENT.get(layout_key, 'title is the main line (larger), body is a smaller supporting line below it')

    briefs = slide_briefs_for(layout, topic, total)

    prompts = []
    for i, brief in enumerate(briefs):
        sections = []

        # 1. Opening line — sets canvas + slide context immediately
        sections.append(
            f'Create a {realism}, {aspect_label}, slide {i + 1} of {total} in a cohesive carousel.'
        )

        # 2. Global visual theme (lowercase header, narrative flow)
        sections.append('')
        sections.append('Global visual theme that must stay consistent with the full carousel:')
        sections.append(f"{theme['label']} aesthetic — cohesive and identical styling across all slides.")
        sections.append(f"Color palette only: {theme['palette']}.")
        sections.append(f"Typography: {theme['typography']}.")
        sections.append(f"Mood: {theme['mood']}.")
        sections.append(f"Treatment: {theme['treatment']}.")
        sections.append(f"Decoration motifs: {theme['decoration']}.")
        sections.append('Keep palette, fonts, texture, and decorative motifs identical to the other slides in the carousel.')

        # 3. Composition rules (lowercase header)
        sections.append('')
        sections.append('Composition rules that must be followed exactly:')
        sections.append(layout['composition'])

        # 4. Voice & tone (compact, only mentions tone/style not the rule wall)
        sections.append('')
        sections.append(f"Voice and tone for any text shown: {voice['label']} ({voice['tone']}).")

        # 5. This specific slide content
        sections.append('')
        sections.append('This specific slide content:')
        sections.append(brief)
        if layout_key == 'photo-driven':
            sections.append(_photo_direction_for(theme, voice, topic))

        # 6. Text lock + placement (only when plan provides explicit text)
        if plan and i < len(plan):
            slide = plan[i]
            title = _escape(slide.get('title', ''))
            body = _escape(slide.get('body', ''))
            if title or body:
                sections.append('')
                sections.append(
                    'Text lock — render these strings exactly, character for character, '
                    'in the same language they are written. Do not paraphrase, do not add words, '
                    'keep punctuation as-is.'
                )
                if title:
                    sections.append(f'Title: "{title}"')
                if body:
                    sections.append(f'Body: "{body}"')
                sections.append(f'Text placement: {placement}.')

        # 7. Final quality directive (no contradictions — uses realism hint)
        sections.append('')
        sections.append(
            'Text must be legible, well-kerned, and free of garbled or extra letters. '
            'No watermark, no logo, no signature on the slide.'
        )

        prompts.append('\n'.join(sections))

    return prompts
