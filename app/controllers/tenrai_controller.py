"""All Tenrai endpoints: search, anime details and anime episodes, in one router."""

from typing import Annotated

from fastapi import APIRouter, Depends, Path

from app.api.deps import AnimeSearchParams, get_anime_search_params, make_provider_getter
from app.models.domain.anime import AnimeSearchPage, AnimeSearchResult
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
