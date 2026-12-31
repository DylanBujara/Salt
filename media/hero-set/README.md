# Homepage carousel shots

Three studio stills for the first image on the homepage: `set`, `drop` and `carry`. They reuse the pack, bottle and tab from `../dose-film/scene.py`.

```bash
python3 scene.py set set.png 64 1080
```

Save each as `public/img/product/hero-<name>.webp` (1080px) and `hero-<name>-720.webp`, then run `npm run build`. The slides and captions are in `public/index.html` (`data-carousel`).
