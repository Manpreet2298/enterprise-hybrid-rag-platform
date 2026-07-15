import json, hashlib
from pathlib import Path
from datetime import datetime, timezone

class ManifestStore:
    def __init__(self, folder: Path, rag_name: str):
        self.path = folder / f".{rag_name}.manifest.json"
        self.data = {"files": {}, "versions": []}
        if self.path.exists():
            self.data = json.loads(self.path.read_text())

    @staticmethod
    def hash_file(path: Path) -> str:
        h = hashlib.sha256()
        with path.open("rb") as f:
            for block in iter(lambda: f.read(1024 * 1024), b""):
                h.update(block)
        return h.hexdigest()

    def changed_files(self, files: list[Path]) -> tuple[list[Path], list[str]]:
        current = {p.name: self.hash_file(p) for p in files}
        old = self.data.get("files", {})
        changed = [p for p in files if old.get(p.name) != current[p.name]]
        deleted = [name for name in old if name not in current]
        self.current = current
        return changed, deleted

    def save_version(self, rag_name: str, department: str):
        self.data["files"] = getattr(self, "current", self.data.get("files", {}))
        self.data.setdefault("versions", []).append({
            "rag_name": rag_name,
            "department": department,
            "upload_date": datetime.now(timezone.utc).isoformat(),
            "file_count": len(self.data["files"]),
        })
        self.path.write_text(json.dumps(self.data, indent=2))
