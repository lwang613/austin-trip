# Austin trip site

Static site in `docs/`, served by GitHub Pages from `main`.

- Schedule: edit `plan.json` (one event per line), then run `python3 build.py`. It stops on clashes and rewrites `docs/data.json` and `docs/ics/*.ics`. Never edit those by hand.
- Who does what: `"jobs": {"Dad": "Drive."}` on an event. Each person sees theirs first in their calendar and on the page. Anyone with a job must be in `who`.
- Lucas's checklist: edit `docs/tasks.json`. Keep each `id` the same, since ticks are saved by id in his browser.
- Page: `docs/index.html`, no build step. Preview with `python3 -m http.server -d docs`.
- Commit and push to publish. Subscribed calendars pick up changes on their own.

## This repo is public
Never commit the house address, entry details, booking or check-in links (use `{VR}` for the Sandbox VR one), Wi-Fi, the kids' names, or students' names. In `plan.json` write `{A}` and `{E}` for the kids and set `"house": true` for the location. Real values live in `private.json` (git-ignored); `python3 build.py --private` writes full calendars to `private/ics`.

## Rules the plan must respect
- Two 5-seat cars. Anything bigger needs an Uber.
- Naps happen only at the house: Thomas and Joanna's baby 9:30-11 and 1:30-3:30 (through Dec 30), {E} 1:30-3:30.
- Study is never at the house. Lucas teaches online from the car.
- `"own": true` events are already on Lucas's calendar, so they stay out of his .ics.
- Sundays (Dec 27, Jan 3): church, then no spending except transportation. Eat at home; only free activities.
- Event times are when people are at the place. Leave a gap for the drive and put "Leave at ..." in the notes.
