// =============================================================================
// Lesson Detail Screen
// =============================================================================
// Displays detailed information about a specific driving lesson including
// statistics, route map preview, recorded mistakes, and notes.
// =============================================================================

import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';

import '../../config/theme.dart';
import '../../models/lesson.dart';
import '../../models/mistake.dart';
import '../../providers/lesson_provider.dart';

/// Screen displaying detailed information about a lesson.
///
/// Features to implement:
/// - Lesson summary header (date, duration, distance)
/// - Route map preview with tap to expand
/// - Statistics cards (speed, distance, time)
/// - Mistakes list with severity indicators
/// - Notes section (editable)
/// - Delete lesson option
/// - Share lesson summary
/// - If lesson is active, show continue button
class LessonDetailScreen extends StatefulWidget {
  /// The ID of the lesson to display.
  final String lessonId;

  const LessonDetailScreen({
    super.key,
    required this.lessonId,
  });

  @override
  State<LessonDetailScreen> createState() => _LessonDetailScreenState();
}

class _LessonDetailScreenState extends State<LessonDetailScreen> {
  // ---------------------------------------------------------------------------
  // State Variables
  // ---------------------------------------------------------------------------

  /// Whether data is loading.
  bool _isLoading = true;

  // ---------------------------------------------------------------------------
  // Lifecycle Methods
  // ---------------------------------------------------------------------------

  @override
  void initState() {
    super.initState();
    // Load lesson details
    WidgetsBinding.instance.addPostFrameCallback((_) {
      _loadLessonDetails();
    });
  }

  // ---------------------------------------------------------------------------
  // Data Loading
  // ---------------------------------------------------------------------------

  /// Load lesson details from the API.
  ///
  /// TODO: Implement the following:
  /// 1. Call LessonProvider.getLesson() with lessonId
  /// 2. Handle loading and error states
  /// 3. Update UI with lesson data
  Future<void> _loadLessonDetails() async {
    setState(() => _isLoading = true);

    try {
      final lessonProvider = context.read<LessonProvider>();
      await lessonProvider.getLesson(widget.lessonId);
    } finally {
      if (mounted) {
        setState(() => _isLoading = false);
      }
    }
  }

  // ---------------------------------------------------------------------------
  // Navigation
  // ---------------------------------------------------------------------------

  /// Navigate to active lesson screen to continue tracking.
  void _navigateToActiveLesson() {
    context.push('/lessons/${widget.lessonId}/active');
  }

  /// Navigate to add mistake screen.
  void _navigateToAddMistake() {
    context.push('/lessons/${widget.lessonId}/mistakes/add');
  }

  /// Navigate to route map screen.
  void _navigateToRouteMap() {
    context.push('/lessons/${widget.lessonId}/map');
  }

  // ---------------------------------------------------------------------------
  // Actions
  // ---------------------------------------------------------------------------

