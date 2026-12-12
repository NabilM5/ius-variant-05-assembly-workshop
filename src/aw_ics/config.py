"""Paths and settings of the prototype. Everything runtime-generated lives in var/ (git-ignored)."""
import os
import secrets
from dataclasses import dataclass, field
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


@dataclass
class Settings:
    var: Path = field(default_factory=lambda: Path(os.environ.get("AW_VAR", REPO / "var")))
    # AI execution mode: "docker" = harness and MCP server in containers (isolation, D-89);
    # "inprocess" = harness and MCP server inside the app process: for tests only, NOT a sandbox.
    ai_mode: str = field(default_factory=lambda: os.environ.get("AW_AI_MODE", "docker"))
    image: str = field(default_factory=lambda: os.environ.get("AW_AI_IMAGE", "aw-ics-ai:0.3"))
    network: str = "aw_ai_net"
    mcp_container: str = "aw-ics-mcp"
    mcp_port: int = 8080
    stub_scenario: str = field(default_factory=lambda: os.environ.get("AW_STUB_SCENARIO", "valid"))
    # Model provider (TASK 09): "stub" = scripted answers (default); "ollama" = a real local model. The URL is the address
    # as seen from this computer (for example an SSH tunnel on the loopback interface); it must not carry credentials.
    model_mode: str = field(default_factory=lambda: os.environ.get("AW_MODEL_MODE", "stub"))
    ollama_url: str = field(default_factory=lambda: os.environ.get("AW_OLLAMA_URL", "http://127.0.0.1:11435"))
    model_name: str = field(default_factory=lambda: os.environ.get("AW_MODEL_NAME", "qwen3:0.6b"))
    tool_mode: str = field(default_factory=lambda: os.environ.get("AW_TOOL_MODE", "orchestrated"))
    egress_network: str = "aw_ai_egress"
    relay_container: str = "aw-ics-relay"
    relay_port: int = 8090
    # "demonstration" (default): synthetic data, the AI may be asked if AI_ENABLED is set. Any other value, e.g. "operation":
    # the AI is never asked, whatever AI_ENABLED says, because policy AI-16 needs an evaluation on real labelled cases (G0)
    # and none exists. There is deliberately no setting that lifts this; it needs a decision and a code change (D-123).
    profile: str = field(default_factory=lambda: os.environ.get("AW_PROFILE", "demonstration"))
    demo: bool = field(default_factory=lambda: os.environ.get("AW_DEMO", "0") == "1")

    @property
    def db_path(self):
        return self.var / "aw.db"

    @property
    def snapshots(self):
        return self.var / "snapshots"

    @property
    def mcp_state(self):
        return self.var / "mcp-state"

    @property
    def secrets_dir(self):
        return self.var / "secrets"

    @property
    def cap_key_path(self):
        return self.secrets_dir / "cap.key"

    def ensure_dirs(self):
        for d in (self.var, self.snapshots, self.mcp_state, self.secrets_dir):
            d.mkdir(parents=True, exist_ok=True)
        os.chmod(self.secrets_dir, 0o700)
        # The MCP container user (UID 10001) must be able to read snapshots and write its own state directory.
        os.chmod(self.snapshots, 0o755)
        os.chmod(self.mcp_state, 0o777)

    def secret(self, name, nbytes=32):
        """Read or create a random secret file (mode 0600). Never printed or logged."""
        self.ensure_dirs()
        p = self.secrets_dir / name
        if not p.exists():
            p.write_bytes(secrets.token_bytes(nbytes))
            os.chmod(p, 0o600)
        return p.read_bytes()

    def cap_key(self):
        key = self.secret("cap.key")
        # The MCP container reads the key through a read-only bind mount as UID 10001; the directory stays 0700.
        os.chmod(self.cap_key_path, 0o644)
        return key


SETTINGS = Settings()
