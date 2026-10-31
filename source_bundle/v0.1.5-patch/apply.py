from pathlib import Path
import base64
import hashlib
import lzma
import subprocess

root = Path(__file__).resolve().parent
payload = root / "patch.xz.b64"
if not payload.is_file():
    raise SystemExit("Missing v0.1.5 compressed overlay payload")
compressed = base64.b64decode(payload.read_text(encoding="ascii").strip(), validate=True)
expected = "ccfdd689bf3967198b044bce2475279fb8e8f06a038eb146d93400e9d54ed5a7"
actual = hashlib.sha256(compressed).hexdigest()
if actual != expected:
    raise SystemExit(f"v0.1.5 overlay hash mismatch: {actual}")
patch = lzma.decompress(compressed)
patch_path = Path("AIMP-UPnP-Receiver-v0.1.5-overlay.patch")
patch_path.write_bytes(patch)
subprocess.run(["git", "apply", "--whitespace=nowarn", str(patch_path)], check=True)
print("Applied verified v0.1.5 adapter telemetry, source diagnostics and bidirectional GENA observer overlay.")
