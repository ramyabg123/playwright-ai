import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class AppConfig:
    environment: str
    base_url: str
    action_timeout_ms: int
    navigation_timeout_ms: int
    test_username: str
    test_password: str


def load_config(target_env: str) -> AppConfig:
    environment = target_env.upper()

    if environment == "DEV":
        base_url = os.getenv("BASE_URL")
        test_username = os.getenv("TEST_USERNAME", "")
        test_password = os.getenv("TEST_PASSWORD", "")
    else:
        base_url = os.getenv(f"{environment}_BASE_URL")
        test_username = os.getenv(f"{environment}_TEST_USERNAME", "")
        test_password = os.getenv(f"{environment}_TEST_PASSWORD", "")

    if not base_url:
        raise ValueError(
            f"Set {environment}_BASE_URL before running tests against {target_env}."
        )

    return AppConfig(
        environment=target_env.lower(),
        base_url=base_url,
        action_timeout_ms=int(os.getenv("ACTION_TIMEOUT_MS", "10000")),
        navigation_timeout_ms=int(os.getenv("NAVIGATION_TIMEOUT_MS", "30000")),
        test_username=test_username,
        test_password=test_password,
    )
