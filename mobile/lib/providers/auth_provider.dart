// =============================================================================
// Auth Provider
// =============================================================================
// This provider manages authentication state including login, signup,
// logout, and session management.
// =============================================================================

import 'package:flutter/foundation.dart';
import 'package:dio/dio.dart';

import '../models/user.dart';
import '../services/api_service.dart';
import '../services/storage_service.dart';

/// Authentication state.
enum AuthStatus {
  initial,
  loading,
  authenticated,
  unauthenticated,
  error,
}

/// Provider for managing authentication state.
///
/// Handles login, signup, logout, and persistent session management.
class AuthProvider extends ChangeNotifier {
  final ApiService _apiService;
  final StorageService _storageService;

  AuthStatus _status = AuthStatus.initial;
  User? _user;
  String? _error;

  /// Create an auth provider.
  AuthProvider({
    required ApiService apiService,
    required StorageService storageService,
  })  : _apiService = apiService,
        _storageService = storageService;

  // ===========================================================================
  // Getters
  // ===========================================================================

  /// Current authentication status.
  AuthStatus get status => _status;

  /// Currently authenticated user.
  User? get user => _user;

  /// Last error message.
  String? get error => _error;

  /// Whether the user is authenticated.
  bool get isAuthenticated => _status == AuthStatus.authenticated;

  /// Whether authentication is loading.
  bool get isLoading => _status == AuthStatus.loading;

  // ===========================================================================
  // Authentication Methods
  // ===========================================================================

  /// Check authentication status on app start.
  ///
  /// Checks for stored token and validates it.
  Future<void> checkAuthStatus() async {
    _status = AuthStatus.loading;
    notifyListeners();

    try {
      // Check for stored token
      final hasToken = await _storageService.hasToken();

      if (!hasToken) {
        _status = AuthStatus.unauthenticated;
        notifyListeners();
        return;
      }

      // Validate token by fetching user profile
      final userData = await _apiService.getMe();
      _user = User.fromJson(userData);
      _status = AuthStatus.authenticated;
    } on DioException catch (e) {
      // Token is invalid or expired
      if (e.response?.statusCode == 401) {
        await _storageService.deleteToken();
        _status = AuthStatus.unauthenticated;
      } else {
        _error = 'Connection error. Please try again.';
        _status = AuthStatus.error;
      }
    } catch (e) {
      _error = 'An error occurred. Please try again.';
      _status = AuthStatus.error;
    }

    notifyListeners();
  }

  /// Sign up a new user.
  Future<bool> signup({
    required String name,
    required String email,
    required String password,
    String? licenseType,
    String? experienceLevel,
  }) async {
    _status = AuthStatus.loading;
    _error = null;
    notifyListeners();

    try {
      // Create account
      final userData = await _apiService.signup(
        name: name,
        email: email,
        password: password,
        licenseType: licenseType,
        experienceLevel: experienceLevel,
      );

      // Auto-login after signup
      final tokenData = await _apiService.login(
        email: email,
        password: password,
      );

      // Store token
      await _storageService.saveToken(tokenData['access_token'] as String);

      // Store user data
      _user = User.fromJson(userData);
      await _storageService.saveUserData(userData);

      _status = AuthStatus.authenticated;
      notifyListeners();
      return true;
    } on DioException catch (e) {
      _handleDioError(e);
      return false;
    } catch (e) {
      _error = 'An error occurred. Please try again.';
      _status = AuthStatus.error;
      notifyListeners();
      return false;
    }
  }

  /// Login with email and password.
  Future<bool> login({
    required String email,
    required String password,
  }) async {
    _status = AuthStatus.loading;
    _error = null;
    notifyListeners();

    try {
      // Get access token
      final tokenData = await _apiService.login(
        email: email,
        password: password,
      );

      // Store token
      await _storageService.saveToken(tokenData['access_token'] as String);

      // Fetch user profile
      final userData = await _apiService.getMe();
      _user = User.fromJson(userData);
      await _storageService.saveUserData(userData);

      _status = AuthStatus.authenticated;
      notifyListeners();
      return true;
    } on DioException catch (e) {
      _handleDioError(e);
      return false;
    } catch (e) {
      _error = 'An error occurred. Please try again.';
      _status = AuthStatus.error;
      notifyListeners();
      return false;
    }
  }

  /// Logout the current user.
  Future<void> logout() async {
    _status = AuthStatus.loading;
    notifyListeners();

    try {
      // Call logout endpoint (optional, mainly for server-side cleanup)
      await _apiService.logout();
    } catch (e) {
      // Ignore errors - we're logging out anyway
    }

    // Clear local data
    await _storageService.clearAll();

    _user = null;
    _status = AuthStatus.unauthenticated;
    notifyListeners();
  }

  /// Update user profile.
  Future<bool> updateProfile({
    String? name,
    String? licenseType,
    String? experienceLevel,
  }) async {
    if (_user == null) return false;

    try {
      final userData = await _apiService.updateProfile(
        _user!.id,
        name: name,
        licenseType: licenseType,
        experienceLevel: experienceLevel,
      );

      _user = User.fromJson(userData);
      await _storageService.saveUserData(userData);
      notifyListeners();
      return true;
    } on DioException catch (e) {
      _handleDioError(e);
      return false;
    } catch (e) {
      _error = 'Failed to update profile.';
      notifyListeners();
      return false;
    }
  }

  /// Clear any error state.
  void clearError() {
    _error = null;
    notifyListeners();
  }

  // ===========================================================================
  // Private Methods
  // ===========================================================================

  /// Handle Dio errors and set appropriate error messages.
  void _handleDioError(DioException e) {
    if (e.response?.statusCode == 400) {
      final data = e.response?.data;
      if (data is Map && data.containsKey('detail')) {
        _error = data['detail'] as String;
      } else {
        _error = 'Invalid request. Please check your input.';
      }
    } else if (e.response?.statusCode == 401) {
      _error = 'Invalid email or password.';
    } else if (e.response?.statusCode == 422) {
      _error = 'Invalid input. Please check all fields.';
    } else if (e.type == DioExceptionType.connectionTimeout ||
        e.type == DioExceptionType.receiveTimeout) {
      _error = 'Connection timeout. Please try again.';
    } else if (e.type == DioExceptionType.connectionError) {
      _error = 'No internet connection. Please check your network.';
    } else {
      _error = 'An error occurred. Please try again.';
    }

    _status = AuthStatus.error;
    notifyListeners();
  }
}
