// =============================================================================
// Application Constants
// =============================================================================
// This file contains all application-wide constants including API
// configuration, default values, and enumerations.
// =============================================================================

/// API configuration constants.
class ApiConstants {
  // Private constructor to prevent instantiation
  ApiConstants._();

  /// Base URL for the API server.
  /// Change this to your production URL when deploying.
  /// Use 'http://10.0.2.2:8000' for Android emulator
  /// Use 'http://localhost:8000' for iOS simulator
  /// Use 'http://YOUR_IP:8000' for physical device
  static const String baseUrl = 'http://localhost:8000';

  /// API prefix for all endpoints.
  static const String apiPrefix = '/api';

  /// Full API base URL.
  static String get apiBaseUrl => '$baseUrl$apiPrefix';

  /// Connection timeout in milliseconds.
  static const int connectTimeout = 30000;

  /// Receive timeout in milliseconds.
  static const int receiveTimeout = 30000;
}

/// Storage keys for local data.
class StorageKeys {
  StorageKeys._();

  /// Key for storing the JWT access token.
  static const String accessToken = 'access_token';

  /// Key for storing user data.
  static const String userData = 'user_data';

  /// Key for storing app settings.
  static const String settings = 'app_settings';

  /// Key for storing cached lessons.
  static const String cachedLessons = 'cached_lessons';
}

/// GPS tracking configuration.
class GpsConfig {
  GpsConfig._();

  /// Minimum interval between GPS updates in seconds.
  static const int updateIntervalSeconds = 2;

  /// Minimum distance change to trigger update in meters.
  static const double minDistanceMeters = 5.0;

  /// Maximum age of a GPS reading to be considered valid.
  static const int maxAgeSeconds = 10;

  /// Batch size for uploading route points.
  static const int uploadBatchSize = 50;
}

/// Speed thresholds for segment classification (km/h).
class SpeedThresholds {
  SpeedThresholds._();

  /// Speed above which is considered highway.
  static const double highway = 80.0;

  /// Speed below which is considered city driving.
  static const double city = 50.0;
}

/// Mistake severity levels.
enum SeverityLevel {
  minor(1, 'Minor'),
  moderate(2, 'Moderate'),
  significant(3, 'Significant'),
  major(4, 'Major'),
  critical(5, 'Critical');

  const SeverityLevel(this.value, this.label);

  final int value;
  final String label;

  /// Get color for severity level.
  String get colorHex {
    switch (this) {
      case SeverityLevel.minor:
        return '#4CAF50'; // Green
      case SeverityLevel.moderate:
        return '#8BC34A'; // Light Green
      case SeverityLevel.significant:
        return '#FFC107'; // Amber
      case SeverityLevel.major:
        return '#FF9800'; // Orange
      case SeverityLevel.critical:
        return '#F44336'; // Red
    }
  }
}

/// License types.
enum LicenseType {
  manual('manual', 'Manual'),
  automatic('automatic', 'Automatic');

  const LicenseType(this.value, this.label);

  final String value;
  final String label;

  static LicenseType fromString(String value) {
    return LicenseType.values.firstWhere(
      (e) => e.value == value,
      orElse: () => LicenseType.automatic,
    );
  }
}

/// Experience levels.
enum ExperienceLevel {
  beginner('beginner', 'Beginner'),
  intermediate('intermediate', 'Intermediate'),
  advanced('advanced', 'Advanced');

  const ExperienceLevel(this.value, this.label);

  final String value;
  final String label;

  static ExperienceLevel fromString(String value) {
    return ExperienceLevel.values.firstWhere(
      (e) => e.value == value,
      orElse: () => ExperienceLevel.beginner,
    );
  }
}

/// Road segment types.
enum SegmentType {
  highway('highway', 'Highway'),
  city('city', 'City'),
  unknown('unknown', 'Unknown');

  const SegmentType(this.value, this.label);

  final String value;
  final String label;

  static SegmentType fromString(String value) {
    return SegmentType.values.firstWhere(
      (e) => e.value == value,
      orElse: () => SegmentType.unknown,
    );
  }

  /// Classify segment type based on speed.
  static SegmentType fromSpeed(double speedKmh) {
    if (speedKmh >= SpeedThresholds.highway) {
      return SegmentType.highway;
    } else if (speedKmh <= SpeedThresholds.city) {
      return SegmentType.city;
    }
    return SegmentType.unknown;
  }
}

/// Common lesson tags.
class LessonTags {
  LessonTags._();

  static const List<String> predefined = [
    'highway',
    'city',
    'night',
    'rain',
    'parking',
    'morning',
    'evening',
    'rush_hour',
    'weekend',
  ];
}
