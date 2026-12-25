"""Draw every template in English and Chinese with the example data."""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXTRA = {"fig1_route_map": ["--capacity", "100"], "fig2_convergence": ["--reference", "1000"]}

for script in sorted(HERE.glob("fig*.py")):
    for lang in ("en", "zh"):
        out = HERE / "output" / f"{script.stem}_{lang}"
        subprocess.run([sys.executable, str(script), "--lang", lang, "--out", str(out),
                        *EXTRA.get(script.stem, []), *sys.argv[1:]], check=True)
