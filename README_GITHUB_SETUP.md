# MTG Codex Commander Lab Preview 1.3

Target repo:
`https://github.com/rinmefornoodles-max/mtg-codex-commander-lab-preview`

## Update the repo

1. Unzip the Preview 1.3 package.
2. In the GitHub repo, use **Add file → Upload files**.
3. Upload/replace everything from the package, including the hidden `.github` folder and the `scripts` folder.
4. Commit the changes to `main`.

## Official precon catalog

Preview 1.3 includes a GitHub Action named **Build official precon catalog**.

The action is configured to run automatically when its workflow/builder is first uploaded. It downloads MTGJSON's Commander deck data on GitHub's servers, converts it into small same-origin files under `data/precons`, and commits those generated files back into the repo.

After uploading Preview 1.3:

1. Open the repo's **Actions** tab.
2. Open **Build official precon catalog**.
3. If a run is already active, wait for the green checkmark.
4. If no run started, click **Run workflow → Run workflow** once.
5. After it finishes, wait for GitHub Pages to redeploy and refresh the site.

This avoids the browser CORS problem that caused the old “deployed precon catalog is missing” error.

### If GitHub refuses the Action's commit

Go to **Settings → Actions → General → Workflow permissions**, select **Read and write permissions**, then save and run **Build official precon catalog** again.

## GitHub Pages

Keep Pages configured as:
- Source: **Deploy from a branch**
- Branch: **main**
- Folder: **/(root)**

Expected URL:
`https://rinmefornoodles-max.github.io/mtg-codex-commander-lab-preview/`
