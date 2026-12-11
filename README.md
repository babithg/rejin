# rejin.in

Portfolio website for **Rejin CK**, commercial photographer in Kozhikode, Kerala.
A static site (HTML, CSS and a little JavaScript, no framework and no build step to serve it),
designed around a film contact sheet: frames with edge numbers, a loupe on hover,
a light table for full-size prints and grease-pencil rings that draw themselves.

## Pages

| Path | What it is |
| --- | --- |
| `index.html` | Home: film-strip hero, the selects, about teaser, contact |
| `work/index.html` | The full rolls: every photo by category, light-table viewer, reels |
| `about/index.html` | About Rejin, how a shoot works, brands, contact |
| `product/`, `automobile/`, `interior/`, `videos/`, `about-1/`, `portfolio-1/` | Redirects from the old Adobe Portfolio addresses |
| `404.html` | Not-found page |

Paths are relative, so the site works both at `https://<user>.github.io/rejin/` and on the custom domain.

## Run it locally

```bash
python3 -m http.server 8000
```

Then open http://localhost:8000.

## Add or change photos

1. Put the full-size image (long side about 1800 px) and a thumbnail (long side about 720 px) in
   `assets/img/<category>/`, named like the others, for example `product-18.jpg` and `product-18-sm.jpg`.
   With ImageMagick:

   ```bash
   convert original.jpg -auto-orient -resize '1800x1800>' -strip -interlace Plane -quality 80 assets/img/product/product-18.jpg
   ```

   ```bash
   convert original.jpg -auto-orient -resize '720x720>' -strip -quality 74 assets/img/product/product-18-sm.jpg
   ```

2. Add an entry to `data/photos.json` (category, file, thumb, alt text, width, height).
   Roll names live in `data/rolls.json`, reels in `data/reels.json`.
3. Regenerate the Work page (standard library only, no dependencies):

   ```bash
   uv run tools/build.py
   ```

## Deploy to GitHub Pages

The workflow in `.github/workflows/pages.yml` publishes the site on every push to `main`.

- This repository uses SHA-256 object IDs, which `actions/checkout` does not support, so the workflow clones with plain `git`.
- Only the website files are published (not `data/`, `tools/` or this README).
- Actions are pinned to full commit SHAs; Dependabot (`.github/dependabot.yml`) opens a pull request when a new release is out.
- The `github-pages` environment must allow deploys from `main` (Settings, Environments, github-pages).

1. Merge this branch into `main`.
2. In the repository on GitHub: **Settings, Pages, Build and deployment, Source: GitHub Actions**.
3. Once the first run is green, the site is live at `https://<user>.github.io/rejin/`.

### Point rejin.in at it

1. In **Settings, Pages, Custom domain**, enter `rejin.in` and save (GitHub adds a `CNAME` file).
2. At the domain registrar, replace the Adobe Portfolio records with GitHub's:
   `A` records for `rejin.in` to `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`,
   and a `CNAME` record for `www` to `<user>.github.io`.
3. When the certificate is issued, tick **Enforce HTTPS**.

## Notes

- Reels play from Adobe's video player (the same embeds as the old site), loaded only when a visitor presses play.
  The posters are stills from the photo set until real video thumbnails are added to `data/reels.json`.
- Motion respects the visitor's reduced-motion setting, and the site still works without JavaScript.
