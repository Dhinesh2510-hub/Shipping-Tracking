import requests
import json
import logging
from ..config import settings
import redis

logger = logging.getLogger(__name__)

# Initialize Redis for caching coordinates
try:
    redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)
except Exception as e:
    logger.error(f"❌ GeocodingService: Failed to connect to Redis: {e}")
    redis_client = None

class GeocodingService:
    def __init__(self):
        self.api_key = settings.GOOGLE_MAPS_API_KEY
        self.base_url = "https://maps.googleapis.com/maps/api/geocode/json"

    def get_coordinates(self, address: str):
        """
        Fetches Lat/Lng for a given address. Uses Redis caching to minimize API calls.
        """
        if not self.api_key:
            logger.warning("⚠️ GeocodingService: GOOGLE_MAPS_API_KEY is not set. Returning None.")
            return None

        cache_key = f"geocode:{address.lower().strip()}"
        
        # 1. Try Cache
        if redis_client:
            try:
                cached_coords = redis_client.get(cache_key)
                if cached_coords:
                    logger.info(f"💾 GeocodingService: Cache Hit for '{address}'")
                    return json.loads(cached_coords)
            except Exception as e:
                logger.warning(f"⚠️ GeocodingService: Redis read error: {e}")

        # 2. Call Google Maps API
        logger.info(f"🌐 GeocodingService: Fetching coordinates for '{address}' from Google Maps API...")
        try:
            params = {
                "address": address,
                "key": self.api_key
            }
            response = requests.get(self.base_url, params=params)
            response.raise_for_status()
            data = response.json()

            if data["status"] == "OK":
                location = data["results"][0]["geometry"]["location"]
                coords = {
                    "lat": location["lat"],
                    "lng": location["lng"],
                    "formatted_address": data["results"][0]["formatted_address"]
                }
                
                # 3. Save to Cache
                if redis_client:
                    try:
                        redis_client.setex(cache_key, 86400 * 30, json.dumps(coords)) # Cache for 30 days
                    except Exception as e:
                        logger.warning(f"⚠️ GeocodingService: Redis write error: {e}")
                
                return coords
            else:
                logger.error(f"❌ GeocodingService: API returned status {data['status']} for '{address}'")
                return None

        except Exception as e:
            logger.error(f"❌ GeocodingService: API request failed: {e}")
            return None

# Singleton instance
geocoder = GeocodingService()
