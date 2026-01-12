// =============================================================================
// Active Lesson Screen
// =============================================================================
// Screen for an active driving lesson with GPS tracking, speed display,
// and quick mistake recording functionality.
// =============================================================================

import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';

import '../../config/theme.dart';
import '../../models/lesson.dart';
import '../../providers/lesson_provider.dart';
import '../../providers/location_provider.dart';

/// Screen for managing an active driving lesson.
///
/// Features to implement:
/// - Real-time GPS tracking display
/// - Current speed gauge/display
/// - Duration timer
/// - Distance traveled counter
/// - Quick mistake recording button
/// - Pause/resume tracking
/// - End lesson button with confirmation
/// - Mini map with current position
/// - Route polyline drawing
class ActiveLessonScreen extends StatefulWidget {
  /// The ID of the active lesson.
  final String lessonId;

  const ActiveLessonScreen({
    super.key,
    required this.lessonId,
  });

  @override
  State<ActiveLessonScreen> createState() => _ActiveLessonScreenState();
}

class _ActiveLessonScreenState extends State<ActiveLessonScreen>
    with WidgetsBindingObserver {
  // ---------------------------------------------------------------------------
  // State Variables
  // ---------------------------------------------------------------------------

  /// Timer for updating elapsed time display.
  /// This should update the duration display every second.
  bool _isEnding = false;

  // ---------------------------------------------------------------------------
  // Lifecycle Methods
  // ---------------------------------------------------------------------------

  @override
  void initState() {
    super.initState();
    // Register lifecycle observer to handle app going to background
    WidgetsBinding.instance.addObserver(this);

    // Initialize tracking if not already started
    WidgetsBinding.instance.addPostFrameCallback((_) {
      _initializeTracking();
    });
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    super.dispose();
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    // Handle app lifecycle changes
    // TODO: Implement the following:
    // - On pause: Continue tracking in background if supported
    // - On resume: Ensure tracking state is synced
    // - On detached: Save current data
    super.didChangeAppLifecycleState(state);
  }

  // ---------------------------------------------------------------------------
  // Initialization
  // ---------------------------------------------------------------------------

  /// Initialize GPS tracking for the lesson.
  ///
  /// TODO: Implement the following:
  /// 1. Check if tracking is already active
  /// 2. Start tracking if not active
  /// 3. Load lesson data
  Future<void> _initializeTracking() async {
    final locationProvider = context.read<LocationProvider>();
    final lessonProvider = context.read<LessonProvider>();

    // Load lesson details
    await lessonProvider.getLesson(widget.lessonId);

    // Start tracking if not already started
    if (!locationProvider.isTracking) {
      await locationProvider.startTracking();
    }
  }

  // ---------------------------------------------------------------------------
  // Actions
  // ---------------------------------------------------------------------------

  /// Navigate to add mistake screen.
  void _navigateToAddMistake() {
    context.push('/lessons/${widget.lessonId}/mistakes/add');
  }

  /// Pause or resume tracking.
  void _togglePause() {
    final locationProvider = context.read<LocationProvider>();

    if (locationProvider.state == LocationState.tracking) {
      locationProvider.pauseTracking();
    } else if (locationProvider.state == LocationState.paused) {
      locationProvider.resumeTracking();
    }
  }

  /// End the lesson with confirmation.
  ///
  /// TODO: Implement the following:
  /// 1. Show confirmation dialog
  /// 2. Stop GPS tracking
  /// 3. Upload route points to server
  /// 4. Call LessonProvider.endLesson()
  /// 5. Navigate to lesson detail screen
  Future<void> _endLesson() async {
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('End Lesson'),
        content: const Text(
          'Are you sure you want to end this lesson? Your route data will be saved.',
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.of(context).pop(false),
            child: const Text('Cancel'),
          ),
          ElevatedButton(
            onPressed: () => Navigator.of(context).pop(true),
            style: ElevatedButton.styleFrom(
              backgroundColor: AppTheme.errorColor,
            ),
            child: const Text('End Lesson'),
          ),
        ],
      ),
    );

    if (confirmed != true || !mounted) return;

    setState(() => _isEnding = true);

    try {
      final locationProvider = context.read<LocationProvider>();
      final lessonProvider = context.read<LessonProvider>();

      // Stop tracking
      locationProvider.stopTracking();

      // Get final position for end location
      final position = locationProvider.currentPosition;
      Map<String, dynamic>? endLocation;
      if (position != null) {
        endLocation = {
          'type': 'Point',
          'coordinates': [position.longitude, position.latitude],
        };
      }

      // End the lesson on the server
      await lessonProvider.endLesson(
        widget.lessonId,
        endLocation: endLocation,
      );

      // TODO: Upload route points to server
      // final routePoints = locationProvider.getPointsForUpload();
      // await apiService.uploadRoutePoints(widget.lessonId, routePoints);

      if (mounted) {
        // Navigate to lesson detail
        context.go('/lessons/${widget.lessonId}');
      }
    } finally {
      if (mounted) {
        setState(() => _isEnding = false);
      }
    }
  }

  // ---------------------------------------------------------------------------
  // Build Methods
  // ---------------------------------------------------------------------------

  @override
  Widget build(BuildContext context) {
    return WillPopScope(
      // Prevent accidental back navigation
      onWillPop: () async {
        final shouldPop = await showDialog<bool>(
          context: context,
          builder: (context) => AlertDialog(
            title: const Text('Leave Lesson?'),
            content: const Text(
              'The lesson will continue tracking in the background. '
              'Are you sure you want to leave?',
            ),
            actions: [
              TextButton(
                onPressed: () => Navigator.of(context).pop(false),
                child: const Text('Stay'),
              ),
              TextButton(
                onPressed: () => Navigator.of(context).pop(true),
                child: const Text('Leave'),
              ),
            ],
          ),
        );
        return shouldPop ?? false;
      },
      child: Scaffold(
        body: SafeArea(
          child: Column(
            children: [
              // Header with lesson info
              _buildHeader(),

              // Main content area
              Expanded(
                child: _buildMainContent(),
              ),

              // Bottom action bar
              _buildBottomActionBar(),
            ],
          ),
        ),
      ),
    );
  }

  /// Build the header section.
  Widget _buildHeader() {
    return Consumer<LessonProvider>(
      builder: (context, lessonProvider, child) {
        final lesson = lessonProvider.currentLesson;

        return Container(
          padding: const EdgeInsets.all(16),
          decoration: BoxDecoration(
            color: Theme.of(context).cardColor,
            boxShadow: [
              BoxShadow(
                color: Colors.black.withOpacity(0.05),
                blurRadius: 4,
                offset: const Offset(0, 2),
              ),
            ],
          ),
          child: Row(
            children: [
              // Back button
              IconButton(
                icon: const Icon(Icons.arrow_back),
                onPressed: () async {
                  final shouldPop = await showDialog<bool>(
                    context: context,
                    builder: (context) => AlertDialog(
                      title: const Text('Leave Lesson?'),
                      content: const Text(
                        'The lesson will continue tracking. Are you sure?',
                      ),
                      actions: [
                        TextButton(
                          onPressed: () => Navigator.of(context).pop(false),
                          child: const Text('Stay'),
                        ),
                        TextButton(
                          onPressed: () => Navigator.of(context).pop(true),
                          child: const Text('Leave'),
                        ),
                      ],
                    ),
                  );
                  if (shouldPop == true && mounted) {
                    context.pop();
                  }
                },
              ),
              // Lesson info
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Text(
                      'Active Lesson',
                      style: TextStyle(
                        fontWeight: FontWeight.bold,
                        fontSize: 18,
                      ),
                    ),
                    if (lesson?.instructorName != null)
                      Text(
                        'with ${lesson!.instructorName}',
                        style: TextStyle(
                          color: Colors.grey[600],
                          fontSize: 14,
                        ),
                      ),
                  ],
                ),
              ),
              // Status indicator
              Consumer<LocationProvider>(
                builder: (context, locationProvider, child) {
                  final isTracking = locationProvider.isTracking;
                  final isPaused =
                      locationProvider.state == LocationState.paused;

                  return Container(
                    padding: const EdgeInsets.symmetric(
                      horizontal: 12,
                      vertical: 6,
                    ),
                    decoration: BoxDecoration(
                      color: isPaused
                          ? AppTheme.warningColor
                          : isTracking
                              ? AppTheme.successColor
                              : Colors.grey,
                      borderRadius: BorderRadius.circular(20),
                    ),
                    child: Row(
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        Icon(
                          isPaused ? Icons.pause : Icons.gps_fixed,
                          size: 14,
                          color: Colors.white,
                        ),
                        const SizedBox(width: 4),
                        Text(
                          isPaused ? 'PAUSED' : 'TRACKING',
                          style: const TextStyle(
                            color: Colors.white,
                            fontWeight: FontWeight.bold,
                            fontSize: 12,
                          ),
                        ),
                      ],
                    ),
                  );
                },
              ),
            ],
          ),
        );
      },
    );
  }

  /// Build the main content area with stats and map.
  Widget _buildMainContent() {
    return Consumer<LocationProvider>(
      builder: (context, locationProvider, child) {
        return SingleChildScrollView(
          padding: const EdgeInsets.all(16),
          child: Column(
            children: [
              // Speed gauge
              _buildSpeedGauge(locationProvider),
              const SizedBox(height: 24),

              // Stats row
              _buildStatsRow(locationProvider),
              const SizedBox(height: 24),

              // Map preview
              _buildMapPreview(),
              const SizedBox(height: 24),

              // Mistakes summary
              _buildMistakesSummary(),
            ],
          ),
        );
      },
    );
  }

  /// Build the speed gauge display.
  ///
  /// TODO: Implement the following:
  /// - Circular speed gauge widget
  /// - Current speed in large text
  /// - Speed limit indicator (if available)
  /// - Color coding based on segment type
  Widget _buildSpeedGauge(LocationProvider locationProvider) {
    final speed = locationProvider.currentSpeed;

    return Container(
      width: 200,
      height: 200,
      decoration: BoxDecoration(
        shape: BoxShape.circle,
        color: Colors.grey[100],
        boxShadow: [
          BoxShadow(
            color: Colors.black.withOpacity(0.1),
            blurRadius: 10,
            offset: const Offset(0, 4),
          ),
        ],
      ),
      child: Stack(
        alignment: Alignment.center,
        children: [
          // Speed value
          Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              Text(
                speed.toStringAsFixed(0),
                style: Theme.of(context).textTheme.displayLarge?.copyWith(
                      fontWeight: FontWeight.bold,
                    ),
              ),
              Text(
                'km/h',
                style: Theme.of(context).textTheme.titleMedium?.copyWith(
                      color: Colors.grey[600],
                    ),
              ),
            ],
          ),
          // Progress indicator around the circle
          Positioned.fill(
            child: CircularProgressIndicator(
              value: (speed / 120).clamp(0.0, 1.0),
              strokeWidth: 8,
              backgroundColor: Colors.grey[300],
              valueColor: AlwaysStoppedAnimation<Color>(
                _getSpeedColor(speed),
              ),
            ),
          ),
        ],
      ),
    );
  }

  /// Get color based on current speed.
  Color _getSpeedColor(double speed) {
    if (speed < 30) return AppTheme.successColor;
    if (speed < 60) return AppTheme.primaryColor;
    if (speed < 80) return AppTheme.warningColor;
    return AppTheme.errorColor;
  }

  /// Build the stats row with duration, distance, etc.
  Widget _buildStatsRow(LocationProvider locationProvider) {
    return Row(
      mainAxisAlignment: MainAxisAlignment.spaceEvenly,
      children: [
        _buildStatItem(
          icon: Icons.timer,
          label: 'Duration',
          value: _formatDuration(locationProvider.trackingDuration),
        ),
        _buildStatItem(
          icon: Icons.route,
          label: 'Distance',
          value: '${locationProvider.totalDistance.toStringAsFixed(1)} km',
        ),
        _buildStatItem(
          icon: Icons.speed,
          label: 'Avg Speed',
          value: '${locationProvider.averageSpeed.toStringAsFixed(0)} km/h',
        ),
      ],
    );
  }

  /// Build a single stat item.
  Widget _buildStatItem({
    required IconData icon,
    required String label,
    required String value,
  }) {
    return Column(
      children: [
        Icon(icon, size: 24, color: AppTheme.primaryColor),
        const SizedBox(height: 8),
        Text(
          value,
          style: Theme.of(context).textTheme.titleLarge?.copyWith(
                fontWeight: FontWeight.bold,
              ),
        ),
        Text(
          label,
          style: Theme.of(context).textTheme.bodySmall?.copyWith(
                color: Colors.grey[600],
              ),
        ),
      ],
    );
  }

  /// Build the map preview section.
  ///
  /// TODO: Implement the following:
  /// - Mini Google Map widget
  /// - Current position marker
  /// - Route polyline from recorded points
  /// - Tap to expand to full map view
  Widget _buildMapPreview() {
    return Card(
      child: InkWell(
        onTap: () => context.push('/lessons/${widget.lessonId}/map'),
        borderRadius: BorderRadius.circular(12),
        child: Container(
          height: 180,
          decoration: BoxDecoration(
            color: Colors.grey[200],
            borderRadius: BorderRadius.circular(12),
          ),
          child: Center(
            child: Column(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                Icon(
                  Icons.map_outlined,
                  size: 48,
                  color: Colors.grey[400],
                ),
                const SizedBox(height: 8),
                Text(
                  'View Route Map',
                  style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                        color: Colors.grey[600],
                      ),
                ),
                const SizedBox(height: 4),
                Consumer<LocationProvider>(
                  builder: (context, locationProvider, child) {
                    return Text(
                      '${locationProvider.routePoints.length} points recorded',
                      style: Theme.of(context).textTheme.bodySmall?.copyWith(
                            color: Colors.grey[500],
                          ),
                    );
                  },
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }

  /// Build the mistakes summary section.
  Widget _buildMistakesSummary() {
    return Consumer<LessonProvider>(
      builder: (context, lessonProvider, child) {
        final lesson = lessonProvider.currentLesson;
        final mistakeCount = lesson?.mistakeCount ?? 0;

        return Card(
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Row(
              children: [
                Container(
                  width: 48,
                  height: 48,
                  decoration: BoxDecoration(
                    color: mistakeCount > 0
                        ? AppTheme.warningColor.withOpacity(0.1)
                        : AppTheme.successColor.withOpacity(0.1),
                    borderRadius: BorderRadius.circular(12),
                  ),
                  child: Icon(
                    mistakeCount > 0
                        ? Icons.error_outline
                        : Icons.check_circle_outline,
                    color: mistakeCount > 0
                        ? AppTheme.warningColor
                        : AppTheme.successColor,
                  ),
                ),
                const SizedBox(width: 16),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        'Mistakes Recorded',
                        style: Theme.of(context).textTheme.titleSmall?.copyWith(
                              fontWeight: FontWeight.w600,
                            ),
                      ),
                      Text(
                        mistakeCount == 0
                            ? 'No mistakes yet - keep it up!'
                            : '$mistakeCount mistake${mistakeCount == 1 ? '' : 's'} recorded',
                        style: Theme.of(context).textTheme.bodySmall?.copyWith(
                              color: Colors.grey[600],
                            ),
                      ),
                    ],
                  ),
                ),
                TextButton(
                  onPressed: _navigateToAddMistake,
                  child: const Text('Add'),
                ),
              ],
            ),
          ),
        );
      },
    );
  }

  /// Build the bottom action bar.
  Widget _buildBottomActionBar() {
    return Consumer<LocationProvider>(
      builder: (context, locationProvider, child) {
        final isPaused = locationProvider.state == LocationState.paused;

        return Container(
          padding: const EdgeInsets.all(16),
          decoration: BoxDecoration(
            color: Theme.of(context).cardColor,
            boxShadow: [
              BoxShadow(
                color: Colors.black.withOpacity(0.1),
                blurRadius: 4,
                offset: const Offset(0, -2),
              ),
            ],
          ),
          child: SafeArea(
            top: false,
            child: Row(
              children: [
                // Pause/Resume button
                Expanded(
                  child: OutlinedButton.icon(
                    onPressed: _togglePause,
                    icon: Icon(isPaused ? Icons.play_arrow : Icons.pause),
                    label: Text(isPaused ? 'Resume' : 'Pause'),
                  ),
                ),
                const SizedBox(width: 12),
                // Add mistake button
                Expanded(
                  child: OutlinedButton.icon(
                    onPressed: _navigateToAddMistake,
                    icon: const Icon(Icons.add),
                    label: const Text('Mistake'),
                  ),
                ),
                const SizedBox(width: 12),
                // End lesson button
                Expanded(
                  child: ElevatedButton.icon(
                    onPressed: _isEnding ? null : _endLesson,
                    icon: _isEnding
                        ? const SizedBox(
                            height: 18,
                            width: 18,
                            child: CircularProgressIndicator(
                              strokeWidth: 2,
                              valueColor:
                                  AlwaysStoppedAnimation<Color>(Colors.white),
                            ),
                          )
                        : const Icon(Icons.stop),
                    label: const Text('End'),
                    style: ElevatedButton.styleFrom(
                      backgroundColor: AppTheme.errorColor,
                    ),
                  ),
                ),
              ],
            ),
          ),
        );
      },
    );
  }

  // ---------------------------------------------------------------------------
  // Utility Methods
  // ---------------------------------------------------------------------------

  /// Format duration for display.
  String _formatDuration(double minutes) {
    final hours = (minutes / 60).floor();
    final mins = (minutes % 60).floor();
    final secs = ((minutes % 1) * 60).floor();

    if (hours > 0) {
      return '$hours:${mins.toString().padLeft(2, '0')}:${secs.toString().padLeft(2, '0')}';
    }
    return '${mins.toString().padLeft(2, '0')}:${secs.toString().padLeft(2, '0')}';
  }
}
