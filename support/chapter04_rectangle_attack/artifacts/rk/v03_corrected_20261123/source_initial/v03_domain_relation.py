"""Compatibility entry point for auditing the nested V-03 key domains.

Witnesses and solver outcomes are recorded by the unified relation audit.
"""

import sys


def main(argv=None):
    """Forward all options to the unified domain-relation audit."""
    from v03_audit import main as audit_main

    args = sys.argv[1:] if argv is None else list(argv)
    return audit_main(["--mode", "relation", *args])


if __name__ == "__main__":
    sys.exit(main())
