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
# NAMED FILE
# ============================================================

def extract_named_file(text: str):
    """
    Extract:
        file named main
        file named main.py
        file called test.txt
        document named report.pdf
    """

    patterns = [
        r'\b(?:file|document)\s+(?:named|called)\s+["\']([^"\']+)["\']',
        r'\b(?:file|document)\s+(?:named|called)\s+([a-z0-9_.-]+)',
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)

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
    """
    Extract:
        folder named shlok
        folder called final
        directory named projects
    """

    patterns = [
        r'\b(?:folder|directory)\s+(?:named|called)\s+["\']([^"\']+)["\']',
        r'\b(?:folder|directory)\s+(?:named|called)\s+([a-z0-9_.-]+)',
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)

        if match:
            return match.group(1).strip()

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
    Extract:
        move file to desktop
        copy file into downloads
        transfer main.py to shlok
    """

    # Known Windows locations.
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

    # Arbitrary folder destination.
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
    Extract:
        move main.py to desktop
        copy report.txt into downloads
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
# NEW NAME
# ============================================================

def extract_new_name(text: str):
    """
    Extract:
        rename shlok to daksh
        rename folder shlok as daksh
        edit the name to daksh
        change the name to daksh
    """

    patterns = [

        # rename ... to/as ...
        r'\brename\b'
        r'.*?'
        r'\b(?:to|as)\s+'
        r'["\']?([a-z0-9_.-]+)["\']?',

        # change the name to ...
        r'\bchange\s+(?:the\s+)?name\b'
        r'.*?'
        r'\b(?:to|as)\s+'
        r'["\']?([a-z0-9_.-]+)["\']?',

        # edit the name to ...
        r'\bedit\s+(?:the\s+)?name\b'
        r'.*?'
        r'\b(?:to|as)\s+'
        r'["\']?([a-z0-9_.-]+)["\']?',
    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            text,
            re.IGNORECASE,
        )

        if match:
            return match.group(1)

    return None


# ============================================================
# APPLICATION
# ============================================================

def extract_application(text: str):
    """
    Extract application names.
    """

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

        return match.group(0).rstrip(
            '.,)'
        )

    return None


# ============================================================
# SEARCH QUERY
# ============================================================

def extract_search_query(text: str):
    """
    Extract:
        search for python
        find chrome
        look for report.pdf
    """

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

            # Remove conversational tail.
            value = re.sub(
                r'\b(?:please|asap|today)\b.*$',
                '',
                value,
                flags=re.IGNORECASE,
            ).strip()

            return value

    return None


# ============================================================
# BACKWARD-COMPATIBILITY ALIASES
# ============================================================

# These allow older parser code to continue working.

extract_filename = extract_named_file

extract_folder_name = extract_named_folder

extract_move_copy_target = extract_move_target