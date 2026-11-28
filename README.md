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
   - `summary: "One or two sentences"` sets the text shown under the title on the home page. Without it, the home page shows the opening lines of the essay.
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

To preview before pushing, install Hugo (`brew install hugo`) and run `hugo server` in this folder, then open http://localhost:1313.

## Other files

- `hugo.yaml`: site title, menu and theme settings (tables of contents are off).
- `content/about.md`: the About page.
- `content/archives.md`, `content/search.md`: the Archive and Search pages.
- `layouts/_partials/post_meta.html`: the "Date | Estimated Reading Time | Author" line, styled after Lil'Log.
- `themes/PaperMod/`: the theme, a git submodule. After a fresh clone, run `git submodule update --init`.
- `.github/workflows/hugo.yml`: the build and deploy workflow.
- `content/posts/2026-11-28-test-post.md`: placeholder post; delete it once a real essay is up.
