import requests
from django.conf import settings
from django.core.cache import cache
from requests.exceptions import RequestException

CACHE_KEY_PREFIX = "artic_artwork_valid"


class ArtInstituteService:
    BASE_URL = "https://api.artic.edu/api/v1/artworks"

    @classmethod
    def _cache_timeout(cls) -> int:
        return getattr(settings, "ARTIC_API_CACHE_TIMEOUT", 3600)

    @classmethod
    def validate_place_exists(cls, external_id: str) -> bool:
        """
        Checks if a place (artwork) exists in the external API.
        Results are cached to reduce calls to the Art Institute API.
        """
        cache_key = f"{CACHE_KEY_PREFIX}:{external_id}"
        cached = cache.get(cache_key)
        if cached is not None:
            return cached

        exists = cls._fetch_place_exists(external_id)
        cache.set(cache_key, exists, cls._cache_timeout())
        return exists

    @classmethod
    def _fetch_place_exists(cls, external_id: str) -> bool:
        try:
            response = requests.get(f"{cls.BASE_URL}/{external_id}", timeout=5)
            return response.status_code == 200
        except RequestException:
            return False
