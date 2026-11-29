"""Spatial Nearest-Neighbor Joiner for Weather and Air Quality Stations."""

import math
from typing import Any, Dict, Optional, Tuple

EARTH_RADIUS_KM = 6371.0


class SpatialJoiner:
    """Computes great-circle distances and links sensors to closest weather stations."""

    @staticmethod
    def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """
        Calculate the great-circle distance between two points on Earth in kilometers.

        :param lat1: Latitude of point 1 in decimal degrees.
        :param lon1: Longitude of point 1 in decimal degrees.
        :param lat2: Latitude of point 2 in decimal degrees.
        :param lon2: Longitude of point 2 in decimal degrees.
        :return: Distance in kilometers rounded to 2 decimal places.
        """
        phi1 = math.radians(lat1)
        phi2 = math.radians(lat2)
        delta_phi = math.radians(lat2 - lat1)
        delta_lambda = math.radians(lon2 - lon1)

        a = (
            math.sin(delta_phi / 2.0) ** 2
            + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2.0) ** 2
        )
        c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
        return round(EARTH_RADIUS_KM * c, 2)

    @classmethod
    def find_nearest_station(
        cls,
        target_lat: float,
        target_lon: float,
        candidate_stations: Dict[str, Tuple[float, float]],
        max_distance_km: float = 50.0,
    ) -> Optional[Tuple[str, float]]:
        """
        Find the nearest station from candidate stations within max_distance_km.

        :param target_lat: Target latitude.
        :param target_lon: Target longitude.
        :param candidate_stations: Dict mapping station_id to (lat, lon) tuple.
        :param max_distance_km: Maximum permissible linkage radius.
        :return: Tuple of (nearest_station_id, distance_km) or None if no candidate within radius.
        """
        if not candidate_stations:
            return None

        best_station: Optional[str] = None
        min_distance = float("inf")

        for station_id, (lat, lon) in candidate_stations.items():
            dist = cls.haversine_distance(target_lat, target_lon, lat, lon)
            if dist < min_distance and dist <= max_distance_km:
                min_distance = dist
                best_station = station_id

        if best_station is not None:
            return best_station, min_distance
        return None

    @classmethod
    def build_spatial_crosswalk(
        cls,
        airquality_stations: Dict[str, Tuple[float, float]],
        weather_stations: Dict[str, Tuple[float, float]],
        max_distance_km: float = 50.0,
    ) -> Dict[str, Dict[str, Any]]:
        """
        Build complete spatial crosswalk mapping each air quality station to its nearest weather station.

        :return: Dict mapping aq_station_id to metadata dict with nearest weather station and distance.
        """
        crosswalk: Dict[str, Dict[str, Any]] = {}
        for aq_id, (aq_lat, aq_lon) in airquality_stations.items():
            nearest = cls.find_nearest_station(aq_lat, aq_lon, weather_stations, max_distance_km)
            if nearest:
                w_id, dist_km = nearest
                crosswalk[aq_id] = {
                    "matched_weather_station_id": w_id,
                    "distance_km": dist_km,
                    "aq_latitude": aq_lat,
                    "aq_longitude": aq_lon,
                    "is_spatially_linked": True,
                }
            else:
                crosswalk[aq_id] = {
                    "matched_weather_station_id": None,
                    "distance_km": None,
                    "aq_latitude": aq_lat,
                    "aq_longitude": aq_lon,
                    "is_spatially_linked": False,
                }
        return crosswalk
