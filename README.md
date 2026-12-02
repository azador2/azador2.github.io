# azador2.github.io

Source for the essay site at https://azador2.github.io. It is built with [Hugo](https://gohugo.io) and the [PaperMod](https://github.com/adityatelange/hugo-PaperMod) theme, the same setup as Lilian Weng's Lil'Log. A GitHub Actions workflow builds and publishes it on every push to `main`.

## Publishing a new essay

1. Write the essay in Markdown and save it in `content/posts/`.
2. Name the file `YYYY-MM-DD-short-title.md`, e.g. `content/posts/2026-12-05-my-essay-title.md`. The filename becomes the URL: `https://azador2.github.io/posts/2026-12-05-my-essay-title/`.
3. Start the file with this front matter:

   ```
   ---
   title: "The title as it should appear"
   date: 2026-12-05
   ---
   ```

   Optional fields:
   - `description: "A subtitle"` shows in italics under the title on the post page.
   - `summary: "One sentence"` is the teaser shown under the title on the home page and in link previews (see "Preview text and link cards" below).
   - `draft: true` keeps the essay off the site until you remove the line.
   - `tags: ["neuroscience", "AI"]` tags the essay.

   The body is plain Markdown: `## headings`, `> block quotes`, footnotes written as `text[^1]` with `[^1]: the note` at the end, and images as `![caption](/images/file.png)` with the image file put in `static/images/`.
4. Commit and push:

   ```
   git add content/posts/2026-12-05-my-essay-title.md
   git commit -m "New essay: My essay title"
   git push
   ```

   The site rebuilds automatically and the essay is usually live about one minute after the push. Build status is under the repo's **Actions** tab; a red X means the build failed and the site was left unchanged.

### Reading time and table of contents

- **Estimated reading time** shows under every post title ("Estimated Reading Time: 3 min"), computed by Hugo from the word count. To hide it on one post, add `ShowReadingTime: false` to its front matter.
- **Table of contents**: a clickable "Table of Contents" box, collapsed until clicked as on Lil'Log, linking to each heading. It appears automatically on posts with **at least 3 headings** (`##`, `###` and so on) **or at least 1500 words**; shorter posts get none. A post with no headings never gets one, since there is nothing to list. To override the rule for one post, add one line to its front matter:
  - `ShowToc: true` always shows it;
  - `ShowToc: false` never shows it.

  The thresholds are set at the top of `layouts/_partials/toc.html`.
- **Side outline**: on wide screens (80rem, about 1280px, and up) the box is replaced by a list of the post's title and headings in the left margin, after Stan Kerstjens' essay page. It stays in view while scrolling, each entry jumps to its section, and the section being read is marked (`assets/js/side-toc.js`). It follows the same rule as the box, so `ShowToc: false` in a post's front matter turns both off for that post. Narrower screens and phones show the collapsible box instead.

### Fonts and column

Essay text is set in Palatino (with Book Antiqua, Georgia and so on as fallbacks), headings and everything else in the system sans font, after Stan Kerstjens' page; the text column is 780px wide. Both are set in `assets/css/extended/typography.css`.

### Preview text and link cards

- **Preview text.** Under each title on the home page, and in the description that Google, Twitter/X, Slack, iMessage and so on show with a link to the post, the site shows the essay's one-sentence teaser, set as one line in the front matter:

  ```
  summary: "One catchy sentence that invites the reader in."
  ```

  If a post has no `summary:` line, the site uses the essay's own opening sentence instead, word for word: the first sentence of the first ordinary paragraph, skipping headings, block quotes and images, plus the second sentence if the first is under 8 words. (An abbreviation such as "Dr." can cut that sentence short; a `summary:` line fixes it.)

  The rule lives in `layouts/_partials/preview.html`.
- **Link-preview image.** Every page shares one card image, `static/images/card.png` (1200x630: the brain in a jar, "Tony Zador", "Essays"; rebuilt by `icon-source/make_card.py`), set by `images:` under `params:` in `hugo.yaml`. Links shared on social media and in messaging apps show it as a large card. To give one essay its own card, put the image in `static/images/` and add to that essay's front matter:

  ```
  images: ["images/my-essay-card.png"]
  ```

  (1200x630 PNG or JPG works best). Alternatively, `cover:` with `image: "images/file.png"` sets the card and also shows the image at the top of the post.

### Comments

