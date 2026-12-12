"""Command line of the prototype:  .venv/bin/python -m aw_ics <command>   (PYTHONPATH=src, see README)

  init-db [--no-demo] [--password P]   build var/aw.db from the DDL, the synthetic dataset and the synthetic demo seed
  reset-db [--no-demo] [--password P]  delete and rebuild var/aw.db (and the MCP state)
  build-image                          docker build of the AI image aw-ics-ai:0.3 (harness + MCP server + model relay)
  ai-up | ai-down                      start / stop the AI containers; with AW_MODEL_MODE=ollama also warm the model up
  serve [--port 8000]                  run the web interface on 127.0.0.1 (AW_DEMO=1 enables the demo auto-login)
  demo [--base URL] [--screens DIR] [--protocol-trace]
                                       run the demo scenarios A–D against a running AW_DEMO=1 server (see aw_ics/demo.py)
"""
import argparse
import secrets
import shutil
import subprocess
import sys

from .config import REPO, SETTINGS


def _init(force, demo, password):
    from . import db, services
    if force:
        subprocess.run(["docker", "rm", "-f", SETTINGS.mcp_container], capture_output=True)
        shutil.rmtree(SETTINGS.mcp_state, ignore_errors=True)
        shutil.rmtree(SETTINGS.snapshots, ignore_errors=True)
    db.init_db(force=force, demo=demo)
    pw = password or secrets.token_urlsafe(9)
    services.set_demo_password(pw)
    print(f"database: {SETTINGS.db_path}")
    print(f"demo password for the synthetic accounts (shown once): {pw}" if not password else "demo password set")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="aw_ics", description="AW ICS educational prototype (TASK 08C)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("init-db", "reset-db"):
        s = sub.add_parser(name)
        s.add_argument("--no-demo", action="store_true", help="without the synthetic demo seed")
        s.add_argument("--password", help="demo password for the synthetic accounts (default: random, printed once)")
    sub.add_parser("build-image")
    sub.add_parser("ai-up")
    sub.add_parser("ai-down")
    s = sub.add_parser("serve")
    s.add_argument("--port", type=int, default=8000)
    s = sub.add_parser("demo")
    s.add_argument("--base", default="http://127.0.0.1:8000")
    s.add_argument("--screens", help="directory for headless-Chrome screenshots of the screens")
    s.add_argument("--protocol-trace", action="store_true", help="also save one redacted MCP protocol exchange")
    a = ap.parse_args(argv)
    if a.cmd in ("init-db", "reset-db"):
        try:
            _init(a.cmd == "reset-db", not a.no_demo, a.password)
        except FileExistsError as e:
            print(e)
            return 1
    elif a.cmd == "build-image":
        return subprocess.run(["docker", "build", "-f", "docker/ai/Dockerfile", "-t", SETTINGS.image, "."], cwd=REPO).returncode
    elif a.cmd == "ai-up":
        from .ai import gateway
        if SETTINGS.ai_mode == "docker":
            gateway.ensure_ai_stack()
            print(f"network {SETTINGS.network} (internal) and container {SETTINGS.mcp_container} are running")
        if SETTINGS.model_mode == "ollama":
            if SETTINGS.ai_mode == "docker":
                gateway.ensure_relay()
                print(f"model relay {SETTINGS.relay_container} is running")
            print(f"{SETTINGS.model_name} ({SETTINGS.tool_mode}) is warm after {gateway.warm_up():.1f} s")
    elif a.cmd == "ai-down":
        from .ai import gateway
        gateway.stop_ai_stack()
        print("AI stack stopped")
    elif a.cmd == "serve":
        import uvicorn
        from .web.app import create_app
        uvicorn.run(create_app(), host="127.0.0.1", port=a.port, log_level="info")
    elif a.cmd == "demo":
        from . import demo
        for url, location, flash in demo.run(a.base, a.screens, a.protocol_trace):
            print(f"  POST {url} → {location}  {flash}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
