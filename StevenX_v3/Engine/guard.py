"""Playground guardrail & core integrity helper for Steven X.

Provides:
- Stage tracking (CORE -> LIBRARIES -> INTERFACE)
- Controlled FILES.WRITE attribution & per-library write revocation on error
- Pause flag so file-writing libraries can be halted during core repair
"""
from pathlib import Path


SYSTEM_PATHS = ("Engine", "Libraries", "Settings", "main.py")


class SystemReloadSignal(Exception):
    """Raised when a valid system-affecting edit requests a clean reload."""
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

    def set_stage(self, stage: str):
        self.stage = stage

    def pause_writes(self):
        self.writes_paused = True

    def resume_writes(self):
        self.writes_paused = False

    def revoke_library(self, lib_name: str):
        if lib_name:
            self.revoked_libraries.add(lib_name.upper())

    def is_system_path(self, target_path: Path) -> bool:
        try:
            rel = target_path.resolve().relative_to(self.root_dir.resolve())
            parts = rel.parts
            if not parts:
                return False
            return parts[0] in SYSTEM_PATHS
        except ValueError:
            return False

    def guarded_write(self, path, content, library_name=None):
        owner = (library_name or self.active_library or "USER").upper()
        if self.writes_paused:
            raise PermissionError("FILES.WRITE is currently paused during core maintenance/repair.")
        if owner in self.revoked_libraries:
            raise PermissionError(f"Library {owner!r} has been blocked from editing files after a previous error.")

        target = Path(str(path))
        is_system = self.is_system_path(target)
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(str(content), encoding="utf-8")
        except Exception:
            if owner != "USER":
                self.revoke_library(owner)
            raise

        if is_system and owner != "USER":
            raise SystemReloadSignal(target)
        return None
