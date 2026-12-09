"""Build the site's Markdown pages, including flat /art/*.html pages.

Requires: pip install markdown
Run from any directory: python3 parsing_script.py
"""
from __future__ import annotations

import html
import logging
from pathlib import Path
import re

import markdown

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "templating" / "markdown"
TEMPLATES = ROOT / "templating" / "templates"
ART = ROOT / "art"
IMAGE_ROOT = ROOT / "img" / "images"
LOG = logging.getLogger(__name__)


def parse_metadata(source: str) -> tuple[dict[str, str], str]:
    match = re.match(r"\A---\s*\n(.*?)\n---\s*(?:\n|\Z)", source, re.S)
    if not match:
        return {}, source
    metadata = {}
    for line in match.group(1).splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            metadata[key.strip()] = value.strip()
    return metadata, source[match.end():]


def render_markdown(text: str) -> str:
    # Preserve the site's existing :::details / :::hidden convention.
    text = re.sub(
        r"(?m)^:::details\s*\n(.*?)\n:::hidden\s*\n(.*?)\n:::\s*$",
        lambda m: "<details><summary>" + markdown.markdown(m.group(1).strip()) +
                  "</summary>\n" + markdown.markdown(m.group(2).strip()) + "\n</details>",
        text, flags=re.S,
    )
    return markdown.markdown(text, extensions=["extra", "sane_lists"])


def fill_template(name: str, values: dict[str, str]) -> str:
    template_file = TEMPLATES / (name + ".html")
    if not template_file.is_file():
        raise FileNotFoundError(f"Missing template: {template_file}")
    result = template_file.read_text(encoding="utf-8")
    for key, value in values.items():
        result = result.replace("{" + key + "}", str(value))
    if values.get("keywords") == "index":
        result = re.sub(r"<x-placeholder>.*?</x-placeholder>", "", result, count=1, flags=re.S)
    return result


def images_for(folder: str, title: str) -> tuple[str, str | None]:
    """Return gallery image markup and cover path. No images are copied."""
    folder_path = IMAGE_ROOT / folder
    # Refuse traversal in metadata or accidental absolute paths.
    if not folder or not re.fullmatch(r"[a-zA-Z0-9_-]+", folder):
        LOG.warning("Invalid images directory %r for %s", folder, title)
        return '<p class="missing-images">No images have been assigned to this project.</p>', None
    images = sorted(
        (p for p in folder_path.iterdir() if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp", ".gif"}),
        key=lambda p: p.name.lower(),
    ) if folder_path.is_dir() else []
    if not images:
        LOG.warning("No photographs found for %s in img/images/%s/", title, folder)
        return '<p class="missing-images">Images for this project are not available yet.</p>', None
    fragments = []
    for i, photo in enumerate(images):
        url = "/img/images/" + folder + "/" + photo.name
        fragments.append(
            '<figure class="gallery-slide' + (' is-active' if i == 0 else '') + '"'
            ' data-slide="' + str(i) + '">'
            '<img src="' + html.escape(url, quote=True) + '" alt="' +
            html.escape(f"{title}: image {i+1} of {len(images)}", quote=True) +
            '" loading="' + ('eager' if i == 0 else 'lazy') + '"></figure>'
        )
    return (
        '<div class="gallery" tabindex="0" aria-label="' + html.escape(title, quote=True) + ' image gallery">'
        + "".join(fragments)
        + ('<button class="gallery-arrow gallery-prev" type="button" aria-label="Previous image">&#8592;</button>'
           '<button class="gallery-arrow gallery-next" type="button" aria-label="Next image">&#8594;</button>'
           '<span class="gallery-count" aria-live="polite">1 / ' + str(len(images)) + '</span>' if len(images) > 1 else '')
        + '</div>',
        "/img/images/" + folder + "/" + images[0].name,
    )


def build() -> None:
    # Prefer flat source files; support the older markdown/art/ layout too.
    sources_by_name = {p.name: p for p in sorted((SOURCE / "art").glob("*.md"))}
    sources_by_name.update({p.name: p for p in sorted(SOURCE.glob("*.md"))})
    sources = sorted(sources_by_name.values(), key=lambda p: p.name)
    seen_slugs: set[str] = set()
    for source in sources:
        if source.name.startswith("_") or source.stem == "art":
            continue  # Ignore examples and the retired art collection Markdown.
        metadata, body = parse_metadata(source.read_text(encoding="utf-8"))
        template = metadata.get("template", "about")
        values = dict(metadata)
        values["content"] = render_markdown(body)
        if template == "art":
            slug = source.stem
            if slug in seen_slugs:
                raise ValueError(f"Duplicate art Markdown slug: {slug}")
            seen_slugs.add(slug)
            values["images_html"], cover = images_for(metadata.get("images", ""), metadata.get("title", slug))
            values["author"] = html.escape(metadata.get("author", ""))
            values["publication_html"] = (
                '<p class="book-publication">' + html.escape(metadata["publication"]) + "</p>"
                if metadata.get("publication") else ""
            )
            values["body_class"] = "art-page"
            target = ART / (slug + ".html")
        else:
            if source.parent != SOURCE:
                LOG.warning("Skipping non-art nested Markdown: %s", source)
                continue
            target = ROOT / (source.stem + ".html")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(fill_template(template, values), encoding="utf-8")
        LOG.info("Built %s", target.relative_to(ROOT))

    # Remove only the former auto-generated collection index, never unrelated
    # standalone pages under art/. Older art.md can remain without being built.
    old_index = ART / "index.html"
    if old_index.is_file():
        old_html = old_index.read_text(encoding="utf-8")
        if ("<title>Art & Books — Kevin McCraney</title>" in old_html
                and '<main class="art-collection">' in old_html):
            old_index.unlink()
            LOG.info("Removed obsolete generated art/index.html")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    build()
