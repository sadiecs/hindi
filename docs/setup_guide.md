# Setup guide: publish on GitHub and rebuild automatically

Goal: you add a file to the `data/` folder on GitHub, and a few minutes later your practice site shows the new words. You do not need to install anything. Everything below can be done in a web browser.

**Time needed:** about 15 minutes the first time, about 1 minute for each later update.

---

## Part 1: One-time setup

### Step 0. Before you start

- A free GitHub account: <https://github.com/signup>.
- The unzipped `hindi-abhyas` folder on your computer.
- Decide public or private. **Free accounts need a public repository for GitHub Pages**, which also makes your word lists visible to anyone. If that is a problem, check GitHub's current plan page for Pages on private repositories.

### Step 1. Create the repository

1. Sign in to GitHub. Click **+** (top right) → **New repository**.
2. **Repository name:** for example `hindi-abhyas`. (This becomes part of your site address.)
3. Choose **Public**.
4. Leave "Add a README", ".gitignore" and "license" **unchecked**. Your folder already has a README.
5. Click **Create repository**.

### Step 2. Upload the project

Pick **one** method.

#### Method A: browser upload (no software needed)

1. On the new empty repository page, click **uploading an existing file**.
2. Open the unzipped `hindi-abhyas` folder on your computer. Select **everything inside it** (not the folder itself) and drag it into the browser window. Folders such as `data/` and `docs/` upload with their structure.
   - If the page lists fewer than 100 files, you can do it in one go. If you have more, upload in several rounds.
   - A single file must be under 25 MB in the browser.
3. Scroll down. Leave "Commit directly to the **main** branch" selected. Click **Commit changes**.
4. **Add the workflow file.** Browsers often skip folders that start with a dot, so `.github` may not have uploaded. Check: if the repository does not show a `.github` folder, do this:
   1. Click **Add file → Create new file**.
   2. In the name box type exactly `.github/workflows/build.yml`. Typing the slashes creates the folders.
   3. Open `.github/workflows/build.yml` from your unzipped folder in any text editor, copy everything, and paste it into GitHub's editor.
   4. Click **Commit changes** → **Commit changes**.

#### Method B: Git on your computer

