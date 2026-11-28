"""Clean, provider-independent domain models for anime.

Pipeline position:
    models/raw (permissive) -> mapper -> models/domain/anime.py (strict)

Kept separate from ``media.py`` and ``season.py`` so general media/TMDB
models stay focused while anime can represent formats (TV, movie, OVA, ONA,
specials, PVs, etc.) and anime-specific metadata cleanly.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field

DEFAULT_PAGE_SIZE = 100
DEFAULT_SORT = "asc"
DEFAULT_SEARCH_ORDER_BY = "mal_id"
DEFAULT_TYPE_EXCLUDE = "special,ona,music,cm,pv,tv_special"
DEFAULT_EPISODE_ORDER_BY = "mal_id"


class AnimeType(str, Enum):
    """Release/format classification for an anime entry."""

    TV = "tv"
    MOVIE = "movie"
    OVA = "ova"
    SPECIAL = "special"
    ONA = "ona"
    MUSIC = "music"
    CM = "cm"
    PV = "pv"
    TV_SPECIAL = "tv_special"


class AnimeStatus(str, Enum):
    """Airing or release status of an anime entry."""

    UPCOMING = "upcoming"
    ONGOING = "ongoing"
    FINISHED = "finished"
    CANCELLED = "cancelled"


class AiringSeason(str, Enum):
    """Seasonal release window."""

    WINTER = "winter"
    SPRING = "spring"
    SUMMER = "summer"
    FALL = "fall"


class SortDirection(str, Enum):
    """Sort direction for animes."""

    ASC = "asc"
    DESC = "desc"


class SearchPagination(BaseModel):
    """Pagination metadata for an anime search response."""

    last_visible_page: int | None = None
    has_next_page: bool = False
    current_page: int | None = None
    count: int | None = None
    total: int | None = None
    per_page: int | None = None


class AnimeSearchQuery(BaseModel):
    """Query parameters for searching anime titles."""

    title: str
    anime_type: AnimeType | None = None
    type_exclude: Sequence[AnimeType | str] | None = None
    page: int | None = None
    limit: int = DEFAULT_PAGE_SIZE
    order_by: str | None = DEFAULT_SEARCH_ORDER_BY
    sort: str | None = DEFAULT_SORT
    extra: dict[str, Any] = Field(default_factory=dict)

    def to_params(self) -> dict[str, Any]:
        """Serialize query fields into HTTP query parameters."""
        params: dict[str, Any] = {
            "q": self.title,
            "include_adult": "false",
            "type": self.anime_type.value if isinstance(self.anime_type, Enum) else self.anime_type,
            "type_exclude": (
                ",".join(t.value if isinstance(t, Enum) else str(t) for t in self.type_exclude)
                if self.type_exclude is not None
                else DEFAULT_TYPE_EXCLUDE
            ),
            "limit": self.limit,
            **self.extra,
        }
        if self.page is not None:
            params["page"] = self.page
        if self.order_by:
            params["order_by"] = self.order_by
        if self.sort:
            params["sort"] = self.sort
        return params


class AnimeEpisodesQuery(BaseModel):
    """Filter and pagination parameters for fetching anime episodes."""

    filler: bool | None = None
    recap: bool | None = None
    order_by: str | None = DEFAULT_EPISODE_ORDER_BY
    sort: str | None = DEFAULT_SORT
    page: int | None = None

    def to_params(self) -> dict[str, Any]:
        """Serialize active episode filter and pagination parameters."""
        params: dict[str, Any] = {
            "page": self.page,
            "filler": self.filler,
            "recap": self.recap,
            "order_by": self.order_by,
            "sort": self.sort,
        }

        return params


class AnimeSearchResult(BaseModel):
    """Summary anime record returned from a title search."""

    source: str
    source_id: str | int
    default_title: str
    english_title: str | None = None
    anime_type: AnimeType | None = None
    plot: str | None = None
    year: int | None = None
    poster_url: str | None = None


class AnimeSearchPage(BaseModel):
    """Paginated anime search results."""

    pagination: SearchPagination | None = None
    results: list[AnimeSearchResult] = Field(default_factory=list)


class AnimeEpisodePagination(BaseModel):
    """Pagination metadata for an anime episode listing."""

    last_visible_page: int | None = None
    has_next_page: bool = False


class AnimeEpisode(BaseModel):
    """Domain representation of a single anime episode."""

    # --- Provenance ---
    source: str

    # --- Titles ---
    anime_title: str
    episode_title: str
    romanized_title: str | None = None
    episode_mal_id: str | int

    # --- Schedule & Flags ---
    aired: str
    is_filler: bool | None = None
    is_recap: bool | None = None

    # --- Summary ---
    synopsis: str | None = None


class AnimeEpisodesPage(BaseModel):
    """Paginated list of anime episodes."""

    pagination: AnimeEpisodePagination
    results: list[AnimeEpisode] = Field(default_factory=list)
