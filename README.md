# This Day in Stone City History

A day-by-day archive of what Jones County newspapers printed about Stone City, Iowa.
Compiled for the Stone City Schoolhouse (https://www.stonecityschoolhouse.com/).

## What is here

- `data/entries.json` is the record behind the archive: one entry per calendar day, with the
  newspaper, issue date, page, a short summary, tags, a link to the scanned page, and
  `publish_at`, the moment the day goes public.
- `clippings/` holds the newspaper clippings.
- `tools/template.html` is the page design and `tools/build.py` fills it in.
- `netlify/functions/release.mjs` is the timer that releases each day at its time.
- `site/` is the built website. It is generated on every deploy and is not kept in the repository.

## When a day appears

A day is shown only when both are true:

1. `"checked_against_scan": true`, meaning it has been compared with the original newspaper page.
2. Its `publish_at` time has passed, for example `"2027-01-01T08:00:00-06:00"`.

Twice an hour the release timer compares the clock with the next `publish_at`. When that time
has passed it asks Netlify to rebuild, and the new build includes the day. Days whose time has
not come are left out of the built site entirely, clippings included.

The timer needs one setting in Netlify: an environment variable `BUILD_HOOK_URL` holding a
build hook URL for this project.

## Building by hand

    python3 tools/build.py
    BUILD_NOW=2027-01-03T15:00:00+00:00 python3 tools/build.py   # preview a later moment

## Source

The Jones County Genealogical Society's digital newspaper archive,
jonescounty.advantage-preservation.com.
