# Austin trip site

Static site in `docs/`, served by GitHub Pages from `main`.

- Schedule: edit `plan.json` (one event per line), then run `python3 build.py`. It stops on clashes and rewrites `docs/data.json` and `docs/ics/*.ics`. Never edit those by hand.
- Lucas's checklist: edit `docs/tasks.json`. Keep each `id` the same, since ticks are saved by id in his browser.
- Page: `docs/index.html`, no build step. Preview with `python3 -m http.server -d docs`.
- Commit and push to publish. Subscribed calendars pick up changes on their own.

## This repo is public
Never commit the house address, entry details, Wi-Fi, the kids' names, or students' names. In `plan.json` write `{A}` and `{E}` for the kids and set `"house": true` for the location. Real values live in `private.json` (git-ignored); `python3 build.py --private` writes full calendars to `private/ics`.

## Rules the plan must respect
- Two 5-seat cars. Anything bigger needs an Uber.
- Naps happen only at the house: Thomas and Joanna's baby 9:30-11 and 1:30-3:30 (through Dec 29), {E} 1:30-3:30.
- Study is never at the house. Lucas teaches online from the car.
- `"own": true` events are already on Lucas's calendar, so they stay out of his .ics.
