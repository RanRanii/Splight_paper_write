"""Compatibility entry point for the V-03 marginal nibble-support audit.

Marginal support sets do not establish independent degrees of freedom or
the size of the joint key domain. Enumeration frequencies are not a
uniform-key probability distribution.
"""

import sys


def main(argv=None):
    """Delegate to the shared audit without choosing an artifact directory."""
    from v03_audit import main as audit_main

    args = sys.argv[1:] if argv is None else list(argv)
    return audit_main(["--mode", "nibbles", *args])


if __name__ == "__main__":
    sys.exit(main())
