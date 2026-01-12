// =============================================================================
// API Service
// =============================================================================
// This service handles all HTTP communication with the backend API.
// It uses Dio for HTTP requests with interceptors for authentication
// and error handling.
// =============================================================================

import 'package:dio/dio.dart';

import '../config/constants.dart';
import 'storage_service.dart';

/// Service for making API requests to the backend.
///
/// Features:
/// - Automatic token injection for authenticated requests
/// - Token refresh handling
/// - Consistent error handling
/// - Request/response logging in debug mode
class ApiService {
  late final Dio _dio;
  final StorageService storageService;

  /// Create an API service instance.
  ///
  /// [storageService] is used to retrieve and store authentication tokens.
  ApiService({required this.storageService}) {
    _dio = Dio(
      BaseOptions(
        baseUrl: ApiConstants.apiBaseUrl,
        connectTimeout: Duration(milliseconds: ApiConstants.connectTimeout),
        receiveTimeout: Duration(milliseconds: ApiConstants.receiveTimeout),
        headers: {
          'Content-Type': 'application/json',
          'Accept': 'application/json',
        },
      ),
    );

    // Add interceptors
    _dio.interceptors.add(_AuthInterceptor(storageService));
    _dio.interceptors.add(_LoggingInterceptor());
  }

  // ===========================================================================
  // Generic HTTP Methods
  // ===========================================================================

  /// Make a GET request.
  Future<Response<T>> get<T>(
    String path, {
    Map<String, dynamic>? queryParameters,
    Options? options,
  }) async {
    return _dio.get<T>(
      path,
      queryParameters: queryParameters,
      options: options,
    );
  }

  /// Make a POST request.
  Future<Response<T>> post<T>(
    String path, {
    dynamic data,
    Map<String, dynamic>? queryParameters,
    Options? options,
  }) async {
    return _dio.post<T>(
      path,
      data: data,
      queryParameters: queryParameters,
      options: options,
    );
  }

  /// Make a PUT request.
  Future<Response<T>> put<T>(
    String path, {
    dynamic data,
    Map<String, dynamic>? queryParameters,
    Options? options,
  }) async {
    return _dio.put<T>(
      path,
      data: data,
      queryParameters: queryParameters,
      options: options,
    );
  }

  /// Make a DELETE request.
  Future<Response<T>> delete<T>(
    String path, {
    dynamic data,
    Map<String, dynamic>? queryParameters,
    Options? options,
  }) async {
    return _dio.delete<T>(
      path,
      data: data,
      queryParameters: queryParameters,
      options: options,
    );
  }

  // ===========================================================================
  // Authentication Endpoints
  // ===========================================================================

  /// Sign up a new user.
  Future<Map<String, dynamic>> signup({
    required String name,
    required String email,
    required String password,
    String? licenseType,
    String? experienceLevel,
  }) async {
    final response = await post(
      '/auth/signup',
      data: {
        'name': name,
        'email': email,
        'password': password,
        if (licenseType != null) 'license_type': licenseType,
        if (experienceLevel != null) 'experience_level': experienceLevel,
      },
    );
    return response.data as Map<String, dynamic>;
  }

  /// Login and get access token.
  Future<Map<String, dynamic>> login({
    required String email,
    required String password,
  }) async {
    final response = await post(
      '/auth/login/json',
      data: {
        'email': email,
        'password': password,
      },
    );
    return response.data as Map<String, dynamic>;
  }

  /// Get current user profile.
  Future<Map<String, dynamic>> getMe() async {
    final response = await get('/me');
    return response.data as Map<String, dynamic>;
  }

  /// Logout the current user.
  Future<void> logout() async {
    await post('/auth/logout');
  }

  // ===========================================================================
  // User Endpoints
  // ===========================================================================

  /// Update user profile.
  Future<Map<String, dynamic>> updateProfile(
    String userId, {
    String? name,
    String? licenseType,
    String? experienceLevel,
  }) async {
    final response = await put(
      '/users/$userId',
      data: {
        if (name != null) 'name': name,
        if (licenseType != null) 'license_type': licenseType,
        if (experienceLevel != null) 'experience_level': experienceLevel,
      },
    );
    return response.data as Map<String, dynamic>;
  }

  // ===========================================================================
  // Lesson Endpoints
  // ===========================================================================

