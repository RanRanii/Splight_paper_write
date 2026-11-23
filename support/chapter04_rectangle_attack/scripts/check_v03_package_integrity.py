"""Check support-file integrity without overwriting the V-01/V-02 record."""
import ast
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]


def main():
    errors, links, json_count, python_count = [], 0, 0, 0
    output = ROOT / 'artifacts/v03_integrity.json'
    for path in ROOT.rglob('*.md'):
        content = path.read_text(encoding='utf-8-sig')
        if any(s in content for s in (r'\(', r'\)', r'\[', r'\]')):
            errors.append(f'chat math delimiters: {path.relative_to(ROOT)}')
        targets = re.findall(r'\]\((<[^>]+>|[^)]+)\)', content)
        targets += re.findall(r'^\[[^\]]+\]:\s*(\S+)', content, re.M)
        for target in targets:
            target = target.strip('<>').split('#')[0]
            if not target or re.match(r'https?://', target):
                continue
            target = re.sub(r':\d+$', '', target)
            resolved = Path(target) if Path(target).is_absolute() else path.parent / target
            links += 1
            if not resolved.exists() and resolved.resolve() != output.resolve():
                errors.append(f'broken link: {path.relative_to(ROOT)} -> {target}')
    for path in ROOT.rglob('*.json'):
        json.loads(path.read_text(encoding='utf-8-sig'))
        json_count += 1
    for path in (ROOT / 'scripts').glob('*.py'):
        ast.parse(path.read_text(encoding='utf-8-sig'), filename=str(path))
        python_count += 1
    manifest = json.loads((ROOT / 'artifacts/input_manifest.json').read_text(encoding='utf-8-sig'))
    inputs = []
    for item in manifest['inputs']:
        same = hashlib.sha256((REPO / item['path']).read_bytes()).hexdigest().lower() == item['sha256'].lower()
        inputs.append({'path': item['path'], 'unchanged': same})
        if not same:
            errors.append(f'changed scientific input: {item["path"]}')
    report = {'study_date': '2026-11-23', 'result': 'PASS' if not errors else 'FAIL',
              'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'local_links_checked': links, 'json_files_parsed': json_count,
              'python_files_parsed': python_count, 'scientific_inputs': inputs,
              'errors': errors, 'scope': 'file integrity only; mathematical evidence has separate certification'}
    output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report, indent=2))
    if errors:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
