"""Compatibility entry point for theta support, including the bit2 query.

The unified audit records query outcomes; this entry point does not assume
that bit2 is fixed or interpret repeated solver queries as new evidence.
"""

import sys


def main(argv=None):
    """Forward the requested domain and options to the theta audit."""
    from v03_audit import main as audit_main

    args = sys.argv[1:] if argv is None else list(argv)
    return audit_main(["--mode", "theta", *args])


if __name__ == "__main__":
    sys.exit(main())
