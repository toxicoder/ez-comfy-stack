"""File browser sidebar: the output and input folders, minus the graph.

JS chrome plus fail-soft HTTP routes. No canvas nodes. The panel lists,
searches, renames, moves, and deletes inside two roots the server names;
the client never sends a path for a root. Delete is permanent.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from .routes import register_routes

if TYPE_CHECKING:
    from ez_common import NodeRegistry

NODE_CLASS_MAPPINGS: NodeRegistry = {}
"""Comfy registry (empty - JS + routes only)."""

NODE_DISPLAY_NAME_MAPPINGS: dict[str, str] = {}
"""Comfy display-name registry (empty - no canvas nodes)."""

WEB_DIRECTORY = "./js"
"""Comfy extra web assets (Files sidebar under ``js/``)."""

register_routes()

__all__ = [
    "NODE_CLASS_MAPPINGS",
    "NODE_DISPLAY_NAME_MAPPINGS",
    "WEB_DIRECTORY",
    "register_routes",
]
