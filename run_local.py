import importlib.util
import sys
from pathlib import Path

import uvicorn
from fastapi.staticfiles import StaticFiles

ROOT = Path(__file__).resolve().parent
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8000

for needed in ("api/index.py", "public/index.html"):
    if not (ROOT / needed).exists():
        sys.exit(f"Missing {needed}. Run this script from inside a project folder.")

spec = importlib.util.spec_from_file_location("api_index", ROOT / "api" / "index.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

app = module.app
app.mount("/", StaticFiles(directory=ROOT / "public", html=True), name="static")

if __name__ == "__main__":
    print(f"\nRunning {ROOT.name} at http://localhost:{PORT}  (Ctrl+C to stop)\n")
    uvicorn.run(app, host="127.0.0.1", port=PORT)