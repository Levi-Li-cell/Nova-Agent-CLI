from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import List


@dataclass
class Skill:
    name: str
    description: str
    triggers: List[str]
    body: str
    path: Path


META_RE = re.compile(r"^---\n(.*?)\n---\n", re.DOTALL)


def _parse_meta(raw: str) -> dict:
    meta = {}
    for line in raw.splitlines():
        line = line.strip()
        if not line or ":" not in line:
            continue
        key, val = line.split(":", 1)
        meta[key.strip()] = val.strip().strip('"')
    return meta


def load_skills(skills_dir: Path) -> List[Skill]:
    if not skills_dir.exists():
        return []
    skills: List[Skill] = []
    for path in skills_dir.glob("*.md"):
        raw = path.read_text(encoding="utf-8", errors="replace")
        meta_match = META_RE.search(raw)
        if meta_match:
            meta_raw = meta_match.group(1)
            meta = _parse_meta(meta_raw)
            body = raw[meta_match.end() :].strip()
        else:
            meta = {}
            body = raw.strip()

        triggers = []
        trigger_raw = meta.get("triggers", "")
        if trigger_raw:
            triggers = [x.strip() for x in trigger_raw.split(",") if x.strip()]

        skills.append(
            Skill(
                name=meta.get("name", path.stem),
                description=meta.get("description", ""),
                triggers=triggers,
                body=body,
                path=path,
            )
        )
    return skills


def match_skills(text: str, skills: List[Skill]) -> List[Skill]:
    low = text.lower()
    result: List[Skill] = []
    for skill in skills:
        if skill.name.lower() in low:
            result.append(skill)
            continue
        for trigger in skill.triggers:
            if trigger.lower() in low:
                result.append(skill)
                break
    return result
