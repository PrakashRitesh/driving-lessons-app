// =============================================================================
// Lesson Provider
// =============================================================================
// This provider manages lesson state including CRUD operations,
// mistake tracking, and lesson statistics.
// =============================================================================

import 'package:flutter/foundation.dart';
import 'package:dio/dio.dart';

import '../models/lesson.dart';
import '../models/mistake.dart';
import '../services/api_service.dart';

/// Provider for managing lesson state.
class LessonProvider extends ChangeNotifier {
  final ApiService _apiService;

  List<Lesson> _lessons = [];
  Lesson? _currentLesson;
  List<MistakeCategory> _mistakeCategories = [];
  bool _isLoading = false;
  String? _error;
  int _totalLessons = 0;
  int _currentPage = 1;

  /// Create a lesson provider.
  LessonProvider({required ApiService apiService}) : _apiService = apiService;

  // ===========================================================================
  // Getters
  // ===========================================================================

  /// List of loaded lessons.
  List<Lesson> get lessons => _lessons;

  /// Currently selected/active lesson.
  Lesson? get currentLesson => _currentLesson;

  /// Available mistake categories.
  List<MistakeCategory> get mistakeCategories => _mistakeCategories;

  /// Whether loading data.
  bool get isLoading => _isLoading;

  /// Last error message.
  String? get error => _error;

  /// Total number of lessons.
  int get totalLessons => _totalLessons;

  /// Whether there are more lessons to load.
  bool get hasMore => _lessons.length < _totalLessons;

  /// Get the currently active lesson (if any).
  Lesson? get activeLesson {
    try {
      return _lessons.firstWhere((l) => l.isActive);
    } catch (_) {
      return null;
    }
  }

  // ===========================================================================
  // Lesson CRUD Operations
  // ===========================================================================

  /// Load lessons with pagination.
  Future<void> loadLessons({
    bool refresh = false,
    bool activeOnly = false,
  }) async {
    if (_isLoading) return;

    if (refresh) {
      _currentPage = 1;
      _lessons = [];
    }

    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      final response = await _apiService.getLessons(
        page: _currentPage,
        pageSize: 20,
        activeOnly: activeOnly,
      );

      final newLessons = (response['lessons'] as List)
          .map((json) => Lesson.fromJson(json as Map<String, dynamic>))
          .toList();

      _lessons = refresh ? newLessons : [..._lessons, ...newLessons];
      _totalLessons = response['total'] as int;
      _currentPage++;
    } on DioException catch (e) {
      _error = _extractError(e);
    } catch (e) {
      _error = 'Failed to load lessons.';
    }

