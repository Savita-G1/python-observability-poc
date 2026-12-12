## Drill 1 - App down (2026-12-12)
- Symptom: python-app target DOWN, up=0, /health connection refused
- Investigation: ps showed no uvicorn process; ss showed nothing on 8000/8001
- Root cause: app process killed
- Fix: restarted uvicorn with nohup (logs in app.log)
- Prevention: added TargetDown alert (up == 0 for 30s)
