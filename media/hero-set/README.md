# Homepage carousel shots

The homepage carousel uses photo-style shots, one per lifestyle. The runner set comes from `runner.py` (`python3 runner.py r-runner.png 72 1080`), the weightlifter is `pack-gym-bag`. The rest come from `photo.py`:

```bash
python3 photo.py business|trades|delivery|carry OUT.png 48 1080
```

`carry` is the phone, wallet and keys picture in section 01. Backgrounds are real 360 photos that ship with Blender (CC0). Surfaces in `tex/` are from Poly Haven (CC0). Save renders as `r-<name>.png`, run `python3 finish.py FOLDER` for the photo finish and web sizes, then `npm run build`.

`sets.py gym|office|site|parcels OUT.png 72 1080` makes the other four slides in the runner look (preview, not on the site yet).

`photo.py` takes its object builders from `scene.py`, which also makes the earlier orange studio sets. `spares.py` makes the first lighter versions. Those pictures are kept in `marketing/social/extra/` for posts.
