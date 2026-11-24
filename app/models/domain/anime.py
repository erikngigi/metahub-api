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
DEFAULT_ORDER_BY = "mal_id"
DEFAULT_TYPE_EXCLUDE = "special,ona,music,cm,pv,tv_special"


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

    current_page: int | None = None
    last_visible_page: int | None = None
    has_next_page: bool = False
    count: int | None = None
    total: int | None = None
    per_page: int | None = None


class AnimeSearchQuery(BaseModel):
    """Internal representation of anime search arguments and query params."""

    title: str
    anime_type: AnimeType | None = None
    type_exclude: Sequence[AnimeType | str] | None = None
    page: int | None = None
    limit: int = DEFAULT_PAGE_SIZE
    order_by: str | None = DEFAULT_ORDER_BY
    sort: str | None = None
    extra: dict[str, Any] = Field(default_factory=dict)

    def to_params(self) -> dict[str, Any]:
        """Convert the query fields into HTTP query parameters."""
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


class AnimeSearchResult(BaseModel):
    """Lightweight candidate match from an anime title search."""

    source: str
    source_id: str | int
    default_title: str
    english_title: str | None = None
    anime_type: AnimeType | None = None
    year: int | None = None
    poster_url: str | None = None


class AnimeSearchPage(BaseModel):
    """Paginated search results returned by a search query."""

    pagination: SearchPagination | None = None
    results: list[AnimeSearchResult] = Field(default_factory=list)


class AnimeEpisode(BaseModel):
    """An episode or part belonging to an anime entry."""

    source: str
    episode_id: str | int
    number: int | None = None
    season_number: int | None = None
    title: str | None = None
    air_date: date | None = None
    duration_minutes: int | None = None
    rating: float | None = None
    is_filler: bool | None = None
    is_recap: bool | None = None


class Anime(BaseModel):
    """Full domain model for an anime title (series, movie, OVA, ONA, special, etc.)."""

    # --- Provenance ---
    source: str
    source_id: str | int
    external_ids: dict[str, str | int] = Field(default_factory=dict)

    # --- Titles ---
    title: str
    original_title: str | None = None
    alternative_titles: list[str] = Field(default_factory=list)

    # --- Classification & Schedule ---
    anime_type: AnimeType | None = None
    status: AnimeStatus | None = None
    airing_season: AiringSeason | None = None
    year: int | None = None
    end_year: int | None = None
    start_date: date | None = None
    end_date: date | None = None

    # --- Counts & Runtime ---
    episode_count: int | None = None
    runtime_minutes: int | None = None

    # --- Descriptive Data ---
    plot: str | None = None
    genres: list[str] = Field(default_factory=list)
    studios: list[str] = Field(default_factory=list)
    source_material: str | None = None
    rating: float | None = None
    poster_url: str | None = None
    is_adult: bool | None = None


class AnimeEpisodesResponse(BaseModel):
    """An anime title paired with its known episodes."""

    anime: Anime
    episodes: list[AnimeEpisode] = Field(default_factory=list)
