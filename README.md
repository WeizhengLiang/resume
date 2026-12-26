# Weizheng Liang

USC M.S. in Game Design and Development · Expected May 2028 · Los Angeles

I build games and developer tools. For a webcam dance game, I built a sequencer that lets choreographers test one move in the middle of a song. For coding agents, I turned past bugs into tests that can reject a patch even after an AI reviewer approves it.

[LinkedIn](https://www.linkedin.com/in/weizhengliang/) · [GitHub](https://github.com/WeizhengLiang) · [Portfolio](https://weizhengliang.github.io/) · [Agent Kit](https://github.com/WeizhengLiang/agent-kit)

## Résumés

Each PDF is one page. Choose the role closest to the work you have in mind.

| Role | Selected work |
| --- | --- |
| [Gameplay engineering](public/Weizheng_Liang_gameplay.pdf) | Camera input, beat timing and practice loops in Unity, and pathfinding in a C++ engine |
| [Technical game design](public/Weizheng_Liang_technical-design.pdf) | Photo discovery and story pacing in Unreal, a card tutorial across phones, and a jam game changed after player feedback |
| [Software engineering](public/Weizheng_Liang_software.pdf) | WebSocket recovery, drawing performance and deterministic replay |
| [AI engineering](public/Weizheng_Liang_ai.pdf) | Grading coding agents against historical bugs and testing AI reviewers |

## Update a résumé

[Profile](data/profile.json) holds the shared header and education. [Experience](data/experience.json) holds each project's role, dates, links and bullet text. The [gameplay](data/gameplay.json), [design](data/technical-design.json), [software](data/software.json) and [AI](data/ai.json) files select those bullets by ID, in reading order. Wrap short highlights in `**`.

For a new application, compare the job description with the evidence in the experience file. Lead with your closest example. Keep the conditions behind each measurement and distinguish individual work from team results. Leave unverified skills out. Keep employer-specific drafts, interview notes and application questions in the ignored `private/` directory.

### Build

Use Python 3.10 or later, LibreOffice Writer (`soffice`), Poppler (`pdftotext` and `pdffonts`) and Lato Regular and Bold. On Ubuntu or Debian the system packages are `libreoffice-writer poppler-utils fonts-lato python3-venv`.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python build.py
```

The build needs Lato and stops when a PDF uses any other font. On a Mac with Homebrew, LibreOffice may not find Lato even when it is installed. If that happens, run this command and build again:

```sh
export FONTCONFIG_FILE="$(brew --prefix)/etc/fonts/fonts.conf"
```

Before it replaces the public PDFs, the script checks fonts, page count and common contact patterns, and that the text of each PDF matches the data. Editable Word files go to the ignored `build/` directory. To build a single track, run `python build.py --role gameplay`. Inspect the rendered page before committing changes.

To check the PDFs already in `public/`, run this command:

```sh
python build.py --check
```

It applies the same checks, changes no file and does not need LibreOffice. It names each PDF that fails. To fix one, run `python build.py` and commit the result. `ci` runs this check before the build. The check does not compare link addresses, colors or layout.

LibreOffice 26.8.4.1 on Apple silicon made the PDFs now in `public/`. `pdfinfo` shows this as `LibreOffice 26.8.4.1 (AARCH64)`. Another version of LibreOffice or Lato can break lines in other places.

### Private application copies

Create an untracked `private/contact.json` containing two string fields, `phone` and `email`. Run `python build.py --private` to generate PDF and Word copies in `private/exports/`. This mode leaves the public PDFs untouched. Keep credentials, private project files and personal contact information out of the public data and commit history.
