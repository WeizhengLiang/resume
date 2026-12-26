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
- Using a bullet that is already in `data/experience.json` is a selection, not a new fact. The issue must still name the entry and the bullet ID.
- Never invent or round a number.
- Add a skill only when the issue gives its exact text.
- One fact can appear in several bullets under different IDs. Before you change a number or a name, search all of `data/` for it, for example with `grep -rn "402 steps" data/`. List the other places in the PR.
- Keep the conditions behind a measurement, such as the sample count or the test setup.
- Keep a team result marked as a team result.
- An empty bullet list is deliberate. Do not add bullets to that entry.
- When a fact is missing or two sources disagree, stop and ask in the issue or PR.

`build.py` does not check whether a fact is true.

## When you add a bullet

The pages are nearly full, so a new bullet usually needs one bullet removed. The issue names the bullet to remove.
If the page overflows because the issue names none, or its choice is not enough, do not choose one yourself:

1. Remove one other bullet from `data/<role>.json`, run `python build.py --role ai` with your role, and put the bullet back. Do this for each bullet.
2. Undo your trial edits. Restore the PDF too, because a build that passes replaces it.
3. Stop, and report in the issue or PR which single removals make the page fit.

## After a data change

The commands below use `ai`. Put the role that you need in its place.

1. Run `python build.py`. It rebuilds all four PDFs.
2. Turn each changed resume into a picture and look at it. This command writes `build/ai.png`, which git ignores:
   `mkdir -p build && pdftoppm -png -singlefile public/Weizheng_Liang_ai.pdf build/ai`
3. Restore each PDF whose resume did not change: `git restore public/Weizheng_Liang_ai.pdf`
4. Commit the other rebuilt PDFs in `public/` with the data. Do not commit pictures. Describe the visible change in the PR.

`python build.py --check` applies the checks below to the PDFs in `public/`. It changes no file and needs no LibreOffice.
`ci` runs it, and fails when the text of a PDF does not match the data. The check does not compare link addresses, colors or layout.

## What the build checks

`build.py` stops with an error, and leaves `public/` as it was, when one of these checks fails:

- Each PDF uses only the Lato font. If not, read Build in [README.md](README.md).
- Each resume fits on one page.
- The PDF has exactly the text in the data, in the same order. Spaces and line breaks do not count.
- The data files and the PDFs have no text that looks like an email address or a phone number.

The contact check does not know every phone number format. Read the text yourself too.

When a page overflows after any other change, stop and report it in the issue or PR.
Do not change the font size, the margins or `LAYOUT` in `build.py` unless the issue asks for it.

## What never enters the repo, an issue or a PR

- Phone numbers and email addresses.
- Drafts for a specific employer.
- Application notes.

These belong in the `private/` folder, which git ignores.
