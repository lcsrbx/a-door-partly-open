# A Door Partly Open

A History Day website by Lucas Sun and Eric Wong about Chinese exclusion and the limits of its repeal. The site follows a continuous timeline from 1875 to 1965, with original illustrations, scroll animations, primary-source evidence, and an annotated bibliography.

## View the website

Open `docs/index.html` in a browser. Keep the `assets` folder beside it. The website also works offline.

For GitHub Pages, choose **Settings → Pages → Deploy from a branch**, then select **main** and **/docs**. GitHub Pages requires a public repository on GitHub Free.

## Edit the website

Run `python3 build.py` after editing the narrative, bibliography data, illustrations, styles, or animations. No extra dependencies are required. Styles and animations live in `docs/assets`. Original SVG illustrations live in `illustrations`, and bibliography data lives in `research/annotated-bibliography.json`.

The downloadable bibliography is `docs/assets/annotated-bibliography.pdf`. The website includes citations and image credits. Additional source details are in `research/asset-ledger.json`.
