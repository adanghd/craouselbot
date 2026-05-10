"""12 preset VOICE (gaya bahasa konten)."""

VOICES = {
    'edukatif': {
        'label': 'Edukatif',
        'tone': 'neutral, factual, explanatory — like a teacher',
        'rule': (
            'Title harus terdengar seperti judul pelajaran: definisi, pertanyaan terbuka, atau frasa "Apa itu", "Cara kerja", "Memahami". '
            'Body memberi penjelasan jelas dengan analogi sederhana, hindari hype dan jargon. '
            'CTA: "Pelajari lebih lanjut", "Save untuk catatan", "Bookmark sebagai referensi".'
        ),
        'example': 'Apa Itu Compound Interest?',
        'tags': ['educate', 'knowledge', 'tutorial', 'general', 'serious'],
        'suitable': 'edukasi, pelajaran, tutorial, knowledge sharing',
    },
    'persuasif': {
        'label': 'Persuasif',
        'tone': 'reasoned, convincing — builds a case',
        'rule': (
            'Title menggunakan struktur sebab-akibat atau "Kenapa kamu harus", "X alasan untuk", "Yang perlu kamu tahu sebelum". '
            'Body membangun argumen logis dengan bukti / data / contoh konkret. '
            'CTA: "Coba sekarang", "Pertimbangkan ini", "Buktikan sendiri".'
        ),
        'example': 'Kenapa Investasi Reksadana Layak Dipertimbangkan',
        'tags': ['persuade', 'sell', 'business', 'b2c', 'reasoned'],
        'suitable': 'marketing, opini, advocacy, change behavior',
    },
    'hard-sell': {
        'label': 'Hard-Sell',
        'tone': 'direct, urgent, sales-driven',
        'rule': (
            'Title to-the-point sales: "BELI SEKARANG", "Diskon 50% Hari Ini", "Stok Terakhir", harga prominent dengan unit currency. '
            'Body fokus benefit + urgency + scarcity. Sertakan harga, before/after, atau bonus. '
            'CTA: "Order sekarang", "Klik link di bio", "Stok cepat habis", "DM untuk pesan".'
        ),
        'example': 'PROMO! Ayam Geprek 15K Aja — Hari Ini',
        'tags': ['sell', 'hard-sell', 'promo', 'b2c', 'casual', 'urgent'],
        'suitable': 'flash sale, diskon, promo terbatas, F&B drop',
    },
    'storytelling': {
        'label': 'Storytelling',
        'tone': 'narrative arc — character, conflict, resolution',
        'rule': (
            'Title membuka adegan atau memperkenalkan karakter: "Ketika saya pertama kali", "Cerita di balik", "Hari itu". '
            'Body bergerak naratif: setup -> konflik -> twist -> resolusi. '
            'Hindari bullet points dan header generik — gunakan kalimat yang mengalir.'
        ),
        'example': 'Hari Pertama Saya Coba Bisnis Online',
        'tags': ['story', 'narrative', 'inspire', 'lifestyle', 'b2c'],
        'suitable': 'personal brand, journey, case study, brand origin',
    },
    'kontroversial': {
        'label': 'Kontroversial',
        'tone': 'provocative, challenges norms',
        'rule': (
            'Title menggunakan negasi keras atau klaim kontra-intuitif: "Stop", "Salah Besar", "Kebohongan tentang", "Bukan X, tapi Y". '
            'Body menyerang asumsi populer dan menawarkan sudut pandang berlawanan dengan dukungan logika/contoh. '
            'CTA: "Setuju? Komen", "Tag yang masih percaya X", "Save kalau berani jujur".'
        ),
        'example': 'Stop Beli Kopi 50K Tiap Hari — Ini yang Sebenarnya Terjadi',
        'tags': ['controversial', 'opinion', 'engage', 'gen-z', 'punchy'],
        'suitable': 'opini berani, mythbusting, debate, viral hook',
    },
    'hiburan': {
        'label': 'Hiburan',
        'tone': 'humorous, light, playful',
        'rule': (
            'Title mengandung punchline, parodi, atau wordplay. Boleh pakai meme reference, slang asal kontekstual. '
            'Body mengandung jokes ringan, observasi relatable, atau exaggeration komedik. '
            'CTA: "Tag temen yang gini", "Save kalau ngakak", "Komen kalau relate".'
        ),
        'example': 'POV: Niat Diet, Tapi Ada Promo McD',
        'tags': ['entertain', 'humor', 'casual', 'gen-z', 'viral'],
        'suitable': 'meme, viral, light content, lifestyle ringan',
    },
    'konsultatif': {
        'label': 'Konsultatif',
        'tone': 'advisor — speaks from experience',
        'rule': (
            'Title berbicara dari pengalaman: "Setelah 5 tahun saya …", "Klien saya selalu nanya", "Saran dari yang udah pernah". '
            'Body memberi rekomendasi prescriptive berdasarkan pengalaman / case nyata. '
            'CTA: "Save kalau butuh saran", "DM untuk konsultasi", "Hubungi kami".'
        ),
        'example': '8 Tahun Jadi Financial Advisor — Ini 3 Saran Saya',
        'tags': ['advise', 'b2b', 'professional', 'business', 'serious'],
        'suitable': 'jasa konsultan, coach, advisor, agency',
    },
    'informatif': {
        'label': 'Informatif',
        'tone': 'just the facts — news-like',
        'rule': (
            'Title singkat, deskriptif, news-style: "Update: …", "Resmi: …", "Per Mei 2026, …". '
            'Body menjawab who/what/when/where/how dengan urutan kepala paragraf. Tanpa hype, tanpa opini. '
            'CTA: "Selengkapnya di link", "Sumber resmi tertera", "Update lainnya: follow".'
        ),
        'example': 'Update: BI Rate Naik ke 6.25% Per 2 Mei 2026',
        'tags': ['inform', 'news', 'b2b', 'serious', 'general'],
        'suitable': 'news, update kebijakan, rilis produk, fakta',
    },
    'soft-sell': {
        'label': 'Soft-Sell',
        'tone': 'gentle, value-first',
        'rule': (
            'Title berfokus value pembaca, bukan produk: "5 cara hemat …", "Tips simpel …" — produk hanya disebut di slide akhir sebagai opsi. '
            'Body memberi tips/nilai tulus 5 dari 6 slide. Slide akhir menyebutkan produk dengan kalimat pengantar lembut. '
            'CTA: "Kalau tertarik, link di bio", "Cocok kalau kamu …", "Tanya-tanya boleh".'
        ),
        'example': '5 Cara Bikin Kulit Glowing — Tanpa Skincare Mahal',
        'tags': ['sell', 'soft-sell', 'b2c', 'lifestyle', 'beauty'],
        'suitable': 'beauty, wellness, brand awareness, content marketing',
    },
    'inspiratif': {
        'label': 'Inspiratif',
        'tone': 'motivational, uplifting',
        'rule': (
            'Title menggunakan kata aspirational: "Mulai", "Berani", "Kamu bisa", "Selalu ada jalan". '
            'Body mengangkat kemungkinan, mengakui kesulitan, lalu menawarkan dorongan. Tone hangat, encouraging. '
            'CTA: "Save untuk hari berat", "Share kalau butuh pengingat", "Tag yang lagi struggling".'
        ),
        'example': 'Mulai Aja Dulu — Sempurnanya Belakangan',
        'tags': ['inspire', 'motivational', 'lifestyle', 'b2c', 'mass'],
        'suitable': 'motivasi, mental health, journey, personal growth',
    },
    'curiosity-gap': {
        'label': 'Curiosity-Gap',
        'tone': 'tease + withhold — hook-driven',
        'rule': (
            'Title membuka loop tanpa menyelesaikannya: "Kebanyakan orang gak tau …", "Yang gak ada yang ceritain tentang …", "Slide #4 bikin kaget". '
            'Body memberi info partial -> tease lebih banyak di slide berikut. Jangan ungkap semua di slide awal. '
            'CTA terakhir: "Save dulu, baca ulang nanti", "Komen tebakan kamu", "Slide 6 jawabannya".'
        ),
        'example': 'Kebanyakan Investor Pemula Salah di Hal Ini',
        'tags': ['hook', 'engage', 'gen-z', 'viral', 'sell', 'casual'],
        'suitable': 'hook viral, listicle, content TikTok',
    },
    'nostalgic': {
        'label': 'Nostalgic',
        'tone': 'looks back fondly — memory-anchored',
        'rule': (
            'Title merujuk era/momen: "Inget jaman …", "Kamu yang lahir 90an pasti …", "Throwback ke …". '
            'Body memicu memori kolektif: nama brand lama, lagu, gadget, kebiasaan. Tone hangat, sedikit melankolik tapi positif. '
            'CTA: "Tag temen seangkatan", "Komen yang masih inget", "Share kalau pernah ngerasain".'
        ),
        'example': 'Inget Jaman SD Beli Chiki Balls 500 Perak?',
        'tags': ['nostalgic', 'entertain', 'casual', 'lifestyle', 'mass'],
        'suitable': 'throwback, gen-x/millennial brand, retro product',
    },
}

VOICE_KEYS = list(VOICES.keys())
DEFAULT_VOICE = 'edukatif'


def resolve_voice(name):
    if not name:
        return {'key': DEFAULT_VOICE, **VOICES[DEFAULT_VOICE]}
    k = name.lower().strip()
    if k in VOICES:
        return {'key': k, **VOICES[k]}
    for v in VOICE_KEYS:
        if v == k or v.startswith(k) or k in v:
            return {'key': v, **VOICES[v]}
    raise ValueError(f'Voice "{name}" tidak dikenal. Pilihan: {", ".join(VOICE_KEYS)}')


def voice_guide(voice):
    return ' '.join([
        f"VOICE — {voice['label']} ({voice['tone']}). All slide text must follow this voice strictly:",
        voice['rule'],
        f"Example title in this voice: \"{voice['example']}\".",
        'Apply identical voice across all 6 slides — only the slide-specific content varies.',
    ])