Install Git (<https://git-scm.com>), then in a terminal, inside the unzipped folder:

```bash
git init
git add .
git commit -m "First version"
git branch -M main
git remote add origin https://github.com/<your-username>/<your-repo>.git
git push -u origin main
```

GitHub will ask you to sign in. Use a personal access token or the GitHub sign-in prompt, not your password. This method includes `.github/` automatically.

### Step 3. Turn on GitHub Pages with "GitHub Actions" as the source

1. In your repository click **Settings** (top tab).
2. In the left menu click **Pages**.
3. Under **Build and deployment**, set **Source** to **GitHub Actions**.
   - Do **not** choose "Deploy from a branch". With that choice the workflow fails with "Get Pages site failed".
4. There is no Save button for this choice. It applies immediately.

### Step 4. Run the workflow for the first time

If you uploaded **before** turning on Pages (Step 3), the first run failed at the deploy stage. That is expected. Run it again:

1. Click the **Actions** tab.
2. If GitHub shows a button "I understand my workflows, go ahead and enable them", click it.
3. In the left list click **Build and publish**.
4. Click **Run workflow** (right side) → choose branch `main` → **Run workflow**.
5. Refresh after a few seconds. Click the new run. You should see two jobs, `build` then `deploy`, each with a green tick. This takes about one to two minutes.

### Step 5. Open your site

1. Go to **Settings → Pages**. The address is at the top: `https://<your-username>.github.io/<your-repo>/`
2. Or open the finished run in the Actions tab and click the link shown under the `deploy` job.
3. The first publication can take a minute or two to appear. If you see a 404, wait and refresh.

Bookmark it. On a phone, use "Add to Home Screen" to get an app-like icon.

Setup is done.

---

## Part 2: Adding new words (the everyday routine)

### Step 1. Prepare the file

- Save it as `.csv`, `.xlsx`, `.md`, `.txt` or `.pdf`. Layouts are listed in the [README](../README.md#accepted-file-layouts).
- **Check the Hindi spelling.** The app teaches whatever the file contains.
- For a PDF: if you are not sure the Hindi extracts cleanly, convert it to `.md` and check it against the PDF first.

### Step 2. Upload it into the right folder

1. In your repository open the `data` folder.
2. Open the set folder it belongs to, for example `data/admin-glossary`. To start a **new set**, you will create a new folder in the next step.
3. Click **Add file → Upload files**, drag your file in.
4. **To create a new set:** instead choose **Add file → Create new file**, type `data/my-new-set/` then the file name, for example `data/my-new-set/words.md`, and paste the content. A new folder is created and becomes a new word set called "My new set".
5. Leave "Commit directly to the main branch" selected. Click **Commit changes**.

### Step 3. Wait for the automatic build

1. Click the **Actions** tab. A new run named after your commit appears and shows a yellow spinner.
2. About one to two minutes later it turns into a green tick.
3. Refresh your site (use a hard refresh, `Ctrl+Shift+R`, or close and reopen on a phone if you still see old words).
4. Open the **Word set** dropdown. Your new set is listed.

### Step 4. Check the build log (recommended after adding a PDF)

1. In the Actions tab, click the run → `build` job → expand the step **Run python build.py**.
2. Look at the line for your file: `public-enterprises/yourfile.pdf: 100 entries`.
3. If it says `0 entries` or `none found`, the file could not be read. See the troubleshooting table.
4. The last line shows the total: `Built index.html with 2610 unique entries`.

---

## Part 3: Changing or removing data

- **Fix a spelling:** open the file in GitHub → pencil icon (Edit) → change → **Commit changes**. The site rebuilds.
- **Remove a word set:** open its folder → each file → trash icon → commit. Or delete the whole folder by deleting all its files.
- **Undo a bad update:** open **Commits**, find the bad commit, click **…** → **Revert**. This creates a new commit that undoes it, and the site rebuilds to the previous state.
- **Edit the app itself** (look, drills, grammar groups): edit `template.html` the same way. The workflow also runs when `template.html` or `build.py` change.

---

## Part 4: Testing on your own computer (optional)

```bash
pip install openpyxl pdfplumber    # only needed for xlsx and pdf files
python build.py                    # rebuilds index.html
```

Then double-click `index.html`. To serve it like a website: `python -m http.server 8000` and open <http://localhost:8000>.

This is useful to catch a broken file before you commit it.

---

## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| Deploy job fails with **"Get Pages site failed"** or "Not Found" | Pages is not set to GitHub Actions | Settings → Pages → Source → **GitHub Actions**, then re-run the workflow. |
| The workflow does not start after I upload a file | The file is outside `data/`, or your default branch is not `main` | Put the file under `data/`. If your branch is named `master`, edit `branches: [main]` in `build.yml` to your branch name. |
| No **Actions** tab content, or "workflows disabled" | Actions not enabled | Actions tab → click the enable button. |
| `.github/workflows/build.yml` is missing in the repo | The browser skipped the dot-folder | Create it with **Add file → Create new file** (Part 1, Step 2, Method A.4). |
| Build job fails at `python build.py` | A broken file (corrupt xlsx, unreadable pdf) | Open the log, find the file named in the error, fix or remove it. |
| `0 entries` / `none found` for a file | Wrong layout, scanned PDF, or old Hindi font | Check the layout against the README. For PDFs, convert to `.md` manually and verify. |
| Hindi looks broken (vowel signs in the wrong place, odd letters) | PDF text extraction problem | Do not publish it. Convert to `.md` and check the spelling against the source. |
| Words appear without English meaning | The line had no Latin text | Add `- English meaning` after the Hindi, or accept that those words skip the English-prompt drills. |
| Site shows old words after a successful run | Browser cache | Hard refresh (`Ctrl+Shift+R`). On a phone, close the tab and reopen. |
| 404 on the site address | First deployment not finished, or wrong address | Wait two minutes. Check the address under Settings → Pages. It includes the repository name. |
| Warning about **Node 20 deprecated** in the log | An action is on an old major version | Update the `uses:` lines in `build.yml` to the newest major versions listed on each action's page. |
| My practice progress is gone | New browser, new device, or cleared browser data | Progress is stored per browser. It cannot be moved between devices. |
| A new word set did not appear | The file was put directly in `data/` | Move it into a sub-folder. Files directly in `data/` go into a set called "General". |
| Upload rejected, file too big | Browser limit of 25 MB per file | Use Git (Method B), up to 100 MB per file, or split the file. |

---

## Reference

### The workflow in one paragraph

On every push to `main` that touches `data/**`, `template.html`, `build.py` or the workflow itself, GitHub starts a virtual machine, checks out your repository, installs Python and two libraries, runs `build.py` to create `index.html`, packages it as a Pages artifact, and deploys it. The `index.html` committed in the repository is not changed by this process.

### Useful addresses

| What | Where |
|---|---|
| Your site | `https://<username>.github.io/<repo>/` |
| Build history and logs | Repository → **Actions** |
| Pages settings | Repository → **Settings → Pages** |
| Run a build by hand | Actions → **Build and publish** → **Run workflow** |
| Deployment history | Repository → **Environments → github-pages** |

### Costs and limits

- GitHub Actions and Pages are free for public repositories.
- A Pages site can be up to 1 GB. This project is under 1 MB.
- Browser uploads: 25 MB per file. Git pushes: 100 MB per file.
- Plan limits change. Check GitHub's current documentation if you rely on a limit.

### Security notes

- The workflow has the minimum permissions it needs and uses no secrets.
- Anything you commit to a public repository is public. Do not add private data.
- Only people with write access to your repository can change the site.
