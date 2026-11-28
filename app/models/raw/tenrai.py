"""Permissive raw Pydantic models for Tenrai anime search responses.

Mirrors the approach in ``models/raw/tmdb.py``: unknown fields are ignored and
fields are mostly optional so partial or varying payloads do not fail raw
parsing; strictness is applied later in ``tenrai_mapper``.
"""

from pydantic import BaseModel, ConfigDict, Field


class TenraiModel(BaseModel):
    """Base model for Tenrai raw payloads; ignores undeclared fields."""

    model_config = ConfigDict(extra="ignore")


class TenraiPaginationItems(TenraiModel):
    """Item count metadata inside a Tenrai pagination object."""

    count: int | None = None
    total: int | None = None
    per_page: int | None = None


class TenraiPagination(TenraiModel):
    """Pagination metadata returned by search endpoints."""

    last_visible_page: int | None = None
    has_next_page: bool | None = None
    current_page: int | None = None
    items: TenraiPaginationItems | None = None


class TenraiImageSet(TenraiModel):
    """Image URL variants for a single format (e.g. ``jpg`` or ``webp``)."""

    image_url: str | None = None
    small_image_url: str | None = None
    large_image_url: str | None = None


class TenraiImages(TenraiModel):
    """Container for ``jpg`` and ``webp`` image sets."""

    jpg: TenraiImageSet | None = None
    webp: TenraiImageSet | None = None


class TenraiTitleEntry(TenraiModel):
    """Localized or alternate title entry in ``titles``."""

    type: str | None = None
    title: str | None = None


class TenraiDateProp(TenraiModel):
    """Day/month/year breakdown for an aired boundary."""

    day: int | None = None
    month: int | None = None
    year: int | None = None


class TenraiAiredPropRange(TenraiModel):
    """``from`` and ``to`` date breakdowns inside ``aired.prop``."""

    from_: TenraiDateProp | None = Field(default=None, alias="from")
    to: TenraiDateProp | None = None


class TenraiAired(TenraiModel):
    """Air date range and formatted string for an anime entry."""

    from_: str | None = Field(default=None, alias="from")
    to: str | None = None
    prop: TenraiAiredPropRange | None = None
    string: str | None = None


class TenraiNamedResource(TenraiModel):
    """Reference object used for genres, studios, producers, licensors, etc."""

    mal_id: int | None = None
    type: str | None = None
    name: str | None = None
    url: str | None = None


class TenraiAnimeSearchItem(TenraiModel):
    """One anime record from ``data`` in the Tenrai search response."""

    mal_id: int
    url: str | None = None
    images: TenraiImages | None = None
    approved: bool | None = None
    titles: list[TenraiTitleEntry] = Field(default_factory=list)
    title: str | None = None
    title_english: str | None = None
    title_japanese: str | None = None
    title_synonyms: list[str] = Field(default_factory=list)
    type: str | None = None
    source: str | None = None
    episodes: int | None = None
    status: str | None = None
    airing: bool | None = None
    aired: TenraiAired | None = None
    duration: str | None = None
    rating: str | None = None
    score: float | None = None
    scored_by: int | None = None
    rank: int | None = None
    popularity: int | None = None
    members: int | None = None
    favorites: int | None = None
    synopsis: str | None = None
    background: str | None = None
    season: str | None = None
    year: int | None = None
    genres: list[TenraiNamedResource] = Field(default_factory=list)
    explicit_genres: list[TenraiNamedResource] = Field(default_factory=list)
    themes: list[TenraiNamedResource] = Field(default_factory=list)
    demographics: list[TenraiNamedResource] = Field(default_factory=list)
    studios: list[TenraiNamedResource] = Field(default_factory=list)
    producers: list[TenraiNamedResource] = Field(default_factory=list)
    licensors: list[TenraiNamedResource] = Field(default_factory=list)


class TenraiAnimeSearchResponse(TenraiModel):
    """Top-level response envelope for Tenrai anime search."""

    pagination: TenraiPagination | None = None
    data: list[TenraiAnimeSearchItem] = Field(default_factory=list)


class TenraiAnimeResponse(TenraiModel):
    """Top-level response envelope for a single Tenrai anime (data is one object)."""

    data: TenraiAnimeSearchItem


class TenraiEpisodePagination(BaseModel):
    """Pagination metadata returned by Tenrai episode search endpoints."""

    model_config = ConfigDict(extra="ignore")

    last_visible_page: int | None = None
    has_next_page: bool | None = None


class TenraiAnimeEpisodeItem(BaseModel):
    """One episode record from ``data`` in a Tenrai episode search response."""

    model_config = ConfigDict(extra="ignore")

    mal_id: int
    url: str | None = None
    title: str | None = None
    title_japanese: str | None = None
    title_romanji: str | None = None
    duration: int | None = None
    aired: str | None = None
    score: float | None = None
    filler: bool | None = None
    recap: bool | None = None
    synopsis: str | None = None
    replies: int | None = None
    forum_url: str | None = None


class TenraiAnimeEpisodesResponse(BaseModel):
    """Top-level response envelope for Tenrai anime episode search."""

    model_config = ConfigDict(extra="ignore")

    pagination: TenraiEpisodePagination | None = None
    data: list[TenraiAnimeEpisodeItem] = Field(default_factory=list)
