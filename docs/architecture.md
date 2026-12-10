# Architecture

This document explains how Hindi Abhyas is put together, how data flows from your files to the published site, and the decisions and limits behind it.

## 1. Overview

The project is a **static site generator** with one job: turn word lists into a single self-contained HTML page.

```mermaid
flowchart LR
    A[data/ files<br/>csv, xlsx, md, txt, pdf] --> B[build.py]
    T[template.html] --> B
    B --> C[index.html<br/>words embedded as JSON]
    C --> D[Browser<br/>drills + localStorage]
    subgraph GitHub
      E[push to main] --> F[Actions: build job]
      F --> G[Pages artifact]
      G --> H[Actions: deploy job]
      H --> I[GitHub Pages site]
    end
    A -. commit .-> E
    I --> D
```

There is no backend. All logic that runs for the learner runs in the browser. All logic that touches your files runs once, at build time.

## 2. Components

| Component | File | Role |
|---|---|---|
| Data sources | `data/<set>/*` | Raw word lists. The sub-folder name is the **set** name. |
| Build script | `build.py` | Reads every file under `data/`, extracts `(Hindi, English)` pairs, merges duplicates, tags each word with its set(s), injects the result into the template. |
| Template | `template.html` | The whole app: HTML, CSS, JavaScript, and one placeholder `__DATA__`. |
| Built page | `index.html` | Template with `__DATA__` replaced by the word list. This is what users open. |
| CI workflow | `.github/workflows/build.yml` | Runs `build.py` on GitHub and deploys the result to GitHub Pages. |

`template.html` and `build.py` are the source. `index.html` is generated output.

## 3. Build pipeline (`build.py`)

1. **Discover files.** Recursively lists everything under `data/`. The first folder level is the **tag** (set). A file placed directly in `data/` gets the tag `general`.
2. **Read each file by extension.**
   - `.csv`: rows of `Serial, Hindi, English`.
   - `.xlsx`: every sheet, every row. Some exports put a whole CSV row inside one cell; the reader detects this and splits it.
   - `.md` / `.txt`: one entry per line.
   - `.pdf`: `pdfplumber` reads table rows if the page has a table, otherwise text lines.
3. **Split Hindi from English.**
   - *Column files:* tokens after the serial number belong to Hindi while they contain Devanagari characters. The first token without Devanagari starts the English. This is why a comma inside a Hindi phrase does not break the row.
   - *Line files:* markdown markers and list numbers are stripped, then the line is split at the first Latin letter. Hindi is the part before, English the part after, with separators (`- – — : | = ,`) trimmed. A line with no Latin letters is Hindi-only. Lines over 14 words are skipped as prose.
4. **Normalise.** Unicode NFC, collapse whitespace. This keeps visually identical text from becoming two entries.
5. **Merge.** Entries are keyed by the Hindi text. The same Hindi appearing twice becomes one entry. Different English meanings are joined with ` / `. Tags are collected into a list, so a word that appears in two sets belongs to both.
6. **Report.** Prints entries per file and flags files that yielded nothing (a sign of a scanned or legacy-font PDF).
7. **Emit.** Writes `index.html` with the data as compact JSON: `[[hindi, english, [tags]], ...]`.

### Why the data is embedded, not fetched

The page has no network dependency at run time. It opens from disk, works offline, and cannot fail because a data file is missing. The cost is that the whole list ships in the page (about 150 KB for 2,600 entries), which is small.

## 4. The app (`template.html`)

### 4.1 Structure

- A **tab bar** selects the drill. Two dropdowns filter by **word set** and by **words / phrases**.
- A single **card** area is re-rendered for each question. Each drill is a function in the object `R`: `guided`, `pick`, `type`, `spot`, `cloze`, `order`. The `test` tab is a wrapper that runs 20 `pick` or `type` questions and shows a summary.
- A **feedback** box appears after each answer with the result, the meaning, and a Next button.

### 4.2 Generating wrong spellings

Distractors are made by applying **one** realistic edit to the correct text, taken from a confusion table:

`ि↔ी`, `ु↔ू`, `ं↔ँ`, `े↔ै`, `ो↔ौ`, `श↔ष`, `स→श`, `न↔ण`, `ब↔व`, `ड→ढ`, `त↔ट`, and dropping `ा`.

All possible one-edit variants of the word are computed, then three are picked at random. A word with fewer than two possible variants (for example one made only of consonants with no confusable letters) is skipped for the drills that need distractors.

### 4.3 Grammar drill

The **Fill the gap** drill finds phrases that contain a function word from a fixed group, blanks it out, and offers the other members of the group as choices. The right answer is whatever your data contains, so the drill teaches the usage in your own material. A short rule for the group is shown afterwards. Groups: `का/की/के`, `में/से/पर/को/तक`, `और/एवं/व/या`, `है/हैं/होगा`, `द्वारा/हेतु/लिए`.

### 4.4 Choosing the next word

