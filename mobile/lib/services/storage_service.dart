// =============================================================================
// Storage Service
// =============================================================================
// This service handles local data persistence using Flutter Secure Storage
// for sensitive data (tokens) and SharedPreferences for general settings.
// =============================================================================

import 'dart:convert';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../config/constants.dart';

/// Service for managing local storage.
///
/// Provides secure storage for sensitive data like tokens and
/// regular storage for app settings and cached data.
class StorageService {
  // Secure storage for tokens (encrypted)
  late FlutterSecureStorage _secureStorage;

  // Shared preferences for settings
  SharedPreferences? _prefs;

  /// Initialize the storage service.
  ///
  /// Must be called before using any storage methods.
  Future<void> init() async {
    // Initialize secure storage with Android-specific options
    _secureStorage = const FlutterSecureStorage(
      aOptions: AndroidOptions(
        encryptedSharedPreferences: true,
      ),
      iOptions: IOSOptions(
        accessibility: KeychainAccessibility.first_unlock,
      ),
    );

    // Initialize shared preferences
    _prefs = await SharedPreferences.getInstance();
  }

  // ===========================================================================
  // Token Management (Secure Storage)
  // ===========================================================================

  /// Save the access token securely.
  ///
  /// The token is encrypted before storage.
  Future<void> saveToken(String token) async {
    await _secureStorage.write(
      key: StorageKeys.accessToken,
      value: token,
    );
  }

  /// Get the stored access token.
  ///
  /// Returns null if no token is stored.
  Future<String?> getToken() async {
    return await _secureStorage.read(key: StorageKeys.accessToken);
  }

  /// Delete the stored access token.
  Future<void> deleteToken() async {
    await _secureStorage.delete(key: StorageKeys.accessToken);
  }

  /// Check if a token is stored.
  Future<bool> hasToken() async {
    final token = await getToken();
    return token != null && token.isNotEmpty;
  }

  // ===========================================================================
  // User Data (Secure Storage)
  // ===========================================================================

  /// Save user data securely.
  Future<void> saveUserData(Map<String, dynamic> userData) async {
    await _secureStorage.write(
      key: StorageKeys.userData,
      value: jsonEncode(userData),
    );
  }

  /// Get stored user data.
  Future<Map<String, dynamic>?> getUserData() async {
    final data = await _secureStorage.read(key: StorageKeys.userData);
    if (data != null) {
      return jsonDecode(data) as Map<String, dynamic>;
    }
    return null;
  }

  /// Delete stored user data.
  Future<void> deleteUserData() async {
    await _secureStorage.delete(key: StorageKeys.userData);
  }

  // ===========================================================================
  // App Settings (Shared Preferences)
  // ===========================================================================

  /// Save a string setting.
  Future<void> setString(String key, String value) async {
    await _prefs?.setString(key, value);
  }

  /// Get a string setting.
  String? getString(String key) {
    return _prefs?.getString(key);
  }

  /// Save a boolean setting.
  Future<void> setBool(String key, bool value) async {
    await _prefs?.setBool(key, value);
  }

  /// Get a boolean setting.
  bool? getBool(String key) {
    return _prefs?.getBool(key);
  }

  /// Save an integer setting.
  Future<void> setInt(String key, int value) async {
    await _prefs?.setInt(key, value);
  }

  /// Get an integer setting.
  int? getInt(String key) {
    return _prefs?.getInt(key);
  }

  /// Save a JSON object.
  Future<void> setJson(String key, Map<String, dynamic> value) async {
    await _prefs?.setString(key, jsonEncode(value));
  }

  /// Get a JSON object.
  Map<String, dynamic>? getJson(String key) {
    final data = _prefs?.getString(key);
    if (data != null) {
      return jsonDecode(data) as Map<String, dynamic>;
    }
    return null;
  }

  /// Remove a setting.
  Future<void> remove(String key) async {
    await _prefs?.remove(key);
  }

  // ===========================================================================
  // Cache Management
  // ===========================================================================

  /// Save cached lessons.
  Future<void> cacheLessons(List<Map<String, dynamic>> lessons) async {
    await _prefs?.setString(
      StorageKeys.cachedLessons,
      jsonEncode(lessons),
    );
  }

  /// Get cached lessons.
  List<Map<String, dynamic>>? getCachedLessons() {
    final data = _prefs?.getString(StorageKeys.cachedLessons);
    if (data != null) {
      final list = jsonDecode(data) as List;
      return list.map((e) => e as Map<String, dynamic>).toList();
    }
    return null;
  }

  /// Clear lesson cache.
  Future<void> clearLessonCache() async {
    await _prefs?.remove(StorageKeys.cachedLessons);
  }

  // ===========================================================================
  // Full Clear
  // ===========================================================================

  /// Clear all stored data (for logout).
  Future<void> clearAll() async {
    await _secureStorage.deleteAll();
    await _prefs?.clear();
  }
}
