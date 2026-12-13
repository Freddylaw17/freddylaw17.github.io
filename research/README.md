# Church Maps research editions

[Data and citations](https://churchmaps.org/research/) separates live maps, fixed
GitHub source revisions and dated area tables. The two tables count directory
records by reported geography. They do not use the precomputed ward, constituency
or TPU totals. Changes in the directory can reflect data corrections.

| Edition | Unit | Assigned | Unassigned | Total |
| --- | --- | ---: | ---: | ---: |
| [London 2026-12-13](ChurchMaps-london-2026-12-13.csv) | Borough, including City of London | 5,090 | 0 | 5,090 |
| [Hong Kong 2026-12-13](ChurchMaps-hk-2026-12-13.csv) | District | 1,510 | 45 | 1,555 |

Each CSV contains area (the original label), assignment (assigned or unassigned),
and directory_records (an integer count of distinct source identifiers). Include
the unassigned row in city totals only. Multiple congregations may share a venue.

## Reproduce the counts

Use Python 3.9+ and unmodified exports from the commits in [sources.json](sources.json).
The script checks input hashes including notices and the source licence. Preserve
LF line endings. From the root of this repository, with the source checkouts alongside it, run

```sh
python3 -m unittest discover -s research
python3 research/snapshot.py london ../london
python3 research/snapshot.py hk ../hk
```

The default operation checks the matching table without writing files. To prepare a
local candidate, add an output directory outside the checkouts. It must not already exist.

```sh
python3 research/snapshot.py london ../london --out ../review-london
python3 research/snapshot.py hk ../hk --out ../review-hk
```

The ZIP contains counts.csv, README.md, provenance.json, DATA-LICENSE.md, NOTICE.md
and SHA256SUMS. The full source notices are preserved. Database licensing follows
the originating city. Credit Freddy Law and © OpenStreetMap contributors.

- [5000 London Churches and London Data](https://github.com/Freddylaw17/london) · [notices](https://github.com/Freddylaw17/london/blob/e1551321a5d6b8395a9e3a23176b1a83482928d2/NOTICE.md) · [ODbL and DbCL](https://github.com/Freddylaw17/london/blob/e1551321a5d6b8395a9e3a23176b1a83482928d2/data/LICENSE.md)
- [Hong Kong 1500 Churches and Community Data](https://github.com/Freddylaw17/hk) · [notices](https://github.com/Freddylaw17/hk/blob/78f4d00c794853f8315806f90bf0772226b53374/NOTICE.md) · [ODbL and DbCL](https://github.com/Freddylaw17/hk/blob/78f4d00c794853f8315806f90bf0772226b53374/data/LICENSE.md)

## Zenodo review checklist

1. Review the ZIP member list, reconcile the totals with an independent group-by,
   and check for disclosure, rights and corrections before publishing. Verify
   SHA256SUMS after extraction. Only the aggregate CSV is intended for this deposit.
   Never upload a repository ZIP or turn a whole-repository release into an aggregate
   deposit. That could include contacts, raw review material or third-party map imagery.
2. Prepare one manual **Dataset** draft per city using the candidate ZIP. Enter the title,
   version and creator from provenance.json, describe the grouping, missing assignments and
   limitations from README.md, and credit the underlying sources. Add the fixed source
   as a related work and include the city map URL. Confirm the licence and actual
   publication date. Add an ORCID only after the creator confirms their identity.
3. Publish only after owner review. Verify the downloaded archive and DOI landing page.
   Link the version DOI next to the matching dated table. Reserve the concept DOI for
   the series. Keep full-map citations separate from the aggregate dataset.
4. At each quarterly review check source and schema changes, missing IDs, changed
   assignments and potential disclosures. Update the pinned inputs and edition only
   after review. Retain previous dated files, add a change note and use Zenodo's
   new-version action for revised data. Summarise method and coverage changes annually.
5. Keep NYC out of the archive pending review of removals and inferred tags. Shenzhen
   is linked for its existing public-building statistics only. No NYC or Shenzhen
   release bundle is built here.

[Zenodo upload guide](https://help.zenodo.org/docs/deposit/create-new-upload/) ·
[Version DOIs](https://zenodo.org/help/versioning)
