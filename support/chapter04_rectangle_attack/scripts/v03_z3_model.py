"""Compatibility entry point for the shared V-03 model and theta audit."""

import sys


def build(include_middle):
    """Return the legacy four-item model tuple from the shared builder."""
    from v03_enumerate import build_constraints

    return build_constraints(include_middle)


def main(argv=None):
    """Delegate theta support and bit2 queries to the unified audit."""
    from v03_audit import main as audit_main

    args = sys.argv[1:] if argv is None else list(argv)
    return audit_main(["--mode", "theta", *args])


if __name__ == "__main__":
    sys.exit(main())
