// =============================================================================
// Lessons List Screen
// =============================================================================
// Displays a paginated list of all driving lessons. Supports pull-to-refresh,
// infinite scrolling, and filtering/sorting options.
// =============================================================================

import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';

import '../../config/routes.dart';
import '../../config/theme.dart';
import '../../models/lesson.dart';
import '../../providers/lesson_provider.dart';

/// Screen displaying a paginated list of all lessons.
///
/// Features to implement:
/// - Paginated list with infinite scrolling
/// - Pull-to-refresh functionality
/// - Filter by date range, tags
/// - Sort by date, duration, distance
/// - Search by instructor name or notes
/// - Empty state with call-to-action
/// - Active lesson indicator at top
class LessonsListScreen extends StatefulWidget {
  const LessonsListScreen({super.key});

  @override
  State<LessonsListScreen> createState() => _LessonsListScreenState();
}

class _LessonsListScreenState extends State<LessonsListScreen> {
  // ---------------------------------------------------------------------------
  // State Variables
  // ---------------------------------------------------------------------------

  /// Scroll controller for detecting end of list.
  final _scrollController = ScrollController();

  /// Currently selected filter option.
  String _filterOption = 'all';

  /// Currently selected sort option.
  String _sortOption = 'date_desc';

  // ---------------------------------------------------------------------------
  // Lifecycle Methods
  // ---------------------------------------------------------------------------

  @override
  void initState() {
    super.initState();

    // Setup scroll listener for pagination
    _scrollController.addListener(_onScroll);

    // Load initial data
    WidgetsBinding.instance.addPostFrameCallback((_) {
      _loadLessons(refresh: true);
    });
  }

  @override
  void dispose() {
    _scrollController.dispose();
    super.dispose();
  }

  // ---------------------------------------------------------------------------
  // Data Loading
  // ---------------------------------------------------------------------------

  /// Load lessons with optional refresh.
  ///
  /// TODO: Implement the following:
  /// 1. Call LessonProvider.loadLessons()
  /// 2. Handle loading states
  /// 3. Apply current filters and sorting
  Future<void> _loadLessons({bool refresh = false}) async {
    final lessonProvider = context.read<LessonProvider>();

    await lessonProvider.loadLessons(
      refresh: refresh,
      activeOnly: _filterOption == 'active',
    );
  }

  /// Handle scroll events for pagination.
  ///
  /// TODO: Implement the following:
  /// 1. Detect when user scrolls near end of list
  /// 2. Load more lessons if available
  /// 3. Prevent multiple simultaneous loads
  void _onScroll() {
    if (!_scrollController.hasClients) return;

    final maxScroll = _scrollController.position.maxScrollExtent;
    final currentScroll = _scrollController.position.pixels;

    // Load more when user is near the bottom
    if (currentScroll >= maxScroll - 200) {
      final lessonProvider = context.read<LessonProvider>();
      if (!lessonProvider.isLoading && lessonProvider.hasMore) {
        _loadLessons();
      }
    }
  }

  // ---------------------------------------------------------------------------
  // Navigation
  // ---------------------------------------------------------------------------

  /// Navigate to lesson detail screen.
  void _navigateToLessonDetail(Lesson lesson) {
    context.push('/lessons/${lesson.id}');
  }

  /// Navigate to create lesson screen.
  void _navigateToCreateLesson() {
    context.push(Routes.createLesson);
  }

  // ---------------------------------------------------------------------------
  // Filter/Sort Actions
  // ---------------------------------------------------------------------------

  /// Show filter options dialog.
  ///
  /// TODO: Implement the following:
  /// - Filter by: All, Active only, Completed only
  /// - Filter by date range
  /// - Filter by tags
  void _showFilterDialog() {
    showModalBottomSheet(
      context: context,
      shape: const RoundedRectangleBorder(
        borderRadius: BorderRadius.vertical(top: Radius.circular(16)),
      ),
      builder: (context) => _buildFilterSheet(),
    );
  }

  /// Show sort options dialog.
  ///
  /// TODO: Implement the following:
  /// - Sort by: Date (newest/oldest), Duration, Distance, Mistakes
  void _showSortDialog() {
    showModalBottomSheet(
      context: context,
      shape: const RoundedRectangleBorder(
        borderRadius: BorderRadius.vertical(top: Radius.circular(16)),
      ),
      builder: (context) => _buildSortSheet(),
    );
  }

