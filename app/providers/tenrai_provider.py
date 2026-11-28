"""Tenrai adapter: calls the Tenrai v2 API and returns domain models.

This is the only module that knows Tenrai's URLs and parameters. It fetches JSON,
validates it into ``models/raw/tenrai`` shapes, and hands them to ``tenrai_mapper``.

Pipeline position:
    controller -> TenraiProvider (this file) -> HttpClient -> Tenrai
                                           -> tenrai_mapper -> domain models

Errors:
    Everything raised is a ``ProviderError`` subclass. Tenrai reports problems
    with real HTTP status codes, which ``HttpClient`` already translates, so no
    error-text parsing is needed here.
"""

import asyncio
import logging
from collections.abc import Sequence
from enum import Enum
from typing import Any, TypeVar

from pydantic import BaseModel, SecretStr, ValidationError

from app.core.config import Settings
from app.core.http_client import HttpClient
from app.exceptions.errors import ProviderAuthError, ProviderBadResponse, ProviderNotFound
from app.mappers import tenrai_mapper
from app.models.domain.anime import (
    DEFAULT_EPISODE_ORDER_BY,
    DEFAULT_PAGE_SIZE,
    DEFAULT_SEARCH_ORDER_BY,
    DEFAULT_SORT,
    AnimeEpisodesFormattedResponse,
    AnimeEpisodesItemResponse,
    AnimeEpisodesQuery,
    AnimeSearchPage,
    AnimeSearchQuery,
    AnimeSearchResult,
    AnimeType,
)
from app.models.domain.search_result import SearchResult
from app.models.raw.tenrai import TenraiAnimeEpisodesResponse, TenraiAnimeResponse, TenraiAnimeSearchResponse
from app.providers.base import BaseProvider

logger = logging.getLogger(__name__)

T = TypeVar("T", bound=BaseModel)


class TenraiProvider(BaseProvider):
    """Anime provider backed by the Tenrai search endpoint."""

    name = "tenrai"

    def __init__(self, http: HttpClient, settings: Settings) -> None:
        self._http = http
        self._base_url = (settings.tenrai_base_url or "").rstrip("/")

    # ---------- Internals ----------
    async def _fetch(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        query = {k: v for k, v in (params or {}).items() if v is not None}

        if not self._base_url:
            raise ProviderAuthError(self.name, "tenrai_base_url is not configured")

        data = await self._http.get_json(self.name, f"{self._base_url}{path}", params=query)
        if not isinstance(data, dict):
            raise ProviderBadResponse(self.name, "expected a JSON object")
        return data

    # async def _validate(self, model: type[T], data: dict[str, Any], what: str) -> T:
    #     try:
    #         return model.model_validate(data)
    #     except ValidationError as exc:
    #         raise ProviderBadResponse(self.name, f"unexpected {what} payload") from exc
    async def _validate(self, model: type[T], data: dict[str, Any], what: str) -> T:
        try:
            return model.model_validate(data)
        except ValidationError as exc:
            logger.error("Tenrai %s validation failed: %s", what, exc.errors())
            logger.debug("Tenrai %s raw payload: %s", what, data)
            raise ProviderBadResponse(self.name, f"unexpected {what} payload") from exc

    # ---------- Public API ----------

    async def search(
        self,
        title: str,
        *,
        anime_type: AnimeType | None = None,
        type_exclude: Sequence[AnimeType | str] | None = None,
        page: int | None = None,
        limit: int = DEFAULT_PAGE_SIZE,
        order_by: str | None = DEFAULT_SEARCH_ORDER_BY,
        sort: str | None = None,
    ) -> AnimeSearchPage:
        """Fetch anime details for a given title."""

        query = AnimeSearchQuery(
            title=title,
            anime_type=anime_type,
            type_exclude=type_exclude,
            page=page,
            limit=limit,
            order_by=order_by,
            sort=sort,
        )

        data = await self._fetch("/anime", query.to_params())
        raw = await self._validate(TenraiAnimeSearchResponse, data, "search")
        results = tenrai_mapper.map_search_response(raw)

        return results

    async def get_anime_episodes(self, mal_id: int) -> AnimeEpisodesItemResponse:
        """Fetch episodes for a given Tenrai/MAL anime identifier."""
        data = await self._fetch(f"/anime/{mal_id}/episodes")
        raw = await self._validate(TenraiAnimeEpisodesResponse, data, "get_anime_episodes")
        return tenrai_mapper.map_anime_episodes_response(raw)

    async def get_formatted_anime_episodes(
        self,
        mal_id: int,
        page: int,
        filler: bool | None = None,
        recap: bool | None = None,
        order_by: str | None = DEFAULT_EPISODE_ORDER_BY,
        sort: str | None = DEFAULT_SORT,
    ) -> AnimeEpisodesFormattedResponse:
        """Fetch a formatted list of episodes for a given Tenrai/MAL anime identifier."""

        query = AnimeEpisodesQuery(
            page=page,
            filler=filler,
            recap=recap,
            sort=sort,
            order_by=order_by,
        )

        anime_data, episodes_data = await asyncio.gather(
            self._fetch(f"/anime/{mal_id}"),
            self._fetch(f"/anime/{mal_id}/episodes", query.to_params()),
        )

        anime_raw = await self._validate(TenraiAnimeResponse, anime_data, "search")
        episodes_raw = await self._validate(TenraiAnimeEpisodesResponse, episodes_data, "get_formatted_anime_episodes")

        anime_title = tenrai_mapper._pick_title(anime_raw.data)

        if not anime_title:
            raise ProviderBadResponse(self.name, "anime has no usable title")

        return tenrai_mapper.map_anime_episode_names_response(episodes_raw, anime_title)

    async def get_details(self, provider_id: str):
        """Fetch full anime details for a provider-specific identifier."""
        raise NotImplementedError("Tenrai get_details is not implemented yet")
