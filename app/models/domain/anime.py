"""Clean, provider-independent domain models for anime.

Pipeline position:
    models/raw (permissive) -> mapper -> models/domain/anime.py (strict)

Kept separate from ``media.py`` and ``season.py`` so general media/TMDB
models stay focused while anime can represent formats (TV, movie, OVA, ONA,
specials, PVs, etc.) and anime-specific metadata cleanly.
"""

from datetime import date
from enum import Enum

from pydantic import BaseModel, Field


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


class AnimeSearchResult(BaseModel):
    """Lightweight candidate match from an anime title search."""

    source: str
    source_id: str | int
    title: str
    original_title: str | None = None
    anime_type: AnimeType | None = None
    year: int | None = None
    poster_url: str | None = None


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
