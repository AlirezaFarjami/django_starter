import os
import subprocess
import sys

from dotenv import dotenv_values

from config.constants import BASE_DIR


def test_dev_settings__when_using_example_env__then_django_checks_pass():
    # Start Django in a fresh interpreter so it reads the example before settings load.
    example = dotenv_values(BASE_DIR / ".env.example")
    subprocess.run(
        [sys.executable, "manage.py", "check", "--settings=config.settings.dev"],
        cwd=BASE_DIR,
        env={**os.environ, **example},
        check=True,
    )
