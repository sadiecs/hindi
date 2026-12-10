# Hindi Abhyas (हिंदी अभ्यास)

A small, offline-capable web app for practising **Hindi spelling** and **basic grammar**. The word lists come from your own files (CSV, Excel, Markdown, text, PDF). The site rebuilds and republishes itself on GitHub Pages every time you add or change data.

- Live site: `https://<your-username>.github.io/<your-repo>/` (after you follow the [setup guide](docs/setup_guide.md))
- No server, no database, no framework. The published site is **one HTML file** that contains all the words.

## What you can practise

| Tab | What you do |
|---|---|
| **Guided: choose, then write** | See the English meaning. Choose the correct spelling from four options. Then write that spelling yourself. Check, then go to the next word. |
| **Pick the spelling** | Choose the correct spelling from four options. Wrong options are realistic mistakes (ि/ी, ु/ू, ं/ँ, श/ष/स, न/ण, ब/व and so on). |
| **Type it** | See the English meaning and type the Hindi word. Wrong letters in your answer are underlined. |
| **Spot the error** | A phrase has one misspelt word. Tap it. |
| **Fill the gap** | Choose the missing grammar word (का/की/के, में/से/पर/को, और/एवं/व/या, है/हैं, द्वारा/हेतु/लिए). A short rule is shown after each answer. |
| **Word order** | Tap scrambled words into the right order. |
| **Spelling test** | 20 questions, no hints. You get a score and a list of words to review. |

Other features:

- **Word sets:** practise one source at a time (for example only the administrative glossary) or everything together.
- **Weak words come back more often.** Your progress is saved in your browser (`localStorage`). It never leaves your device.
- **Listen button** reads the word aloud if your device has a Hindi voice.
- Works on phones, and follows the light or dark mode of your device.

## Word sets included

| Set (folder) | Source | Entries |
|---|---|---|
| `election` | Election and EVM terminology lists (CSV and Excel) | 1,573 |
| `admin-glossary` | NACIN Administrative Glossary, English–Hindi | 974 |
| `public-enterprises` | DPE "Difficult Words" list | 100 |

The two PDF-based sets were read from page images and checked word by word against the PDFs. Typos found in the PDFs were corrected. See `verification_report.xlsx` if you have it.

## Quick start (on your computer)

1. Download or clone this repository.
2. Double-click **`index.html`**. It opens in your browser and needs no internet. (With internet it uses Google's Devanagari font. Offline it uses your system's Hindi font.)

## Adding words

1. Put your file in a **sub-folder of `data/`**. The folder name becomes the name of a word set in the app (`data/my-new-list/` appears as "My new list").
2. Rebuild:
   - **On GitHub:** commit the file. The GitHub Action rebuilds and republishes automatically (see the [setup guide](docs/setup_guide.md)).
   - **On your computer:** run `python build.py`, then refresh `index.html`.

### Accepted file layouts

| Type | Layout |
|---|---|
| `.csv`, `.xlsx` | Columns `Serial, Hindi, English`. Commas inside the Hindi are fine. |
| `.md`, `.txt` | One entry per line: `Hindi - English`, `Hindi: English`, `Hindi (English)`, or a Markdown table row. A line with only Hindi also works (those words skip the drills that need an English prompt). |
| `.pdf` | Table rows or text lines are read like `.md`. **Least reliable**, see below. |

Example `.md` file:

```markdown
# My list
- मतदान केंद्र - Polling station
- निर्वाचन आयोग: Election Commission
| मतपेटी | Ballot box |
```

### About PDFs

Many Hindi PDFs use old, non-Unicode fonts or are scanned images. For those, text extraction gives garbage or nothing. If `build.py` prints `none found`, or the Hindi in the app looks broken (vowel signs in the wrong place), convert the PDF to a `.md` file first and check it against the PDF. Do not trust unchecked PDF text for a spelling app: it will teach mistakes.

## Repository layout

```
.
├── index.html                  # built app (generated, also usable offline)
├── template.html               # app source: design, drills, logic (edit this)
├── build.py                    # reads data/, writes index.html
├── data/
│   ├── election/               # one folder = one word set
│   ├── admin-glossary/
│   └── public-enterprises/
├── .github/workflows/build.yml # GitHub Action: build and publish to Pages
└── docs/
    ├── architecture.md         # how it works
    └── setup_guide.md          # step-by-step GitHub setup
```

## Documentation

- [docs/setup_guide.md](docs/setup_guide.md): publish on GitHub with automatic rebuilds, step by step, with troubleshooting.
- [docs/architecture.md](docs/architecture.md): components, data flow, parsing rules, design decisions and limits.

## FAQ

**Do I need to install anything?** To use the app, no. To rebuild on your computer you need Python 3 (and `pip install openpyxl pdfplumber` for Excel and PDF files). On GitHub, nothing: the Action installs what it needs.

**Why is the spelling "wrong" in my app?** The app treats the spelling in your data as correct. Fix the entry in `data/` and rebuild.

**Is my progress shared between my phone and computer?** No. It lives in each browser separately. Clearing browser data clears it.

**Can I keep the repository private?** Only if your GitHub plan allows Pages for private repositories. On a free plan the repository must be public, which also makes your word lists public.
