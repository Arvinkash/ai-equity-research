from bs4 import BeautifulSoup


def html_to_text(html):
    """
    Convert an SEC HTML filing into clean text.

    This function removes HTML elements that are
    unlikely to contain useful document content.

    It does not attempt to interpret financial data.
    """

    soup = BeautifulSoup(
        html,
        "html.parser"
    )

    # --------------------------------------------------
    # Remove non-document elements
    # --------------------------------------------------

    tags_to_remove = [
        "script",
        "style",
        "noscript",
        "svg",
        "iframe",
        "object",
        "embed",
        "link",
        "meta",
    ]

    for tag_name in tags_to_remove:

        for tag in soup.find_all(tag_name):
            tag.decompose()

    # --------------------------------------------------
    # Remove hidden elements
    # --------------------------------------------------

    for tag in soup.find_all(
        style=lambda value:
        value and "display:none" in value.lower()
    ):
        tag.decompose()

    # --------------------------------------------------
    # Extract visible text
    # --------------------------------------------------

    text = soup.get_text(
        separator="\n",
        strip=True
    )

    # --------------------------------------------------
    # Clean individual lines
    # --------------------------------------------------

    cleaned_lines = []

    for line in text.splitlines():

        line = line.strip()

        if not line:
            continue

        # Collapse excessive spaces
        line = " ".join(line.split())

        cleaned_lines.append(line)

    # --------------------------------------------------
    # Remove consecutive duplicate lines
    # --------------------------------------------------

    final_lines = []

    previous_line = None

    for line in cleaned_lines:

        if line == previous_line:
            continue

        final_lines.append(line)

        previous_line = line

    return "\n".join(final_lines)