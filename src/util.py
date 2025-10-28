import os
import re
from typing import Optional

from decouple import config

DESCRIPTION_KEYWORD = config("DESCRIPTION_KEYWORD", default="autocomment_bot")
LAST_POST_FILE = "data/last_post_id.txt"


def bot_message_from_community_description(description: Optional[str]) -> Optional[str]:
    if not description:
        return None
    pattern = f'{DESCRIPTION_KEYWORD}\\s*:?(.*?)(?:/{DESCRIPTION_KEYWORD}|-->|$)'

    match = re.search(pattern, description, re.DOTALL)
    if match:
        return match.group(1).strip()

    return None


def load_last_post_id() -> Optional[str]:
    if os.path.exists(LAST_POST_FILE):
        with open(LAST_POST_FILE, "r") as f:
            return f.read().strip()
    return None


def save_last_post_id(post_id: Optional[str]):
    if not post_id:
        return
    os.makedirs(os.path.dirname(LAST_POST_FILE), exist_ok=True)
    with open(LAST_POST_FILE, "w") as f:
        f.write(str(post_id))