  // ---------------------------------------------------------------------------
  // Build Methods
  // ---------------------------------------------------------------------------

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Lessons'),
        actions: [
          // Filter button
          IconButton(
            icon: const Icon(Icons.filter_list),
            onPressed: _showFilterDialog,
            tooltip: 'Filter',
          ),
          // Sort button
          IconButton(
            icon: const Icon(Icons.sort),
            onPressed: _showSortDialog,
            tooltip: 'Sort',
          ),
        ],
      ),
      body: Consumer<LessonProvider>(
        builder: (context, lessonProvider, child) {
          return RefreshIndicator(
            onRefresh: () => _loadLessons(refresh: true),
            child: _buildLessonsList(lessonProvider),
          );
        },
      ),
      // FAB to create new lesson
      floatingActionButton: FloatingActionButton(
        onPressed: _navigateToCreateLesson,
        child: const Icon(Icons.add),
      ),
    );
  }

  /// Build the main lessons list.
  ///
  /// TODO: Implement the following:
  /// - Handle empty state
  /// - Handle loading state
  /// - Handle error state
  /// - Build lesson cards with pagination
  Widget _buildLessonsList(LessonProvider lessonProvider) {
    final lessons = lessonProvider.lessons;
    final isLoading = lessonProvider.isLoading;
    final error = lessonProvider.error;

    // Error state
    if (error != null && lessons.isEmpty) {
      return _buildErrorState(error);
    }

    // Empty state
    if (!isLoading && lessons.isEmpty) {
      return _buildEmptyState();
    }

    // Lessons list
    return ListView.builder(
      controller: _scrollController,
      padding: const EdgeInsets.all(16),
      itemCount: lessons.length + (lessonProvider.hasMore ? 1 : 0),
      itemBuilder: (context, index) {
        // Loading indicator at the end
        if (index >= lessons.length) {
          return const Center(
            child: Padding(
              padding: EdgeInsets.all(16),
              child: CircularProgressIndicator(),
            ),
          );
        }

        return _buildLessonCard(lessons[index]);
      },
    );
  }

  /// Build an individual lesson card.
  ///
  /// TODO: Implement the following:
  /// - Display lesson date and time
  /// - Show instructor name if available
  /// - Display duration, distance, mistake count
  /// - Show active indicator if lesson is in progress
  /// - Display tags as chips
  Widget _buildLessonCard(Lesson lesson) {
    return Card(
      margin: const EdgeInsets.only(bottom: 12),
      child: InkWell(
        onTap: () => _navigateToLessonDetail(lesson),
        borderRadius: BorderRadius.circular(12),
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              // Header row with date and status
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  // Date and time
                  Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        _formatDate(lesson.startTime),
                        style: Theme.of(context).textTheme.titleMedium?.copyWith(
                              fontWeight: FontWeight.bold,
                            ),
                      ),
                      Text(
                        _formatTime(lesson.startTime),
                        style: Theme.of(context).textTheme.bodySmall?.copyWith(
                              color: Colors.grey[600],
                            ),
                      ),
                    ],
                  ),
                  // Status badge
                  if (lesson.isActive)
                    Container(
                      padding: const EdgeInsets.symmetric(
                        horizontal: 12,
                        vertical: 6,
                      ),
                      decoration: BoxDecoration(
                        color: AppTheme.successColor,
                        borderRadius: BorderRadius.circular(20),
                      ),
                      child: const Row(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          Icon(
                            Icons.circle,
                            size: 8,
                            color: Colors.white,
                          ),
                          SizedBox(width: 6),
                          Text(
                            'ACTIVE',
                            style: TextStyle(
                              color: Colors.white,
                              fontSize: 12,
                              fontWeight: FontWeight.bold,
                            ),
                          ),
                        ],
                      ),
                    ),
                ],
              ),

              // Instructor name if available
              if (lesson.instructorName != null) ...[
                const SizedBox(height: 8),
                Row(
                  children: [
                    const Icon(Icons.person_outline, size: 16, color: Colors.grey),
                    const SizedBox(width: 4),
                    Text(
                      lesson.instructorName!,
                      style: Theme.of(context).textTheme.bodyMedium,
                    ),
                  ],
                ),
              ],

              const SizedBox(height: 12),

              // Stats row
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceAround,
                children: [
                  _buildStatItem(
                    icon: Icons.timer_outlined,
                    value: lesson.formattedDuration,
                    label: 'Duration',
                  ),
                  _buildStatItem(
                    icon: Icons.route,
                    value: lesson.formattedDistance,
                    label: 'Distance',
                  ),
                  _buildStatItem(
                    icon: Icons.speed,
                    value: lesson.formattedAvgSpeed,
                    label: 'Avg Speed',
                  ),
                  _buildStatItem(
                    icon: Icons.error_outline,
                    value: lesson.mistakeCount.toString(),
                    label: 'Mistakes',
                    valueColor: lesson.mistakeCount > 0
                        ? AppTheme.warningColor
                        : null,
                  ),
                ],
              ),

              // Tags if available
              if (lesson.tags.isNotEmpty) ...[
                const SizedBox(height: 12),
                Wrap(
                  spacing: 8,
                  runSpacing: 4,
                  children: lesson.tags.map((tag) {
                    return Chip(
                      label: Text(
                        tag,
                        style: const TextStyle(fontSize: 12),
                      ),
                      materialTapTargetSize: MaterialTapTargetSize.shrinkWrap,
                      visualDensity: VisualDensity.compact,
                      padding: EdgeInsets.zero,
                    );
                  }).toList(),
                ),
              ],
            ],
          ),
        ),
      ),
    );
  }

  /// Build a stat item for the lesson card.
  Widget _buildStatItem({
    required IconData icon,
    required String value,
    required String label,
    Color? valueColor,
  }) {
    return Column(
      children: [
        Icon(icon, size: 20, color: Colors.grey[600]),
        const SizedBox(height: 4),
        Text(
          value,
          style: Theme.of(context).textTheme.titleSmall?.copyWith(
                fontWeight: FontWeight.bold,
                color: valueColor,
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

  /// Build empty state widget.
  Widget _buildEmptyState() {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(32),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(
              Icons.directions_car_outlined,
              size: 80,
              color: Colors.grey[400],
            ),
            const SizedBox(height: 24),
            Text(
              'No Lessons Yet',
              style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                    fontWeight: FontWeight.bold,
                  ),
            ),
            const SizedBox(height: 8),
            Text(
              'Start tracking your driving lessons to see your progress and get personalized insights.',
              style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                    color: Colors.grey[600],
                  ),
              textAlign: TextAlign.center,
            ),
            const SizedBox(height: 24),
            ElevatedButton.icon(
              onPressed: _navigateToCreateLesson,
              icon: const Icon(Icons.add),
              label: const Text('Start First Lesson'),
            ),
          ],
        ),
      ),
    );
  }

  /// Build error state widget.
  Widget _buildErrorState(String error) {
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
              'Something went wrong',
              style: Theme.of(context).textTheme.titleLarge,
            ),
            const SizedBox(height: 8),
            Text(
              error,
              style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                    color: Colors.grey[600],
                  ),
              textAlign: TextAlign.center,
            ),
            const SizedBox(height: 24),
            ElevatedButton(
              onPressed: () => _loadLessons(refresh: true),
              child: const Text('Retry'),
            ),
          ],
        ),
      ),
    );
  }

  /// Build the filter bottom sheet.
  Widget _buildFilterSheet() {
    return Container(
      padding: const EdgeInsets.all(24),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            'Filter Lessons',
            style: Theme.of(context).textTheme.titleLarge?.copyWith(
                  fontWeight: FontWeight.bold,
                ),
          ),
          const SizedBox(height: 24),
          // Filter options
          _buildFilterOption('all', 'All Lessons', Icons.list),
          _buildFilterOption('active', 'Active Only', Icons.play_circle),
          _buildFilterOption('completed', 'Completed Only', Icons.check_circle),
          const SizedBox(height: 16),
        ],
      ),
    );
  }

  /// Build a filter option tile.
  Widget _buildFilterOption(String value, String label, IconData icon) {
    final isSelected = _filterOption == value;

    return ListTile(
      leading: Icon(
        icon,
        color: isSelected ? AppTheme.primaryColor : Colors.grey,
      ),
      title: Text(label),
      trailing: isSelected
          ? const Icon(Icons.check, color: AppTheme.primaryColor)
          : null,
      onTap: () {
        setState(() => _filterOption = value);
        Navigator.pop(context);
        _loadLessons(refresh: true);
      },
    );
  }

  /// Build the sort bottom sheet.
  Widget _buildSortSheet() {
    return Container(
      padding: const EdgeInsets.all(24),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            'Sort By',
            style: Theme.of(context).textTheme.titleLarge?.copyWith(
                  fontWeight: FontWeight.bold,
                ),
          ),
          const SizedBox(height: 24),
          // Sort options
          _buildSortOption('date_desc', 'Newest First', Icons.arrow_downward),
          _buildSortOption('date_asc', 'Oldest First', Icons.arrow_upward),
          _buildSortOption('duration', 'Duration', Icons.timer),
          _buildSortOption('distance', 'Distance', Icons.route),
          _buildSortOption('mistakes', 'Most Mistakes', Icons.error_outline),
          const SizedBox(height: 16),
        ],
      ),
    );
  }

  /// Build a sort option tile.
  Widget _buildSortOption(String value, String label, IconData icon) {
    final isSelected = _sortOption == value;

    return ListTile(
      leading: Icon(
        icon,
        color: isSelected ? AppTheme.primaryColor : Colors.grey,
      ),
      title: Text(label),
      trailing: isSelected
          ? const Icon(Icons.check, color: AppTheme.primaryColor)
          : null,
      onTap: () {
        setState(() => _sortOption = value);
        Navigator.pop(context);
        // TODO: Apply sorting and reload
        _loadLessons(refresh: true);
      },
    );
  }

  // ---------------------------------------------------------------------------
  // Utility Methods
  // ---------------------------------------------------------------------------

  /// Format date for display.
  String _formatDate(DateTime date) {
    final now = DateTime.now();
    final today = DateTime(now.year, now.month, now.day);
    final lessonDate = DateTime(date.year, date.month, date.day);

    if (lessonDate == today) {
      return 'Today';
    } else if (lessonDate == today.subtract(const Duration(days: 1))) {
      return 'Yesterday';
    } else {
      return '${date.day}/${date.month}/${date.year}';
    }
  }

  /// Format time for display.
  String _formatTime(DateTime date) {
    final hour = date.hour.toString().padLeft(2, '0');
    final minute = date.minute.toString().padLeft(2, '0');
    return '$hour:$minute';
  }
}
