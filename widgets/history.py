from __future__ import annotations

import gooey_gui as gui
from furl import furl
from starlette.requests import Request

from app_users.models import AppUser
from bots.models import SavedRun
from daras_ai_v2.fastapi_tricks import get_route_path
from daras_ai_v2.meta_content import raw_build_meta_tags
from daras_ai_v2.urls import paginate_queryset
from gooey_gui.types.history_page_props import HistoryPageProps, SurfaceTabData
from gooey_gui.types.home_page_props import AuthorData, WorkflowCardData
from routers.custom_api_router import CustomAPIRouter
from routers.root import get_og_url_path, page_wrapper
from widgets.home_surfaces import (
    DEFAULT_SURFACE,
    SURFACE_ICONS,
    parse_surface,
    visible_surfaces,
)
from widgets.workflow_cards import author_from_user, history_card
from workspaces.models import Workspace
from workspaces.widgets import get_current_workspace

META_TITLE = "History | Gooey.AI"
META_DESCRIPTION = "Your run history on Gooey.AI"

HISTORY_PAGE_SIZE = 24

app = CustomAPIRouter()


@gui.route(app, "/history/", "/history/{surface}/")
def history_page(request: Request, surface: str = None):
    history_surface = parse_surface(surface)
    with page_wrapper(request):
        render(request, history_surface)

    return {
        "meta": build_meta_tags(url=get_og_url_path(request)),
    }


def render(request: Request, surface: SavedRun.Surface):
    user = request.user
    if user is None or user.is_anonymous:
        raise gui.RedirectException(
            str(furl("/login", query_params={"next": request.url.path}))
        )

    surfaces = visible_surfaces(user)
    if surface not in surfaces:
        raise gui.RedirectException(_surface_href(DEFAULT_SURFACE))

    workspace = get_current_workspace(user, request.session)
    cards, load_more_href = _load_history(
        user=user,
        workspace=workspace,
        surface=surface,
        request=request,
    )

    gui.model_component(
        HistoryPageProps(
            surface_tabs=_build_surface_tabs(surface, surfaces),
            cards=cards,
            load_more_href=load_more_href,
            empty_message=f"No {surface.label} history yet.",
        )
    )


def build_meta_tags(url: str):
    return raw_build_meta_tags(
        url=url,
        title=META_TITLE,
        description=META_DESCRIPTION,
        robots="noindex,nofollow",
    )


def _load_history(
    *,
    user: AppUser,
    workspace: Workspace,
    surface: SavedRun.Surface,
    request: Request,
) -> tuple[list[WorkflowCardData], str | None]:
    # uses the ["workspace", "surface", "-updated_at"] index on SavedRun
    qs = SavedRun.objects.filter(
        workspace=workspace, surface=surface
    ).select_related("parent_version__published_run")

    runs, next_cursor = paginate_queryset(
        qs=qs,
        ordering=["-updated_at"],
        cursor=request.query_params,
        page_size=HISTORY_PAGE_SIZE,
    )

    authors = _resolve_authors(runs, current_user=user)
    cards = [history_card(sr, author=authors.get(sr.uid)) for sr in runs]
    return cards, _load_more_href(request, next_cursor)


def _resolve_authors(
    runs: list[SavedRun], *, current_user: AppUser
) -> dict[str, AuthorData | None]:
    # batch-load the run creators so workspace history doesn't N+1 per card
    uids = {sr.uid for sr in runs if sr.uid}
    users_by_uid = {u.uid: u for u in AppUser.objects.filter(uid__in=uids)}
    return {
        uid: author_from_user(users_by_uid.get(uid), current_user=current_user)
        for uid in uids
    }


def _build_surface_tabs(
    active: SavedRun.Surface, surfaces: list[SavedRun.Surface]
) -> list[SurfaceTabData]:
    return [
        SurfaceTabData(
            id=surface.name,
            title=surface.label,
            icon=SURFACE_ICONS.get(surface),
            href=_surface_href(surface),
            active=surface == active,
        )
        for surface in surfaces
    ]


def _surface_href(surface: SavedRun.Surface) -> str:
    return get_route_path(history_page, path_params={"surface": surface.name})


def _load_more_href(request: Request, next_cursor: dict[str, str] | None) -> str | None:
    if not next_cursor:
        return None
    f = furl(request.url).set(origin=None)
    f.query.params.update(next_cursor)
    return str(f)
