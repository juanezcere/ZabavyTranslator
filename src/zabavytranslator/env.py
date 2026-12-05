from os import getenv
from typing import Any

from dotenv import load_dotenv

load_dotenv()


def get_env(variable: str) -> Any:
    return getenv(variable)
