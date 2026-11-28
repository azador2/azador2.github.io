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
   - `summary: "..."` overrides the preview text (see "Preview text and link cards" below). Normally leave it out.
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

### Preview text and link cards

- **Preview text.** Under each title on the home page, and in the description that Google, Twitter/X, Slack, iMessage and so on show with a link to the post, the site uses the essay's own opening sentence, word for word, as Lil'Log does. This is automatic: it takes the first sentence of the first ordinary paragraph, skipping headings, block quotes and images, and adds the second sentence if the first is under 8 words. To choose the text yourself (for instance if the first sentence contains an abbreviation such as "Dr." that cuts it short), paste the sentence(s) into the front matter as one line:

  ```
  summary: "The exact opening sentence of the essay."
  ```

  The rule lives in `layouts/_partials/preview.html`.
- **Link-preview image.** Every page shares one card image, `static/images/card.png` (1200x630: the brain, "Tony Zador", "Essays"; rebuilt by `icon-source/make_card.py`), set by `images:` under `params:` in `hugo.yaml`. Links shared on social media and in messaging apps show it as a large card. To give one essay its own card, put the image in `static/images/` and add to that essay's front matter:

  ```
  images: ["images/my-essay-card.png"]
  ```

  (1200x630 PNG or JPG works best). Alternatively, `cover:` with `image: "images/file.png"` sets the card and also shows the image at the top of the post.

To preview before pushing, install Hugo (`brew install hugo`) and run `hugo server` in this folder, then open http://localhost:1313.

## Other files

- `hugo.yaml`: site title, menu and theme settings.
- `content/about.md`: the About page.
- `content/archives.md`, `content/search.md`: the Archive and Search pages.
- `layouts/_partials/post_meta.html`: the "Date | Estimated Reading Time | Author" line, styled after Lil'Log.
- `layouts/_partials/preview.html`: the opening-sentence preview rule. `layouts/list.html`, `layouts/_partials/head.html` and `layouts/_partials/templates/{opengraph,twitter_cards,schema_json}.html` are copies of PaperMod's files changed only to use it.
- `layouts/_partials/toc.html`: the automatic table-of-contents rule; it hands off to `toc_papermod.html`, an unchanged copy of PaperMod's own table of contents.
- `themes/PaperMod/`: the theme, a git submodule. After a fresh clone, run `git submodule update --init`.
- `.github/workflows/hugo.yml`: the build and deploy workflow.
