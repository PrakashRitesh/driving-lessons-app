// =============================================================================
// Route Map Screen
// =============================================================================
// Full-screen Google Maps view showing the lesson route, speed variations,
// and mistake locations. Supports zoom, pan, and route segment highlighting.
// =============================================================================

import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';
// TODO: Uncomment when google_maps_flutter is added to dependencies
// import 'package:google_maps_flutter/google_maps_flutter.dart';

import '../../config/theme.dart';
import '../../models/lesson.dart';
import '../../models/mistake.dart';
import '../../models/route_point.dart';
import '../../providers/lesson_provider.dart';
import '../../providers/location_provider.dart';

/// Full-screen map view for lesson route visualization.
///
/// Features to implement:
/// - Google Maps integration with route polyline
/// - Speed-colored route segments (green/yellow/red)
/// - Start and end location markers
/// - Mistake location markers with info windows
/// - Route statistics overlay
/// - Segment type highlighting (city/highway)
/// - Export/share route functionality
/// - Replay animation (future enhancement)
class RouteMapScreen extends StatefulWidget {
  /// The ID of the lesson to display the route for.
  final String lessonId;

  const RouteMapScreen({
    super.key,
    required this.lessonId,
  });

  @override
  State<RouteMapScreen> createState() => _RouteMapScreenState();
}

class _RouteMapScreenState extends State<RouteMapScreen> {
  // ---------------------------------------------------------------------------
  // State Variables
  // ---------------------------------------------------------------------------

  /// Google Maps controller.
  /// TODO: Uncomment when google_maps_flutter is added
  // GoogleMapController? _mapController;

  /// Whether to show speed coloring on the route.
  bool _showSpeedColors = true;

  /// Whether to show mistake markers.
  bool _showMistakes = true;

  /// Whether to show segment types (city/highway).
  bool _showSegments = false;

  /// Whether stats overlay is expanded.
  bool _statsExpanded = false;

  /// Whether data is loading.
  bool _isLoading = true;

  /// Route points for visualization.
  List<RoutePoint> _routePoints = [];

  /// Lesson mistakes for markers.
  List<Mistake> _mistakes = [];

  // ---------------------------------------------------------------------------
  // Lifecycle Methods
  // ---------------------------------------------------------------------------

  @override
  void initState() {
    super.initState();
    // Load route data
    WidgetsBinding.instance.addPostFrameCallback((_) {
      _loadRouteData();
    });
  }

  // ---------------------------------------------------------------------------
  // Data Loading
  // ---------------------------------------------------------------------------

  /// Load route data for the lesson.
  ///
  /// TODO: Implement the following:
  /// 1. Load route points from API or local cache
  /// 2. Load lesson details including mistakes
  /// 3. Calculate route bounds for initial camera position
  Future<void> _loadRouteData() async {
    setState(() => _isLoading = true);

    try {
      final lessonProvider = context.read<LessonProvider>();
      final locationProvider = context.read<LocationProvider>();

      // Load lesson details
      await lessonProvider.getLesson(widget.lessonId);
      final lesson = lessonProvider.currentLesson;

      if (lesson != null) {
        _mistakes = lesson.mistakes ?? [];
      }

      // Get route points from location provider if active lesson
      // Otherwise, would need to load from API
      _routePoints = locationProvider.routePoints;

      // TODO: Load route points from API for completed lessons
      // _routePoints = await apiService.getRoutePoints(widget.lessonId);
    } finally {
      if (mounted) {
        setState(() => _isLoading = false);
      }
    }
  }

  // ---------------------------------------------------------------------------
  // Map Actions
  // ---------------------------------------------------------------------------

  /// Handle map creation.
  ///
  /// TODO: Implement the following:
  /// 1. Store map controller reference
  /// 2. Set initial camera position based on route bounds
  /// 3. Add route polylines and markers
  void _onMapCreated(dynamic controller) {
    // _mapController = controller;
    _updateMapView();
  }

  /// Update map view with current options.
  void _updateMapView() {
    // TODO: Implement map updates based on current options
    // - Add/remove polylines
    // - Add/remove markers
    // - Update colors based on settings
  }

  /// Fit map to show entire route.
  void _fitRouteToScreen() {
    // TODO: Calculate route bounds and animate camera
  }

  /// Center map on a specific point.
  void _centerOnPoint(RoutePoint point) {
    // TODO: Animate camera to point location
  }

  /// Center map on a mistake location.
  void _centerOnMistake(Mistake mistake) {
    // TODO: Animate camera to mistake location and show info window
  }

