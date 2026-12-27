# Instructions for agents

This repo makes one public one-page resume, `public/Weizheng_Liang_Resume.pdf`. It shows the whole range of work.
The readers are people who hire for games, tools and game AI. They read that PDF.
For one application, `build.py` can also make a tailored copy in `private/`, which git ignores.

- For setup, read [README.md](README.md).
- For the branch and PR rules, read [CONTRIBUTING.md](CONTRIBUTING.md).

## Where the data is

- `data/experience.json` holds the entries. Each entry has a name, a role, a date and bullets. Some have a link.
- `data/resume.json` holds the title, sections and skills of the public page. It selects entries and bullets by ID, in reading order.
- `data/profile.json` holds the header and education. Tailored copies use it too.
- `private/<name>.json` is the selection for one tailored copy. It has the same form as `data/resume.json`. It may also have `entries`, which add to or replace values of `data/experience.json` for that copy only.
- `private/contact.json` holds `phone`, `email` and an optional `note` for tailored copies. The public page never shows them.

`data/experience.json` also holds bullets that the public page does not use. Do not remove them, because tailored copies use them.
Before you edit a bullet, check `data/resume.json` for its ID, to know if the public page changes.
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
- Text in `entries` of a private file is for that copy only. Do not move it to `data/` unless the issue gives it.
- When a fact is missing or two sources disagree, stop and ask in the issue or PR.

`build.py` does not check whether a fact is true.

## When you add a bullet

The page is nearly full, so a new bullet usually needs one bullet removed. The issue names the bullet to remove.
If the page overflows because the issue names none, or its choice is not enough, do not choose one yourself:

1. Remove one other bullet from `data/resume.json`, run `python build.py`, and put the bullet back. Do this for each bullet.
2. Undo your trial edits. Restore the PDF too, because a build that passes replaces it.
3. Stop, and report in the issue or PR which single removals make the page fit.

## After a data change

1. Run `python build.py`. It rebuilds the public PDF.
2. Turn the page into a picture and look at it. This command writes `build/resume.png`, which git ignores:
   `mkdir -p build && pdftoppm -png -singlefile public/Weizheng_Liang_Resume.pdf build/resume`
3. If the page did not change, for example because it does not use the bullet, restore the PDF: `git restore public/Weizheng_Liang_Resume.pdf`
4. If the page changed, commit the PDF with the data. Do not commit pictures. Describe the visible change in the PR.

`python build.py --check` applies the checks below to the PDF in `public/`. It changes no file and needs no LibreOffice.
`ci` runs it, and fails when the text of the PDF does not match the data or when `public/` holds any other PDF. The check does not compare link addresses, colors or layout.

## What the build checks

`build.py` stops with an error, and leaves `public/` as it was, when one of these checks fails:

- The PDF uses only the Lato font. If not, read Build in [README.md](README.md).
- The resume fits on one page.
- The PDF has exactly the text in the data, in the same order. Spaces and line breaks do not count.
- The data files and the public PDF have no text that looks like an email address or a phone number.
- Each entry ID and bullet ID in the selection exists.

The contact check does not know every phone number format. Read the text yourself too.

When a page overflows after any other change, stop and report it in the issue or PR.
Do not change the font size, the margins or `LAYOUT` in `build.py` unless the issue asks for it.

## What never enters the repo, an issue or a PR

- Phone numbers and email addresses.
- Work authorization.
- Drafts for a specific employer.
- The name of an employer that an application is for.
- Application notes.

These belong in the `private/` folder, which git ignores.
