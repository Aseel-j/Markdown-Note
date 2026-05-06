import markdown
import bleach


def render_markdown_to_html(text: str) -> str:
    # 1. convert markdown → html
    html = markdown.markdown(text)

    # 2. sanitize html (important security step)
    clean_html = bleach.clean(
        html,
        tags=[
            "p", "b", "i", "strong", "em",
            "ul", "ol", "li", "br",
            "h1", "h2", "h3", "a"
        ],
        attributes={
            "a": ["href", "title"]
        },
        strip=True
    )

    return clean_html