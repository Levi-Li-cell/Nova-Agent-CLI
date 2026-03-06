from __future__ import annotations

import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

from nova_cli.models import Message


def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


class SessionStore:
    def __init__(self, root: Path):
        self.root = root
        self.root.mkdir(parents=True, exist_ok=True)

    def create_session(self, title: str = "chat") -> str:
        session_id = f"sess_{uuid.uuid4().hex[:10]}"
        payload = {
            "session_id": session_id,
            "title": title,
            "created_at": _now(),
            "updated_at": _now(),
            "messages": [],
        }
        self._write(session_id, payload)
        return session_id

    def load_messages(self, session_id: str) -> List[Message]:
        data = self._read(session_id)
        out: List[Message] = []
        for m in data.get("messages", []):
            out.append(Message(role=str(m.get("role", "user")), content=str(m.get("content", ""))))
        return out

    def append_message(self, session_id: str, message: Message) -> None:
        data = self._read(session_id)
        data.setdefault("messages", []).append({"role": message.role, "content": message.content})
        data["updated_at"] = _now()
        self._write(session_id, data)

    def list_sessions(self) -> List[Dict[str, Any]]:
        rows: List[Dict[str, Any]] = []
        for path in self.root.glob("*.json"):
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
            except Exception:
                continue
            if isinstance(data, dict):
                rows.append(
                    {
                        "session_id": data.get("session_id", path.stem),
                        "title": data.get("title", ""),
                        "updated_at": data.get("updated_at", ""),
                        "message_count": len(data.get("messages", [])),
                    }
                )
        rows.sort(key=lambda x: str(x.get("updated_at", "")), reverse=True)
        return rows

    def _session_path(self, session_id: str) -> Path:
        return self.root / f"{session_id}.json"

    def _read(self, session_id: str) -> Dict[str, Any]:
        path = self._session_path(session_id)
        if not path.exists():
            return {"session_id": session_id, "messages": []}
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            return {"session_id": session_id, "messages": []}

    def _write(self, session_id: str, data: Dict[str, Any]) -> None:
        path = self._session_path(session_id)
        temp = path.with_suffix(".tmp")
        temp.write_text(json.dumps(data, indent=2, ensure_ascii=True), encoding="utf-8")
        temp.replace(path)
