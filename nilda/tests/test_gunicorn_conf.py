import json

import pytest
from gunicorn.config import Config
from gunicorn.glogging import Logger

from nilda import gunicorn_conf


def test_gunicorn_error_log_is_json_on_stdout(
    capsys: pytest.CaptureFixture[str],
) -> None:
    cfg = Config()
    cfg.set("logconfig_dict", gunicorn_conf.logconfig_dict)

    Logger(cfg).error("boot")

    line = json.loads(capsys.readouterr().out.splitlines()[-1])
    assert (line["event"], line["level"]) == ("boot", "error")
