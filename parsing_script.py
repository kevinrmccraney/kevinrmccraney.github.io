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


def normalize_legacy_details(text: str) -> tuple[str, dict[str, str]]:
    """Convert old project <details>/<summary> content to non-disclosure TL;DR markup.

    The summary always displays. The body is controlled only by the tl;dr
    button. Render both parts as Markdown, rather than leaving formatting raw
    inside an HTML element. No native <details> tags reach the browser.
    """
    pattern = re.compile(
        r"<details\b[^>]*>\s*<summary\b[^>]*>(.*?)</summary>\s*(?:<br\s*/?>)?(.*?)</details>",
        re.I | re.S,
    )
    replacements: dict[str, str] = {}

    def replace(match: re.Match[str]) -> str:
        token = f"MDLEGACYDETAILTOKEN{len(replacements)}X"
        summary, expanded = (part.strip() for part in match.groups())
        # The contents of legacy summary/body often contain Markdown.
        summary_html = markdown.markdown(summary, extensions=["extra", "sane_lists"])
        expanded_html = markdown.markdown(expanded, extensions=["extra", "sane_lists"])
        replacements[token] = (
            '<div class="tldr-group"><div class="tldr-summary">' + summary_html
            + '</div><div class="tldr-extra">' + expanded_html + '</div></div>'
        )
        return "\n\n" + token + "\n\n"

    return pattern.sub(replace, text), replacements


def render_markdown(text: str) -> str:
    """Render :::details/:::hidden in one Markdown pass, preserving list flow.

    :::details begins normal content, :::hidden marks content hidden in tl;dr
    mode, and ::: ends the block. Each hidden paragraph or list item gets a
    CSS class; no wrapper elements or native disclosure controls are created.
    """
    text, legacy_blocks = normalize_legacy_details(text)
    marker = "MDTLDRHIDDENMARKERX"
    state = "normal"
    output: list[str] = []
    start_of_block = True

    def is_list_item(line: str) -> bool:
        return bool(re.match(r"^\s*(?:[-+*]\s+|\d+[.)]\s+)", line))

    for line in text.splitlines():
        directive = line.strip()
        if directive == ":::details":
            if state != "normal":
                raise ValueError("Nested :::details blocks are unsupported")
            state = "visible"
            continue
        if directive == ":::hidden":
            if state != "visible":
                raise ValueError(":::hidden must occur inside :::details")
            state = "hidden"
            # Paragraph boundaries must survive, but a list must remain one list.
            if output and output[-1].strip() and not is_list_item(output[-1]):
                output.append("")
            start_of_block = True
            continue
        if directive == ":::":
            if state == "normal":
                raise ValueError("Unexpected ::: outside :::details")
            state = "normal"
            if output and output[-1].strip() and not is_list_item(output[-1]):
                output.append("")
            start_of_block = True
            continue

        if not line.strip():
            output.append(line)
            start_of_block = True
            continue

        list_match = re.match(r"^(\s*(?:[-+*]\s+|\d+[.)]\s+))(.*)$", line)
        if state == "hidden":
            if list_match:
                line = list_match.group(1) + marker + list_match.group(2)
            elif start_of_block and not line.startswith(("    ", "\t")):
                # Heading/paragraph tokens become classes on the rendered nodes.
                line = (re.sub(r"^(#{1,6}\s+)", r"\1" + marker, line)
                        if re.match(r"^#{1,6}\s+", line) else marker + line)
        output.append(line)
        start_of_block = bool(list_match)

    if state != "normal":
        raise ValueError("Unclosed :::details block")

    rendered = markdown.markdown("\n".join(output), extensions=["extra", "sane_lists"])
    # The marker is only prepended at the beginning of a rendered element.
    # Preserve <ul>/<ol> continuity and keep markup/links fully Markdown-rendered.
    rendered = re.sub(
        r"(<(?:li|p|h[1-6])\b)([^>]*>)(\s*)" + marker,
        lambda m: m.group(1) + m.group(2)[:-1] +
                  (' class="tldr-extra"' if 'class=' not in m.group(2) else '') +
                  ">" + m.group(3),
        rendered,
    )
    # Python-Markdown may wrap loose-list item contents in <p> tags.
    # The visibility class still belongs on the <li>, never the paragraph.
    rendered = re.sub(
        r"(<li\b)([^>]*>)(\s*<p>)" + marker,
        lambda m: m.group(1) + m.group(2)[:-1] +
                  (' class="tldr-extra"' if 'class=' not in m.group(2) else '') +
                  ">" + m.group(3),
        rendered,
    )
    if marker in rendered:
        raise ValueError("Unconsumed tl;dr marker in Markdown output")
    for token, replacement in legacy_blocks.items():
        rendered, count = re.subn(r"<p>\s*" + token + r"\s*</p>|" + token,
                                  lambda _: replacement, rendered)
        if count != 1:
            raise ValueError(f"Could not place legacy details block: {token}")
    return rendered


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