  /// Show delete confirmation dialog.
  ///
  /// TODO: Implement the following:
  /// 1. Show confirmation dialog
  /// 2. Call LessonProvider.deleteLesson() on confirm
  /// 3. Navigate back on success
  Future<void> _showDeleteDialog() async {
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Delete Lesson'),
        content: const Text(
          'Are you sure you want to delete this lesson? This action cannot be undone.',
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
            child: const Text('Delete'),
          ),
        ],
      ),
    );

    if (confirmed == true && mounted) {
      final lessonProvider = context.read<LessonProvider>();
      final success = await lessonProvider.deleteLesson(widget.lessonId);

      if (success && mounted) {
        context.pop();
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(
            content: Text('Lesson deleted'),
            backgroundColor: AppTheme.successColor,
          ),
        );
      }
    }
  }

  /// End an active lesson.
  ///
  /// TODO: Implement the following:
  /// 1. Show confirmation dialog
  /// 2. Call LessonProvider.endLesson()
  /// 3. Refresh lesson data
  Future<void> _endLesson() async {
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('End Lesson'),
        content: const Text('Are you sure you want to end this lesson?'),
        actions: [
          TextButton(
            onPressed: () => Navigator.of(context).pop(false),
            child: const Text('Cancel'),
          ),
          ElevatedButton(
            onPressed: () => Navigator.of(context).pop(true),
            child: const Text('End Lesson'),
          ),
        ],
      ),
    );

    if (confirmed == true && mounted) {
      final lessonProvider = context.read<LessonProvider>();
      await lessonProvider.endLesson(widget.lessonId);
      await _loadLessonDetails();
    }
  }

  // ---------------------------------------------------------------------------
  // Build Methods
  // ---------------------------------------------------------------------------

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Lesson Details'),
        actions: [
          // Delete button
          IconButton(
            icon: const Icon(Icons.delete_outline),
            onPressed: _showDeleteDialog,
            tooltip: 'Delete',
          ),
        ],
      ),
      body: Consumer<LessonProvider>(
        builder: (context, lessonProvider, child) {
          final lesson = lessonProvider.currentLesson;

          if (_isLoading) {
            return const Center(
              child: CircularProgressIndicator(),
            );
          }

          if (lesson == null) {
            return _buildErrorState();
          }

          return RefreshIndicator(
            onRefresh: _loadLessonDetails,
            child: SingleChildScrollView(
              physics: const AlwaysScrollableScrollPhysics(),
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  // Active lesson banner
                  if (lesson.isActive) _buildActiveBanner(lesson),

                  // Lesson header with date and time
                  _buildLessonHeader(lesson),
                  const SizedBox(height: 24),

                  // Statistics cards
                  _buildStatisticsSection(lesson),
                  const SizedBox(height: 24),

                  // Route map preview
                  _buildRouteMapPreview(lesson),
                  const SizedBox(height: 24),

                  // Mistakes section
                  _buildMistakesSection(lesson),
                  const SizedBox(height: 24),

                  // Notes section
                  _buildNotesSection(lesson),
                  const SizedBox(height: 24),

                  // Tags section
                  if (lesson.tags.isNotEmpty) ...[
                    _buildTagsSection(lesson),
                    const SizedBox(height: 24),
                  ],

                  // Action buttons for active lesson
                  if (lesson.isActive) ...[
                    _buildActiveActions(),
                    const SizedBox(height: 32),
                  ],
                ],
              ),
            ),
          );
        },
      ),
    );
  }

  /// Build active lesson banner.
  Widget _buildActiveBanner(Lesson lesson) {
    return Container(
      margin: const EdgeInsets.only(bottom: 16),
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: AppTheme.successColor.withOpacity(0.1),
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: AppTheme.successColor),
      ),
      child: Row(
        children: [
          Container(
            width: 12,
            height: 12,
            decoration: const BoxDecoration(
              color: AppTheme.successColor,
              shape: BoxShape.circle,
            ),
          ),
          const SizedBox(width: 12),
          const Expanded(
            child: Text(
              'This lesson is currently active',
              style: TextStyle(
                color: AppTheme.successColor,
                fontWeight: FontWeight.w600,
              ),
            ),
          ),
          TextButton(
            onPressed: _navigateToActiveLesson,
            child: const Text('Continue'),
          ),
        ],
      ),
    );
  }

  /// Build the lesson header section.
  Widget _buildLessonHeader(Lesson lesson) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        // Date and time
        Text(
          _formatFullDate(lesson.startTime),
          style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                fontWeight: FontWeight.bold,
              ),
        ),
        const SizedBox(height: 4),
        Text(
          _formatTimeRange(lesson.startTime, lesson.endTime),
          style: Theme.of(context).textTheme.bodyLarge?.copyWith(
                color: Colors.grey[600],
              ),
        ),
        // Instructor name if available
        if (lesson.instructorName != null) ...[
          const SizedBox(height: 8),
          Row(
            children: [
              const Icon(Icons.person_outline, size: 18, color: Colors.grey),
              const SizedBox(width: 8),
              Text(
                'Instructor: ${lesson.instructorName}',
                style: Theme.of(context).textTheme.bodyMedium,
              ),
            ],
          ),
        ],
      ],
    );
  }

  /// Build the statistics section with cards.
  ///
  /// TODO: Implement the following:
  /// - Duration card
  /// - Distance card
  /// - Average speed card
  /// - Max speed card
  Widget _buildStatisticsSection(Lesson lesson) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          'Statistics',
          style: Theme.of(context).textTheme.titleLarge?.copyWith(
                fontWeight: FontWeight.bold,
              ),
        ),
        const SizedBox(height: 12),
        GridView.count(
          crossAxisCount: 2,
          shrinkWrap: true,
          physics: const NeverScrollableScrollPhysics(),
          mainAxisSpacing: 12,
          crossAxisSpacing: 12,
          childAspectRatio: 1.5,
          children: [
            _buildStatCard(
              icon: Icons.timer,
              label: 'Duration',
              value: lesson.formattedDuration,
              color: AppTheme.primaryColor,
            ),
            _buildStatCard(
              icon: Icons.route,
              label: 'Distance',
              value: lesson.formattedDistance,
              color: AppTheme.accentColor,
            ),
            _buildStatCard(
              icon: Icons.speed,
              label: 'Avg Speed',
              value: lesson.formattedAvgSpeed,
              color: AppTheme.successColor,
            ),
            _buildStatCard(
              icon: Icons.speed,
              label: 'Max Speed',
              value: lesson.maxSpeedKmh != null
                  ? '${lesson.maxSpeedKmh!.toStringAsFixed(0)} km/h'
                  : '-',
              color: AppTheme.warningColor,
            ),
          ],
        ),
      ],
    );
  }

  /// Build a single stat card.
  Widget _buildStatCard({
    required IconData icon,
    required String label,
    required String value,
    required Color color,
  }) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(icon, color: color, size: 28),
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
        ),
      ),
    );
  }

  /// Build the route map preview section.
  ///
  /// TODO: Implement the following:
  /// - Display a static map image preview
  /// - Show tap hint to expand
  /// - Navigate to full map screen on tap
  Widget _buildRouteMapPreview(Lesson lesson) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          mainAxisAlignment: MainAxisAlignment.spaceBetween,
          children: [
            Text(
              'Route',
              style: Theme.of(context).textTheme.titleLarge?.copyWith(
                    fontWeight: FontWeight.bold,
                  ),
            ),
            TextButton.icon(
              onPressed: _navigateToRouteMap,
              icon: const Icon(Icons.fullscreen, size: 18),
              label: const Text('View Full Map'),
            ),
          ],
        ),
        const SizedBox(height: 12),
        // Map preview container
        InkWell(
          onTap: _navigateToRouteMap,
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
                    'Tap to view route map',
                    style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                          color: Colors.grey[600],
                        ),
                  ),
                ],
              ),
            ),
          ),
        ),
      ],
    );
  }

  /// Build the mistakes section.
  ///
  /// TODO: Implement the following:
  /// - List all recorded mistakes
  /// - Show category, severity, timestamp, location
  /// - Add delete option for each mistake
  Widget _buildMistakesSection(Lesson lesson) {
    final mistakes = lesson.mistakes ?? [];

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          mainAxisAlignment: MainAxisAlignment.spaceBetween,
          children: [
            Row(
              children: [
                Text(
                  'Mistakes',
                  style: Theme.of(context).textTheme.titleLarge?.copyWith(
                        fontWeight: FontWeight.bold,
                      ),
                ),
                const SizedBox(width: 8),
                Container(
                  padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
                  decoration: BoxDecoration(
                    color: lesson.mistakeCount > 0
                        ? AppTheme.warningColor
                        : AppTheme.successColor,
                    borderRadius: BorderRadius.circular(12),
                  ),
                  child: Text(
                    lesson.mistakeCount.toString(),
                    style: const TextStyle(
                      color: Colors.white,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                ),
              ],
            ),
            if (lesson.isActive)
              TextButton.icon(
                onPressed: _navigateToAddMistake,
                icon: const Icon(Icons.add, size: 18),
                label: const Text('Add'),
              ),
          ],
        ),
        const SizedBox(height: 12),

        if (mistakes.isEmpty)
          Card(
            child: Padding(
              padding: const EdgeInsets.all(24),
              child: Center(
                child: Column(
                  children: [
                    Icon(
                      Icons.check_circle_outline,
                      size: 48,
                      color: AppTheme.successColor.withOpacity(0.5),
                    ),
                    const SizedBox(height: 12),
                    Text(
                      'No mistakes recorded',
                      style: Theme.of(context).textTheme.bodyLarge?.copyWith(
                            color: Colors.grey[600],
                          ),
                    ),
                    if (lesson.isActive) ...[
                      const SizedBox(height: 8),
                      Text(
                        'Great job! Keep it up.',
                        style: Theme.of(context).textTheme.bodySmall,
                      ),
                    ],
                  ],
                ),
              ),
            ),
          )
        else
          ...mistakes.map((mistake) => _buildMistakeCard(mistake)),
      ],
    );
  }

  /// Build an individual mistake card.
  Widget _buildMistakeCard(Mistake mistake) {
    return Card(
      margin: const EdgeInsets.only(bottom: 8),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Severity indicator
            Container(
              width: 8,
              height: 40,
              decoration: BoxDecoration(
                color: AppTheme.getSeverityColor(mistake.severity),
                borderRadius: BorderRadius.circular(4),
              ),
            ),
            const SizedBox(width: 16),
            // Mistake details
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    mistake.categoryName,
                    style: Theme.of(context).textTheme.titleSmall?.copyWith(
                          fontWeight: FontWeight.w600,
                        ),
                  ),
                  const SizedBox(height: 4),
                  Row(
                    children: [
                      Text(
                        mistake.severityLabel,
                        style: Theme.of(context).textTheme.bodySmall?.copyWith(
                              color: AppTheme.getSeverityColor(mistake.severity),
                            ),
                      ),
                      if (mistake.timestamp != null) ...[
                        const SizedBox(width: 8),
                        Text(
                          '- ${_formatTime(mistake.timestamp!)}',
                          style: Theme.of(context).textTheme.bodySmall?.copyWith(
                                color: Colors.grey[600],
                              ),
                        ),
                      ],
                    ],
                  ),
                  if (mistake.description != null) ...[
                    const SizedBox(height: 8),
                    Text(
                      mistake.description!,
                      style: Theme.of(context).textTheme.bodySmall,
                    ),
                  ],
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }

  /// Build the notes section.
  Widget _buildNotesSection(Lesson lesson) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          'Notes',
          style: Theme.of(context).textTheme.titleLarge?.copyWith(
                fontWeight: FontWeight.bold,
              ),
        ),
        const SizedBox(height: 12),
        Card(
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Text(
              lesson.notes ?? 'No notes for this lesson.',
              style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                    color: lesson.notes != null ? null : Colors.grey[600],
                    fontStyle: lesson.notes != null ? null : FontStyle.italic,
                  ),
            ),
          ),
        ),
      ],
    );
  }

  /// Build the tags section.
  Widget _buildTagsSection(Lesson lesson) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          'Tags',
          style: Theme.of(context).textTheme.titleLarge?.copyWith(
                fontWeight: FontWeight.bold,
              ),
        ),
        const SizedBox(height: 12),
        Wrap(
          spacing: 8,
          runSpacing: 8,
          children: lesson.tags.map((tag) {
            return Chip(
              label: Text(tag),
            );
          }).toList(),
        ),
      ],
    );
  }

  /// Build action buttons for active lesson.
  Widget _buildActiveActions() {
    return Row(
      children: [
        Expanded(
          child: OutlinedButton.icon(
            onPressed: _navigateToAddMistake,
            icon: const Icon(Icons.add),
            label: const Text('Add Mistake'),
          ),
        ),
        const SizedBox(width: 12),
        Expanded(
          child: ElevatedButton.icon(
            onPressed: _endLesson,
            icon: const Icon(Icons.stop),
            label: const Text('End Lesson'),
            style: ElevatedButton.styleFrom(
              backgroundColor: AppTheme.errorColor,
            ),
          ),
        ),
      ],
    );
  }

  /// Build error state widget.
  Widget _buildErrorState() {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(32),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            const Icon(
              Icons.error_outline,
              size: 64,
              color: AppTheme.errorColor,
            ),
            const SizedBox(height: 16),
            Text(
              'Lesson not found',
              style: Theme.of(context).textTheme.titleLarge,
            ),
            const SizedBox(height: 24),
            ElevatedButton(
              onPressed: () => context.pop(),
              child: const Text('Go Back'),
            ),
          ],
        ),
      ),
    );
  }

  // ---------------------------------------------------------------------------
  // Utility Methods
  // ---------------------------------------------------------------------------

  /// Format full date for display.
  String _formatFullDate(DateTime date) {
    const weekdays = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
    const months = [
      'January', 'February', 'March', 'April', 'May', 'June',
      'July', 'August', 'September', 'October', 'November', 'December'
    ];

    final weekday = weekdays[date.weekday - 1];
    final month = months[date.month - 1];

    return '$weekday, $month ${date.day}, ${date.year}';
  }

  /// Format time range for display.
  String _formatTimeRange(DateTime start, DateTime? end) {
    final startTime = _formatTime(start);

    if (end != null) {
      final endTime = _formatTime(end);
      return '$startTime - $endTime';
    }

    return 'Started at $startTime';
  }

  /// Format time for display.
  String _formatTime(DateTime date) {
    final hour = date.hour.toString().padLeft(2, '0');
    final minute = date.minute.toString().padLeft(2, '0');
    return '$hour:$minute';
  }
}
