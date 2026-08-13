import re

WORD_CORRECTIONS = {
    "chorme": "chrome",
    "chrmoe": "chrome",
    "dowloads": "downloads",
    "downlaods": "downloads",
    "deskop": "desktop",
    "desktp": "desktop",
    "foler": "folder",
    "flder": "folder",
    "floder": "folder",
    "fiile": "file",
    "fle": "file",
    "tolded": "told",
    "tolde": "told",
    "insde": "inside",
}

FILLER_WORDS = {
    "uh", "uhh", "uhhh", "uhhhh", "uhhhhh",
    "um", "umm", "ummm", "ummmm",
    "hmm", "hmmm",
    "basically",
    "actually",
}

CONVERSATIONAL_PHRASES = [
    r"\bhello\s+my\s+friend\b",
    r"\bhi\s+my\s+friend\b",
    r"\bplease\s+do\s+it\s+for\s+me\b",
    r"\bdo\s+it\s+for\s+me\b",
    r"\bfor\s+me\b",
    r"\basap\b",
    r"\btoday\b",
]


def normalize(text: str) -> str:
    text = text.strip().lower()

    # Fix words that speech-to-text commonly joins together.
    joined_words = {
        "insidedesktop": "inside desktop",
        "insidedownloads": "inside downloads",
        "insidedocuments": "inside documents",
        "insidepictures": "inside pictures",
        "insidevideos": "inside videos",
        "insidehome": "inside home",
    }

    for old, new in joined_words.items():
        text = re.sub(
            rf"\b{re.escape(old)}\b",
            new,
            text,
        )

    # Speech forms.
    text = re.sub(
        r"\bdot\s+([a-z0-9]+)\b",
        r".\1",
        text,
    )

    text = re.sub(
        r"\bslash\b",
        "/",
        text,
    )

    # IMPORTANT: raw string prevents the old bad-escape crash.
    text = re.sub(
        r"\bbackslash\b",
        r"\\",
        text,
    )

    text = re.sub(
        r"\bcolon\b",
        ":",
        text,
    )

    # Remove conversational framing.
    for pattern in CONVERSATIONAL_PHRASES:
        text = re.sub(pattern, " ", text)

    # Tokenize.
    tokens = re.findall(
        r"[a-z0-9_.:/\\'-]+",
        text,
    )

    # Correct known STT errors.
    tokens = [
        WORD_CORRECTIONS.get(token, token)
        for token in tokens
    ]

    # Remove hesitation words.
    tokens = [
        token
        for token in tokens
        if token not in FILLER_WORDS
    ]

    text = " ".join(tokens)

    return re.sub(
        r"\s+",
        " ",
        text,
    ).strip()