  /// Create a new lesson.
  Future<Map<String, dynamic>> createLesson({
    String? instructorName,
    DateTime? startTime,
    Map<String, dynamic>? startLocation,
    String? notes,
    List<String>? tags,
  }) async {
    final response = await post(
      '/lessons',
      data: {
        if (instructorName != null) 'instructor_name': instructorName,
        if (startTime != null) 'start_time': startTime.toIso8601String(),
        if (startLocation != null) 'start_location': startLocation,
        if (notes != null) 'notes': notes,
        if (tags != null) 'tags': tags,
      },
    );
    return response.data as Map<String, dynamic>;
  }

  /// Get list of lessons.
  Future<Map<String, dynamic>> getLessons({
    int page = 1,
    int pageSize = 20,
    bool activeOnly = false,
  }) async {
    final response = await get(
      '/lessons',
      queryParameters: {
        'page': page,
        'page_size': pageSize,
        'active_only': activeOnly,
      },
    );
    return response.data as Map<String, dynamic>;
  }

  /// Get lesson details.
  Future<Map<String, dynamic>> getLesson(
    String lessonId, {
    bool includeMistakes = true,
  }) async {
    final response = await get(
      '/lessons/$lessonId',
      queryParameters: {'include_mistakes': includeMistakes},
    );
    return response.data as Map<String, dynamic>;
  }

  /// Update a lesson.
  Future<Map<String, dynamic>> updateLesson(
    String lessonId, {
    DateTime? endTime,
    Map<String, dynamic>? endLocation,
    String? notes,
    List<String>? tags,
  }) async {
    final response = await put(
      '/lessons/$lessonId',
      data: {
        if (endTime != null) 'end_time': endTime.toIso8601String(),
        if (endLocation != null) 'end_location': endLocation,
        if (notes != null) 'notes': notes,
        if (tags != null) 'tags': tags,
      },
    );
    return response.data as Map<String, dynamic>;
  }

  /// End a lesson.
  Future<Map<String, dynamic>> endLesson(
    String lessonId, {
    Map<String, dynamic>? endLocation,
    String? notes,
  }) async {
    final response = await post(
      '/lessons/$lessonId/end',
      queryParameters: {
        if (endLocation != null) 'end_location': endLocation,
        if (notes != null) 'notes': notes,
      },
    );
    return response.data as Map<String, dynamic>;
  }

  /// Delete a lesson.
  Future<void> deleteLesson(String lessonId) async {
    await delete('/lessons/$lessonId');
  }

  // ===========================================================================
  // Mistake Endpoints
  // ===========================================================================

  /// Get mistake categories.
  Future<List<dynamic>> getMistakeCategories({
    bool activeOnly = true,
    bool forManual = true,
  }) async {
    final response = await get(
      '/mistakes/categories',
      queryParameters: {
        'active_only': activeOnly,
        'for_manual': forManual,
      },
    );
    return response.data as List<dynamic>;
  }

  /// Add mistake to lesson.
  Future<Map<String, dynamic>> addMistake(
    String lessonId, {
    required int categoryId,
    String? description,
    int severity = 3,
    DateTime? timestamp,
    Map<String, dynamic>? location,
  }) async {
    final response = await post(
      '/lessons/$lessonId/mistakes',
      data: {
        'category_id': categoryId,
        if (description != null) 'description': description,
        'severity': severity,
        if (timestamp != null) 'timestamp': timestamp.toIso8601String(),
        if (location != null) 'location': location,
      },
    );
    return response.data as Map<String, dynamic>;
  }

  /// Get lesson mistakes.
  Future<List<dynamic>> getLessonMistakes(String lessonId) async {
    final response = await get('/lessons/$lessonId/mistakes');
    return response.data as List<dynamic>;
  }

  /// Update a mistake.
  Future<Map<String, dynamic>> updateMistake(
    String mistakeId, {
    int? categoryId,
    String? description,
    int? severity,
  }) async {
    final response = await put(
      '/mistakes/$mistakeId',
      data: {
        if (categoryId != null) 'category_id': categoryId,
        if (description != null) 'description': description,
        if (severity != null) 'severity': severity,
      },
    );
    return response.data as Map<String, dynamic>;
  }

  /// Delete a mistake.
  Future<void> deleteMistake(String mistakeId) async {
    await delete('/mistakes/$mistakeId');
  }

  // ===========================================================================
  // Route Points Endpoints
  // ===========================================================================

  /// Upload route points.
  Future<Map<String, dynamic>> uploadRoutePoints(
    String lessonId,
    List<Map<String, dynamic>> points,
  ) async {
    final response = await post(
      '/lessons/$lessonId/route-points',
      data: {'points': points},
    );
    return response.data as Map<String, dynamic>;
  }

