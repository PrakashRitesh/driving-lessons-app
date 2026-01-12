// =============================================================================
// Insight Provider
// =============================================================================
// This provider manages AI-generated insights and readiness scores.
// =============================================================================

import 'package:flutter/foundation.dart';
import 'package:dio/dio.dart';

import '../models/insight.dart';
import '../services/api_service.dart';

/// Provider for managing insights and readiness scores.
class InsightProvider extends ChangeNotifier {
  final ApiService _apiService;

  ReadinessScore? _readinessScore;
  Insight? _latestInsight;
  List<Insight> _insightHistory = [];
  bool _isLoading = false;
  String? _error;

  /// Create an insight provider.
  InsightProvider({required ApiService apiService}) : _apiService = apiService;

  // ===========================================================================
  // Getters
  // ===========================================================================

  /// Current readiness score.
  ReadinessScore? get readinessScore => _readinessScore;

  /// Latest generated insight.
  Insight? get latestInsight => _latestInsight;

  /// History of insights.
  List<Insight> get insightHistory => _insightHistory;

  /// Whether loading data.
  bool get isLoading => _isLoading;

  /// Last error message.
  String? get error => _error;

  // ===========================================================================
  // Readiness Score
  // ===========================================================================

  /// Load the current readiness score.
  Future<void> loadReadinessScore(String userId, {int periodDays = 30}) async {
    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      final response = await _apiService.getReadinessScore(
        userId,
        periodDays: periodDays,
      );

      _readinessScore = ReadinessScore.fromJson(response);
    } on DioException catch (e) {
      _error = _extractError(e);
    } catch (e) {
      _error = 'Failed to load readiness score.';
    }

    _isLoading = false;
    notifyListeners();
  }

  // ===========================================================================
  // Insight Generation
  // ===========================================================================

  /// Generate a new insight.
  Future<Insight?> generateInsight({
    int periodDays = 30,
    bool forceRegenerate = false,
  }) async {
    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      final response = await _apiService.generateInsight(
        periodDays: periodDays,
        forceRegenerate: forceRegenerate,
      );

      _latestInsight = Insight.fromJson(response);

      // Update readiness score from insight
      _readinessScore = ReadinessScore(
        score: _latestInsight!.readinessScore,
        label: _latestInsight!.readinessLabel,
      );

      _isLoading = false;
      notifyListeners();
      return _latestInsight;
    } on DioException catch (e) {
      _error = _extractError(e);
      _isLoading = false;
      notifyListeners();
      return null;
    }
  }

  /// Load insight history.
  Future<void> loadInsightHistory(String userId, {int limit = 10}) async {
    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      final response = await _apiService.getUserInsights(
        userId,
        limit: limit,
      );

      _insightHistory = (response['insights'] as List)
          .map((json) => Insight.fromJson(json as Map<String, dynamic>))
          .toList();

      // Set latest insight if available
      if (_insightHistory.isNotEmpty && _latestInsight == null) {
        _latestInsight = _insightHistory.first;
      }
    } on DioException catch (e) {
      _error = _extractError(e);
    } catch (e) {
      _error = 'Failed to load insight history.';
    }

    _isLoading = false;
    notifyListeners();
  }

  /// Get weekly insight.
  Future<Insight?> getWeeklyInsight() async {
    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      final response = await _apiService.getWeeklyInsight();
      final insight = Insight.fromJson(response);

      _latestInsight = insight;

      _isLoading = false;
      notifyListeners();
      return insight;
    } on DioException catch (e) {
      _error = _extractError(e);
      _isLoading = false;
      notifyListeners();
      return null;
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

  /// Clear all insight data.
  void clear() {
    _readinessScore = null;
    _latestInsight = null;
    _insightHistory = [];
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
