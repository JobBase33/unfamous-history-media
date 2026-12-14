# Unfamous History media
Video files used for scheduled posts.

## Posting HQ dashboard
`dashboard/index.html` is the Posting HQ page (published at https://claude.ai/artifact/G9AgsTfNd1AQtEBR1RSCi9).
Its **Files** tab lists every video and Short in the `videoN/` folders, with download links, in
**To post** and **Posted** folders. After adding a new `videoN/` folder (main video, `shorts/`,
`UPLOAD_KIT.md`), run:

    python3 dashboard/build_files.py

then republish `dashboard/index.html` to that artifact so the new files show up.
Keep files at their current paths: scheduled post tasks download them from
`raw.githubusercontent.com/.../main/videoN/...`.
