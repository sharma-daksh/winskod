import re


# ============================================================
# LOCATIONS
# ============================================================

LOCATIONS = {
    "downloads": "Downloads",
    "download": "Downloads",
    "desktop": "Desktop",
    "documents": "Documents",
    "document": "Documents",
    "pictures": "Pictures",
    "picture": "Pictures",
    "music": "Music",
    "videos": "Videos",
    "video": "Videos",
    "home": "Home",
}


# ============================================================
# SHARED NAME INDICATORS
# ============================================================

NAME_INDICATORS = (
    r"(?:named|name|called|call\s+it|name\s+it|"
    r"with\s+the\s+name|with\s+name|by\s+the\s+name|"
    r"known\s+as|titled)"
)


# ============================================================
# NAMED FILE
# ============================================================

def extract_named_file(text: str):
  """Extract file names with expanded name indicators."""

  patterns = [
      rf'\b(?:file|document)\s+{NAME_INDICATORS}\s+["\']([^"\']+)["\']',
      rf'\b(?:file|document)\s+{NAME_INDICATORS}\s+([a-z0-9_.-]+)',
  ]

  for pattern in patterns:
    match = re.search(
        pattern,
        text,
        re.IGNORECASE,
    )

    if match:
      return match.group(1).strip()

  # Fallback for explicit filenames.
  match = re.search(
      r'\b([a-z0-9_-]+\.[a-z0-9]+)\b',
      text,
      re.IGNORECASE,
  )

  if match:
    return match.group(1)

  return None

# ============================================================
# NAMED FOLDER
# ============================================================

def extract_named_folder(text: str):
  """Extract folder names, skipping pronoun artifacts like 'it'."""

  patterns = [
      # Matches things like "name it final" or "called it project"
      rf'\b(?:folder|directory)\b.*?\b{NAME_INDICATORS}\s+(?:it\s+)?(?:as\s+)?["\']?([a-z0-9_.-]+)["\']?',
  ]

  for pattern in patterns:
    match = re.search(
        pattern,
        text,
        re.IGNORECASE,
    )

    if match:
      val = match.group(1)
      # Ensure it doesn't accidentally return 'it' if nothing else followed
      if val and val.lower() != "it":
        return val.strip()

  return None


# ============================================================
# LOCATION
# ============================================================

def extract_location(text: str):
    """
    Extract locations such as:
        inside desktop
        in downloads
        on desktop
        inside the downloads folder
    """

    location_pattern = (
        r'\b(?:inside|in|under|within|on|at)\s+'
        r'(?:the\s+)?'
        r'(downloads?|desktop|documents?|pictures?|'
        r'music|videos?|home)'
        r'(?:\s+folder|\s+directory)?\b'
    )

    match = re.search(
        location_pattern,
        text,
        re.IGNORECASE,
    )

    if match:
        return LOCATIONS.get(
            match.group(1).lower()
        )

    return None


# ============================================================
# DESTINATION
# ============================================================

def extract_destination(text: str):
    """
    Extract destination locations.
    """

    match = re.search(
        r'\b(?:to|into)\s+'
        r'(?:the\s+)?'
        r'(downloads?|desktop|documents?|pictures?|'
        r'music|videos?|home)'
        r'(?:\s+folder|\s+directory)?\b',
        text,
        re.IGNORECASE,
    )

    if match:
        return LOCATIONS.get(
            match.group(1).lower()
        )

    match = re.search(
        r'\b(?:to|into)\s+'
        r'(?:the\s+)?'
        r'([a-z0-9_.-]+)',
        text,
        re.IGNORECASE,
    )

    if match:
        return match.group(1)

    return None


# ============================================================
# MOVE / COPY TARGET
# ============================================================

def extract_move_target(text: str):
    """
    Extract move/copy source items.
    """

    patterns = [
        r'\b(?:move|copy|transfer|relocate)\s+'
        r'(.+?)\s+'
        r'(?:to|into)\s+'
        r'(?:the\s+)?'
        r'(?:downloads?|desktop|documents?|pictures?|'
        r'music|videos?|home)\b',

        r'\b(?:move|copy|transfer|relocate)\s+'
        r'(.+?)\s+'
        r'(?:to|into)\s+'
        r'[a-z0-9_.-]+\b',
    ]

    for pattern in patterns:
        match = re.search(
            pattern,
            text,
            re.IGNORECASE,
        )

        if match:
            value = match.group(1).strip()
            value = re.sub(
                r'^(?:the|a|an)\s+',
                '',
                value,
                flags=re.IGNORECASE,
            )
            return value

    return None


