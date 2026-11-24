"""Converts raw Tenrai models into clean domain models.

Every function here is pure: no network, no I/O, no state. That makes them easy
to unit test with saved JSON fixtures from Tenrai.

Pipeline position:
    models/raw/tenrai -> tenrai_mapper (this file) -> models/domain
"""

from datetime import date, datetime

from app.exceptions.errors import ProviderBadResponse
from app.models.domain.anime import (
    AiringSeason,
    AnimeEpisodeItem,
    AnimeEpisodePagination,
    AnimeEpisodesItemResponse,
    AnimeSearchPage,
    AnimeSearchResult,
    AnimeStatus,
    AnimeType,
    SearchPagination,
)
from app.models.domain.search_result import SearchResult
from app.models.raw.tenrai import (
    TenraiAnimeEpisodeItem,
    TenraiAnimeEpisodesResponse,
    TenraiAnimeSearchItem,
    TenraiAnimeSearchResponse,
    TenraiEpisodePagination,
    TenraiNamedResource,
    TenraiPagination,
)

PROVIDER_NAME = "tenrai"

_ENDED_STATUSES = {"finished airing", "discontinued"}
_STATUS_MAP = {
    "currently airing": AnimeStatus.ONGOING,
    "not yet aired": AnimeStatus.UPCOMING,
    "finished airing": AnimeStatus.FINISHED,
    "discontinued": AnimeStatus.CANCELLED,
}

# ---------- Cleaning helpers ----------


def _clean(value: str | None) -> str | None:
    """Strip whitespace and turn empty strings into ``None``."""
    if value is None:
        return None
    cleaned = value.strip()
    return cleaned or None


def _parse_year(value: str | None) -> int | None:
    """Extract a four-digit year from an ISO/date string, or return ``None``."""
    cleaned = _clean(value)
    if not cleaned or len(cleaned) < 4 or not cleaned[:4].isdigit():
        return None
    return int(cleaned[:4])


def _parse_date(value: str | None) -> date | None:
    """Parse an ISO date or timestamp string into a ``date``, or ``None``."""
    cleaned = _clean(value)
    if not cleaned:
        return None
    date_part = cleaned[:10]
    try:
        return date.fromisoformat(date_part)
    except ValueError:
        return None


def _parse_dmy_date(value: str | None) -> date | None:
    """Parse a ``dd-mm-yy`` date string into ``date``, or return ``None``."""
    cleaned = _clean(value)
    if not cleaned:
        return None
    try:
        return datetime.strptime(cleaned, "%d-%m-%y").date()
    except ValueError:
        return None


def _poster_url(item: TenraiAnimeSearchItem) -> str | None:
    """Pick the best available poster URL from ``images.jpg`` or ``images.webp``."""
    images = item.images
    if not images:
        return None
    for variant in (images.jpg, images.webp):
        if variant is None:
            continue
        for candidate in (variant.large_image_url, variant.image_url, variant.small_image_url):
            cleaned = _clean(candidate)
            if cleaned:
                return cleaned
    return None


def _rating(value: float | None) -> float | None:
    """Round a score to one decimal place, or ``None`` when absent."""
    return round(value, 1) if value is not None else None


def _genre_names(genres: list[TenraiNamedResource]) -> list[str]:
    """Return cleaned names for entries that have one."""
    names: list[str] = []
    for g in genres:
        cleaned = _clean(g.name)
        if cleaned:
            names.append(cleaned)
    return names


def _map_media_type(raw_type: str | None) -> AnimeType:
    """Map Tenrai's anime ``type`` field to ``AnimeType.MOVIE``, ``AnimeType.TV`` or ``AnimeType.OVA``."""
    normalized = (_clean(raw_type) or "").lower()
    if normalized == "movie":
        return AnimeType.MOVIE
    elif normalized == "tv":
        return AnimeType.TV
    elif normalized == "ova":
        return AnimeType.OVA
    return None


def _map_status(status: str | None) -> AnimeStatus | None:
    """Translate Tenrai's airing status text into ``MediaStatus``."""
    return _STATUS_MAP.get((_clean(status) or "").lower())


