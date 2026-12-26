# Contributing

Corrections are the most useful contribution: a wrong service time, a church
that has closed or moved, a missing church.

## Reporting a correction

Open an issue with the **Data correction** template. Include the charity number
or record id (`n`), what is wrong, and a link that shows the right value (the
church's own website, the Charity Commission register, a diocesan directory).

## Sending a fix

1. Edit `data/churches.json` (or another JSON file in `data/`). Keep the source
   fields pointing at where the new value came from, and update
   `location_basis` if you move a point.
2. Run `python3 scripts/build.py`, then `python3 scripts/validate.py`. If your
   fix resolves an entry in `data/known_issues.json`, run
   `python3 scripts/validate.py --update-known`.
3. Open a pull request. The checks must pass.

By contributing you agree that your contribution is released under the
repository's licences: ODbL 1.0 for data, MIT for code.
