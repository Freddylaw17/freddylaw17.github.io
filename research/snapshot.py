"""Build a local aggregate candidate for review. Never publishes or traverses a checkout."""
import argparse
import csv
import hashlib
import io
import json
from collections import Counter
from pathlib import Path
from zipfile import ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
SPECS = json.loads((HERE / 'sources.json').read_text(encoding='utf-8'))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def tally(raw, spec):
    rows = csv.DictReader(io.StringIO(raw.decode('utf-8-sig'), newline=''), strict=True)
    key, place = spec['id'], spec['field']
    if any((rows.fieldnames or []).count(name) != 1 for name in (key, place)):
        raise ValueError('Missing or duplicate identifier or area column')
    seen, counts = set(), Counter()
    for row in rows:
        if None in row or None in row.values():
            raise ValueError('Malformed CSV record')
        uid = row[key].strip()
        area = row[place].strip()
        if not uid or uid in seen:
            raise ValueError('Missing or duplicate record identifier')
        if area and area not in spec['areas']:
            raise ValueError('Area outside the reviewed list')
        seen.add(uid)
        counts[area] += 1
    if len(seen) != spec['records'] or counts[''] != spec['unassigned']:
        raise ValueError('Coverage changed. Review the new source before issuing a new edition.')
    buf = io.StringIO(newline='')
    writer = csv.writer(buf, lineterminator='\n')
    writer.writerow(['area', 'assignment', 'directory_records'])
    for area in spec['areas']:
        writer.writerow([area, 'assigned', counts[area]])
    writer.writerow(['', 'unassigned', counts['']])
    return buf.getvalue().encode('utf-8-sig')


def inputs(root, spec):
    files = {}
    for name, expected in spec['sha256'].items():
        data = (root / name).read_bytes()
        if digest(data) != expected:
            raise ValueError(f'Unexpected input bytes for {name}. Check the pinned source commit.')
        files[name] = data
    return files


def build(city, root):
    spec = SPECS[city]
    src = inputs(root, spec)
    counts = tally(src[spec['csv']], spec)
    url = f"https://github.com/Freddylaw17/{city}"
    ref = spec['commit']
    version = spec['edition']
    credit = spec['credit']
    basis = spec['field']
    title = spec['title']
    n = spec['records']
    missing = spec['unassigned']
    readme = f"""# {title}

Freddy Law · {version} · {n:,} directory records · {len(spec['areas'])} areas
Map: https://churchmaps.org/{city}/
Fixed source: {url}/blob/{ref}/{spec['csv']}

## What this table counts

One row of the source directory per unique, non-empty `{spec['id']}`.
Group by the trimmed `{basis}` field. Preserve missing assignments separately.
{n-missing:,} assigned + {missing:,} unassigned = {n:,} directory records.
{spec['note']}

The edition date identifies this extraction. It is not a survey date.
Multiple records can share a building. A change in coverage can reflect a
correction or a newly discovered record. These figures alone cannot establish
openings, closures, attendance, capacity or local demand. Do not compare cities
as if their units of observation and collection methods were identical.

## Data dictionary

`counts.csv` uses UTF-8 with a byte order mark. Column definitions:

- `area`: source label, empty for the unassigned group.
- `assignment`: assigned or unassigned. The final row is not a geographic area.
- `directory_records`: non-negative integer. Sum all rows for the directory total.

Only aggregates are supplied. No directory rows, maps, contact details, tiles,
ward indicators, estimates or rankings are included.

## Citation and attribution

Law, Freddy. {title}. Edition {version}. Source revision {ref}.
Source database: {credit}, by Freddy Law, {url}.
ODbL 1.0 for the database, DbCL 1.0 for individual contents.
© OpenStreetMap contributors. Keep NOTICE.md and DATA-LICENSE.md with the data.
These notices describe the wider source repository, including material not packaged here.
See {url}/blob/{ref}/data/LICENSE.md for the original licence context.

## Reproduction

Use the source CSV at the fixed revision, verify its SHA-256 in provenance.json,
check the identifiers and group as above. SHA256SUMS covers the five payload files.
"""
    provenance = dict(title=title, creator='Law, Freddy', version=version,
                      source=f"{url}/tree/{ref}", input_sha256=spec['sha256'],
                      id_column=spec['id'], group_by=basis, records=n,
                      unassigned=missing, area_count=len(spec['areas']),
                      counts_sha256=digest(counts), database_license='ODbL-1.0')
    files = {
        'counts.csv': counts,
        'README.md': readme.encode(),
        'NOTICE.md': src['NOTICE.md'],
        'DATA-LICENSE.md': src['data/LICENSE.md'],
        'provenance.json': (json.dumps(provenance, ensure_ascii=False, indent=2)+'\n').encode()
    }
    files['SHA256SUMS'] = ''.join(f'{digest(v)}  {k}\n' for k, v in files.items()).encode()
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('city', choices=SPECS)
    parser.add_argument('source', type=Path, help='Local city checkout with the reviewed files')
    parser.add_argument('--out', type=Path, help='New directory outside both repositories')
    args = parser.parse_args()
    files = build(args.city, args.source)
    name = f"ChurchMaps-{args.city}-{SPECS[args.city]['edition']}"
    if not args.out:
        if (HERE / (name + '.csv')).read_bytes() != files['counts.csv']:
            raise SystemExit('The published table differs from the reviewed inputs')
        print(name, 'verified')
        return
    out = args.out.resolve()
    for folder in (HERE.parent, args.source.resolve()):
        if out == folder or folder in out.parents:
            raise SystemExit('Choose a new output directory outside both repositories')
    out.mkdir(parents=True, exist_ok=False)
    (out / (name + '.csv')).write_bytes(files['counts.csv'])
    with ZipFile(out / (name + '.zip'), 'x') as z:
        for path, content in files.items():
            z.writestr(ZipInfo(path), content)
    print('Local review files only:', out)


if __name__ == '__main__':
    main()
