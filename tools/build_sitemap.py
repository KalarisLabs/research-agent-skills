import json
import urllib.parse
from pathlib import Path


def main():
    catalog_path = Path("web/public/skills.json")
    sitemap_path = Path("web/public/sitemap.xml")
    data = json.loads(catalog_path.read_text(encoding="utf-8"))
    base = "https://skills.kalarislabs.com"

    urls = [
        f"  <url>\n    <loc>{base}/</loc>\n"
        "    <changefreq>daily</changefreq>\n    <priority>1.0</priority>\n  </url>",
        f"  <url>\n    <loc>{base}/skills</loc>\n"
        "    <changefreq>daily</changefreq>\n    <priority>0.9</priority>\n  </url>",
        f"  <url>\n    <loc>{base}/evals</loc>\n"
        "    <changefreq>weekly</changefreq>\n    <priority>0.8</priority>\n  </url>",
    ]

    for skill in data["skills"]:
        name = urllib.parse.quote(skill["name"])
        urls.append(
            f"  <url>\n    <loc>{base}/skills/{name}</loc>\n"
            "    <changefreq>weekly</changefreq>\n    <priority>0.8</priority>\n  </url>"
        )

    entries = "\n".join(urls)
    content = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{entries}
</urlset>
"""
    sitemap_path.write_text(content, encoding="utf-8")
    print(f"Generated {sitemap_path} with {len(urls)} URLs")

if __name__ == "__main__":
    main()
