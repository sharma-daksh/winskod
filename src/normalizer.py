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
    "just",
    "please",
}

CONVERSATIONAL_PHRASES = [
    r"\bcan\s+you\s+(?:please\s+)?(?:be\s+)?",
    r"\bcould\s+you\s+(?:please\s+)?(?:be\s+)?",
    r"\bhello\s+my\s+friend\b",
    r"\bhi\s+my\s+friend\b",
    r"\bplease\s+do\s+it\s+for\s+me\b",
    r"\bdo\s+it\s+for\s+me\b",
    r"\bfor\s+me\b",
    r"\basap\b",
    r"\btoday\b",
]


def lemmatize_token(token: str) -> str:
    """
    Lightweight rule-based lemmatizer for OS command terms.
    Skips structural entity keywords so they don't break regex extraction.
    """
    # Do not lemmatize structural words used by entity extractors
    protected_words = {
        "named", "name", "called", "file", "files", 
        "folder", "folders", "directory", "directories"
    }
    if token in protected_words:
        return token

    irregular_lemmas = {
        "directories": "directory",
        "folders": "folder",
        "files": "file",
        "documents": "document",
        "creates": "create",
        "creating": "create",
        "created": "create",
        "deletes": "delete",
        "deleting": "delete",
        "deleted": "delete",
        "moves": "move",
        "moving": "move",
        "moved": "move",
        "copies": "copy",
        "copying": "copy",
        "copied": "copy",
        "renames": "rename",
        "renaming": "rename",
        "renamed": "rename",
        "opens": "open",
        "opening": "open",
        "opened": "open",
        "closes": "close",
        "closing": "close",
        "closed": "closed",
        "searches": "search",
        "searching": "search",
        "searched": "search",
        "lists": "list",
        "listing": "list",
        "listed": "list",
    }

    if token in irregular_lemmas:
        return irregular_lemmas[token]

    if token.endswith("ing") and len(token) > 4:
        return token[:-3]

    if token.endswith("es") and len(token) > 3:
        return token[:-1]

    if token.endswith("s") and not token.endswith("ss") and len(token) > 3:
        return token[:-1]

    return token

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

    # Remove hesitation words and fillers.
    tokens = [
        token
        for token in tokens
        if token not in FILLER_WORDS
    ]

    # Apply lightweight lemmatization to each token
    tokens = [
        lemmatize_token(token)
        for token in tokens
    ]

    text = " ".join(tokens)

    return re.sub(
        r"\s+",
        " ",
        text,
    ).strip()