Each word has a weight: `1 + 4 × wrong / (right + wrong + 1)`, plus 1 if never seen. Words you miss are drawn more often, new words are favoured over mastered ones, and the word just shown is excluded.

### 4.5 Answer checking

- **Type it / Guided:** compare NFC-normalised, whitespace-collapsed strings. The mismatch display uses a longest-common-subsequence diff, so only the wrong characters are underlined.
- **Order:** the joined tokens must equal the original phrase.

### 4.6 Persistence

Progress is stored under the `localStorage` key `hv2` as `{ "<hindi text>": { r: rightCount, w: wrongCount } }`.

- It is keyed by the **Hindi text**, not by list position, so adding or reordering words does not scramble your progress.
- Reads and writes are wrapped in `try/catch`. If storage is blocked, the app still works but forgets progress.
- Nothing is sent anywhere.

### 4.7 Theming and fonts

Colours are CSS variables with light and dark values. Fonts: *Tiro Devanagari Hindi* and *Mukta* from Google Fonts, with system Devanagari fonts (Noto, Kohinoor, Nirmala UI, Mangal) as fallbacks so the page stays readable offline.

## 5. CI/CD (`.github/workflows/build.yml`)

```mermaid
sequenceDiagram
    participant U as You
    participant R as Repository (main)
    participant B as build job
    participant D as deploy job
    participant P as GitHub Pages
    U->>R: commit a file into data/
    R->>B: push event (path filter matches)
    B->>B: checkout, set up Python, pip install openpyxl pdfplumber
    B->>B: python build.py
    B->>B: copy index.html to site/
    B->>D: upload Pages artifact
    D->>P: deploy
    P-->>U: updated site live
```

Key points:

- **Trigger:** a push to `main` that changes `data/**`, `template.html`, `build.py` or the workflow file. A manual run is also possible (`workflow_dispatch`).
- **Permissions:** `contents: read`, `pages: write`, `id-token: write`. These are the minimum for a Pages deployment.
- **Concurrency:** one deployment at a time. A newer push cancels an older one still running.
- **Two jobs:** `build` produces the artifact; `deploy` publishes it to the `github-pages` environment. Keeping them separate is GitHub's recommended pattern.
- **Nothing is committed back.** The Action builds a fresh `index.html` inside the runner and deploys it. The `index.html` stored in the repository is only for people who download the repo, and may be older than the live site unless you rebuild locally.
- **Dependencies are installed per run:** `openpyxl` (Excel) and `pdfplumber` (PDF).

Action versions used: `checkout@v6`, `setup-python@v6`, `upload-pages-artifact@v5`, `deploy-pages@v5`. GitHub is moving runners from Node 20 to Node 24, so older major versions produce warnings or stop working. If a run warns about deprecation, check each action's releases page for the newest major.

## 6. Design decisions

| Decision | Reason | Trade-off |
|---|---|---|
| One static HTML file | Works offline, trivial hosting, nothing to break | The whole list is loaded at once (fine up to tens of thousands of words) |
| Build at CI time, not in the browser | Parsing PDFs and Excel in the browser is slow and fragile | Needs a rebuild after every data change (automated) |
| Data folder = word set | Zero configuration to add a set | Folder names become labels |
| Merge by Hindi text | No duplicate words across files | Two different English words with the same Hindi share one entry |
| Distractors from a confusion table | Realistic mistakes teach more than random letters | Covers common errors only |
| Progress keyed by Hindi text | Survives data changes | Editing a word's spelling resets that word's history |
| No server, no accounts | Private, free, simple | Progress is per browser and not synced |

## 7. Limits and risks

- **Garbage in, garbage out.** The app trusts your data. A typo in a data file is taught as correct. PDFs in particular must be checked.
- **PDF extraction** fails on scanned files and on old non-Unicode Hindi fonts. `build.py` reports files that produce zero entries but cannot detect text that is extracted wrongly.
- **Grammar coverage** is limited to function words. There is no gender, number or verb-form drill yet.
- **Speech** depends on the browser having a Hindi voice.
- **Public data.** On GitHub's free plan the repository, and so the word lists, are public.
- **Pages size limits.** A published site is limited to 1 GB. This project is a fraction of a megabyte.

## 8. Extending it

| You want | Change |
|---|---|
| A new word set | Add a folder under `data/` and commit. |
| A new file format | Add a branch to `read()` in `build.py` that yields `(hindi, english)` pairs. |
| More confusable letters | Edit `SUBS` in `template.html`. |
| More grammar groups | Edit `GROUPS` and `RULE` in `template.html`. |
| A new drill | Add a function to `R`, add it to `MODES`, and add a line to `HOW`. |
| Different test length | Change `N:20` in `testStep()`. |
| Different look | Edit the CSS variables at the top of `template.html`. |

After any change to `template.html` or `build.py`, run `python build.py` locally to check, then commit. The Action does the rest.
