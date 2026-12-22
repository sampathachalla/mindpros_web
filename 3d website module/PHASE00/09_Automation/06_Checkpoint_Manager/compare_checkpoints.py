"""Compare two checkpoint version folders by file hashes.

usage: python compare_checkpoints.py <DIR_A> <DIR_B>
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import checkpoint_lib as ck  # noqa: E402

if len(sys.argv) != 3:
    sys.exit(__doc__)
print(json.dumps(ck.compare(sys.argv[1], sys.argv[2]), indent=1))
