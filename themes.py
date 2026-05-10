"""12 preset tema visual. Sama dengan versi JS — palet, font, mood, dekorasi."""

THEMES = {
    'romantic': {
        'label': 'Romantic',
        'palette': 'blush pink #F8C8DC, dusty rose #D4889E, cream ivory #F5E6D3, burgundy accent #6B2737',
        'typography': 'elegant serif headlines (Playfair Display style), light italic subtitles, generous letter-spacing',
        'mood': 'soft, dreamy, intimate, feminine',
        'treatment': 'subtle film grain, warm soft-focus glow, light vignette, paper texture overlay',
        'decoration': 'hand-drawn floral sprigs, thin gold botanical line art, small heart accents, watercolor smudges',
        'suitable': 'wedding, dating, self-love, gift, valentine',
        'tags': ['romance', 'beauty', 'lifestyle', 'feminine', 'soft', 'b2c', 'mass'],
    },
    'neon-dark': {
        'label': 'Neon Dark',
        'palette': 'deep black #0A0A0F, electric magenta #FF2EC4, cyan glow #00F0FF, acid lime #C6FF3D',
        'typography': 'bold condensed sans-serif (Space Grotesk / Inter Display), heavy weight, ALL CAPS headlines, monospace accents',
        'mood': 'futuristic, edgy, high-energy, cyberpunk',
        'treatment': 'neon glow / bloom on text, chromatic aberration, scanline texture, deep contrast, glitch artifacts on edges',
        'decoration': 'wireframe grids, holographic shapes, lens flares, brackets [ ] around words, terminal-style cursors',
        'suitable': 'tech, crypto, gaming, AI tools, nightlife',
        'tags': ['tech', 'modern', 'gen-z', 'edgy', 'gaming', 'crypto', 'b2c'],
    },
    'editorial': {
        'label': 'Editorial Magazine',
        'palette': 'off-white #F4F1EC, deep charcoal #1B1B1B, single bold red accent #E63946',
        'typography': 'large modern serif headlines (Tiempos / GT Sectra style) mixed with clean sans-serif body, tight grid, asymmetric layout',
        'mood': 'sophisticated, journalistic, premium, considered',
        'treatment': 'high-quality print feel, fine paper grain, sharp clean photography crops, generous whitespace',
        'decoration': 'thin horizontal rules, page numbers, drop caps, pull quotes in italic, byline-style metadata',
        'suitable': 'thought leadership, business, opinion, longform, finance',
        'tags': ['business', 'finance', 'serious', 'professional', 'b2b', 'premium', 'news'],
    },
    'kuliner': {
        'label': 'Kuliner / Food',
        'palette': 'warm terracotta #C65D3B, butter yellow #F4C95D, basil green #4A7C59, cream #FBF6EC',
        'typography': 'friendly handwritten script for accents (Caveat style), bold rounded sans-serif headlines, casual menu-style numbering',
        'mood': 'appetizing, warm, inviting, tasty',
        'treatment': 'rich saturated food photography, soft natural window light, slight steam/smoke, glossy highlights on food',
        'decoration': 'hand-drawn food doodles, price-tag stickers, dotted lines, recipe-card framing',
        'suitable': 'resep, kuliner, F&B promo, restaurant, jajanan',
        'tags': ['food', 'lifestyle', 'casual', 'b2c', 'mass', 'sell'],
    },
    'retro-90s': {
        'label': 'Retro 90s',
        'palette': 'hot pink #FF4FA3, electric teal #2EC4B6, mustard yellow #FFBF1F, cream #FFF1D6, black ink #111',
        'typography': 'chunky display fonts (Cooper Black / VHS-style), playful mixed weights, slight slant, sticker letters',
        'mood': 'nostalgic, playful, funky, energetic',
        'treatment': 'halftone dot pattern, photocopy texture, slight CMYK misregistration, off-paper stickers, Polaroid edges',
        'decoration': 'star bursts, "WOW!" speech bubbles, cassette tapes, smiley faces, zigzag borders',
        'suitable': 'fashion, music, throwback, gen-z trend, party',
        'tags': ['nostalgic', 'fashion', 'music', 'gen-z', 'casual', 'b2c', 'entertainment'],
    },
    'luxury-gold': {
        'label': 'Luxury Gold',
        'palette': 'jet black #0B0B0B, champagne gold #C9A96E, deep emerald #0F4C3A, ivory #F2EBDD',
        'typography': 'tall thin elegant serif (Didot / Bodoni style), wide tracking, refined italic flourishes, monogram-style initials',
        'mood': 'opulent, exclusive, refined, timeless',
        'treatment': 'metallic gold foil shimmer, subtle marble or velvet background texture, soft directional lighting, polished finish',
        'decoration': 'thin gold frames, art-deco geometric ornaments, laurel wreaths, hairline borders',
        'suitable': 'high-end product, jewelry, real estate, finance, premium',
        'tags': ['premium', 'finance', 'fashion', 'beauty', 'professional', 'b2c', 'serious'],
    },
    'pastel-cute': {
        'label': 'Pastel Cute',
        'palette': 'baby blue #BEE3F8, peach pink #FFCFD2, mint #C1FBA4, lavender #E0BBE4, butter #FFF6BD',
        'typography': 'rounded chunky sans-serif (Quicksand / Nunito style), bouncy lowercase, hand-lettered accents',
        'mood': 'cheerful, soft, playful, kawaii',
        'treatment': 'flat soft pastels, gentle drop shadows, slight 3D bubble extrusion on text, no harsh contrast',
        'decoration': 'kawaii blob shapes, sparkles, tiny stars, cloud puffs, smiley faces, sticker cutouts',
        'suitable': 'kids, beauty, kawaii brand, journaling, baby',
        'tags': ['kids', 'beauty', 'feminine', 'soft', 'casual', 'lifestyle', 'b2c'],
    },
    'minimal-mono': {
        'label': 'Minimal Mono',
        'palette': 'pure white #FFFFFF, near-black #1A1A1A, single neutral gray #E5E5E5',
        'typography': 'precise geometric sans-serif (Inter / Soehne / Helvetica Now), single weight family, tight modular grid, lowercase',
        'mood': 'calm, intentional, focused, swiss',
        'treatment': 'pure flat color, no gradients, no texture, hairline 1px rules, generous whitespace 60%+',
        'decoration': 'single thin line dividers, small unobtrusive numerals, dot bullet, no illustrations',
        'suitable': 'productivity, design, indie SaaS, philosophy, minimalism',
        'tags': ['productivity', 'tech', 'professional', 'serious', 'b2b', 'modern', 'general'],
    },
    'nature-earth': {
        'label': 'Nature Earth',
        'palette': 'forest green #3A5A40, moss #A3B18A, terracotta clay #BC6C25, sand beige #DDB892, off-white #F5F1E8',
        'typography': 'humanist serif headlines (Lora / Source Serif), organic hand-lettered accents, calm body text, wide kerning',
        'mood': 'grounded, wholesome, natural, calm',
        'treatment': 'organic paper texture, dried botanical pressed feel, soft daylight, matte finish, no gloss',
        'decoration': 'leaf silhouettes, wood grain, stone shapes, hand-drawn mountains, small bird/sun line icons',
        'suitable': 'sustainability, wellness, hiking, organic, slow living',
        'tags': ['wellness', 'sustainability', 'lifestyle', 'soft', 'mass', 'travel', 'b2c'],
    },
    'cinematic': {
        'label': 'Cinematic',
        'palette': 'deep teal #0E3B47, burnt orange #D85F2E, warm cream highlights #EFE4D2, near-black shadow #0A0A0A',
        'typography': 'tall condensed sans-serif (Bebas Neue / Anton style) for impact headlines, subtle film-credit serif for subtitles, ALL CAPS lockup',
        'mood': 'dramatic, cinematic, story-driven, moody',
        'treatment': 'teal-and-orange color grade, anamorphic lens flares, letterbox bars top & bottom, subtle film grain, deep shadows',
        'decoration': 'film slate marks, frame counters, "SCENE 01" labels, dust scratches, light leaks',
        'suitable': 'storytelling, brand film, journey, documentary, travel',
        'tags': ['story', 'travel', 'business', 'lifestyle', 'serious', 'b2b', 'b2c'],
    },
    'comic-pop': {
        'label': 'Comic Pop Art',
        'palette': 'primary red #E63946, primary yellow #FFD60A, primary blue #1D4ED8, white #FFFFFF, black ink #000',
        'typography': 'bold comic display lettering (hand-inked feel, Bangers style), exaggerated weight, dynamic baseline, ALL CAPS exclamations',
        'mood': 'punchy, fun, loud, bold',
        'treatment': 'thick black ink outlines, halftone Ben-Day dots fill, hard cell-shaded shadows, no gradients, action lines',
        'decoration': 'speech bubbles, "POW!" "WOW!" "BOOM!" bursts, motion lines, comic panel borders',
        'suitable': 'gen-z meme, fun product, viral, gaming, energy drink',
        'tags': ['humor', 'gen-z', 'kids', 'gaming', 'casual', 'entertainment', 'viral', 'b2c'],
    },
    'gradient-modern': {
        'label': 'Gradient Modern',
        'palette': 'sunset gradient violet #7C3AED -> pink #EC4899 -> orange #FB923C, soft white text, dark backdrop accent #0F172A',
        'typography': 'clean modern geometric sans-serif (Satoshi / General Sans), variable weight contrast, mixed case, optical kerning',
        'mood': 'fresh, modern, vibrant, startup',
        'treatment': 'smooth multi-stop gradient mesh background, glassmorphism cards with blur, soft glow on text, subtle noise',
        'decoration': 'rounded soft-corner cards, abstract blob shapes, simple glyph icons, dotted progress indicators',
        'suitable': 'startup, app launch, modern brand, fintech, edtech',
        'tags': ['tech', 'modern', 'business', 'b2b', 'b2c', 'general', 'productivity'],
    },
}

THEME_KEYS = list(THEMES.keys())
DEFAULT_THEME = 'gradient-modern'


def resolve_theme(name):
    if not name:
        return {'key': DEFAULT_THEME, **THEMES[DEFAULT_THEME]}
    k = name.lower().strip()
    if k in THEMES:
        return {'key': k, **THEMES[k]}
    for t in THEME_KEYS:
        if t == k or t.startswith(k) or k in t:
            return {'key': t, **THEMES[t]}
    raise ValueError(f'Tema "{name}" tidak dikenal. Pilihan: {", ".join(THEME_KEYS)}')


def style_guide(theme):
    return ' '.join([
        f"VISUAL THEME — {theme['label']} (apply identically to every slide for a cohesive carousel):",
        f"Color palette: {theme['palette']}.",
        f"Typography: {theme['typography']}.",
        f"Mood: {theme['mood']}.",
        f"Treatment: {theme['treatment']}.",
        f"Decoration: {theme['decoration']}.",
        "Keep palette, fonts, texture, and decorative motifs IDENTICAL across all slides — only the layout and content varies.",
    ])
