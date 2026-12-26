# Contributing 參與改進

Corrections are the most useful contribution: a church that has moved or
closed, a wrong address, a missing congregation.
最有用的是更正：堂會遷址或停止聚會、地址錯誤、遺漏的堂會。

## Reporting a correction 報告更正

Open an issue with the **Data correction** template. Give the church's id
(the HKCRM directory number, e.g. `000006`) or name, what is wrong, and a link
showing the right value (the church's own website, the HKCRM directory, the
diocese).

## Sending a fix 提交修正

1. Edit `data.json`. Keep `s` and `u` pointing at where the value came from, and
   set `g` correctly if you move a point.
2. Run `python3 scripts/build.py`, then `python3 scripts/validate.py`. If the fix
   resolves an entry in `data/known_issues.json`, run
   `python3 scripts/validate.py --update-known`.
3. Open a pull request. The checks must pass.

By contributing you agree that your contribution is released under the
repository's licences: ODbL 1.0 for data, MIT for code.
