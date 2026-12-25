#!/usr/bin/env python3
"""Keep the ROCm builds of the base image safe from pip.

lock FILE   write the installed versions as pip constraints
check FILE  fail if any of them changed, or if torch is not a ROCm build
"""
import sys
from importlib.metadata import PackageNotFoundError, version

PACKAGES = ["torch", "torchvision", "torchaudio"]


def installed():
    found = {}
    for name in PACKAGES:
        try:
            found[name] = version(name)
        except PackageNotFoundError:
            pass
    return found


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in ("lock", "check"):
        sys.exit(__doc__)
    mode, path = sys.argv[1:]
    lines = [f"{name}=={ver}" for name, ver in installed().items()]

    if mode == "lock":
        with open(path, "w") as f:
            f.write("\n".join(lines) + "\n")
        print("Locked:", ", ".join(lines))
        return

    with open(path) as f:
        expected = f.read().split()
    if lines != expected:
        sys.exit(f"ROCm packages changed: expected {expected}, found {lines}")

    import torch
    import torchvision  # noqa: F401  (fails if it does not match torch)

    if not torch.version.hip:
        sys.exit(f"torch {torch.__version__} is not a ROCm build")
    print(f"OK: torch {torch.__version__}, HIP {torch.version.hip}")


if __name__ == "__main__":
    main()
