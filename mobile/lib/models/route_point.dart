// =============================================================================
// Route Point Model
// =============================================================================
// This file defines the RoutePoint model for GPS tracking data.
// =============================================================================

import '../config/constants.dart';

/// Represents a GPS point recorded during a lesson.
class RoutePoint {
  /// Unique identifier.
  final String? id;

  /// Lesson this point belongs to.
  final String? lessonId;

  /// Timestamp when recorded.
  final DateTime timestamp;

  /// GPS latitude.
  final double latitude;

  /// GPS longitude.
  final double longitude;

  /// Speed in km/h.
  final double? speedKmh;

  /// Road segment classification.
  final SegmentType segmentType;

  const RoutePoint({
    this.id,
    this.lessonId,
    required this.timestamp,
    required this.latitude,
    required this.longitude,
    this.speedKmh,
    this.segmentType = SegmentType.unknown,
  });

  /// Create from JSON.
  factory RoutePoint.fromJson(Map<String, dynamic> json) {
    return RoutePoint(
      id: json['id'] as String?,
      lessonId: json['lesson_id'] as String?,
      timestamp: DateTime.parse(json['timestamp'] as String),
      latitude: (json['latitude'] as num).toDouble(),
      longitude: (json['longitude'] as num).toDouble(),
      speedKmh: json['speed_kmh'] != null
          ? (json['speed_kmh'] as num).toDouble()
          : null,
      segmentType: json['segment_type'] != null
          ? SegmentType.fromString(json['segment_type'] as String)
          : SegmentType.unknown,
    );
  }

  /// Convert to JSON for API.
  Map<String, dynamic> toJson() {
    return {
      'timestamp': timestamp.toIso8601String(),
      'latitude': latitude,
      'longitude': longitude,
      'speed_kmh': speedKmh,
      'segment_type': segmentType.value,
    };
  }

  /// Create a copy with updated fields.
  RoutePoint copyWith({
    String? id,
    String? lessonId,
    DateTime? timestamp,
    double? latitude,
    double? longitude,
    double? speedKmh,
    SegmentType? segmentType,
  }) {
    return RoutePoint(
      id: id ?? this.id,
      lessonId: lessonId ?? this.lessonId,
      timestamp: timestamp ?? this.timestamp,
      latitude: latitude ?? this.latitude,
      longitude: longitude ?? this.longitude,
      speedKmh: speedKmh ?? this.speedKmh,
      segmentType: segmentType ?? this.segmentType,
    );
  }

  @override
  String toString() {
    return 'RoutePoint(lat: $latitude, lon: $longitude, speed: $speedKmh)';
  }
}

/// Statistics for a route.
class RouteStatistics {
  /// Total distance in km.
  final double totalDistanceKm;

  /// Average speed in km/h.
  final double avgSpeedKmh;

  /// Maximum speed in km/h.
  final double maxSpeedKmh;

  /// Median speed in km/h.
  final double medianSpeedKmh;

  /// Duration in minutes.
  final double durationMinutes;

  /// Number of GPS points.
  final int pointCount;

  /// Breakdown by segment type.
  final Map<String, SegmentStats> segments;

  const RouteStatistics({
    required this.totalDistanceKm,
    required this.avgSpeedKmh,
    required this.maxSpeedKmh,
    required this.medianSpeedKmh,
    required this.durationMinutes,
    required this.pointCount,
    required this.segments,
  });

  /// Create from JSON.
  factory RouteStatistics.fromJson(Map<String, dynamic> json) {
    final segmentsJson = json['segments'] as Map<String, dynamic>? ?? {};
    final segments = segmentsJson.map(
      (key, value) => MapEntry(
        key,
        SegmentStats.fromJson(value as Map<String, dynamic>),
      ),
    );

    return RouteStatistics(
      totalDistanceKm: (json['total_distance_km'] as num).toDouble(),
      avgSpeedKmh: (json['avg_speed_kmh'] as num).toDouble(),
      maxSpeedKmh: (json['max_speed_kmh'] as num).toDouble(),
      medianSpeedKmh: (json['median_speed_kmh'] as num).toDouble(),
      durationMinutes: (json['duration_minutes'] as num).toDouble(),
      pointCount: json['point_count'] as int,
      segments: segments,
    );
  }

  /// Get highway segment stats.
  SegmentStats? get highway => segments['highway'];

  /// Get city segment stats.
  SegmentStats? get city => segments['city'];

  /// Get formatted duration.
  String get formattedDuration {
    final hours = (durationMinutes / 60).floor();
    final minutes = (durationMinutes % 60).round();

    if (hours > 0) {
      return '${hours}h ${minutes}m';
    }
    return '${minutes}m';
  }
}

/// Statistics for a segment type.
class SegmentStats {
  /// Number of points.
  final int count;

  /// Percentage of route.
  final double percentage;

  /// Average speed in segment.
  final double avgSpeed;

  /// Distance covered in segment.
  final double totalDistanceKm;

  const SegmentStats({
    required this.count,
    required this.percentage,
    required this.avgSpeed,
    required this.totalDistanceKm,
  });

  /// Create from JSON.
  factory SegmentStats.fromJson(Map<String, dynamic> json) {
    return SegmentStats(
      count: json['count'] as int,
      percentage: (json['percentage'] as num).toDouble(),
      avgSpeed: (json['avg_speed'] as num).toDouble(),
      totalDistanceKm: (json['total_distance_km'] as num).toDouble(),
    );
  }
}
