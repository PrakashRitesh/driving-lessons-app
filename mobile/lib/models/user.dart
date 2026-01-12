// =============================================================================
// User Model
// =============================================================================
// This file defines the User model for the driving lessons app.
// =============================================================================

import '../config/constants.dart';

/// Represents a user in the application.
///
/// Contains profile information, authentication status, and preferences.
class User {
  /// Unique identifier.
  final String id;

  /// User's full name.
  final String name;

  /// Email address (used for login).
  final String email;

  /// Type of driving license.
  final LicenseType? licenseType;

  /// Current experience level.
  final ExperienceLevel? experienceLevel;

  /// Account creation timestamp.
  final DateTime? createdAt;

  /// Last update timestamp.
  final DateTime? updatedAt;

  const User({
    required this.id,
    required this.name,
    required this.email,
    this.licenseType,
    this.experienceLevel,
    this.createdAt,
    this.updatedAt,
  });

  /// Create a User from JSON data.
  factory User.fromJson(Map<String, dynamic> json) {
    return User(
      id: json['id'] as String,
      name: json['name'] as String,
      email: json['email'] as String,
      licenseType: json['license_type'] != null
          ? LicenseType.fromString(json['license_type'] as String)
          : null,
      experienceLevel: json['experience_level'] != null
          ? ExperienceLevel.fromString(json['experience_level'] as String)
          : null,
      createdAt: json['created_at'] != null
          ? DateTime.parse(json['created_at'] as String)
          : null,
      updatedAt: json['updated_at'] != null
          ? DateTime.parse(json['updated_at'] as String)
          : null,
    );
  }

  /// Convert User to JSON.
  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'name': name,
      'email': email,
      'license_type': licenseType?.value,
      'experience_level': experienceLevel?.value,
      'created_at': createdAt?.toIso8601String(),
      'updated_at': updatedAt?.toIso8601String(),
    };
  }

  /// Create a copy with updated fields.
  User copyWith({
    String? id,
    String? name,
    String? email,
    LicenseType? licenseType,
    ExperienceLevel? experienceLevel,
    DateTime? createdAt,
    DateTime? updatedAt,
  }) {
    return User(
      id: id ?? this.id,
      name: name ?? this.name,
      email: email ?? this.email,
      licenseType: licenseType ?? this.licenseType,
      experienceLevel: experienceLevel ?? this.experienceLevel,
      createdAt: createdAt ?? this.createdAt,
      updatedAt: updatedAt ?? this.updatedAt,
    );
  }

  @override
  String toString() {
    return 'User(id: $id, name: $name, email: $email)';
  }

  @override
  bool operator ==(Object other) {
    if (identical(this, other)) return true;
    return other is User && other.id == id;
  }

  @override
  int get hashCode => id.hashCode;
}
