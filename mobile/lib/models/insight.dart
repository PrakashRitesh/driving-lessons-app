// =============================================================================
// Insight Model
// =============================================================================
// This file defines models for AI-generated insights and readiness scores.
// =============================================================================

/// Represents an AI-generated insight for a user.
class Insight {
  /// Unique identifier.
  final String id;

  /// User ID this insight is for.
  final String userId;

  /// Analysis period start date.
  final DateTime periodStart;

  /// Analysis period end date.
  final DateTime periodEnd;

  /// Readiness score (0-100).
  final int readinessScore;

  /// Human-readable readiness label.
  final String readinessLabel;

  /// AI-generated summary text.
  final String? summaryText;

  /// List of identified strengths.
  final List<InsightItem> strengths;

  /// List of identified weaknesses.
  final List<InsightItem> weaknesses;

  /// List of practice recommendations.
  final List<Recommendation> recommendations;

  /// Number of lessons analyzed.
  final int lessonCount;

  /// Total mistakes in the period.
  final int totalMistakes;

  /// When the insight was generated.
  final DateTime createdAt;

  const Insight({
    required this.id,
    required this.userId,
    required this.periodStart,
    required this.periodEnd,
    required this.readinessScore,
    required this.readinessLabel,
    this.summaryText,
    this.strengths = const [],
    this.weaknesses = const [],
    this.recommendations = const [],
    this.lessonCount = 0,
    this.totalMistakes = 0,
    required this.createdAt,
  });

  /// Create from JSON.
  factory Insight.fromJson(Map<String, dynamic> json) {
    return Insight(
      id: json['id'] as String,
      userId: json['user_id'] as String,
      periodStart: DateTime.parse(json['period_start'] as String),
      periodEnd: DateTime.parse(json['period_end'] as String),
      readinessScore: json['readiness_score'] as int,
      readinessLabel: json['readiness_label'] as String,
      summaryText: json['summary_text'] as String?,
      strengths: (json['strengths'] as List<dynamic>?)
              ?.map((e) => InsightItem.fromJson(e as Map<String, dynamic>))
              .toList() ??
          [],
      weaknesses: (json['weaknesses'] as List<dynamic>?)
              ?.map((e) => InsightItem.fromJson(e as Map<String, dynamic>))
              .toList() ??
          [],
      recommendations: (json['recommendations'] as List<dynamic>?)
              ?.map((e) => Recommendation.fromJson(e as Map<String, dynamic>))
              .toList() ??
          [],
      lessonCount: json['lesson_count'] as int? ?? 0,
      totalMistakes: json['total_mistakes'] as int? ?? 0,
      createdAt: DateTime.parse(json['created_at'] as String),
    );
  }

  /// Convert to JSON.
  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'user_id': userId,
      'period_start': periodStart.toIso8601String(),
      'period_end': periodEnd.toIso8601String(),
      'readiness_score': readinessScore,
      'readiness_label': readinessLabel,
      'summary_text': summaryText,
      'strengths': strengths.map((e) => e.toJson()).toList(),
      'weaknesses': weaknesses.map((e) => e.toJson()).toList(),
      'recommendations': recommendations.map((e) => e.toJson()).toList(),
      'lesson_count': lessonCount,
      'total_mistakes': totalMistakes,
      'created_at': createdAt.toIso8601String(),
    };
  }

  @override
  String toString() {
    return 'Insight(score: $readinessScore, lessons: $lessonCount)';
  }
}

/// Represents a strength or weakness item.
class InsightItem {
  /// Category/area name.
  final String area;

  /// Explanatory note.
  final String? note;

  /// Count of occurrences (for weaknesses).
  final int? count;

  /// Average severity (for weaknesses).
  final double? avgSeverity;

  const InsightItem({
    required this.area,
    this.note,
    this.count,
    this.avgSeverity,
  });

  /// Create from JSON.
  factory InsightItem.fromJson(Map<String, dynamic> json) {
    return InsightItem(
      area: json['area'] as String? ?? json['category'] as String? ?? 'Unknown',
      note: json['note'] as String?,
      count: json['count'] as int?,
      avgSeverity: json['avg_severity'] != null
          ? (json['avg_severity'] as num).toDouble()
          : null,
    );
  }

  /// Convert to JSON.
  Map<String, dynamic> toJson() {
    return {
      'area': area,
      'note': note,
      'count': count,
      'avg_severity': avgSeverity,
    };
  }
}

/// Represents a practice recommendation.
class Recommendation {
  /// Recommendation text.
  final String text;

  /// Priority level (high/medium/low).
  final String priority;

  /// Related category/area.
  final String? relatedArea;

  const Recommendation({
    required this.text,
    this.priority = 'medium',
    this.relatedArea,
  });

  /// Create from JSON.
  factory Recommendation.fromJson(Map<String, dynamic> json) {
    return Recommendation(
      text: json['text'] as String,
      priority: json['priority'] as String? ?? 'medium',
      relatedArea: json['related_area'] as String?,
    );
  }

  /// Convert to JSON.
  Map<String, dynamic> toJson() {
    return {
      'text': text,
      'priority': priority,
      'related_area': relatedArea,
    };
  }
}

/// Simple readiness score response.
class ReadinessScore {
  /// Current score (0-100).
  final int score;

  /// Human-readable label.
  final String label;

  /// Change from previous calculation.
  final int? changeFromPrevious;

  /// Top weakness area.
  final String? topWeakness;

  /// Top strength area.
  final String? topStrength;

  /// Top priority recommendation.
  final String? recommendation;

  /// Last update timestamp.
  final DateTime? lastUpdated;

  const ReadinessScore({
    required this.score,
    required this.label,
    this.changeFromPrevious,
    this.topWeakness,
    this.topStrength,
    this.recommendation,
    this.lastUpdated,
  });

  /// Create from JSON.
  factory ReadinessScore.fromJson(Map<String, dynamic> json) {
    return ReadinessScore(
      score: json['readiness_score'] as int,
      label: json['readiness_label'] as String,
      changeFromPrevious: json['change_from_previous'] as int?,
      topWeakness: json['top_weakness'] as String?,
      topStrength: json['top_strength'] as String?,
      recommendation: json['recommendation'] as String?,
      lastUpdated: json['last_updated'] != null
          ? DateTime.parse(json['last_updated'] as String)
          : null,
    );
  }

  /// Get trend indicator.
  String get trendIndicator {
    if (changeFromPrevious == null) return '';
    if (changeFromPrevious! > 0) return '↑';
    if (changeFromPrevious! < 0) return '↓';
    return '→';
  }

  /// Check if improving.
  bool get isImproving => changeFromPrevious != null && changeFromPrevious! > 0;

  /// Check if declining.
  bool get isDeclining => changeFromPrevious != null && changeFromPrevious! < 0;
}
