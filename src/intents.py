import re


# ============================================================
# PRIMARY INTENT DETECTION
# ============================================================

def detect_intent(text: str) -> tuple[str, float]:
    """
    Detect the PRIMARY OS action.

    Examples:
        create a file named main.py
            -> create_file

        create a folder named shlok
            -> create_folder

        create a folder and rename it
            -> create_folder
            The parser handles the second action separately.
    """

    text = text.lower()

    # --------------------------------------------------------
    # CREATE FILE
    # --------------------------------------------------------

    if re.search(
        r"\b(create|make|new|generate)\b"
        r".{0,100}?"
        r"\b(file|files|document|documents)\b",
        text,
    ):
        return "create_file", 0.93

    # --------------------------------------------------------
    # CREATE FOLDER
    # --------------------------------------------------------

    if re.search(
        r"\b(create|make|new|generate)\b"
        r".{0,100}?"
        r"\b(folder|folders|directory|directories)\b",
        text,
    ):
        return "create_folder", 0.93

    # --------------------------------------------------------
    # DELETE
    # --------------------------------------------------------

    if re.search(
        r"\b(delete|remove|erase|destroy)\b",
        text,
    ):
        return "delete", 0.90

    # --------------------------------------------------------
    # MOVE
    # --------------------------------------------------------

    if re.search(
        r"\b(move|transfer|relocate)\b",
        text,
    ):
        return "move", 0.88

    # --------------------------------------------------------
    # COPY
    # --------------------------------------------------------

    if re.search(
        r"\b(copy|duplicate)\b",
        text,
    ):
        return "copy", 0.88

    # --------------------------------------------------------
    # RENAME
    # --------------------------------------------------------

    if re.search(
        r"\b(rename|renamed)\b"
        r"|"
        r"\bchange\s+(?:the\s+)?name\b"
        r"|"
        r"\bedit\s+(?:the\s+)?name\b",
        text,
    ):
        return "rename", 0.90

    # --------------------------------------------------------
    # OPEN APPLICATION
    # --------------------------------------------------------

    if re.search(
        r"\b(open|launch|start|run)\b"
        r".{0,80}?"
        r"\b(chrome|firefox|edge|notepad|"
        r"calculator|terminal|cmd|powershell|"
        r"explorer|vscode|code)\b",
        text,
    ):
        return "open_application", 0.88

    # --------------------------------------------------------
    # CLOSE APPLICATION
    # --------------------------------------------------------

    if re.search(
        r"\b(close|quit|exit|terminate|stop)\b"
        r".{0,80}?"
        r"\b(chrome|firefox|edge|notepad|"
        r"calculator|terminal|cmd|powershell|"
        r"explorer|vscode|code)\b",
        text,
    ):
        return "close_application", 0.88

    # --------------------------------------------------------
    # OPEN URL
    # --------------------------------------------------------

    if re.search(
        r"\b(open|visit|go\s+to)\b"
        r".{0,100}?"
        r"(?:https?://|www\.)",
        text,
    ):
        return "open_url", 0.90

    # --------------------------------------------------------
    # SEARCH
    # --------------------------------------------------------

    if re.search(
        r"\b(search|find|look\s+for|look\s+up)\b",
        text,
    ):
        return "search", 0.85

    # --------------------------------------------------------
    # LIST DIRECTORY
    # --------------------------------------------------------

    if re.search(
        r"\b(list|show|display)\b"
        r".{0,80}?"
        r"\b(files?|folders?|contents?|directory)\b",
        text,
    ):
        return "list_directory", 0.85

    return "unknown", 0.0


# ============================================================
# DETECT ALL INTENTS
# ============================================================

def detect_all_intents(text: str) -> list[str]:
    """
    Detect every OS action contained in the input.

    Example:

        create a folder named shlok in desktop
        and rename it to daksh

    returns:

        ["create_folder", "rename"]
    """

    text = text.lower()

    intents = []

    # --------------------------------------------------------
    # CREATE FOLDER
    # --------------------------------------------------------

    if re.search(
        r"\b(create|make|new|generate)\b"
        r".{0,100}?"
        r"\b(folder|folders|directory|directories)\b",
        text,
    ):
        intents.append("create_folder")

    # --------------------------------------------------------
    # CREATE FILE
    # --------------------------------------------------------

    if re.search(
        r"\b(create|make|new|generate)\b"
        r".{0,100}?"
        r"\b(file|files|document|documents)\b",
        text,
    ):
        intents.append("create_file")

    # --------------------------------------------------------
    # RENAME
    # --------------------------------------------------------

    if re.search(
        r"\b(rename|renamed)\b"
        r"|"
        r"\bchange\s+(?:the\s+)?name\b"
        r"|"
        r"\bedit\s+(?:the\s+)?name\b",
        text,
    ):
        intents.append("rename")

    # --------------------------------------------------------
    # DELETE
    # --------------------------------------------------------

    if re.search(
        r"\b(delete|remove|erase|destroy)\b",
        text,
    ):
        intents.append("delete")

    # --------------------------------------------------------
    # MOVE
    # --------------------------------------------------------

    if re.search(
        r"\b(move|transfer|relocate)\b",
        text,
    ):
        intents.append("move")

    # --------------------------------------------------------
    # COPY
    # --------------------------------------------------------

    if re.search(
        r"\b(copy|duplicate)\b",
        text,
    ):
        intents.append("copy")

    # --------------------------------------------------------
    # OPEN APPLICATION
    # --------------------------------------------------------

    if re.search(
        r"\b(open|launch|start|run)\b"
        r".{0,80}?"
        r"\b(chrome|firefox|edge|notepad|"
        r"calculator|terminal|cmd|powershell|"
        r"explorer|vscode|code)\b",
        text,
    ):
        intents.append("open_application")

    # --------------------------------------------------------
    # CLOSE APPLICATION
    # --------------------------------------------------------

    if re.search(
        r"\b(close|quit|exit|terminate|stop)\b"
        r".{0,80}?"
        r"\b(chrome|firefox|edge|notepad|"
        r"calculator|terminal|cmd|powershell|"
        r"explorer|vscode|code)\b",
        text,
    ):
        intents.append("close_application")

    # --------------------------------------------------------
    # OPEN URL
    # --------------------------------------------------------

    if re.search(
        r"\b(open|visit|go\s+to)\b"
        r".{0,100}?"
        r"(?:https?://|www\.)",
        text,
    ):
        intents.append("open_url")

    # --------------------------------------------------------
    # SEARCH
    # --------------------------------------------------------

    if re.search(
        r"\b(search|find|look\s+for|look\s+up)\b",
        text,
    ):
        intents.append("search")

    # --------------------------------------------------------
    # LIST DIRECTORY
    # --------------------------------------------------------

    if re.search(
        r"\b(list|show|display)\b"
        r".{0,80}?"
        r"\b(files?|folders?|contents?|directory)\b",
        text,
    ):
        intents.append("list_directory")

    return intents