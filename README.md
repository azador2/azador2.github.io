# azador2.github.io

Source for the essay site at https://azador2.github.io (Jekyll, minima theme, built by GitHub Pages).

## Publishing a new essay

1. Write the essay in Markdown and save it in the `_posts/` folder.
2. Name the file `YYYY-MM-DD-short-title.md`, e.g. `_posts/2026-12-05-my-essay-title.md`. The date in the filename is the publication date; the rest becomes the URL (`/2026/12/05/my-essay-title/`).
3. Start the file with this front matter:

   ```
   ---
   layout: post
   title: "The title as it should appear"
   date: 2026-12-05
   ---
   ```

   The body follows in plain Markdown: `## headings`, `> block quotes`, footnotes written as `text[^1]` with `[^1]: the note` at the end, and images as `![caption](/images/file.png)` with the image file put in `images/`.
4. Commit and push to `main`. The site rebuilds automatically and the essay is usually live within one to two minutes. Build status is under the repo's **Actions** tab.

To keep a draft off the site, leave it out of `_posts/` (or add `published: false` to its front matter).

## Other files

- `_config.yml`: site title and settings.
- `about.md`: the About page.
- `assets/main.scss`: typography tweaks (serif body, narrower column) on top of minima.
- `_posts/2026-11-28-test-post.md`: placeholder post; delete it once a real essay is up.
