"""Intégration rapport Power BI (iframe)."""
from __future__ import annotations

import streamlit.components.v1 as components


def render_powerbi_embed(url: str, title: str = "Bilan social ETAP", height: int = 600) -> None:
    if not url or not url.strip():
        return
    safe_url = url.strip().replace('"', "%22")
    html = f"""
    <iframe
        title="{title}"
        width="100%"
        height="{height}"
        src="{safe_url}"
        frameborder="0"
        allowFullScreen="true"
        style="border: none; border-radius: 8px;"
    ></iframe>
    """
    components.html(html, height=height + 16, scrolling=True)