# ============================================================
# NEW NAME & RENAME TARGET EXTRACTION
# ============================================================

def extract_new_name(text: str):
    """
    Extract new names for renaming.
    """
    patterns = [
        r'\brename\b.*?\b(?:to|as)\s+["\']?([a-z0-9_.-]+)["\']?',
        r'\bchange\s+(?:the\s+)?name\b.*?\b(?:to|as)\s+["\']?([a-z0-9_.-]+)["\']?',
        r'\bedit\s+(?:the\s+)?name\b.*?\b(?:to|as)\s+["\']?([a-z0-9_.-]+)["\']?',
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(1)

    return None


def extract_rename_target(text: str):
    """
    Extract the original item name when renaming, e.g.:
    'rename file old to new' -> extracts 'old'
    """
    match = re.search(
        r'\brename\b\s+(?:file|document|folder|directory)?\s*(?:the\s+)?["\']?([a-z0-9_.-]+)["\']?\s+to\b',
        text,
        re.IGNORECASE,
    )
    if match:
        val = match.group(1).lower()
        if val not in {"file", "document", "folder", "directory"}:
            return match.group(1)
            
    # Fallback pattern if 'file' keyword isn't used
    match2 = re.search(
        r'\brename\b\s+["\']?([a-z0-9_.-]+)["\']?\s+to\b',
        text,
        re.IGNORECASE,
    )
    if match2:
        return match2.group(1)

    return None


# ============================================================
# APPLICATION
# ============================================================

def extract_application(text: str):
    """Extract application names."""

    match = re.search(
        r'\b(?:open|launch|start|run|close|quit|exit)\s+'
        r'([a-z0-9_.+-]+)',
        text,
        re.IGNORECASE,
    )

    if match:
        app = match.group(1).lower()
        if app not in LOCATIONS:
            return app

    return None


# ============================================================
# URL
# ============================================================

def extract_url(text: str):
    match = re.search(
        r'(?:https?://|www\.)[^\s]+',
        text,
        re.IGNORECASE,
    )

    if match:
        return match.group(0).rstrip('.,)')

    return None


# ============================================================
# SEARCH QUERY
# ============================================================

def extract_search_query(text: str):
    patterns = [
        r'\bsearch\s+(?:for\s+)?(.+)',
        r'\bfind\s+(.+)',
        r'\blook\s+for\s+(.+)',
        r'\blook\s+up\s+(.+)',
    ]

    for pattern in patterns:
        match = re.search(
            pattern,
            text,
            re.IGNORECASE,
        )

        if match:
            value = match.group(1).strip()
            value = re.sub(
                r'\b(?:please|asap|today)\b.*$',
                '',
                value,
                flags=re.IGNORECASE,
            ).strip()
            return value

    return None

def extract_multiple_items(text: str):
    """
    Extract multiple items from commands like:
    'delete file a, b, and c' or 'create file a b and w'
    """
    # Added 'create' and 'make' to the stripped action verbs
    cleaned = re.sub(
        r'^\b(?:create|make|delete|remove|erase|copy|move|open|close)\b\s+(?:file|files|document|documents|folder|folders|directory|directories|named|called)?\s*',
        '',
        text,
        flags=re.IGNORECASE
    )
    
    # Clean up filler words like 'and' or 'or' standing alone
    cleaned = re.sub(r'\b(?:and|or)\b', ',', cleaned, flags=re.IGNORECASE)
    
    # Split by commas or whitespace blocks
    parts = re.split(r'\s*,\s*|\s+', cleaned)
    
    # Filter out empty strings and generic keywords
    items = [
        p.strip() for p in parts 
        if p.strip() and p.strip().lower() not in {
            "file", "files", "folder", "folders", "directory", "directories", "document", "documents"
        }
    ]
    
    return items if len(items) > 1 else []

# ============================================================
# BACKWARD-COMPATIBILITY ALIASES
# ============================================================

extract_filename = extract_named_file
extract_folder_name = extract_named_folder
extract_move_copy_target = extract_move_target