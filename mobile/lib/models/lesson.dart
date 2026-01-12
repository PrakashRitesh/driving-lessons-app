// =============================================================================
// Lesson Model
// =============================================================================
// This file defines the Lesson model representing a driving lesson session.
// =============================================================================

import 'mistake.dart';

/// Represents a driving lesson session.
///
/// Contains lesson details, timing, location data, and computed statistics.
class Lesson {
  /// Unique identifier.
  final String id;

  /// ID of the user who took this lesson.
  final String userId;

  /// Name of the driving instructor.
  final String? instructorName;

  /// When the lesson started.
  final DateTime startTime;

  /// When the lesson ended (null if still active).
  final DateTime? endTime;

  /// Starting location as GeoJSON.
  final Map<String, dynamic>? startLocation;

  /// Ending location as GeoJSON.
  final Map<String, dynamic>? endLocation;

  /// Notes about the lesson.
  final String? notes;

  /// Tags for categorization.
  final List<String> tags;

  /// Total distance driven in km.
  final double? totalDistanceKm;

  /// Average speed in km/h.
  final double? avgSpeedKmh;

  /// Maximum speed in km/h.
  final double? maxSpeedKmh;

  /// Duration in minutes (computed).
  final double? durationMinutes;

  /// Whether the lesson is still in progress.
  final bool isActive;

  /// Number of mistakes recorded.
  final int mistakeCount;

  /// List of mistakes (when loaded).
  final List<Mistake>? mistakes;

  /// Record creation timestamp.
  final DateTime createdAt;

  const Lesson({
    required this.id,
    required this.userId,
    this.instructorName,
    required this.startTime,
    this.endTime,
    this.startLocation,
    this.endLocation,
    this.notes,
    this.tags = const [],
    this.totalDistanceKm,
    this.avgSpeedKmh,
    this.maxSpeedKmh,
    this.durationMinutes,
    this.isActive = true,
    this.mistakeCount = 0,
    this.mistakes,
    required this.createdAt,
  });

  /// Create a Lesson from JSON data.
  factory Lesson.fromJson(Map<String, dynamic> json) {
    return Lesson(
      id: json['id'] as String,
      userId: json['user_id'] as String,
      instructorName: json['instructor_name'] as String?,
      startTime: DateTime.parse(json['start_time'] as String),
      endTime: json['end_time'] != null
          ? DateTime.parse(json['end_time'] as String)
          : null,
      startLocation: json['start_location'] as Map<String, dynamic>?,
      endLocation: json['end_location'] as Map<String, dynamic>?,
      notes: json['notes'] as String?,
      tags: (json['tags'] as List<dynamic>?)?.cast<String>() ?? [],
      totalDistanceKm: json['total_distance_km'] != null
          ? (json['total_distance_km'] as num).toDouble()
          : null,
      avgSpeedKmh: json['avg_speed_kmh'] != null
          ? (json['avg_speed_kmh'] as num).toDouble()
          : null,
      maxSpeedKmh: json['max_speed_kmh'] != null
          ? (json['max_speed_kmh'] as num).toDouble()
          : null,
      durationMinutes: json['duration_minutes'] != null
          ? (json['duration_minutes'] as num).toDouble()
          : null,
      isActive: json['is_active'] as bool? ?? true,
      mistakeCount: json['mistake_count'] as int? ?? 0,
      mistakes: json['mistakes'] != null
          ? (json['mistakes'] as List)
              .map((m) => Mistake.fromJson(m as Map<String, dynamic>))
              .toList()
          : null,
      createdAt: DateTime.parse(json['created_at'] as String),
    );
  }

  /// Convert Lesson to JSON.
  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'user_id': userId,
      'instructor_name': instructorName,
      'start_time': startTime.toIso8601String(),
      'end_time': endTime?.toIso8601String(),
      'start_location': startLocation,
      'end_location': endLocation,
      'notes': notes,
      'tags': tags,
      'total_distance_km': totalDistanceKm,
      'avg_speed_kmh': avgSpeedKmh,
      'max_speed_kmh': maxSpeedKmh,
      'duration_minutes': durationMinutes,
      'is_active': isActive,
      'mistake_count': mistakeCount,
      'created_at': createdAt.toIso8601String(),
    };
  }

  /// Get formatted duration string.
  String get formattedDuration {
    if (durationMinutes == null) return '-';

    final hours = (durationMinutes! / 60).floor();
    final minutes = (durationMinutes! % 60).round();

    if (hours > 0) {
      return '${hours}h ${minutes}m';
    }
    return '${minutes}m';
  }

  /// Get formatted distance string.
  String get formattedDistance {
    if (totalDistanceKm == null) return '-';
    return '${totalDistanceKm!.toStringAsFixed(1)} km';
  }

  /// Get formatted average speed string.
  String get formattedAvgSpeed {
    if (avgSpeedKmh == null) return '-';
    return '${avgSpeedKmh!.toStringAsFixed(0)} km/h';
  }

  /// Create a copy with updated fields.
  Lesson copyWith({
    String? id,
    String? userId,
    String? instructorName,
    DateTime? startTime,
    DateTime? endTime,
    Map<String, dynamic>? startLocation,
    Map<String, dynamic>? endLocation,
    String? notes,
    List<String>? tags,
    double? totalDistanceKm,
    double? avgSpeedKmh,
    double? maxSpeedKmh,
    double? durationMinutes,
    bool? isActive,
    int? mistakeCount,
    List<Mistake>? mistakes,
    DateTime? createdAt,
  }) {
    return Lesson(
      id: id ?? this.id,
      userId: userId ?? this.userId,
      instructorName: instructorName ?? this.instructorName,
      startTime: startTime ?? this.startTime,
      endTime: endTime ?? this.endTime,
      startLocation: startLocation ?? this.startLocation,
      endLocation: endLocation ?? this.endLocation,
      notes: notes ?? this.notes,
      tags: tags ?? this.tags,
      totalDistanceKm: totalDistanceKm ?? this.totalDistanceKm,
      avgSpeedKmh: avgSpeedKmh ?? this.avgSpeedKmh,
      maxSpeedKmh: maxSpeedKmh ?? this.maxSpeedKmh,
      durationMinutes: durationMinutes ?? this.durationMinutes,
      isActive: isActive ?? this.isActive,
      mistakeCount: mistakeCount ?? this.mistakeCount,
      mistakes: mistakes ?? this.mistakes,
      createdAt: createdAt ?? this.createdAt,
    );
  }

  @override
  String toString() {
    return 'Lesson(id: $id, startTime: $startTime, isActive: $isActive)';
  }
}
