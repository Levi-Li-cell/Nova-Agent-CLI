from pathlib import Path

from nova_cli.tools.builtin import register_builtin_tools
from nova_cli.tools.registry import ToolRegistry


def test_builtin_tools_shell_and_file(tmp_path: Path) -> None:
    registry = ToolRegistry()
    root = tmp_path
    register_builtin_tools(registry, root)

    write_res = registry.call("write_file", {"path": "a.txt", "content": "hello"})
    assert write_res.get("ok") is True

    read_res = registry.call("read_file", {"path": "a.txt"})
    assert read_res.get("ok") is True
    assert "hello" in read_res.get("content", "")

    block_res = registry.call("shell", {"command": "rm -rf /"})
    assert block_res.get("ok") is False
    assert block_res.get("blocked") is True
