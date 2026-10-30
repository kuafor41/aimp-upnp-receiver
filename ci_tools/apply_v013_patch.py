from pathlib import Path
import base64, gzip, hashlib, subprocess
parts_dir = Path("source_bundle/v0.1.3-patch")
parts = sorted(parts_dir.glob("part*.b64"))
if len(parts) != 6:
    raise SystemExit(f"Expected six patch chunks, found {len(parts)}")
encoded = "".join(p.read_text(encoding="ascii").strip() for p in parts)
compressed = base64.b64decode(encoded, validate=True)
expected = "caeecbf76b18b40513a57982e7e891b8012cad26ccd887f8b20ee1de9b03fbe9"
actual = hashlib.sha256(compressed).hexdigest()
if actual != expected:
    raise SystemExit(f"Patch hash mismatch: {actual}")
patch = gzip.decompress(compressed)
patch_path = Path("AIMP-UPnP-Receiver-v0.1.3-overlay.patch")
patch_path.write_bytes(patch)
subprocess.run(["git", "apply", "--whitespace=nowarn", str(patch_path)], check=True)
print("Applied verified v0.1.3 SSDP compatibility and diagnostics patch.")