    _isLoading = false;
    notifyListeners();
  }

  /// Create a new lesson.
  Future<Lesson?> createLesson({
    String? instructorName,
    DateTime? startTime,
    Map<String, dynamic>? startLocation,
    String? notes,
    List<String>? tags,
  }) async {
    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      final response = await _apiService.createLesson(
        instructorName: instructorName,
        startTime: startTime,
        startLocation: startLocation,
        notes: notes,
        tags: tags,
      );

      final lesson = Lesson.fromJson(response);
      _lessons.insert(0, lesson);
      _currentLesson = lesson;
      _totalLessons++;

      _isLoading = false;
      notifyListeners();
      return lesson;
    } on DioException catch (e) {
      _error = _extractError(e);
      _isLoading = false;
      notifyListeners();
      return null;
    }
  }

  /// Get lesson details.
  Future<Lesson?> getLesson(String lessonId) async {
    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      final response = await _apiService.getLesson(lessonId);
      final lesson = Lesson.fromJson(response);
      _currentLesson = lesson;

      // Update in list
      final index = _lessons.indexWhere((l) => l.id == lessonId);
      if (index != -1) {
        _lessons[index] = lesson;
      }

      _isLoading = false;
      notifyListeners();
      return lesson;
    } on DioException catch (e) {
      _error = _extractError(e);
      _isLoading = false;
      notifyListeners();
      return null;
    }
  }

  /// Update a lesson.
  Future<Lesson?> updateLesson(
    String lessonId, {
    DateTime? endTime,
    Map<String, dynamic>? endLocation,
    String? notes,
    List<String>? tags,
  }) async {
    try {
      final response = await _apiService.updateLesson(
        lessonId,
        endTime: endTime,
        endLocation: endLocation,
        notes: notes,
        tags: tags,
      );

      final lesson = Lesson.fromJson(response);

      // Update in list
      final index = _lessons.indexWhere((l) => l.id == lessonId);
      if (index != -1) {
        _lessons[index] = lesson;
      }

      if (_currentLesson?.id == lessonId) {
        _currentLesson = lesson;
      }

      notifyListeners();
      return lesson;
    } on DioException catch (e) {
      _error = _extractError(e);
      notifyListeners();
      return null;
    }
  }

  /// End an active lesson.
  Future<Lesson?> endLesson(
    String lessonId, {
    Map<String, dynamic>? endLocation,
    String? notes,
  }) async {
    try {
      final response = await _apiService.endLesson(
        lessonId,
        endLocation: endLocation,
        notes: notes,
      );

      final lesson = Lesson.fromJson(response);

      // Update in list
      final index = _lessons.indexWhere((l) => l.id == lessonId);
      if (index != -1) {
        _lessons[index] = lesson;
      }

      if (_currentLesson?.id == lessonId) {
        _currentLesson = lesson;
      }

      notifyListeners();
      return lesson;
    } on DioException catch (e) {
      _error = _extractError(e);
      notifyListeners();
      return null;
    }
  }

  /// Delete a lesson.
  Future<bool> deleteLesson(String lessonId) async {
    try {
      await _apiService.deleteLesson(lessonId);

      _lessons.removeWhere((l) => l.id == lessonId);
      if (_currentLesson?.id == lessonId) {
        _currentLesson = null;
      }
      _totalLessons--;

      notifyListeners();
      return true;
    } on DioException catch (e) {
      _error = _extractError(e);
      notifyListeners();
      return false;
    }
  }

  /// Set the current lesson for detail view.
  void setCurrentLesson(Lesson? lesson) {
    _currentLesson = lesson;
    notifyListeners();
  }

  // ===========================================================================
  // Mistake Operations
  // ===========================================================================

  /// Load mistake categories.
  Future<void> loadMistakeCategories({bool forManual = true}) async {
    try {
      final response = await _apiService.getMistakeCategories(
        forManual: forManual,
      );

      _mistakeCategories = (response as List)
          .map((json) => MistakeCategory.fromJson(json as Map<String, dynamic>))
          .toList();

      notifyListeners();
    } catch (e) {
      // Use default empty list
      _mistakeCategories = [];
    }
  }

  /// Add a mistake to a lesson.
  Future<Mistake?> addMistake(
    String lessonId, {
    required int categoryId,
    String? description,
    int severity = 3,
    DateTime? timestamp,
    Map<String, dynamic>? location,
  }) async {
    try {
      final response = await _apiService.addMistake(
        lessonId,
        categoryId: categoryId,
        description: description,
        severity: severity,
        timestamp: timestamp,
        location: location,
      );

      final mistake = Mistake.fromJson(response);

      // Update lesson mistake count
      final index = _lessons.indexWhere((l) => l.id == lessonId);
      if (index != -1) {
        _lessons[index] = _lessons[index].copyWith(
          mistakeCount: _lessons[index].mistakeCount + 1,
        );
      }

      // Refresh current lesson if needed
      if (_currentLesson?.id == lessonId) {
        await getLesson(lessonId);
      }

      notifyListeners();
      return mistake;
    } on DioException catch (e) {
      _error = _extractError(e);
      notifyListeners();
      return null;
    }
  }

  /// Delete a mistake.
  Future<bool> deleteMistake(String mistakeId, String lessonId) async {
    try {
      await _apiService.deleteMistake(mistakeId);

      // Update lesson mistake count
      final index = _lessons.indexWhere((l) => l.id == lessonId);
      if (index != -1 && _lessons[index].mistakeCount > 0) {
        _lessons[index] = _lessons[index].copyWith(
          mistakeCount: _lessons[index].mistakeCount - 1,
        );
      }

      // Refresh current lesson if needed
      if (_currentLesson?.id == lessonId) {
        await getLesson(lessonId);
      }

      notifyListeners();
      return true;
    } on DioException catch (e) {
      _error = _extractError(e);
      notifyListeners();
      return false;
    }
  }

  // ===========================================================================
  // Utility Methods
  // ===========================================================================

  /// Clear error state.
  void clearError() {
    _error = null;
    notifyListeners();
  }

  /// Clear all lesson data.
  void clear() {
    _lessons = [];
    _currentLesson = null;
    _totalLessons = 0;
    _currentPage = 1;
    _error = null;
    notifyListeners();
  }

  /// Extract error message from Dio exception.
  String _extractError(DioException e) {
    if (e.response?.data is Map && e.response?.data['detail'] != null) {
      return e.response?.data['detail'] as String;
    }
    return 'An error occurred. Please try again.';
  }
}