def _pick_title(item: TenraiAnimeSearchItem) -> str | None:
    """Choose the primary display title from Tenrai's title fields."""
    for entry in item.titles:
        if entry.type == "Default":
            cleaned = _clean(entry.title)
            if cleaned:
                return cleaned

    for candidate in (item.title, item.title_english, item.title_japanese):
        cleaned = _clean(candidate)
        if cleaned:
            return cleaned

    for entry in item.titles:
        cleaned = _clean(entry.title)
        if cleaned:
            return cleaned

    return None


def _pick_episode_title(item: TenraiAnimeEpisodeItem) -> str | None:
    """Choose the primary display title from Tenrai's episode title fields."""
    for candidate in (item.title, item.title_romanji, item.title_japanese):
        cleaned = _clean(candidate)
        if cleaned:
            return cleaned
    return None


def _pick_year(item: TenraiAnimeSearchItem) -> int | None:
    """Resolve the release/air year from ``year``, ``aired.from_``, or ``aired.prop``."""
    if item.year is not None:
        return item.year
    from_aired = _parse_year(item.aired.from_ if item.aired else None)
    if from_aired is not None:
        return from_aired
    if item.aired and item.aired.prop and item.aired.prop.from_:
        return item.aired.prop.from_.year
    return None


def _map_search_pagination(pagination: TenraiPagination | None) -> SearchPagination | None:
    """Convert raw ``TenraiPagination`` into ``SearchPagination``."""
    if pagination is None:
        return None

    items = pagination.items
    return SearchPagination(
        current_page=pagination.current_page,
        last_visible_page=pagination.last_visible_page,
        has_next_page=bool(pagination.has_next_page),
        count=items.count if items else None,
        total=items.count if items else None,
        per_page=items.per_page if items else None,
    )


# ---------- Search ----------


def map_search_item(item: TenraiAnimeSearchItem) -> AnimeSearchResult | None:
    """Convert one raw anime search item into a ``AnimeSearchResult``, or ``None``."""
    title = _pick_title(item)
    if not title:
        return None

    english_title = _clean(item.title_english)

    if not english_title:
        english_title = None

    return AnimeSearchResult(
        source=PROVIDER_NAME,
        source_id=str(item.mal_id),
        anime_type=_map_media_type(item.type),
        default_title=title,
        english_title=english_title,
        plot=_clean(item.synopsis),
        year=_pick_year(item),
        poster_url=_poster_url(item),
    )


def map_search_response(response: TenraiAnimeSearchResponse) -> AnimeSearchPage:
    """Convert a ``TenraiAnimeSearchResponse`` into ``AnimeSearchPage`` items."""
    results = [mapped for item in response.data if (mapped := map_search_item(item)) is not None]

    return AnimeSearchPage(pagination=_map_search_pagination(response.pagination), results=results)


# ---------- Anime Episode Details ----------


def _map_anime_episodes_pagination(pagination: TenraiEpisodePagination | None) -> AnimeEpisodePagination:
    """Convert raw ``TenraiEpisodePagination`` into ``AnimeEpisodePagination``."""
    if pagination is None:
        return AnimeEpisodePagination()

    return AnimeEpisodePagination(
        last_visible_page=pagination.last_visible_page,
        has_next_page=bool(pagination.has_next_page),
    )


def map_anime_episodes(raw: TenraiAnimeEpisodeItem) -> AnimeEpisodeItem | None:
    """Convert one raw anime episode search item into a ``AnimeSearchResult``, or ``None``."""

    title = _pick_episode_title(raw)

    if not title:
        return None

    episode_aired_date = _parse_date(raw.aired)

    if episode_aired_date is None:
        return None

    return AnimeEpisodeItem(
        source=PROVIDER_NAME,
        episode_mal_id=int(raw.mal_id),
        title=title,
        alternative_title=_clean(raw.title_romanji),
        aired=str(episode_aired_date),
        is_filler=bool(raw.filler),
        is_recap=bool(raw.recap),
        synopsis=_clean(raw.synopsis),
    )


def map_anime_episodes_response(response: TenraiAnimeEpisodesResponse) -> AnimeEpisodesItemResponse:
    """Convert a ``TenraiAnimeEpisodesResponse`` into ``AnimeEpisodesItemResponse`` items."""

    results = [mapped for item in response.data if (mapped := map_anime_episodes(item)) is not None]

    return AnimeEpisodesItemResponse(
        pagination=_map_anime_episodes_pagination(response.pagination),
        results=results,
    )
