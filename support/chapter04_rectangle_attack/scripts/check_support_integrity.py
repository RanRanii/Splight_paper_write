"""Check support links, source syntax and the frozen scientific-input hashes."""
import ast
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]


def main():
    errors, links, json_count = [], 0, 0
    for path in ROOT.rglob('*.md'):
        text = path.read_text(encoding='utf-8-sig')
        if any(s in text for s in [r'\(', r'\)', r'\[', r'\]']):
            errors.append(f'chat math delimiters: {path.relative_to(ROOT)}')
        targets = re.findall(r'\]\((<[^>]+>|[^)]+)\)', text)
        targets += re.findall(r'^\[[^\]]+\]:\s*(\S+)', text, re.M)
        for target in targets:
            target = target.strip('<>').split('#')[0]
            if not target or re.match(r'https?://', target):
                continue
            target = re.sub(r':\d+$', '', target)
            resolved = Path(target) if Path(target).is_absolute() else path.parent/target
            links += 1
            if not resolved.exists():
                errors.append(f'broken link: {path.relative_to(ROOT)} -> {target}')
    for path in ROOT.rglob('*.json'):
        json.loads(path.read_text(encoding='utf-8-sig'))
        json_count += 1
    for path in (ROOT/'scripts').glob('*.py'):
        ast.parse(path.read_text(encoding='utf-8-sig'), filename=str(path))
    manifest = json.loads((ROOT/'artifacts'/'input_manifest.json').read_text(encoding='utf-8-sig'))
    inputs = []
    for item in manifest['inputs']:
        digest = hashlib.sha256((REPO/item['path']).read_bytes()).hexdigest()
        same = digest.lower() == item['sha256'].lower()
        inputs.append({'path': item['path'], 'unchanged': same})
        if not same:
            errors.append(f'changed scientific input: {item["path"]}')
    report = {'study_date': '2026-11-22', 'result': 'PASS' if not errors else 'FAIL',
              'local_links_checked': links, 'json_files_parsed': json_count,
              'scientific_inputs': inputs, 'errors': errors,
              'scope': 'file integrity, not mathematical correctness or probability validation'}
    output = ROOT/'artifacts'/'v01_v02_integrity.json'
    output.write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps(report, indent=2))
    assert not errors


if __name__ == '__main__':
    main()
