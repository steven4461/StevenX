"""Runtime guard for controlled file writes and safe system reloads."""
from pathlib import Path

SYSTEM_PATHS = ("Engine", "Libraries", "Settings", "main.py")

class SystemReloadSignal(Exception):
    def __init__(self, target_path):
        self.target_path = str(target_path)
        super().__init__(f"Reload requested after editing {target_path}")

class PlaygroundGuard:
    def __init__(self, root_dir: Path | None = None):
        self.root_dir = Path(root_dir) if root_dir else Path(__file__).resolve().parent.parent
        self.stage = "INIT"
        self.writes_paused = False
        self.revoked_libraries = set()
        self.active_library = None

    def set_stage(self, stage: str): self.stage = stage
    def pause_writes(self): self.writes_paused = True
    def resume_writes(self): self.writes_paused = False
    def revoke_library(self, name):
        if name: self.revoked_libraries.add(name.upper())

    def is_system_path(self, path):
        try:
            rel = Path(path).resolve().relative_to(self.root_dir.resolve())
            return bool(rel.parts) and rel.parts[0] in SYSTEM_PATHS
        except ValueError: return False

    def guarded_write(self, path, content, library_name=None):
        owner = (library_name or self.active_library or "USER").upper()
        if self.writes_paused: raise PermissionError("FILES.WRITE is paused during core maintenance.")
        if owner in self.revoked_libraries: raise PermissionError(f"Library {owner!r} is blocked after a previous write error.")
        target = Path(str(path)).expanduser()
        if not target.is_absolute(): target = self.root_dir / target
        system = self.is_system_path(target)
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(str(content), encoding="utf-8")
        except Exception:
            if owner != "USER": self.revoke_library(owner)
            raise
        if system and owner != "USER": raise SystemReloadSignal(target)
        return None
