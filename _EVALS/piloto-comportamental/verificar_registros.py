#!/usr/bin/env python3
"""Confere integridade do registro, sem aprovar o comportamento observado."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pilot_records


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('record', type=Path)
    args=parser.parse_args()
    try:
        data=json.loads(args.record.read_text(encoding='utf-8'))
        errors=pilot_records.validate_behavior(data,args.record.parent,Path(__file__).resolve().parents[2])
    except (OSError, ValueError, TypeError) as exc:
        errors=[str(exc)]
    print(json.dumps(dict(integrity='fail' if errors else 'pass', errors=errors),ensure_ascii=False))
    return 1 if errors else 0


if __name__=='__main__':
    sys.exit(main())
