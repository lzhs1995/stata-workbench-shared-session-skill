"""Build the ten-file operating-guide archive from its package-specific README."""
import argparse
import io
import json
from pathlib import Path
import re
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PREFIX = 'stata-workbench-shared-session/'
SKILL_FILES = (
    'SKILL.md',
    'references/daily-workflow.md',
    'references/host-entry.md',
    'references/mhjung-light-mode-guardrails.md',
    'references/empirical-routing-cases.md',
    'runtime-compatibility.json',
    'scripts/runtime_compatibility.py',
    'scripts/stata_route_advisor.py',
)


def package_bytes(root=ROOT):
    root = Path(root)
    skill = root / 'skills/stata-workbench-shared-session'
    members = {'LICENSE': (root / 'LICENSE').read_bytes(),
               'README.md': (root / 'packaging/README.md').read_bytes()}
    members.update((name, (skill / name).read_bytes()) for name in SKILL_FILES)
    if members['runtime-compatibility.json'] != (root / 'runtime-compatibility.json').read_bytes():
        raise ValueError('Compatibility copies differ; preserve the original candidate binding')
    record = json.loads(members['runtime-compatibility.json'])
    if not re.fullmatch(r'0\.1\.0-dev\.[1-9][0-9]*', record.get('skillVersion', '')):
        raise ValueError('Invalid skill version')
    output = io.BytesIO()
    with zipfile.ZipFile(output, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name, content in sorted(members.items()):
            info = zipfile.ZipInfo(PREFIX + name, (2026, 11, 26, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            info.create_system = 3
            archive.writestr(info, content)
    return output.getvalue()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(argv)
    payload = package_bytes()
    with args.output.open('xb') as stream:
        stream.write(payload)
    print(args.output.resolve())
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
