"""Weather module service.

If OPENWEATHER_API_KEY is configured, live current + forecast data is fetched and
cached; otherwise the module transparently falls back to WeatherCache rows seeded by
scripts/seed_db.py so the Weather page and the Context Engine always have something
to work with. This is the "scaffolded" module pattern used across
Weather/Market/Schemes/Livestock: real DB-backed API, seeded data by default, one
env var away from a live integration.
"""
import logging
from datetime import datetime, timedelta

import httpx
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.weather_cache import WeatherCache

logger = logging.getLogger(__name__)

CACHE_TTL = timedelta(hours=3)


def _fetch_live_weather(location_key: str, lat: float | None, lon: float | None) -> dict | None:
    if not settings.OPENWEATHER_API_KEY or lat is None or lon is None:
        return None
    try:
        with httpx.Client(timeout=8.0) as client:
            current_resp = client.get(
                "https://api.openweathermap.org/data/2.5/weather",
                params={"lat": lat, "lon": lon, "appid": settings.OPENWEATHER_API_KEY, "units": "metric"},
            )
            forecast_resp = client.get(
                "https://api.openweathermap.org/data/2.5/forecast",
                params={"lat": lat, "lon": lon, "appid": settings.OPENWEATHER_API_KEY, "units": "metric"},
            )
        current_resp.raise_for_status()
        forecast_resp.raise_for_status()
        current_json = current_resp.json()
        forecast_json = forecast_resp.json()

        current = {
            "temp_c": current_json["main"]["temp"],
            "humidity_pct": current_json["main"]["humidity"],
            "condition": current_json["weather"][0]["description"],
            "wind_kmh": round(current_json["wind"]["speed"] * 3.6, 1),
            "rainfall_mm": current_json.get("rain", {}).get("1h", 0),
        }
        # Collapse 3-hourly forecast entries into a daily summary (first entry per day)
        forecast: list[dict] = []
        seen_days = set()
        for entry in forecast_json.get("list", []):
            day = entry["dt_txt"].split(" ")[0]
            if day in seen_days:
                continue
            seen_days.add(day)
            forecast.append({
                "date": day,
                "temp_c": entry["main"]["temp"],
                "condition": entry["weather"][0]["description"],
                "rain_probability_pct": round(entry.get("pop", 0) * 100),
            })
        return {"current": current, "forecast": forecast[:7], "alerts": []}
    except Exception:
        logger.exception("Live weather fetch failed for %s; falling back to cache", location_key)
        return None


def get_weather(db: Session, location_key: str, lat: float | None = None, lon: float | None = None) -> WeatherCache:
    cache = db.query(WeatherCache).filter(WeatherCache.location_key == location_key).first()

    is_stale = cache is None or (datetime.utcnow() - cache.fetched_at) > CACHE_TTL
    if is_stale:
        live = _fetch_live_weather(location_key, lat, lon)
        if live:
            if cache is None:
                cache = WeatherCache(location_key=location_key, latitude=lat, longitude=lon)
                db.add(cache)
            cache.current = live["current"]
            cache.forecast = live["forecast"]
            cache.alerts = live["alerts"]
            cache.fetched_at = datetime.utcnow()
            cache.source = "openweather"
            db.commit()
            db.refresh(cache)

    if cache is None:
        # No live key configured and nothing seeded for this location — return a
        # clearly-labeled synthetic placeholder rather than a hard failure.
        cache = WeatherCache(
            location_key=location_key,
            current={"temp_c": 28, "humidity_pct": 65, "condition": "partly cloudy", "wind_kmh": 10, "rainfall_mm": 0},
            forecast=[],
            alerts=[],
            source="synthetic_placeholder",
        )
        db.add(cache)
        db.commit()
        db.refresh(cache)

    return cache
