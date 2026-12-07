# Social post images: Oxbridge Content (OC) and Personal Statement Service (PSS)

Images for the Mon/Wed/Fri social posts. A scheduled task renders them, pushes them here and posts them to Instagram and Facebook through Windsor, using the public raw links.

## Layout
- `tools/render.py`: image renderer (Pillow). Usage: `python3 tools/render.py <oc|pss> "<text with • separators>" <out.jpg> <feed|story> <1 if Review else 0> <photo path or -> logo`
- `assets/logos/`: approved logos (OC reverse and colour, PSS white and colour)
- `assets/photos/`: free stock photos (Unsplash Licence) with credits in `photos.csv`
- `images/`: published posts, named `YYYY-MM-DD-<oc|pss>-<feed|story>.jpg`

## Rules
- Feed images are 1080x1350, Stories 1080x1920.
- The calendar doc is the source of content; wording is used exactly as written.
- Do not delete files in `images/`: the live posts link to them.
