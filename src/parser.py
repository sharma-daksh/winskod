import re

from .models import CommandResult
from .normalizer import normalize
from .intents import detect_intent

from .entities import (
    extract_named_file,
    extract_named_folder,
    extract_location,
    extract_destination,
    extract_application,
    extract_url,
    extract_move_target,
    extract_new_name,
    extract_search_query,
    extract_rename_target,
    extract_multiple_items,
)


class OSCommandParser:

    def parse(
        self,
        raw_text: str,
    ) -> CommandResult:

        normalized = normalize(
            raw_text
        )

        intent, confidence = detect_intent(
            normalized
        )

        target = None
        location = None
        destination = None
        new_name = None

        items = []

        ambiguous = False
        reason = None

        confirmation = False

        # -------------------------
        # CREATE FILE
        # -------------------------

        if intent == "create_file":

            # Check for multiple items first (synced with delete)
            items = extract_multiple_items(normalized)

            if items:
                target = items[0]
            else:
                target = (
                    extract_named_file(
                        normalized
                    )
                )
                items = [target] if target else []

            location = extract_location(
                normalized
            )

            if not target:
                # Fallback pattern for simple names
                match = re.search(
                    r"\b(create|make)\s+(?:file|document)?\s*([a-z0-9_.-]+)",
                    normalized,
                )
                if match:
                    target = match.group(2)
                    items = [target]

            if not target:
                ambiguous = True
                reason = "File name was not specified."
                confidence = 0.55

        # -------------------------
        # CREATE FOLDER
        # -------------------------

        elif intent == "create_folder":

            target = extract_named_folder(
                normalized
            )

            location = extract_location(
                normalized
            )

            # Detect files contained in folder.
            matches = re.finditer(
                r"\bfile\s+"
                r"(?:named|called)\s+"
                r"([a-z0-9_.-]+)\b",
                normalized,
            )

            for match in matches:

                items.append(
                    match.group(1)
                )

            if not target:

                ambiguous = True

                reason = (
                    "Folder name was not specified."
                )

                confidence = 0.55

        # -------------------------
        # DELETE
        # -------------------------

        elif intent == "delete":

            confirmation = True

            # Check for multiple items first
            items = extract_multiple_items(normalized)

            if items:
                target = items[0] # Primary target for backward compatibility
            else:
                target = (
                    extract_named_file(
                        normalized
                    )
                    or extract_named_folder(
                        normalized
                    )
                )
                items = [target] if target else []

            location = extract_location(
                normalized
            )

            if not target:

                match = re.search(
                    r"\b(delete|remove|erase)\s+"
                    r"(?:the\s+)?"
                    r"([a-z0-9_.-]+)",
                    normalized,
                )

                if match:

                    target = (
                        match.group(2)
                    )
                    items = [target]

            if not target:

                ambiguous = True

                reason = (
                    "The item to delete "
                    "was not specified."
                )

                confidence = 0.45

        # -------------------------
        # MOVE / COPY
        # -------------------------

        elif intent in {
            "move",
            "copy",
        }:

            target = extract_move_target(
                normalized
            )

            destination = extract_destination(
                normalized
            )

            if not target or not destination:

                ambiguous = True

                missing = []

                if not target:
                    missing.append(
                        "source"
                    )

                if not destination:
                    missing.append(
                        "destination"
                    )

                reason = (
                    "Missing "
                    + " and ".join(missing)
                    + "."
                )

                confidence = 0.55

       # -------------------------
        # RENAME
        # -------------------------

        elif intent == "rename":

            new_name = extract_new_name(
                normalized
            )

            target = (
                extract_rename_target(
                    normalized
                )
                or extract_named_file(
                    normalized
                )
                or extract_named_folder(
                    normalized
                )
            )

            location = extract_location(
                normalized
            )

            if not target or not new_name:

                ambiguous = True

                reason = (
                    "Both the old and "
                    "new names are required."
                )

                confidence = 0.55

        # -------------------------
        # OPEN / CLOSE APP
        # -------------------------

        elif intent in {
            "open_application",
            "close_application",
        }:

            target = extract_application(
                normalized
            )

            if not target:

                ambiguous = True

                reason = (
                    "Application name "
                    "was not specified."
                )

                confidence = 0.55

        # -------------------------
        # URL
        # -------------------------

        elif intent == "open_url":

            target = extract_url(
                normalized
            )

            if not target:

                ambiguous = True

                reason = (
                    "URL was not specified."
                )

                confidence = 0.55

        # -------------------------
        # SEARCH
        # -------------------------

        elif intent == "search":

            target = extract_search_query(
                normalized
            )

            if not target:

                ambiguous = True

                reason = (
                    "Search query "
                    "was not specified."
                )

                confidence = 0.55

        # -------------------------
        # LIST
        # -------------------------

        elif intent == "list_directory":

            location = (
                extract_location(
                    normalized
                )
                or "current directory"
            )

        command = self.build_command(
            intent,
            target,
            location,
            destination,
            new_name,
            items,
        )

        return CommandResult(
            intent=intent,
            confidence=round(
                confidence,
                2,
            ),
            command=command,
            location=location,
            target=target,
            destination=destination,
            new_name=new_name,
            items=items,
            requires_confirmation=confirmation,
            ambiguous=ambiguous,
            ambiguity_reason=reason,
            normalized_input=normalized,
        )

    @staticmethod
    def build_command(
        intent,
        target,
        location,
        destination,
        new_name,
        items,
    ):

        if intent == "create_file":

            if items and len(items) > 1:
                if len(items) == 2:
                    items_str = f"{items[0]} and {items[1]}"
                else:
                    items_str = ", ".join(items[:-1]) + f", and {items[-1]}"
                    
                if location:
                    return f"Create files ({items_str}) inside {location}."
                return f"Create files: {items_str}."

            if target and location:

                return (
                    f"Create a file named "
                    f"{target} inside "
                    f"{location}."
                )

            if target:

                return (
                    f"Create a file named "
                    f"{target}."
                )

            return "Create a file."

        if intent == "create_folder":

            if (
                target
                and location
                and items
            ):

                return (
                    f"Create a folder named "
                    f"{target} inside "
                    f"{location} containing "
                    f"a file named "
                    f"{items[0]}."
                )

            if target and location:

                return (
                    f"Create a folder named "
                    f"{target} inside "
                    f"{location}."
                )

            if target:

                return (
                    f"Create a folder named "
                    f"{target}."
                )

            return "Create a folder."

        if intent == "delete":

            if items and len(items) > 1:
                if len(items) == 2:
                    items_str = f"{items[0]} and {items[1]}"
                else:
                    items_str = ", ".join(items[:-1]) + f", and {items[-1]}"
                    
                if location:
                    return f"Delete items ({items_str}) from {location}."
                return f"Delete items: {items_str}."

            if target and location:
                return f"Delete {target} from {location}."

            if target:
                return f"Delete {target}."

            return "Delete the specified item."

        if intent == "move":

            if target and destination:

                return (
                    f"Move {target} "
                    f"to {destination}."
                )

            return (
                "Move the specified item."
            )

        if intent == "copy":

            if target and destination:

                return (
                    f"Copy {target} "
                    f"to {destination}."
                )

            return (
                "Copy the specified item."
            )

        if intent == "rename":

            if target and new_name:

                return (
                    f"Rename {target} "
                    f"to {new_name}."
                )

            return (
                "Rename the specified item."
            )

        if intent == "open_application":

            if target:

                return f"Open {target}."

            return (
                "Open the specified application."
            )

        if intent == "close_application":

            if target:

                return f"Close {target}."

            return (
                "Close the specified application."
            )

        if intent == "open_url":

            if target:

                return f"Open {target}."

            return (
                "Open the specified URL."
            )

        if intent == "search":

            if target:

                return (
                    f"Search for {target}."
                )

            return "Search."

        if intent == "list_directory":

            return f"List {location}."

        return (
            "Unable to determine "
            "the requested OS action."
        )