  // ---------------------------------------------------------------------------
  // Build Methods
  // ---------------------------------------------------------------------------

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Route Map'),
        leading: IconButton(
          icon: const Icon(Icons.arrow_back),
          onPressed: () => context.pop(),
        ),
        actions: [
          // Map options
          IconButton(
            icon: const Icon(Icons.layers),
            onPressed: _showMapOptions,
            tooltip: 'Map Options',
          ),
          // Fit to screen
          IconButton(
            icon: const Icon(Icons.fit_screen),
            onPressed: _fitRouteToScreen,
            tooltip: 'Fit Route',
          ),
        ],
      ),
      body: Stack(
        children: [
          // Map view
          _buildMapView(),

          // Loading overlay
          if (_isLoading) _buildLoadingOverlay(),

          // Stats overlay
          Positioned(
            left: 16,
            right: 16,
            bottom: 16,
            child: _buildStatsOverlay(),
          ),

          // Legend
          Positioned(
            top: 16,
            right: 16,
            child: _buildLegend(),
          ),
        ],
      ),
    );
  }

  /// Build the Google Maps view.
  ///
  /// TODO: Implement the following:
  /// 1. Initialize GoogleMap widget
  /// 2. Add initial camera position
  /// 3. Add polylines for route segments
  /// 4. Add markers for start, end, and mistakes
  Widget _buildMapView() {
    // Placeholder until Google Maps is integrated
    return Container(
      color: Colors.grey[200],
      child: Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(
              Icons.map,
              size: 80,
              color: Colors.grey[400],
            ),
            const SizedBox(height: 24),
            Text(
              'Google Maps Integration',
              style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                    color: Colors.grey[600],
                  ),
            ),
            const SizedBox(height: 8),
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 32),
              child: Text(
                'The map will display your route with speed coloring, '
                'mistake markers, and segment highlighting.',
                style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                      color: Colors.grey[500],
                    ),
                textAlign: TextAlign.center,
              ),
            ),
            const SizedBox(height: 24),
            // Route summary
            _buildRouteSummary(),
          ],
        ),
      ),
    );
  }

  /// Build route summary for placeholder view.
  Widget _buildRouteSummary() {
    return Card(
      margin: const EdgeInsets.symmetric(horizontal: 32),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          children: [
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceAround,
              children: [
                _buildSummaryItem(
                  Icons.location_on,
                  '${_routePoints.length}',
                  'Points',
                ),
                _buildSummaryItem(
                  Icons.error_outline,
                  '${_mistakes.length}',
                  'Mistakes',
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }

  /// Build a summary item.
  Widget _buildSummaryItem(IconData icon, String value, String label) {
    return Column(
      children: [
        Icon(icon, color: AppTheme.primaryColor),
        const SizedBox(height: 4),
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

  /// Build the loading overlay.
  Widget _buildLoadingOverlay() {
    return Container(
      color: Colors.black.withOpacity(0.3),
      child: const Center(
        child: Card(
          child: Padding(
            padding: EdgeInsets.all(24),
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                CircularProgressIndicator(),
                SizedBox(height: 16),
                Text('Loading route data...'),
              ],
            ),
          ),
        ),
      ),
    );
  }

  /// Build the stats overlay.
  Widget _buildStatsOverlay() {
    return Consumer<LessonProvider>(
      builder: (context, lessonProvider, child) {
        final lesson = lessonProvider.currentLesson;

        if (lesson == null) {
          return const SizedBox.shrink();
        }

        return Card(
          child: InkWell(
            onTap: () => setState(() => _statsExpanded = !_statsExpanded),
            borderRadius: BorderRadius.circular(12),
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  // Header
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      Text(
                        'Route Statistics',
                        style: Theme.of(context).textTheme.titleMedium?.copyWith(
                              fontWeight: FontWeight.bold,
                            ),
                      ),
                      Icon(
                        _statsExpanded
                            ? Icons.keyboard_arrow_down
                            : Icons.keyboard_arrow_up,
                        color: Colors.grey,
                      ),
                    ],
                  ),

                  // Basic stats (always visible)
                  const SizedBox(height: 12),
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceAround,
                    children: [
                      _buildStatItem(
                        Icons.route,
                        lesson.formattedDistance,
                        'Distance',
                      ),
                      _buildStatItem(
                        Icons.timer,
                        lesson.formattedDuration,
                        'Duration',
                      ),
                      _buildStatItem(
                        Icons.speed,
                        lesson.formattedAvgSpeed,
                        'Avg Speed',
                      ),
                    ],
                  ),

                  // Expanded stats
                  if (_statsExpanded) ...[
                    const SizedBox(height: 16),
                    const Divider(),
                    const SizedBox(height: 12),
                    Row(
                      mainAxisAlignment: MainAxisAlignment.spaceAround,
                      children: [
                        _buildStatItem(
                          Icons.speed,
                          lesson.maxSpeedKmh != null
                              ? '${lesson.maxSpeedKmh!.toStringAsFixed(0)} km/h'
                              : '-',
                          'Max Speed',
                        ),
                        _buildStatItem(
                          Icons.error_outline,
                          '${lesson.mistakeCount}',
                          'Mistakes',
                        ),
                        _buildStatItem(
                          Icons.location_on,
                          '${_routePoints.length}',
                          'GPS Points',
                        ),
                      ],
                    ),
                  ],
                ],
              ),
            ),
          ),
        );
      },
    );
  }

  /// Build a stat item.
  Widget _buildStatItem(IconData icon, String value, String label) {
    return Column(
      children: [
        Icon(icon, size: 20, color: AppTheme.primaryColor),
        const SizedBox(height: 4),
        Text(
          value,
          style: Theme.of(context).textTheme.titleSmall?.copyWith(
                fontWeight: FontWeight.bold,
              ),
        ),
        Text(
          label,
          style: Theme.of(context).textTheme.bodySmall?.copyWith(
                color: Colors.grey[600],
                fontSize: 10,
              ),
        ),
      ],
    );
  }

  /// Build the map legend.
  Widget _buildLegend() {
    if (!_showSpeedColors && !_showSegments) {
      return const SizedBox.shrink();
    }

    return Card(
      child: Padding(
        padding: const EdgeInsets.all(12),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            if (_showSpeedColors) ...[
              Text(
                'Speed',
                style: Theme.of(context).textTheme.labelSmall?.copyWith(
                      fontWeight: FontWeight.bold,
                    ),
              ),
              const SizedBox(height: 4),
              _buildLegendItem(AppTheme.successColor, '< 30 km/h'),
              _buildLegendItem(AppTheme.primaryColor, '30-60 km/h'),
              _buildLegendItem(AppTheme.warningColor, '60-80 km/h'),
              _buildLegendItem(AppTheme.errorColor, '> 80 km/h'),
            ],
            if (_showSegments) ...[
              if (_showSpeedColors) const SizedBox(height: 12),
              Text(
                'Segments',
                style: Theme.of(context).textTheme.labelSmall?.copyWith(
                      fontWeight: FontWeight.bold,
                    ),
              ),
              const SizedBox(height: 4),
              _buildLegendItem(Colors.orange, 'Highway'),
              _buildLegendItem(Colors.blue, 'City'),
            ],
          ],
        ),
      ),
    );
  }

  /// Build a legend item.
  Widget _buildLegendItem(Color color, String label) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 2),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Container(
            width: 16,
            height: 4,
            decoration: BoxDecoration(
              color: color,
              borderRadius: BorderRadius.circular(2),
            ),
          ),
          const SizedBox(width: 8),
          Text(
            label,
            style: Theme.of(context).textTheme.bodySmall,
          ),
        ],
      ),
    );
  }

  /// Show map options bottom sheet.
  void _showMapOptions() {
    showModalBottomSheet(
      context: context,
      shape: const RoundedRectangleBorder(
        borderRadius: BorderRadius.vertical(top: Radius.circular(16)),
      ),
      builder: (context) => _buildMapOptionsSheet(),
    );
  }

  /// Build map options bottom sheet.
  Widget _buildMapOptionsSheet() {
    return StatefulBuilder(
      builder: (context, setSheetState) {
        return Container(
          padding: const EdgeInsets.all(24),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                'Map Options',
                style: Theme.of(context).textTheme.titleLarge?.copyWith(
                      fontWeight: FontWeight.bold,
                    ),
              ),
              const SizedBox(height: 24),

              // Speed colors toggle
              SwitchListTile(
                title: const Text('Speed Coloring'),
                subtitle: const Text('Color route by speed'),
                value: _showSpeedColors,
                onChanged: (value) {
                  setSheetState(() => _showSpeedColors = value);
                  setState(() {});
                  _updateMapView();
                },
              ),

              // Mistakes toggle
              SwitchListTile(
                title: const Text('Mistake Markers'),
                subtitle: const Text('Show mistake locations'),
                value: _showMistakes,
                onChanged: (value) {
                  setSheetState(() => _showMistakes = value);
                  setState(() {});
                  _updateMapView();
                },
              ),

              // Segments toggle
              SwitchListTile(
                title: const Text('Segment Types'),
                subtitle: const Text('Highlight city/highway segments'),
                value: _showSegments,
                onChanged: (value) {
                  setSheetState(() => _showSegments = value);
                  setState(() {});
                  _updateMapView();
                },
              ),

              const SizedBox(height: 16),
            ],
          ),
        );
      },
    );
  }
}