Every post has a comment box at the bottom, run by [giscus](https://giscus.app). Readers sign in with a GitHub account to comment or react. Each post's comments are stored as one thread in this repo's **Discussions** tab (https://github.com/azador2/azador2.github.io/discussions), category **Announcements**, titled with the post's path; giscus opens the thread when the first comment arrives. The About, Archive and Search pages have no comment box.

To moderate, open the post's thread in Discussions while signed in as azador2. On a comment's **...** menu: **Delete** removes it, **Edit** changes it, **Hide** collapses it (as spam, off-topic and so on). To close a post's comments, use **Lock conversation** on the thread; to block someone, go to their profile and choose **Block or report**. To turn comments off on one post, add `comments: false` to its front matter; to turn them off everywhere, set `comments: false` in `hugo.yaml`.

To preview before pushing, install Hugo (`brew install hugo`) and run `hugo server` in this folder, then open http://localhost:1313.

## Published elsewhere

Essays Tony first published in other outlets (The Transmitter, Scientific American, the Observer) live in `content/published/`, one file each, with the full text copied from the published version, its figures in `static/images/published/<essay>/`, and a note at the top linking to the original. They appear only under the **Published elsewhere** menu item (`/published/`), never in the home-page list, Archive or RSS feed: `mainSections: [posts]` in `hugo.yaml` keeps them off the home page and Archive, and `hiddenInRss` in `content/published/_index.md` keeps them out of the feed. Front matter adds `outlet:`, `original_url:` and, for Transmitter pieces, `doi:`; the outlet shows in the meta line (`layouts/_partials/post_meta.html`). They have no comment box (comments are for `posts` only). Styling for the top note, section breaks and photo credits: `assets/css/extended/published.css`.

## Podcasts

The **Podcasts** menu item (`/podcasts/`) lists Tony's podcast and interview appearances, newest first. The list lives in `data/podcasts.yaml`, one entry per appearance (show, episode title, date, host, other guests, link, optional extra links, and a one-line description only where the show gives one). To add an episode, add an entry there; the order is by `date`. The page itself is `content/podcasts.md` (front matter only), rendered by `layouts/podcasts.html` and styled by `assets/css/extended/podcasts.css`. It is not a section, so nothing on it reaches the home page, Archive or RSS feed.

## Publications page

`https://azador2.github.io/publications/` lists every publication in Tony's CV, built from the CV's own bibliography (`lab stuff/my cv/cv-biblatex/zador.bib` in the Docs folder). The page, `content/publications.md`, is generated: don't edit it by hand. To update it after the CV changes:

```
python3 tools/build_publications.py              # rebuild the page from zador.bib
python3 tools/build_publications.py --sync-pdfs  # also recopy the PDFs (needed when a PDF is added or replaced)
git add content/publications.md tools/zador.bib static/pubs tools/pdf_sources.tsv
git commit -m "Update publications"
git push
```

- **Grouping** follows `zador_cv.tex`: entries with `keywords = {refereed}` go under "Research Papers", `keywords = {review}` under "Reviews, Chapters & Commentary"; inside each, years newest first, and within a year by first author. An entry with neither keyword is left out, as in the CV.
- **Format**: authors (Tony in bold), year, title, journal in italics with volume, issue and pages, then a DOI or arXiv link when the .bib has one and a PDF link when there is a PDF.
- **PDFs** live in `static/pubs/<bib key>.pdf`. `tools/pdf_sources.tsv` says which file on disk each comes from (mostly `PDF/my-papers/`) and which version it is: `preprint`, `manuscript` (author's manuscript), `publisher-OA` (publisher's open-access PDF), `publisher` (publisher's typeset PDF), `publisher-free` (the publisher's own free copy, e.g. NeurIPS/PMLR proceedings or a free journal archive). Policy (Tony, 28 Nov 2026): every PDF is the publisher's final typeset version wherever one can be got; a preprint is kept only for work never formally published, and a preprint or author's manuscript only where no typeset copy could be got. Publisher PDFs not on disk came from Tony's Paperpile library or, for paywalled ones, from a browser on the CSHL network (an SSH tunnel through the cluster); APS, Elsevier ScienceDirect and some Science PDFs stay behind Cloudflare checks even from CSHL. To add a PDF for a new paper, add a line `key<TAB>path relative to the Docs folder<TAB>version` and run with `--sync-pdfs`; PDFs over 8 MB are compressed with ghostscript. A URL in the path column marks a PDF downloaded straight from the web and kept only in `static/pubs/` (none at present).
- Each run copies the CV's `zador.bib` to `tools/zador.bib`, so the repo holds the version the page was built from; on a machine without the Docs folder the script uses that copy.
- Styling: `assets/css/extended/publications.css`.

## Other files

- `hugo.yaml`: site title, menu and theme settings.
- `tools/build_publications.py`, `tools/bibparse.py`, `tools/pdf_sources.tsv`, `static/pubs/`: the Publications page (see above).
- `content/about.md`: the About page.
- `content/archives.md`, `content/search.md`: the Archive and Search pages.
- `layouts/_partials/post_meta.html`: the "Date | Estimated Reading Time | Author" line, styled after Lil'Log.
- `layouts/_partials/preview.html`: the preview-text rule (the `summary:` teaser, else the opening sentence). `layouts/list.html`, `layouts/_partials/head.html` and `layouts/_partials/templates/{opengraph,twitter_cards,schema_json}.html` are copies of PaperMod's files changed only to use it.
- `layouts/_partials/comments.html`: the giscus comment box (posts only; its light/dark theme follows the site toggle).
- `layouts/_partials/toc.html`: the automatic table-of-contents rule; it hands off to `toc_papermod.html`, an unchanged copy of PaperMod's own table of contents.
- `layouts/_partials/side_toc.html`, `assets/css/extended/side-toc.css`, `assets/js/side-toc.js` (loaded by `layouts/_partials/extend_footer.html`): the side outline.
- `assets/css/extended/typography.css`: fonts and column width.
- Posts with prerendered KaTeX math can set `katex: true` in front matter to load the pinned KaTeX CSS and fonts; the link is in `layouts/_partials/extend_head.html`. The Kerstjens–Zador brain essay's figure and reference styles are scoped under `.kerstjens-brain` in `assets/css/extended/kerstjens-brain.css`.
- `themes/PaperMod/`: the theme, a git submodule. After a fresh clone, run `git submodule update --init`.
- `.github/workflows/hugo.yml`: the build and deploy workflow.
