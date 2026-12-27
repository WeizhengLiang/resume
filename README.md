# Weizheng Liang

**[Read my résumé](public/Weizheng_Liang_Resume.pdf)** (PDF, one page)

USC M.S. in Game Design and Development · Expected May 2028 · Los Angeles

I build games and developer tools. For a webcam dance game, I built a sequencer that lets choreographers test one move in the middle of a song. For coding agents, I turned past bugs into tests that can reject a patch even after an AI reviewer approves it.

[LinkedIn](https://www.linkedin.com/in/weizhengliang/) · [GitHub](https://github.com/WeizhengLiang) · [Portfolio](https://weizhengliang.github.io/) · [Agent Kit](https://github.com/WeizhengLiang/agent-kit)

## Main work on the résumé

- **The Last Page**, Masterworks Studios: led the engineering of a tactical card game and rebuilt its C# battle engine.
- **All Good Things**: built the Unity sequencer that runs a webcam dance show.
- **Doodle Cards**: led the shared screen of a multiplayer drawing game and built its rejoin protocol.
- **Masterworks of Horror**: added two-play lookahead to the hardest bots and trained an AI against them.
- **Fly Me 2 the Stars**: built a photo mode in Unreal Engine 5.

## Update the résumé

[Profile](data/profile.json) holds the header and education. [Experience](data/experience.json) holds each entry's role, dates, link and bullet text. [Resume](data/resume.json) holds the title, the sections and the skills. It selects entries and bullets by ID, in reading order. Wrap short highlights in `**`.

The experience file also holds bullets that the public page does not use. Keep them, because tailored copies select them.

### Build

Use Python 3.10 or later, LibreOffice Writer (`soffice`), Poppler (`pdftotext` and `pdffonts`) and Lato Regular and Bold. On Ubuntu or Debian the system packages are `libreoffice-writer poppler-utils fonts-lato python3-venv`.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python build.py
```

The build needs Lato and stops when the PDF uses any other font. On a Mac with Homebrew, LibreOffice may not find Lato even when it is installed. If that happens, run this command and build again:

```sh
export FONTCONFIG_FILE="$(brew --prefix)/etc/fonts/fonts.conf"
```

The script builds `public/Weizheng_Liang_Resume.pdf`. Before it replaces that file, it checks fonts, page count and common contact patterns, and that the text of the PDF matches the data. An editable Word file goes to the ignored `build/` directory. Inspect the rendered page before committing changes.

To check the PDF already in `public/`, run this command:

```sh
python build.py --check
```

It applies the same checks, changes no file and does not need LibreOffice. It also fails when `public/` holds any other PDF. When the text does not match, run `python build.py` and commit the result. `ci` runs this check before the build. The check does not compare link addresses, colors or layout.

LibreOffice 26.8.4.1 on Apple silicon made the PDF now in `public/`. `pdfinfo` shows this as `LibreOffice 26.8.4.1 (AARCH64)`. Another version of LibreOffice or Lato can break lines in other places.

### Make a tailored copy

A tailored copy is for one application. It stays in the `private/` directory, which git ignores.

1. Create `private/contact.json` with two text fields, `phone` and `email`. A third text field, `note`, is optional. The copy shows it before the season in the header, so keep it short.
2. Copy `data/resume.json` to a file in `private/`, for example `private/studio.json`, and change it. Compare the job description with the evidence in the experience file, and lead with your closest example.
3. To change text for this copy only, add `entries`. It has the same form as the experience file. It replaces the values that you give, adds the new ones and keeps the rest. A new entry needs `name`, `role`, `date` and `bullets`.

```json
{
  "title": "Gameplay Engineer",
  "subtitle": "Unity and C#",
  "color": "22568A",
  "sections": {
    "Projects": {
      "dance": ["show", "tracking", "award"],
      "tabletop": ["made"]
    }
  },
  "skills": {
    "Tools": "Unity, C#, Git"
  },
  "entries": {
    "dance": {
      "bullets": {
        "show": "Built the **Unity sequencer** for a webcam dance show with 402 steps."
      }
    }
  }
}
```

4. Build the copy:

```sh
python build.py --private private/studio.json
```

The PDF and the Word file go to `private/exports/studio/`. Without a file name, `python build.py --private` uses the public selection and writes to `private/exports/resume/`. Neither command changes `public/`.

Keep the conditions behind each measurement and distinguish individual work from team results. Leave unverified skills out. Keep contact details, credentials, interview notes, application questions and private project files out of the public data and commit history.
