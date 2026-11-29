from pathlib import Path
import base64
import hashlib
import lzma
import subprocess

root = Path(__file__).resolve().parent
chunks = sorted(root.glob("v2chunk*.b64"))
if len(chunks) != 9:
    raise SystemExit(f"Expected 9 v0.1.4 overlay chunks; found {len(chunks)}")
encoded = "".join(p.read_text(encoding="ascii").strip() for p in chunks)
compressed = base64.b64decode(encoded, validate=True)
expected = "7829ea1081bce862a6679f6943943289ccf48865435ecb89aa27577eca7fe1de"
actual = hashlib.sha256(compressed).hexdigest()
if actual != expected:
    raise SystemExit(f"v0.1.4 overlay hash mismatch: {actual}")
patch = lzma.decompress(compressed)
patch_path = Path("AIMP-UPnP-Receiver-v0.1.4-overlay.patch")
patch_path.write_bytes(patch)
subprocess.run(["git", "apply", "--whitespace=nowarn", str(patch_path)], check=True)
print("Applied verified v0.1.4 dashboard, read-only playback telemetry and diagnostics overlay.")
