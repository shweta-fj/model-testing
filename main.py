"""Parse every resume in input/ with LiteParse (ocria-nano OCR) and save Markdown to output/."""
import json
import os
import shutil
import subprocess
import time
from pathlib import Path

INPUT, OUTPUT = Path("input"), Path("output")
LIT = shutil.which("lit")  # LiteParse CLI: npm i -g @llamaindex/liteparse
# LiteParse converts DOCX/RTF/ODT through LibreOffice; make sure it can find soffice.
os.environ["PATH"] += os.pathsep + r"C:\Program Files\LibreOffice\program"

OUTPUT.mkdir(exist_ok=True)
summary = []

for file in sorted(INPUT.iterdir()):
    out = OUTPUT / f"{file.stem}.md"
    start = time.time()
    result = subprocess.run(
        [LIT, "parse", str(file), "--format", "markdown", "--ocr-backend", "ocria-nano", "-q", "-o", str(out)],
        capture_output=True, text=True,
    )
    ok = result.returncode == 0 and out.exists()
    secs = round(time.time() - start, 1)
    error = None if ok else (result.stderr.strip().splitlines() or ["unknown error"])[-1]
    summary.append({"file": file.name, "ok": ok, "seconds": secs, "error": error})
    print(f"{'OK  ' if ok else 'FAIL'} {file.name} ({secs}s){'  ' + error if error else ''}")

(OUTPUT / "_summary.json").write_text(json.dumps(summary, indent=2))
print(f"\nParsed {sum(s['ok'] for s in summary)}/{len(summary)} files. Summary: output/_summary.json")
