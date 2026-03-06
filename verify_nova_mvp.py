"""End-to-end verification for Nova Agent CLI MVP."""

import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).parent.resolve()


def run(cmd: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        cmd,
        cwd=str(ROOT),
        shell=True,
        text=True,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        timeout=120,
    )


def pass_line(msg: str) -> None:
    print(f"[PASS] {msg}")


def fail(msg: str, detail: str = "") -> None:
    print(f"[FAIL] {msg}")
    if detail:
        print(f"       {detail}")
    raise SystemExit(1)


def main() -> None:
    print("=== verify_nova_mvp ===")

    cp = run("python -m pytest -q")
    if cp.returncode != 0:
        fail("unit tests", cp.stdout + "\n" + cp.stderr)
    pass_line("unit tests")

    cp = run('python -m nova_cli.cli doctor --config "nova.config.toml"')
    if cp.returncode != 0:
        fail("doctor command", cp.stdout + "\n" + cp.stderr)
    pass_line("doctor command")

    cp = run('python -m nova_cli.cli mcp --config "nova.config.toml"')
    if cp.returncode != 0 or "mcp_filesystem_echo" not in (cp.stdout + cp.stderr):
        fail("mcp discovery", cp.stdout + "\n" + cp.stderr)
    pass_line("mcp discovery")

    cp = run('python -m nova_cli.cli chat "please use mcp" --config "nova.config.toml"')
    if cp.returncode != 0 or "Completed" not in cp.stdout:
        fail("mcp chat flow", cp.stdout + "\n" + cp.stderr)
    pass_line("mcp chat flow")

    events_path = ROOT / ".nova" / "runtime" / "events.jsonl"
    if not events_path.exists():
        fail("events log exists")

    content = events_path.read_text(encoding="utf-8", errors="replace")
    if "mcp_filesystem_echo" not in content:
        fail("events contain mcp tool evidence")
    pass_line("events contain mcp evidence")

    print("=== verify_nova_mvp PASSED ===")


if __name__ == "__main__":
    main()
