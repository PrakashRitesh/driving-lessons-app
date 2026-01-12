// =============================================================================
// Home Screen
// =============================================================================
// Main dashboard screen displaying quick stats, recent lessons, and
// navigation to key features. This is the primary landing page after login.
// =============================================================================

import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';

import '../../config/routes.dart';
import '../../config/theme.dart';
import '../../models/lesson.dart';
import '../../providers/auth_provider.dart';
import '../../providers/lesson_provider.dart';
import '../../providers/insight_provider.dart';

/// Home screen with dashboard overview.
///
/// Features to implement:
/// - Welcome message with user name
/// - Quick stats cards (total lessons, hours driven, readiness score)
/// - Start new lesson button (prominent FAB)
/// - Recent lessons list (last 3-5 lessons)
/// - Weekly progress summary
/// - Quick action buttons (view insights, see all lessons)
/// - Pull to refresh functionality
class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  // ---------------------------------------------------------------------------
  // State Variables
  // ---------------------------------------------------------------------------

  /// Whether data is currently loading.
  bool _isLoading = false;

  // ---------------------------------------------------------------------------
  // Lifecycle Methods
  // ---------------------------------------------------------------------------

  @override
  void initState() {
    super.initState();
    // Load initial data when screen opens
    WidgetsBinding.instance.addPostFrameCallback((_) {
      _loadDashboardData();
    });
  }

  // ---------------------------------------------------------------------------
  // Data Loading
  // ---------------------------------------------------------------------------

  /// Load all dashboard data.
  ///
  /// TODO: Implement the following:
  /// 1. Load recent lessons from LessonProvider
  /// 2. Load readiness score from InsightProvider
  /// 3. Handle loading states and errors
  Future<void> _loadDashboardData() async {
    if (_isLoading) return;

    setState(() => _isLoading = true);

    try {
      final lessonProvider = context.read<LessonProvider>();
      final insightProvider = context.read<InsightProvider>();
      final authProvider = context.read<AuthProvider>();

      // Load lessons (first page)
      await lessonProvider.loadLessons(refresh: true);

      // Load readiness score if user is available
      if (authProvider.user != null) {
        await insightProvider.loadReadinessScore(authProvider.user!.id);
      }
    } finally {
      if (mounted) {
        setState(() => _isLoading = false);
      }
    }
  }

  // ---------------------------------------------------------------------------
  // Navigation
  // ---------------------------------------------------------------------------

  /// Navigate to create new lesson screen.
  void _navigateToCreateLesson() {
    context.push(Routes.createLesson);
  }

  /// Navigate to lesson detail screen.
  void _navigateToLessonDetail(String lessonId) {
    context.push('/lessons/$lessonId');
  }

  /// Navigate to profile screen.
  void _navigateToProfile() {
    context.push(Routes.profile);
  }

  // ---------------------------------------------------------------------------
  // Build Methods
  // ---------------------------------------------------------------------------

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Driving Lessons'),
        actions: [
          // Profile button
          IconButton(
            icon: const Icon(Icons.person_outline),
            onPressed: _navigateToProfile,
            tooltip: 'Profile',
          ),
        ],
      ),
      body: RefreshIndicator(
        onRefresh: _loadDashboardData,
        child: SingleChildScrollView(
          physics: const AlwaysScrollableScrollPhysics(),
          padding: const EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              // Welcome section
              _buildWelcomeSection(),
              const SizedBox(height: 24),

              // Quick stats cards
              _buildQuickStatsSection(),
              const SizedBox(height: 24),

              // Readiness score card
              _buildReadinessCard(),
              const SizedBox(height: 24),

              // Recent lessons section
              _buildRecentLessonsSection(),
              const SizedBox(height: 24),

              // Quick actions
              _buildQuickActionsSection(),
              const SizedBox(height: 80), // Space for FAB
            ],
          ),
        ),
      ),
      // Floating action button to start new lesson
      floatingActionButton: FloatingActionButton.extended(
        onPressed: _navigateToCreateLesson,
        icon: const Icon(Icons.add),
        label: const Text('New Lesson'),
        backgroundColor: AppTheme.primaryColor,
      ),
    );
  }

  /// Build the welcome section with user greeting.
  ///
  /// TODO: Implement the following:
  /// - Display personalized greeting based on time of day
  /// - Show user's first name
  Widget _buildWelcomeSection() {
    return Consumer<AuthProvider>(
      builder: (context, authProvider, child) {
        final user = authProvider.user;
        final firstName = user?.name.split(' ').first ?? 'Driver';
        final greeting = _getGreeting();

        return Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              '$greeting,',
              style: Theme.of(context).textTheme.bodyLarge?.copyWith(
                    color: Colors.grey[600],
                  ),
            ),
            Text(
              firstName,
              style: Theme.of(context).textTheme.headlineMedium?.copyWith(
                    fontWeight: FontWeight.bold,
                  ),
            ),
          ],
        );
      },
    );
  }

  /// Get greeting based on current time.
  String _getGreeting() {
    final hour = DateTime.now().hour;
    if (hour < 12) return 'Good morning';
    if (hour < 17) return 'Good afternoon';
    return 'Good evening';
  }

  /// Build the quick stats section with stat cards.
  ///
  /// TODO: Implement the following:
  /// - Total lessons count
  /// - Total hours driven (calculated from lesson durations)
  /// - Total distance driven
  /// - Average mistakes per lesson
  Widget _buildQuickStatsSection() {
    return Consumer<LessonProvider>(
      builder: (context, lessonProvider, child) {
        final lessons = lessonProvider.lessons;

        // Calculate stats from lessons
        final totalLessons = lessonProvider.totalLessons;
        final totalHours = _calculateTotalHours(lessons);
        final totalDistance = _calculateTotalDistance(lessons);

        return Row(
          children: [
            Expanded(
              child: _buildStatCard(
                icon: Icons.book,
                label: 'Lessons',
                value: totalLessons.toString(),
                color: AppTheme.primaryColor,
              ),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: _buildStatCard(
                icon: Icons.timer,
                label: 'Hours',
                value: totalHours.toStringAsFixed(1),
                color: AppTheme.accentColor,
              ),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: _buildStatCard(
                icon: Icons.route,
                label: 'Distance',
                value: '${totalDistance.toStringAsFixed(0)} km',
                color: AppTheme.successColor,
              ),
            ),
          ],
        );
      },
    );
  }

  /// Calculate total hours from lessons.
  double _calculateTotalHours(List<Lesson> lessons) {
    double totalMinutes = 0;
    for (final lesson in lessons) {
      totalMinutes += lesson.durationMinutes ?? 0;
    }
    return totalMinutes / 60;
  }

  /// Calculate total distance from lessons.
  double _calculateTotalDistance(List<Lesson> lessons) {
    double totalDistance = 0;
    for (final lesson in lessons) {
      totalDistance += lesson.totalDistanceKm ?? 0;
    }
    return totalDistance;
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
          children: [
            Icon(icon, color: color, size: 28),
            const SizedBox(height: 8),
            Text(
              value,
              style: Theme.of(context).textTheme.titleLarge?.copyWith(
                    fontWeight: FontWeight.bold,
                  ),
            ),
            const SizedBox(height: 4),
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

  /// Build the readiness score card.
  ///
  /// TODO: Implement the following:
  /// - Display current readiness score with circular progress
  /// - Show score label (e.g., "Ready", "Almost Ready", "Keep Practicing")
  /// - Trend indicator (up/down from previous)
  /// - Tap to navigate to readiness details
  Widget _buildReadinessCard() {
    return Consumer<InsightProvider>(
      builder: (context, insightProvider, child) {
        final score = insightProvider.readinessScore;

        return Card(
          child: InkWell(
            onTap: () => context.push(Routes.readiness),
            borderRadius: BorderRadius.circular(12),
            child: Padding(
              padding: const EdgeInsets.all(20),
              child: Row(
                children: [
                  // Score circle
                  SizedBox(
                    width: 80,
                    height: 80,
                    child: Stack(
                      alignment: Alignment.center,
                      children: [
                        // Background circle
                        CircularProgressIndicator(
                          value: (score?.score ?? 0) / 100,
                          strokeWidth: 8,
                          backgroundColor: Colors.grey[200],
                          valueColor: AlwaysStoppedAnimation<Color>(
                            AppTheme.getReadinessColor(score?.score ?? 0),
                          ),
                        ),
                        // Score text
                        Text(
                          '${score?.score ?? 0}',
                          style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                                fontWeight: FontWeight.bold,
                              ),
                        ),
                      ],
                    ),
                  ),
                  const SizedBox(width: 20),
                  // Score details
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          'Readiness Score',
                          style: Theme.of(context).textTheme.titleMedium?.copyWith(
                                fontWeight: FontWeight.bold,
                              ),
                        ),
                        const SizedBox(height: 4),
                        Text(
                          score?.label ?? 'No data yet',
                          style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                                color: AppTheme.getReadinessColor(score?.score ?? 0),
                              ),
                        ),
                        if (score?.changeFromPrevious != null) ...[
                          const SizedBox(height: 4),
                          Row(
                            children: [
                              Icon(
                                score!.isImproving
                                    ? Icons.trending_up
                                    : Icons.trending_down,
                                size: 16,
                                color: score.isImproving
                                    ? AppTheme.successColor
                                    : AppTheme.errorColor,
                              ),
                              const SizedBox(width: 4),
                              Text(
                                '${score.changeFromPrevious! > 0 ? '+' : ''}${score.changeFromPrevious} from last week',
                                style: Theme.of(context).textTheme.bodySmall,
                              ),
                            ],
                          ),
                        ],
                      ],
                    ),
                  ),
                  const Icon(Icons.chevron_right, color: Colors.grey),
                ],
              ),
            ),
          ),
        );
      },
    );
  }

  /// Build the recent lessons section.
  ///
  /// TODO: Implement the following:
  /// - Section header with "View All" button
  /// - List of 3-5 most recent lessons
  /// - Each lesson shows: date, duration, distance, mistake count
  /// - Tap to navigate to lesson detail
  Widget _buildRecentLessonsSection() {
    return Consumer<LessonProvider>(
      builder: (context, lessonProvider, child) {
        final lessons = lessonProvider.lessons.take(5).toList();

        return Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Section header
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Text(
                  'Recent Lessons',
                  style: Theme.of(context).textTheme.titleLarge?.copyWith(
                        fontWeight: FontWeight.bold,
                      ),
                ),
                TextButton(
                  onPressed: () => context.go(Routes.lessons),
                  child: const Text('View All'),
                ),
              ],
            ),
            const SizedBox(height: 8),

            // Lessons list or empty state
            if (_isLoading)
              const Center(
                child: Padding(
                  padding: EdgeInsets.all(32),
                  child: CircularProgressIndicator(),
                ),
              )
            else if (lessons.isEmpty)
              _buildEmptyLessonsState()
            else
              ...lessons.map((lesson) => _buildLessonCard(lesson)),
          ],
        );
      },
    );
  }

  /// Build empty state when no lessons exist.
  Widget _buildEmptyLessonsState() {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(32),
        child: Column(
          children: [
            Icon(
              Icons.directions_car_outlined,
              size: 48,
              color: Colors.grey[400],
            ),
            const SizedBox(height: 16),
            Text(
              'No lessons yet',
              style: Theme.of(context).textTheme.titleMedium?.copyWith(
                    color: Colors.grey[600],
                  ),
            ),
            const SizedBox(height: 8),
            Text(
              'Start your first driving lesson to track your progress',
              style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                    color: Colors.grey[500],
                  ),
              textAlign: TextAlign.center,
            ),
          ],
        ),
      ),
    );
  }

  /// Build a lesson card for the recent lessons list.
  Widget _buildLessonCard(Lesson lesson) {
    return Card(
      margin: const EdgeInsets.only(bottom: 8),
      child: InkWell(
        onTap: () => _navigateToLessonDetail(lesson.id),
        borderRadius: BorderRadius.circular(12),
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Row(
            children: [
              // Date indicator
              Container(
                width: 48,
                height: 48,
                decoration: BoxDecoration(
                  color: AppTheme.primaryColor.withOpacity(0.1),
                  borderRadius: BorderRadius.circular(8),
                ),
                child: Column(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    Text(
                      lesson.startTime.day.toString(),
                      style: Theme.of(context).textTheme.titleMedium?.copyWith(
                            fontWeight: FontWeight.bold,
                            color: AppTheme.primaryColor,
                          ),
                    ),
                    Text(
                      _getMonthAbbrev(lesson.startTime.month),
                      style: Theme.of(context).textTheme.bodySmall?.copyWith(
                            color: AppTheme.primaryColor,
                          ),
                    ),
                  ],
                ),
              ),
              const SizedBox(width: 16),
              // Lesson details
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      children: [
                        Text(
                          lesson.instructorName ?? 'Driving Lesson',
                          style: Theme.of(context).textTheme.titleSmall?.copyWith(
                                fontWeight: FontWeight.w600,
                              ),
                        ),
                        if (lesson.isActive) ...[
                          const SizedBox(width: 8),
                          Container(
                            padding: const EdgeInsets.symmetric(
                              horizontal: 6,
                              vertical: 2,
                            ),
                            decoration: BoxDecoration(
                              color: AppTheme.successColor,
                              borderRadius: BorderRadius.circular(4),
                            ),
                            child: const Text(
                              'ACTIVE',
                              style: TextStyle(
                                color: Colors.white,
                                fontSize: 10,
                                fontWeight: FontWeight.bold,
                              ),
                            ),
                          ),
                        ],
                      ],
                    ),
                    const SizedBox(height: 4),
                    Row(
                      children: [
                        Icon(Icons.timer_outlined,
                            size: 14, color: Colors.grey[600]),
                        const SizedBox(width: 4),
                        Text(
                          lesson.formattedDuration,
                          style: Theme.of(context).textTheme.bodySmall,
                        ),
                        const SizedBox(width: 12),
                        Icon(Icons.route, size: 14, color: Colors.grey[600]),
                        const SizedBox(width: 4),
                        Text(
                          lesson.formattedDistance,
                          style: Theme.of(context).textTheme.bodySmall,
                        ),
                        const SizedBox(width: 12),
                        Icon(Icons.error_outline,
                            size: 14, color: Colors.grey[600]),
                        const SizedBox(width: 4),
                        Text(
                          '${lesson.mistakeCount} mistakes',
                          style: Theme.of(context).textTheme.bodySmall,
                        ),
                      ],
                    ),
                  ],
                ),
              ),
              const Icon(Icons.chevron_right, color: Colors.grey),
            ],
          ),
        ),
      ),
    );
  }

  /// Get month abbreviation.
  String _getMonthAbbrev(int month) {
    const months = [
      'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
      'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'
    ];
    return months[month - 1];
  }

  /// Build quick actions section.
  ///
  /// TODO: Implement the following:
  /// - View insights button
  /// - See progress button
  /// - Settings button (future)
  Widget _buildQuickActionsSection() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          'Quick Actions',
          style: Theme.of(context).textTheme.titleLarge?.copyWith(
                fontWeight: FontWeight.bold,
              ),
        ),
        const SizedBox(height: 12),
        Row(
          children: [
            Expanded(
              child: _buildActionButton(
                icon: Icons.insights,
                label: 'View Insights',
                onTap: () => context.go(Routes.insights),
              ),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: _buildActionButton(
                icon: Icons.speed,
                label: 'Readiness',
                onTap: () => context.push(Routes.readiness),
              ),
            ),
          ],
        ),
      ],
    );
  }

  /// Build a quick action button.
  Widget _buildActionButton({
    required IconData icon,
    required String label,
    required VoidCallback onTap,
  }) {
    return Card(
      child: InkWell(
        onTap: onTap,
        borderRadius: BorderRadius.circular(12),
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Column(
            children: [
              Icon(icon, size: 32, color: AppTheme.primaryColor),
              const SizedBox(height: 8),
              Text(
                label,
                style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                      fontWeight: FontWeight.w600,
                    ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
