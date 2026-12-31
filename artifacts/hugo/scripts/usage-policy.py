"""Add the site's policy to redirects and static HTML outside the Hugo base layout."""
import re
import sys
from pathlib import Path


def apply(data, meta):
    if b'ai-usage-policy' in data.partition(b'</head>')[0]:
        return data
    if b'<head>' not in data:
        if b'</head>' in data:
            data = re.sub(b'<html[^>]*>', lambda m: m[0]+b'<head>', data, count=1)
        else:
            data = re.sub(b'(?i)<!doctype html>', lambda m: m[0]+b'<head>', data, count=1)
            data = data.replace(b'<a ', b'</head><a ', 1)
    if b'<head>' not in data or b'</head>' not in data:
        raise ValueError('Missing HTML head')
    return data.replace(b'<head>', b'<head>'+meta, 1)


if __name__ == '__main__':
    root = Path(sys.argv[1])
    meta = next(line for line in (root/'layouts/partials/head.html').read_bytes().splitlines()
                if b'ai-usage-policy' in line)
    for path in (root/'public').rglob('*.html'):
        original = path.read_bytes()
        updated = apply(original, meta)
        if updated != original:
            path.write_bytes(updated)
