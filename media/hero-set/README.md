# Homepage carousel shots

Dense product groups on a tan block against burnt orange, for the first image on the homepage: `set` (everyone), then one per lifestyle: `runner`, `lifter`, `business`, `trades`, `delivery`. The pack and tab come from `../dose-film/scene.py`.

`spares.py` makes the earlier lighter versions, including `drop` and `carry`, which are kept in `marketing/social/extra/`.

```bash
python3 scene.py set set.png 64 1080
```

Save each as `public/img/product/hero-<name>.webp` (1080px) and `hero-<name>-720.webp`, then run `npm run build`. The slides and captions are in `public/index.html` (`data-carousel`).