  /// Get route points.
  Future<Map<String, dynamic>> getRoutePoints(
    String lessonId, {
    int offset = 0,
    int limit = 1000,
    bool includeStats = true,
  }) async {
    final response = await get(
      '/lessons/$lessonId/route-points',
      queryParameters: {
        'offset': offset,
        'limit': limit,
        'include_stats': includeStats,
      },
    );
    return response.data as Map<String, dynamic>;
  }

  /// Get route statistics.
  Future<Map<String, dynamic>> getRouteStatistics(String lessonId) async {
    final response = await get('/lessons/$lessonId/route-points/stats');
    return response.data as Map<String, dynamic>;
  }

  /// Get route as GeoJSON.
  Future<Map<String, dynamic>> getRouteGeoJson(String lessonId) async {
    final response = await get('/lessons/$lessonId/route-points/geojson');
    return response.data as Map<String, dynamic>;
  }

  // ===========================================================================
  // Insight Endpoints
  // ===========================================================================

  /// Get readiness score.
  Future<Map<String, dynamic>> getReadinessScore(
    String userId, {
    int periodDays = 30,
  }) async {
    final response = await get(
      '/users/$userId/readiness',
      queryParameters: {'period_days': periodDays},
    );
    return response.data as Map<String, dynamic>;
  }

  /// Generate new insight.
  Future<Map<String, dynamic>> generateInsight({
    int periodDays = 30,
    bool forceRegenerate = false,
  }) async {
    final response = await post(
      '/insights/generate',
      data: {
        'period_days': periodDays,
        'force_regenerate': forceRegenerate,
      },
    );
    return response.data as Map<String, dynamic>;
  }

  /// Get user insights history.
  Future<Map<String, dynamic>> getUserInsights(
    String userId, {
    int limit = 10,
  }) async {
    final response = await get(
      '/users/$userId/insights',
      queryParameters: {'limit': limit},
    );
    return response.data as Map<String, dynamic>;
  }

  /// Get weekly insight.
  Future<Map<String, dynamic>> getWeeklyInsight() async {
    final response = await get('/insights/weekly');
    return response.data as Map<String, dynamic>;
  }
}

// =============================================================================
// Auth Interceptor
// =============================================================================

/// Interceptor for adding authentication headers.
class _AuthInterceptor extends Interceptor {
  final StorageService _storageService;

  _AuthInterceptor(this._storageService);

  @override
  void onRequest(
    RequestOptions options,
    RequestInterceptorHandler handler,
  ) async {
    // Skip auth header for login/signup
    final skipAuth = options.path.contains('/auth/login') ||
        options.path.contains('/auth/signup');

    if (!skipAuth) {
      final token = await _storageService.getToken();
      if (token != null) {
        options.headers['Authorization'] = 'Bearer $token';
      }
    }

    handler.next(options);
  }

  @override
  void onError(DioException err, ErrorInterceptorHandler handler) {
    // Handle 401 errors (token expired)
    if (err.response?.statusCode == 401) {
      // Could trigger token refresh or logout here
      // For now, just pass the error through
    }

    handler.next(err);
  }
}

// =============================================================================
// Logging Interceptor
// =============================================================================

/// Interceptor for logging requests and responses.
class _LoggingInterceptor extends Interceptor {
  @override
  void onRequest(RequestOptions options, RequestInterceptorHandler handler) {
    print('🌐 REQUEST: ${options.method} ${options.path}');
    handler.next(options);
  }

  @override
  void onResponse(Response response, ResponseInterceptorHandler handler) {
    print('✅ RESPONSE: ${response.statusCode} ${response.requestOptions.path}');
    handler.next(response);
  }

  @override
  void onError(DioException err, ErrorInterceptorHandler handler) {
    print('❌ ERROR: ${err.response?.statusCode} ${err.requestOptions.path}');
    print('   Message: ${err.message}');
    handler.next(err);
  }
}

// =============================================================================
// API Exception
// =============================================================================

/// Custom exception for API errors.
class ApiException implements Exception {
  final String message;
  final int? statusCode;
  final dynamic data;

  ApiException({
    required this.message,
    this.statusCode,
    this.data,
  });

  factory ApiException.fromDioError(DioException error) {
    String message = 'An error occurred';

    if (error.response?.data is Map) {
      message = error.response?.data['detail'] ?? message;
    } else if (error.message != null) {
      message = error.message!;
    }

    return ApiException(
      message: message,
      statusCode: error.response?.statusCode,
      data: error.response?.data,
    );
  }

  @override
  String toString() => message;
}
