# Steven X v0.2.0

Run examples from this folder:

```bash
python3 main.py Programs/HelloWorld.sx
python3 main.py Programs/ImageDemo.sx
```

Includes:
- Three-stage boot order (`CORE` -> `LIBRARIES` -> `INTERFACE`) via `Engine/guard.py`
- Guarded `FILES.WRITE` with per-library write revocation on error and `SystemReloadSignal`
- Fixed `REPEAT` boolean check, `IMPORT` global binding, and `invoke` error token positions
- Dependency-free `IMAGE` SVG library in `Libraries/IMAGE/`
