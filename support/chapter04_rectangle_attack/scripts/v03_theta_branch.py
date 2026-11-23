"""Compatibility entry point for V-03 counting with an optional theta filter.

Counts, replay checks, stopping status, and output paths are handled by the
shared counter. Solver enumeration frequencies are not uniform-key estimates.
"""

import sys


def main(argv=None):
    """Forward all counting options without selecting an artifact directory."""
    from v03_count import main as count_main

    args = sys.argv[1:] if argv is None else list(argv)
    return count_main(args)


if __name__ == "__main__":
    sys.exit(main())
