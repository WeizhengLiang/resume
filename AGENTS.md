# Instructions for agents

This repo makes four one-page resumes, one for each file `data/<role>.json`.
The roles are `gameplay`, `technical-design`, `software` and `ai`.
The readers are people who hire for these roles. They read the PDFs in `public/`.

- For setup, read [README.md](README.md).
- For the branch and PR rules, read [CONTRIBUTING.md](CONTRIBUTING.md).

## Where the data is

- `data/experience.json` holds the entries. Each entry has a name, a role, a date and bullets. Some have a link.
- `data/<role>.json` holds the title, sections and skills of one resume. It selects bullets by ID, in reading order.
- `data/profile.json` holds the shared header and education. A change there affects all four resumes.

One bullet can appear in several resumes. Before you edit a bullet, check all four role files for its ID.
Match the entry as well as the ID, because two entries can use the same bullet ID.

## Rules for facts

- Change or add a fact only when the issue gives the exact new text.
- Never invent or round a number, and never add a skill.
- Keep the conditions behind a measurement, such as the sample count or the test setup.
- Keep a team result marked as a team result.
- An empty bullet list is deliberate. Do not add bullets to that entry.
- When a fact is missing or two sources disagree, stop and ask in the issue or PR.

`build.py` does not check whether a fact is true.

## After a data change

1. Run `python build.py`. It rebuilds all four PDFs.
2. Open each changed resume in `public/` and look at the page.
3. Commit the rebuilt PDFs in `public/` with the data. Restore a PDF if its resume did not change.

`ci` builds the resumes, but it does not compare them with the committed PDFs.
It can be green when a PDF in `public/` is out of date.

## What the build checks

`build.py` stops with an error, and leaves `public/` as it was, when one of these checks fails:

- Each PDF uses only the Lato font. If not, read Build in [README.md](README.md).
- Each resume fits on one page.
- The PDF has all the text, in the right order.
- The data files and the PDFs have no text that looks like an email address or a phone number.

The contact check does not know every phone number format. Read the text yourself too.

When a page overflows, stop and report it in the issue or PR.
Do not change the font size, the margins or `LAYOUT` in `build.py` unless the issue asks for it.

## What never enters the repo, an issue or a PR

- Phone numbers and email addresses.
- Drafts for a specific employer.
- Application notes.

These belong in the `private/` folder, which git ignores.
