// =============================================================================
// Mistake Model
// =============================================================================
// This file defines models for driving mistakes and categories.
// =============================================================================

/// Represents a mistake category.
class MistakeCategory {
  /// Unique identifier.
  final int id;

  /// Category slug (snake_case).
  final String name;

  /// Human-readable display name.
  final String displayName;

  /// Description of the mistake type.
  final String? description;

  /// Whether only applicable to manual transmission.
  final bool isManualOnly;

  /// Default severity level (1-5).
  final int defaultSeverity;

  /// Whether the category is active.
  final bool isActive;

  const MistakeCategory({
    required this.id,
    required this.name,
    required this.displayName,
    this.description,
    this.isManualOnly = false,
    this.defaultSeverity = 3,
    this.isActive = true,
  });

  /// Create from JSON.
  factory MistakeCategory.fromJson(Map<String, dynamic> json) {
    return MistakeCategory(
      id: json['id'] as int,
      name: json['name'] as String,
      displayName: json['display_name'] as String,
      description: json['description'] as String?,
      isManualOnly: json['is_manual_only'] as bool? ?? false,
      defaultSeverity: json['default_severity'] as int? ?? 3,
      isActive: json['is_active'] as bool? ?? true,
    );
  }

  /// Convert to JSON.
  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'name': name,
      'display_name': displayName,
      'description': description,
      'is_manual_only': isManualOnly,
      'default_severity': defaultSeverity,
      'is_active': isActive,
    };
  }

  @override
  String toString() => displayName;
}

/// Represents a driving mistake recorded during a lesson.
class Mistake {
  /// Unique identifier.
  final String id;

  /// ID of the lesson this mistake belongs to.
  final String lessonId;

  /// Category ID.
  final int categoryId;

  /// Full category details (when loaded).
  final MistakeCategory? category;

  /// Description of what happened.
  final String? description;

  /// Severity level (1-5).
  final int severity;

  /// When the mistake occurred.
  final DateTime? timestamp;

  /// Location as GeoJSON point.
  final Map<String, dynamic>? location;

  /// Record creation timestamp.
  final DateTime createdAt;

  const Mistake({
    required this.id,
    required this.lessonId,
    required this.categoryId,
    this.category,
    this.description,
    this.severity = 3,
    this.timestamp,
    this.location,
    required this.createdAt,
  });

  /// Create from JSON.
  factory Mistake.fromJson(Map<String, dynamic> json) {
    return Mistake(
      id: json['id'] as String,
      lessonId: json['lesson_id'] as String,
      categoryId: json['category_id'] as int,
      category: json['category'] != null
          ? MistakeCategory.fromJson(json['category'] as Map<String, dynamic>)
          : null,
      description: json['description'] as String?,
      severity: json['severity'] as int? ?? 3,
      timestamp: json['timestamp'] != null
          ? DateTime.parse(json['timestamp'] as String)
          : null,
      location: json['location'] as Map<String, dynamic>?,
      createdAt: DateTime.parse(json['created_at'] as String),
    );
  }

  /// Convert to JSON.
  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'lesson_id': lessonId,
      'category_id': categoryId,
      'description': description,
      'severity': severity,
      'timestamp': timestamp?.toIso8601String(),
      'location': location,
      'created_at': createdAt.toIso8601String(),
    };
  }

  /// Get the display name of the category.
  String get categoryName => category?.displayName ?? 'Unknown';

  /// Get severity label.
  String get severityLabel {
    switch (severity) {
      case 1:
        return 'Minor';
      case 2:
        return 'Moderate';
      case 3:
        return 'Significant';
      case 4:
        return 'Major';
      case 5:
        return 'Critical';
      default:
        return 'Unknown';
    }
  }

  /// Create a copy with updated fields.
  Mistake copyWith({
    String? id,
    String? lessonId,
    int? categoryId,
    MistakeCategory? category,
    String? description,
    int? severity,
    DateTime? timestamp,
    Map<String, dynamic>? location,
    DateTime? createdAt,
  }) {
    return Mistake(
      id: id ?? this.id,
      lessonId: lessonId ?? this.lessonId,
      categoryId: categoryId ?? this.categoryId,
      category: category ?? this.category,
      description: description ?? this.description,
      severity: severity ?? this.severity,
      timestamp: timestamp ?? this.timestamp,
      location: location ?? this.location,
      createdAt: createdAt ?? this.createdAt,
    );
  }

  @override
  String toString() {
    return 'Mistake(id: $id, category: $categoryName, severity: $severity)';
  }
}
