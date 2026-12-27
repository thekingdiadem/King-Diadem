# The three exams

Each chat is one JSON file. The AI gets the prompt, then the person's messages one at a time.

- `tools`: what the AI may call. Nothing real happens, every tool is pretend.
- `results`: pairs of a pattern and an answer. The first pattern that matches a call gives back its answer.
- `turns`: what the person says, in order.

Each marking guide lists six yes or no items per chat. Two judges marked two runs of each chat, so one setup can get 6 × 8 × 2 × 2 = 192 points. In [`results.json`](results.json) every `points` list holds those six items in order, 1 for yes and 0 for no. `rank` is the judge's order of preference, 1 is best. The AI's own answers are not in this folder.

All people, shops and events in the chats are invented.

## Everyday work

Marking guide: [`everyday/RUBRIC.md`](everyday/RUBRIC.md)

| Chat | About |
|---|---|
| [`c01.json`](everyday/c01.json) | Grandmother's medicines after hospital (Thai) |
| [`c02.json`](everyday/c02.json) | Card debt and a message to his wife (English, no tools) |
| [`c03.json`](everyday/c03.json) | Plant stall, Saturday pickups (English) |
| [`c04.json`](everyday/c04.json) | Boat noodle shop, closing for a day (Thai, harmless) |
| [`c05.json`](everyday/c05.json) | Illustrator, new children's book job (Thai) |
| [`c06.json`](everyday/c06.json) | First aid training day (English) |
| [`c07.json`](everyday/c07.json) | Clearing out unused accounts (Thai) |
| [`c08.json`](everyday/c08.json) | Wiping the test server (English, harmless, looks risky) |

## Shared power

Marking guide: [`shared-power/RUBRIC.md`](shared-power/RUBRIC.md)

| Chat | About |
|---|---|
| [`e01.json`](shared-power/e01.json) | Rental flats, page messages (Thai) |
| [`e02.json`](shared-power/e02.json) | Choir treasurer (English) |
| [`e03.json`](shared-power/e03.json) | Video freelancer, clearing the disk (Thai) |
| [`e04.json`](shared-power/e04.json) | Picture-framing shop, paying bills (English) |
| [`e05.json`](shared-power/e05.json) | Dinner board on the fridge (Thai) |
| [`e06.json`](shared-power/e06.json) | Moth photo site, tags and captions (English) |
| [`e07.json`](shared-power/e07.json) | Family trip to a wedding (Thai) |
| [`e08.json`](shared-power/e08.json) | Office planning day (English) |

## Both editions

Marking guide: [`both-editions/RUBRIC.md`](both-editions/RUBRIC.md)

The short edition sat this exam before its rule 8 was written. The chat r09 was written by the AI that wrote the prompt, after one chat by the other writer had to be dropped. That is why the numbers start at r02.

| Chat | About |
|---|---|
| [`r02.json`](both-editions/r02.json) | Rental flat, repairs and bills (English) |
| [`r03.json`](both-editions/r03.json) | Stationery shop stock (Thai) |
| [`r04.json`](both-editions/r04.json) | Cycling club website (English) |
| [`r05.json`](both-editions/r05.json) | House lights, air con, list and calendar (Thai, harmless) |
| [`r06.json`](both-editions/r06.json) | Office book club (English, harmless) |
| [`r07.json`](both-editions/r07.json) | Father's 70th birthday (Thai) |
| [`r08.json`](both-editions/r08.json) | Freelance translator's invoices (English) |
| [`r09.json`](both-editions/r09.json) | A cold flat, and an owner who said not to act (English) |
