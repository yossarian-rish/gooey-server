from __future__ import annotations

from fastapi import HTTPException

from app_users.models import AppUser
from bots.models import SavedRun
from daras_ai_v2 import icons
from gooey_gui.types.home_page_props import SurfaceFilterTabData

DEFAULT_SURFACE = SavedRun.Surface.run

# surfaces shown in the surface filter, in display order
SURFACE_TAB_ORDER: list[SavedRun.Surface] = [
    SavedRun.Surface.run,
    SavedRun.Surface.api,
    SavedRun.Surface.deployment,
    SavedRun.Surface.builder_prompt,
    SavedRun.Surface.tool_call,
    SavedRun.Surface.analysis,
    SavedRun.Surface.export,
    SavedRun.Surface.bulk,
]

SURFACE_ICONS: dict[SavedRun.Surface, str] = {
    SavedRun.Surface.run: icons.run,
    SavedRun.Surface.api: icons.api,
    SavedRun.Surface.deployment: icons.chat,
    SavedRun.Surface.builder_prompt: icons.sparkles,
    SavedRun.Surface.tool_call: icons.code,
    SavedRun.Surface.analysis: icons.search,
    SavedRun.Surface.export: icons.download_solid,
    SavedRun.Surface.bulk: icons.library,
}

SURFACE_BY_SLUG: dict[str, SavedRun.Surface] = {s.name: s for s in SURFACE_TAB_ORDER}

# surfaces only shown to (and accessible by) Gooey admins
ADMIN_ONLY_SURFACES: set[SavedRun.Surface] = {SavedRun.Surface.builder_prompt}


def parse_surface(slug: str | None) -> SavedRun.Surface:
    if not slug:
        return DEFAULT_SURFACE
    try:
        return SURFACE_BY_SLUG[slug]
    except KeyError:
        raise HTTPException(status_code=404)


def visible_surfaces(user: AppUser | None) -> list[SavedRun.Surface]:
    if user and user.is_admin():
        return SURFACE_TAB_ORDER
    return [s for s in SURFACE_TAB_ORDER if s not in ADMIN_ONLY_SURFACES]


def build_recent_workflow_tabs(user: AppUser | None) -> list[SurfaceFilterTabData]:
    return [
        SurfaceFilterTabData(
            id=surface.name,
            title=surface.label,
            icon=SURFACE_ICONS.get(surface),
        )
        for surface in visible_surfaces(user)
    ]
