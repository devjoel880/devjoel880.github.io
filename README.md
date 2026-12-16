# Portfolio

A static site. `docs/` is the finished website; everything else generates it.

    python3 build.py    # rebuild docs/ after any edit
    python3 sync.py     # copy new Medium posts (needs Pillow), then run build.py

- Home page text, projects, jobs and skills: the lists at the top of `build.py`, and `home()`
- Leadership page: add AWS Student Builder Group work to the `LEADERSHIP` list in `build.py`
- Blog posts: `content/posts/` (the first line holds the title, date, tags and summary)
- Colours and layout: `docs/assets/site.css`; interactions: `docs/assets/site.js`

Preview: `python3 -m http.server -d docs 8000`

Live at gbolahanjoel.me: push to `main`, and GitHub Pages serves `/docs`. Keep `docs/CNAME`; it holds the domain.
