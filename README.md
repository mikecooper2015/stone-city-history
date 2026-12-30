# This Day in Stone City History

A day-by-day archive of what Jones County newspapers printed about Stone City, Iowa.
Compiled for the Stone City Schoolhouse (https://www.stonecityschoolhouse.com/).

## What is here

- `index.html` is the archive page. It is generated, so edit the data or the template instead.
- `data/entries.json` is the record behind it: one entry per calendar day, with the
  newspaper, issue date, page, a short summary, tags and a link to the scanned page.
- `clippings/` holds the newspaper clippings, added as each day is checked and posted.
- `tools/template.html` is the page design and `tools/build.py` fills it in.

## Rebuilding the page

    python3 tools/build.py

Only entries marked `"checked_against_scan": true` are shown, so nothing appears on the
site until it has been compared with the original newspaper page.

## Source

The Jones County Genealogical Society's digital newspaper archive,
jonescounty.advantage-preservation.com.
