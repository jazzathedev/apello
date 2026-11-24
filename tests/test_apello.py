"""Run with: blender -b --factory-startup --python tests/test_apello.py"""

import sys
import traceback
from pathlib import Path

from mathutils import Euler, Matrix

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from apello.core import split_child_transform  # noqa: E402

TOL = 1e-4


# === Helpers ===
def close(a: Matrix, b: Matrix) -> bool:
    return all(abs(a[i][j] - b[i][j]) < TOL for i in range(4) for j in range(4))


# === Tests ===
def test_core_roundtrip() -> None:
    pw = Matrix.LocRotScale((1, 2, 3), Euler((0.3, 1.1, -0.4)), (1, 1, 1))
    cw = Matrix.LocRotScale((5, -2, 7), Euler((-1.0, 0.2, 2.5)), (2, 2, 2))
    for flags in [(False, True, False), (True, True, True), (True, False, False)]:
        np, cb = split_child_transform(pw, cw, *flags)
        assert close(np @ cb, cw), flags


# === Runner ===
def main() -> None:
    failed = 0
    tests = [v for k, v in globals().items() if k.startswith("test_")]
    for test in tests:
        try:
            test()
            print(f"PASS {test.__name__}")
        except Exception:
            failed += 1
            print(f"FAIL {test.__name__}")
            traceback.print_exc()
    print(f"{len(tests) - failed}/{len(tests)} passed")
    sys.exit(1 if failed else 0)


main()
