from os import getenv
from typing import Any

from dotenv import load_dotenv

load_dotenv()


def get_env(variable: str, default: str | None = None) -> Any:
    value = getenv(variable)
    if value is None:
        return default
    return value
