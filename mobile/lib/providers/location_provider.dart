// =============================================================================
// Location Provider
// =============================================================================
// This provider manages GPS location tracking during lessons.
// =============================================================================

import 'dart:async';
import 'package:flutter/foundation.dart';
import 'package:geolocator/geolocator.dart';

import '../models/route_point.dart';
import '../config/constants.dart';

/// Location tracking state.
enum LocationState {
  idle,
  initializing,
  tracking,
  paused,
  error,
}

/// Provider for GPS location tracking.
class LocationProvider extends ChangeNotifier {
  LocationState _state = LocationState.idle;
  Position? _currentPosition;
  double _currentSpeed = 0;
  final List<RoutePoint> _routePoints = [];
  StreamSubscription<Position>? _positionSubscription;
  String? _error;

  // Computed statistics
  double _totalDistance = 0;
  DateTime? _trackingStartTime;

  // ===========================================================================
  // Getters
  // ===========================================================================

  /// Current tracking state.
  LocationState get state => _state;

  /// Current GPS position.
  Position? get currentPosition => _currentPosition;

  /// Current speed in km/h.
  double get currentSpeed => _currentSpeed;

  /// Recorded route points.
  List<RoutePoint> get routePoints => List.unmodifiable(_routePoints);

  /// Last error message.
  String? get error => _error;

  /// Whether actively tracking.
  bool get isTracking => _state == LocationState.tracking;

  /// Total distance traveled in km.
  double get totalDistance => _totalDistance;

  /// Tracking duration in minutes.
  double get trackingDuration {
    if (_trackingStartTime == null) return 0;
    return DateTime.now().difference(_trackingStartTime!).inMinutes.toDouble();
  }

  /// Average speed in km/h.
  double get averageSpeed {
    if (_routePoints.isEmpty) return 0;
    final speeds = _routePoints
        .where((p) => p.speedKmh != null && p.speedKmh! > 0)
        .map((p) => p.speedKmh!);
    if (speeds.isEmpty) return 0;
    return speeds.reduce((a, b) => a + b) / speeds.length;
  }

  /// Maximum speed recorded in km/h.
  double get maxSpeed {
    if (_routePoints.isEmpty) return 0;
    final speeds = _routePoints
        .where((p) => p.speedKmh != null)
        .map((p) => p.speedKmh!);
    if (speeds.isEmpty) return 0;
    return speeds.reduce((a, b) => a > b ? a : b);
  }

  // ===========================================================================
  // Permission Management
  // ===========================================================================

  /// Check and request location permissions.
  Future<bool> checkPermissions() async {
    bool serviceEnabled;
    LocationPermission permission;

    // Check if location services are enabled
    serviceEnabled = await Geolocator.isLocationServiceEnabled();
    if (!serviceEnabled) {
      _error = 'Location services are disabled. Please enable GPS.';
      _state = LocationState.error;
      notifyListeners();
      return false;
    }

    // Check permission status
    permission = await Geolocator.checkPermission();
    if (permission == LocationPermission.denied) {
      permission = await Geolocator.requestPermission();
      if (permission == LocationPermission.denied) {
        _error = 'Location permission denied.';
        _state = LocationState.error;
        notifyListeners();
        return false;
      }
    }

    if (permission == LocationPermission.deniedForever) {
      _error = 'Location permissions are permanently denied. '
          'Please enable in settings.';
      _state = LocationState.error;
      notifyListeners();
      return false;
    }

    return true;
  }

  // ===========================================================================
  // Tracking Control
  // ===========================================================================

  /// Start location tracking.
  Future<bool> startTracking() async {
    if (_state == LocationState.tracking) return true;

    _state = LocationState.initializing;
    _error = null;
    notifyListeners();

    // Check permissions
    if (!await checkPermissions()) {
      return false;
    }

    // Clear previous data
    _routePoints.clear();
    _totalDistance = 0;
    _trackingStartTime = DateTime.now();

    // Get initial position
    try {
      _currentPosition = await Geolocator.getCurrentPosition(
        desiredAccuracy: LocationAccuracy.high,
      );

      _addRoutePoint(_currentPosition!);
    } catch (e) {
      _error = 'Failed to get initial position.';
      _state = LocationState.error;
      notifyListeners();
      return false;
    }

    // Start streaming positions
    _positionSubscription = Geolocator.getPositionStream(
      locationSettings: const LocationSettings(
        accuracy: LocationAccuracy.high,
        distanceFilter: 5, // Minimum 5 meters between updates
      ),
    ).listen(
      _onPositionUpdate,
      onError: _onPositionError,
    );

    _state = LocationState.tracking;
    notifyListeners();
    return true;
  }

  /// Stop location tracking.
  void stopTracking() {
    _positionSubscription?.cancel();
    _positionSubscription = null;
    _state = LocationState.idle;
    notifyListeners();
  }

  /// Pause tracking temporarily.
  void pauseTracking() {
    _positionSubscription?.pause();
    _state = LocationState.paused;
    notifyListeners();
  }

  /// Resume paused tracking.
  void resumeTracking() {
    _positionSubscription?.resume();
    _state = LocationState.tracking;
    notifyListeners();
  }

  /// Clear all route data.
  void clearRoute() {
    _routePoints.clear();
    _totalDistance = 0;
    _trackingStartTime = null;
    _currentPosition = null;
    _currentSpeed = 0;
    notifyListeners();
  }

  // ===========================================================================
  // Route Point Management
  // ===========================================================================

  /// Get route points for upload (and optionally clear).
  List<Map<String, dynamic>> getPointsForUpload({bool clear = true}) {
    final points = _routePoints.map((p) => p.toJson()).toList();

    if (clear) {
      _routePoints.clear();
    }

    return points;
  }

  /// Get the route as GeoJSON LineString coordinates.
  List<List<double>> getRouteCoordinates() {
    return _routePoints
        .map((p) => [p.longitude, p.latitude])
        .toList();
  }

  // ===========================================================================
  // Private Methods
  // ===========================================================================

  /// Handle position updates.
  void _onPositionUpdate(Position position) {
    // Calculate distance from last point
    if (_currentPosition != null) {
      final distance = Geolocator.distanceBetween(
        _currentPosition!.latitude,
        _currentPosition!.longitude,
        position.latitude,
        position.longitude,
      );

      // Add to total distance (convert meters to km)
      _totalDistance += distance / 1000;
    }

    _currentPosition = position;
    _currentSpeed = position.speed * 3.6; // Convert m/s to km/h

    _addRoutePoint(position);
    notifyListeners();
  }

  /// Handle position stream errors.
  void _onPositionError(dynamic error) {
    _error = 'GPS error: ${error.toString()}';
    _state = LocationState.error;
    notifyListeners();
  }

  /// Add a route point from a position.
  void _addRoutePoint(Position position) {
    final speedKmh = position.speed * 3.6; // Convert m/s to km/h

    final point = RoutePoint(
      timestamp: DateTime.now(),
      latitude: position.latitude,
      longitude: position.longitude,
      speedKmh: speedKmh > 0 ? speedKmh : null,
      segmentType: SegmentType.fromSpeed(speedKmh),
    );

    _routePoints.add(point);
  }

  @override
  void dispose() {
    _positionSubscription?.cancel();
    super.dispose();
  }
}
