"""Print PDFs via macOS lpr command."""

import os
import subprocess
import time
import uuid

from config import PRINT_DELAY_SECONDS


def print_pdf(pdf_bytes: bytes, filename: str) -> bool:
    safe_name = "".join(c if c.isalnum() or c in "._-" else "_" for c in filename)
    tmp_path = os.path.join("/tmp", f"{uuid.uuid4().hex}_{safe_name}")
    try:
        with open(tmp_path, "wb") as f:
            f.write(pdf_bytes)
        subprocess.run(["lpr", tmp_path], check=True, timeout=30)
        return True
    except Exception:
        return False
    finally:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass


def print_batch(pdfs: list[tuple[str, bytes]]) -> tuple[int, list[str]]:
    successes = 0
    failures: list[str] = []
    for i, (filename, pdf_bytes) in enumerate(pdfs):
        if print_pdf(pdf_bytes, filename):
            successes += 1
        else:
            failures.append(filename)
        if i < len(pdfs) - 1:
            time.sleep(PRINT_DELAY_SECONDS)
    return (successes, failures)
