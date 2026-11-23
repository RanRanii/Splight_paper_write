"""Compatibility entry point for the marginal nibble-support audit.

Marginal support is not a proof of independence or an exact joint count.
SAT, UNSAT, and UNKNOWN handling belongs to the unified audit.
"""

import sys


def main(argv=None):
    """Forward all options without selecting an artifact directory."""
    from v03_audit import main as audit_main

    args = sys.argv[1:] if argv is None else list(argv)
    return audit_main(["--mode", "nibbles", *args])


if __name__ == "__main__":
    sys.exit(main())
