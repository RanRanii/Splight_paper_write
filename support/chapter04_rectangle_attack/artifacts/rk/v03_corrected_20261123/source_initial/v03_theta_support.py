"""Compatibility entry point for existential theta support and bit2 queries.

Support describes possible values, not their probabilities or key counts.
"""

import sys


def main(argv=None):
    """Forward all options to the unified theta audit."""
    from v03_audit import main as audit_main

    args = sys.argv[1:] if argv is None else list(argv)
    return audit_main(["--mode", "theta", *args])


if __name__ == "__main__":
    sys.exit(main())
