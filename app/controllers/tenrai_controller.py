"""All Tenrai endpoints: search, anime details and anime episodes, in one router."""

from typing import Annotated

from fastapi import APIRouter, Depends, Path

from app.api.deps import (
    AnimeEpisodesParams,
    AnimeSearchParams,
    get_anime_episodes_params,
    get_anime_search_params,
    make_provider_getter,
)
from app.models.domain.anime import (
    DEFAULT_EPISODE_ORDER_BY,
    DEFAULT_SORT,
    AnimeEpisodesFormattedResponse,
    AnimeEpisodesItemResponse,
    AnimeSearchPage,
)
from app.providers.base import BaseAnimeProvider

router = APIRouter(prefix="/tenrai", tags=["Tenrai"])

get_anime_provider = make_provider_getter("tenrai")


@router.get("/search", response_model=AnimeSearchPage)
async def search_anime(
    params: AnimeSearchParams = Depends(get_anime_search_params),
    provider: BaseAnimeProvider = Depends(get_anime_provider),
) -> AnimeSearchPage:
    """Search anime title via the configured anime provider."""
    return await provider.search(params.title, anime_type=params.anime_type, type_exclude=params.type_exclude)


@router.get("/{mal_id}/episodes", response_model=AnimeEpisodesItemResponse)
async def get_anime_episodes(
    mal_id: int,
    provider: BaseAnimeProvider = Depends(get_anime_provider),
) -> AnimeEpisodesItemResponse:
    """Fetch episodes for a specific anime ID via the configured anime provider."""
    return await provider.get_anime_episodes(mal_id=mal_id)


@router.get("/{mal_id}/formatted_episodes", response_model=AnimeEpisodesFormattedResponse)
async def get_formatted_anime_episodes(
    mal_id: int,
    params: AnimeEpisodesParams = Depends(get_anime_episodes_params),
    provider: BaseAnimeProvider = Depends(get_anime_provider),
) -> AnimeEpisodesFormattedResponse:
    """Fetch formatted episodes for a specific anime ID via the configued anime provider."""

    return await provider.get_formatted_anime_episodes(
        mal_id,
        page=params.page,
        filler=params.filler,
        recap=params.recap,
        order_by=params.order_by,
        sort=params.sort,
    )
