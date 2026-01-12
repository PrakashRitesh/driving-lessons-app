# =============================================================================
# Geographic Utilities Module
# =============================================================================
# This module provides geographic calculation functions for route processing,
# distance calculations, and GeoJSON handling. It supports the mapping and
# sensor features of the driving lessons app.
#
# Key Functions:
#   - calculate_distance: Haversine distance between two points
#   - calculate_speed: Speed calculation from distance and time
#   - create_geojson_point: Create GeoJSON point from coordinates
#   - classify_segment: Classify road segment based on speed
#
# Usage:
#   from app.utils.geo_utils import calculate_distance, create_geojson_point
#
#   distance = calculate_distance(lat1, lon1, lat2, lon2)
#   point = create_geojson_point(latitude, longitude)
# =============================================================================

import math
from datetime import datetime
from typing import Dict, List, Optional, Tuple, Any

from app.utils.constants import (
    HIGHWAY_SPEED_THRESHOLD,
    CITY_SPEED_THRESHOLD,
    SegmentType,
)


# =============================================================================
# Constants
# =============================================================================

# Earth's radius in kilometers (mean radius)
EARTH_RADIUS_KM = 6371.0


# =============================================================================
# Distance Calculations
# =============================================================================

def calculate_distance(
    lat1: float,
    lon1: float,
    lat2: float,
    lon2: float
) -> float:
    """
    Calculate the great-circle distance between two points using Haversine formula.

    The Haversine formula determines the shortest distance over the earth's
    surface between two points, accounting for the earth's curvature.

    Args:
        lat1: Latitude of the first point in degrees.
        lon1: Longitude of the first point in degrees.
        lat2: Latitude of the second point in degrees.
        lon2: Longitude of the second point in degrees.

    Returns:
        float: Distance between the points in kilometers.

    Example:
        >>> # Distance between New York and Los Angeles
        >>> calculate_distance(40.7128, -74.0060, 34.0522, -118.2437)
        3935.75  # approximately
    """
    # Convert degrees to radians
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lon = math.radians(lon2 - lon1)

    # Haversine formula
    a = (
        math.sin(delta_lat / 2) ** 2 +
        math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    # Calculate distance
    distance = EARTH_RADIUS_KM * c

    return distance


def calculate_total_distance(points: List[Dict[str, float]]) -> float:
    """
    Calculate total distance of a route from a list of GPS points.

    Args:
        points: List of dictionaries with 'latitude' and 'longitude' keys.

    Returns:
        float: Total distance in kilometers.

    Example:
        >>> points = [
        ...     {"latitude": 40.7128, "longitude": -74.0060},
        ...     {"latitude": 40.7589, "longitude": -73.9851},
        ... ]
        >>> calculate_total_distance(points)
        5.23
    """
    if len(points) < 2:
        return 0.0

    total = 0.0
    for i in range(len(points) - 1):
        total += calculate_distance(
            points[i]["latitude"],
            points[i]["longitude"],
            points[i + 1]["latitude"],
            points[i + 1]["longitude"]
        )

    return round(total, 2)


# =============================================================================
# Speed Calculations
# =============================================================================

def calculate_speed(
    distance_km: float,
    time_seconds: float
) -> float:
    """
    Calculate speed in km/h from distance and time.

    Args:
        distance_km: Distance traveled in kilometers.
        time_seconds: Time taken in seconds.

    Returns:
        float: Speed in kilometers per hour.

    Example:
        >>> calculate_speed(0.5, 60)  # 0.5 km in 60 seconds
        30.0  # km/h
    """
    if time_seconds <= 0:
        return 0.0

    # Convert to hours and calculate speed
    time_hours = time_seconds / 3600
    speed = distance_km / time_hours

    return round(speed, 2)


def calculate_speed_between_points(
    point1: Dict[str, Any],
    point2: Dict[str, Any]
) -> float:
    """
    Calculate speed between two GPS points with timestamps.

    Args:
        point1: First point with 'latitude', 'longitude', and 'timestamp'.
        point2: Second point with 'latitude', 'longitude', and 'timestamp'.

    Returns:
        float: Speed in km/h between the two points.

    Note:
        Timestamps should be datetime objects or ISO format strings.
    """
    # Calculate distance
    distance = calculate_distance(
        point1["latitude"],
        point1["longitude"],
        point2["latitude"],
        point2["longitude"]
    )

    # Calculate time difference
    ts1 = point1["timestamp"]
    ts2 = point2["timestamp"]

    if isinstance(ts1, str):
        ts1 = datetime.fromisoformat(ts1.replace("Z", "+00:00"))
    if isinstance(ts2, str):
        ts2 = datetime.fromisoformat(ts2.replace("Z", "+00:00"))

    time_diff = abs((ts2 - ts1).total_seconds())

    return calculate_speed(distance, time_diff)


def calculate_route_statistics(points: List[Dict[str, Any]]) -> Dict[str, float]:
    """
    Calculate comprehensive statistics for a route.

    Args:
        points: List of GPS points with 'latitude', 'longitude', 'timestamp',
               and optionally 'speed_kmh'.

    Returns:
        Dictionary containing:
        - total_distance_km: Total route distance
        - avg_speed_kmh: Average speed
        - max_speed_kmh: Maximum recorded speed
        - median_speed_kmh: Median speed
        - duration_minutes: Total duration

    Example:
        >>> stats = calculate_route_statistics(route_points)
        >>> stats
        {
            "total_distance_km": 15.5,
            "avg_speed_kmh": 45.2,
            "max_speed_kmh": 80.0,
            "median_speed_kmh": 42.0,
            "duration_minutes": 25.3
        }
    """
    if not points:
        return {
            "total_distance_km": 0.0,
            "avg_speed_kmh": 0.0,
            "max_speed_kmh": 0.0,
            "median_speed_kmh": 0.0,
            "duration_minutes": 0.0
        }

    # Calculate total distance
    total_distance = calculate_total_distance(points)

    # Extract speeds (use recorded speed or calculate from consecutive points)
    speeds = []
    for i, point in enumerate(points):
        if "speed_kmh" in point and point["speed_kmh"] is not None:
            speeds.append(point["speed_kmh"])
        elif i > 0:
            speed = calculate_speed_between_points(points[i - 1], point)
            speeds.append(speed)

    # Calculate speed statistics
    if speeds:
        avg_speed = sum(speeds) / len(speeds)
        max_speed = max(speeds)
        sorted_speeds = sorted(speeds)
        median_idx = len(sorted_speeds) // 2
        median_speed = (
            sorted_speeds[median_idx]
            if len(sorted_speeds) % 2 == 1
            else (sorted_speeds[median_idx - 1] + sorted_speeds[median_idx]) / 2
        )
    else:
        avg_speed = max_speed = median_speed = 0.0

    # Calculate duration
    if len(points) >= 2:
        ts_start = points[0]["timestamp"]
        ts_end = points[-1]["timestamp"]

        if isinstance(ts_start, str):
            ts_start = datetime.fromisoformat(ts_start.replace("Z", "+00:00"))
        if isinstance(ts_end, str):
            ts_end = datetime.fromisoformat(ts_end.replace("Z", "+00:00"))

        duration_minutes = abs((ts_end - ts_start).total_seconds()) / 60
    else:
        duration_minutes = 0.0

    return {
        "total_distance_km": round(total_distance, 2),
        "avg_speed_kmh": round(avg_speed, 2),
        "max_speed_kmh": round(max_speed, 2),
        "median_speed_kmh": round(median_speed, 2),
        "duration_minutes": round(duration_minutes, 2)
    }


# =============================================================================
# Segment Classification
# =============================================================================

def classify_segment(speed_kmh: float) -> SegmentType:
    """
    Classify a road segment based on speed.

    This uses a simple heuristic based on speed thresholds:
    - Highway: Sustained speed > 80 km/h
    - City: Speed < 50 km/h
    - Unknown: Between thresholds

    Args:
        speed_kmh: Speed in kilometers per hour.

    Returns:
        SegmentType: Classification of the road segment.

    Example:
        >>> classify_segment(95.0)
        SegmentType.HIGHWAY
        >>> classify_segment(35.0)
        SegmentType.CITY
    """
    if speed_kmh >= HIGHWAY_SPEED_THRESHOLD:
        return SegmentType.HIGHWAY
    elif speed_kmh <= CITY_SPEED_THRESHOLD:
        return SegmentType.CITY
    else:
        return SegmentType.UNKNOWN


def classify_route_segments(
    points: List[Dict[str, Any]]
) -> Dict[str, Dict[str, Any]]:
    """
    Classify all segments of a route and provide statistics.

    Args:
        points: List of GPS points with 'latitude', 'longitude', and 'speed_kmh'.

    Returns:
        Dictionary with segment type statistics:
        - highway: {count, percentage, avg_speed, total_distance}
        - city: {count, percentage, avg_speed, total_distance}
        - unknown: {count, percentage, avg_speed, total_distance}
    """
    segments = {
        SegmentType.HIGHWAY: {"points": [], "speeds": [], "distances": []},
        SegmentType.CITY: {"points": [], "speeds": [], "distances": []},
        SegmentType.UNKNOWN: {"points": [], "speeds": [], "distances": []},
    }

    for i, point in enumerate(points):
        speed = point.get("speed_kmh", 0)
        segment_type = classify_segment(speed)
        segments[segment_type]["points"].append(point)
        segments[segment_type]["speeds"].append(speed)

        if i > 0:
            dist = calculate_distance(
                points[i - 1]["latitude"],
                points[i - 1]["longitude"],
                point["latitude"],
                point["longitude"]
            )
            segments[segment_type]["distances"].append(dist)

    total_points = len(points)
    result = {}

    for seg_type in SegmentType:
        data = segments[seg_type]
        count = len(data["points"])
        result[seg_type.value] = {
            "count": count,
            "percentage": round((count / total_points * 100) if total_points > 0 else 0, 1),
            "avg_speed": round(sum(data["speeds"]) / count if count > 0 else 0, 2),
            "total_distance_km": round(sum(data["distances"]), 2)
        }

    return result


# =============================================================================
# GeoJSON Helpers
# =============================================================================

def create_geojson_point(
    latitude: float,
    longitude: float,
    properties: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Create a GeoJSON Point feature.

    Args:
        latitude: Latitude in degrees (-90 to 90).
        longitude: Longitude in degrees (-180 to 180).
        properties: Optional properties to attach to the feature.

    Returns:
        GeoJSON Point feature dictionary.

    Example:
        >>> create_geojson_point(40.7128, -74.0060, {"name": "New York"})
        {
            "type": "Feature",
            "geometry": {
                "type": "Point",
                "coordinates": [-74.0060, 40.7128]
            },
            "properties": {"name": "New York"}
        }

    Note:
        GeoJSON uses [longitude, latitude] order (opposite of common usage).
    """
    return {
        "type": "Feature",
        "geometry": {
            "type": "Point",
            "coordinates": [longitude, latitude]  # GeoJSON is [lon, lat]
        },
        "properties": properties or {}
    }


def create_geojson_linestring(
    points: List[Tuple[float, float]],
    properties: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Create a GeoJSON LineString feature for a route.

    Args:
        points: List of (latitude, longitude) tuples.
        properties: Optional properties to attach to the feature.

    Returns:
        GeoJSON LineString feature dictionary.

    Example:
        >>> points = [(40.7128, -74.0060), (40.7589, -73.9851)]
        >>> create_geojson_linestring(points)
        {
            "type": "Feature",
            "geometry": {
                "type": "LineString",
                "coordinates": [[-74.0060, 40.7128], [-73.9851, 40.7589]]
            },
            "properties": {}
        }
    """
    # Convert to GeoJSON coordinate order [lon, lat]
    coordinates = [[lon, lat] for lat, lon in points]

    return {
        "type": "Feature",
        "geometry": {
            "type": "LineString",
            "coordinates": coordinates
        },
        "properties": properties or {}
    }


def parse_geojson_point(geojson: Dict[str, Any]) -> Tuple[float, float]:
    """
    Extract latitude and longitude from a GeoJSON Point.

    Args:
        geojson: GeoJSON Point feature or geometry.

    Returns:
        Tuple of (latitude, longitude).

    Raises:
        ValueError: If the GeoJSON is not a valid Point.
    """
    if geojson.get("type") == "Feature":
        geometry = geojson.get("geometry", {})
    else:
        geometry = geojson

    if geometry.get("type") != "Point":
        raise ValueError("Expected GeoJSON Point geometry")

    coordinates = geometry.get("coordinates", [])
    if len(coordinates) < 2:
        raise ValueError("Invalid coordinates in GeoJSON Point")

    # GeoJSON is [lon, lat], we return (lat, lon)
    return (coordinates[1], coordinates[0])
