"""Abstract base contract for metadata provider adapters."""

from abc import ABC, abstractmethod
from collections.abc import Sequence
from typing import ClassVar

from app.models.domain.anime import (
    AnimeEpisodesFormattedResponse,
    AnimeEpisodesItemResponse,
    AnimeSearchResult,
    AnimeType,
)
from app.models.domain.media import Media, MediaType
from app.models.domain.search_result import SearchResult


class BaseProvider(ABC):
    """Contract every provider adapter implements."""

    name: ClassVar[str]

    @property
    def is_configured(self) -> bool:
        """False when credentials are missing; the registry can skip the provider."""
        return True

    @abstractmethod
    async def search(
        self,
        title: str,
        *,
        year: int | None = None,
        media_type: MediaType | None = None,
    ) -> list[SearchResult]:
        """Search for matching titles from the provider."""

    ...

    @abstractmethod
    async def get_details(self, provider_id: str) -> Media:
        """Fetch full media details for a provider-specific identifier."""

    ...


class BaseAnimeProvider(ABC):
    """Contract for anime-specific provider adapters (such as Tenrai)."""

    name: ClassVar[str]

    @property
    def is_configured(self) -> bool:
        """False when credentials are missing: the registry can skip the provider."""
        return True

    @abstractmethod
    async def search(
        self,
        title: str,
        *,
        anime_type: AnimeType | None = None,
        type_exclude: Sequence[AnimeType] | None = None,
    ) -> AnimeSearchResult:
        """Search anime titles from the provider."""

        ...

    @abstractmethod
    async def get_anime_episodes(self, mal_id: int) -> AnimeEpisodesItemResponse:
        """Fetch episodes for an anime title by it provider/MAL identifier."""

        ...

    @abstractmethod
    async def get_formatted_anime_episodes(self, mal_id: int) -> AnimeEpisodesFormattedResponse:
        """Fetch a formatted list of episodes for an anime title by it provider/MAL identifier."""

        ...
