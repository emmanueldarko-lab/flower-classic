import importlib.util
import sys
from pathlib import Path

import uvicorn
from fastapi.staticfiles import StaticFiles

ROOT = Path(__file__).resolve().parent
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
ENTRYPOINT = ROOT / "index.py"
PUBLIC_DIR = ROOT / "public"

if not ENTRYPOINT.exists():
    sys.exit("Missing index.py. Run this script from inside the project folder.")
if not (PUBLIC_DIR / "index.html").exists():
    sys.exit("Missing public/index.html.")

spec = importlib.util.spec_from_file_location("iris_api", ENTRYPOINT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

app = module.app
# Register static frontend after API routes so /api/* remains handled by FastAPI.
app.mount("/", StaticFiles(directory=PUBLIC_DIR, html=True), name="static")

if __name__ == "__main__":
    print(f"\nRunning {ROOT.name} at http://127.0.0.1:{PORT}  (Ctrl+C to stop)\n")
    uvicorn.run(app, host="127.0.0.1", port=PORT)
