import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POSTS_DIR = ROOT / "blog" / "posts"
BLOG_DIR = ROOT / "blog"


def inline_md(text: str) -> str:
    escaped = html.escape(text)
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"\*(.+?)\*", r"<em>\1</em>", escaped)
    escaped = re.sub(r"`(.+?)`", r"<code>\1</code>", escaped)
    return escaped


def parse_post(path: Path) -> dict:
    raw = path.read_text(encoding="utf-8")
    meta = {"title": path.stem, "date": "", "summary": ""}
    body = raw

    if raw.startswith("---"):
        parts = raw.split("---", 2)
        if len(parts) == 3:
            for line in parts[1].strip().splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip()] = v.strip()
            body = parts[2].strip()

    paragraphs = [
        f"<p>{inline_md(p.strip())}</p>"
        for p in re.split(r"\n\s*\n", body)
        if p.strip()
    ]
    slug = path.stem + ".html"
    return {
        "title": meta["title"],
        "date": meta["date"],
        "summary": meta["summary"],
        "slug": slug,
        "html_body": "\n    ".join(paragraphs),
    }


def render_post_page(post: dict) -> str:
    return f"""<!DOCTYPE html>
<html lang="it">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{html.escape(post["title"])} — Angie Cooper</title>
  <link rel="stylesheet" href="../style.css">
</head>
<body>
  <header>
    <a href="../" class="site-title">Angie Cooper</a>
    <nav>
      <a href="../">Home</a>
      <a href="../about/">About</a>
      <a href="./" class="active">Blog</a>
    </nav>
  </header>

  <main>
    <span class="post-date">{html.escape(post["date"])}</span>
    <h1>{html.escape(post["title"])}</h1>
    {post["html_body"]}
    <p><a href="./">&larr; Torna al blog</a></p>
  </main>

  <footer>
    &copy; 2002 - 2026 Angie
  </footer>
</body>
</html>
"""


def render_index_page(posts: list[dict]) -> str:
    items = []
    for p in posts:
        summary_html = f"\n        <p>{html.escape(p['summary'])}</p>" if p["summary"] else ""
        items.append(
            f"""      <li class="post-item">
        <span class="post-date">{html.escape(p["date"])}</span>
        <a href="{html.escape(p["slug"])}" class="post-title">{html.escape(p["title"])}</a>{summary_html}
      </li>"""
        )
    list_html = "\n".join(items) if items else '      <li class="post-item">Nessun articolo ancora.</li>'

    return f"""<!DOCTYPE html>
<html lang="it">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Blog — Angie Cooper</title>
  <link rel="stylesheet" href="../style.css">
</head>
<body>
  <header>
    <a href="../" class="site-title">Angie Cooper</a>
    <nav>
      <a href="../">Home</a>
      <a href="../about/">About</a>
      <a href="./" class="active">Blog</a>
    </nav>
  </header>

  <main>
    <h1>Blog</h1>
    <p>Articoli e note.</p>

    <ul class="post-list">
{list_html}
    </ul>
  </main>

  <footer>
    &copy; 2002 - 2026 Angie
  </footer>
</body>
</html>
"""


def main() -> None:
    POSTS_DIR.mkdir(parents=True, exist_ok=True)
    posts = [parse_post(p) for p in sorted(POSTS_DIR.glob("*.md"), reverse=True)]

    for post in posts:
        (BLOG_DIR / post["slug"]).write_text(render_post_page(post), encoding="utf-8")

    (BLOG_DIR / "index.html").write_text(render_index_page(posts), encoding="utf-8")


if __name__ == "__main__":
    main()
