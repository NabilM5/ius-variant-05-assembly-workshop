"""Runtime tests of the TASK 08C prototype. Each test builds a fresh database from schemas/logical-model.sql, the
synthetic dataset and the synthetic demo seed in a temporary directory. Design checks live in validation/scripts/."""
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from aw_ics import db  # noqa: E402
from aw_ics.config import SETTINGS  # noqa: E402

DEMO_PASSWORD = "test-only-password"


@pytest.fixture()
def fresh(tmp_path):
    """A fresh prototype state in tmp_path/var; AI in-process unless a test switches it."""
    old = (SETTINGS.var, SETTINGS.ai_mode, SETTINGS.stub_scenario, SETTINGS.demo)
    SETTINGS.var = tmp_path / "var"
    SETTINGS.ai_mode = "inprocess"
    SETTINGS.stub_scenario = "valid"
    db.reset_engine_cache()
    db.init_db(force=True)
    from aw_ics import services
    services.set_demo_password(DEMO_PASSWORD)
    yield SETTINGS
    db.reset_engine_cache()
    SETTINGS.var, SETTINGS.ai_mode, SETTINGS.stub_scenario, SETTINGS.demo = old


def docker_ready():
    if not shutil.which("docker"):
        return False
    try:
        if subprocess.run(["docker", "info"], capture_output=True, timeout=20).returncode != 0:
            return False
        # 'docker image ls -q' and not 'docker image inspect <name>': with the containerd image store of Docker Desktop
        # the latter answers "No such image" for a tag that exists and runs (E-76)
        ls = subprocess.run(["docker", "image", "ls", "-q", SETTINGS.image], capture_output=True, text=True, timeout=20)
        return ls.returncode == 0 and ls.stdout.strip() != ""
    except Exception:
        return False


def failed_p4(services, note=None, code="E-BOOT-01"):
    """Register the failed first attempt of demo product P-4 (inspector U-INS-1)."""
    return services.register_attempt("U-INS-1", "P-4", "FAILED", "POST and boot", code, "No boot; drive not listed", note, "2026-12-09T08:00")
