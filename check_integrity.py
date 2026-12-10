
import hashlib
from pathlib import Path

evidence_folder = Path(__file__).parent / "Evidence"

original_file = evidence_folder / "original_evidence.txt"
transferred_file = evidence_folder / "transferred_evidence.txt"


def calculate_sha256(file_path):
    content = file_path.read_text(encoding="utf-8-sig")

    lines = [
        line.strip()
        for line in content.splitlines()
        if line.strip()
    ]

    normalized_content = "\n".join(lines)

    return hashlib.sha256(
        normalized_content.encode("utf-8")
    ).hexdigest()


if not original_file.exists() or not transferred_file.exists():
    print("\nERROR: Evidence file missing!")
    raise SystemExit(1)

original_hash = calculate_sha256(original_file)
transferred_hash = calculate_sha256(transferred_file)

print("\nSHA-256 INTEGRITY CHECK")
print("-----------------------")

print("Original Hash:", original_hash)
print("Transferred Hash:", transferred_hash)

if original_hash == transferred_hash:
    print("\nEvidence Integrity: PASS")
    print("Both files have matching contents.")
else:
    print("\nEvidence Integrity: FAIL")
    print("Evidence modification detected!")
