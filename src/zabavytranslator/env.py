from os import getenv

from dotenv import load_dotenv

load_dotenv()


def get_env(variable: str, default: str | None = None) -> str | None:
    value = getenv(variable)
    if value is None:
        return default
    return value
