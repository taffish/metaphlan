#!/usr/bin/env python3
"""Require explicit local resource selection; never download during profiling."""
import os
from pathlib import Path
import sys


def main():
    args = sys.argv[1:] or ['--help']
    if any(x in args for x in ['-h', '--help', '-v', '--version']):
        os.execv('/opt/conda/bin/metaphlan', ['metaphlan', *args])
    if '--install' in args or '--force_download' in args:
        raise ValueError('use metaphlan-db for explicit, persistent setup; profiling never downloads')
    # Parse with the upstream parser, so aliases and --option=value keep their semantics.
    from metaphlan.metaphlan import read_params
    parsed = read_params(args)
    if parsed.index == 'latest':
        raise ValueError('choose --index ID explicitly and pass --db_dir DIR; no implicit latest/download')
    root = Path(parsed.db_dir)
    if not root.is_dir():
        raise ValueError('database directory missing; prepare it explicitly with metaphlan-db')
    if any(os.path.lexists(root / name) for name in ['FORMAT','READY','recipe.json','SHA256SUMS','RESOURCE_LICENSE.txt']):
        sys.path.insert(0, '/opt/metaphlan/share')
        from resource_validation import verify_member
        rec = verify_member(root.resolve(strict=True))
        if rec['index'] != parsed.index:
            raise ValueError('selected --index differs from installed database identity')
    if '--offline' not in args:
        args.append('--offline')
    os.execv('/opt/conda/bin/metaphlan', ['metaphlan', *args])


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError) as exc:
        print('METAPHLAN_RESOURCE_ERROR ' + str(exc), file=sys.stderr)
        sys.exit(2)
