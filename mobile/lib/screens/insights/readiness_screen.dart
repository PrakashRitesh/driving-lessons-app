// =============================================================================
// Readiness Screen
// =============================================================================
// Detailed readiness score view with gauge visualization, score breakdown,
// historical trends, and actionable insights.
// =============================================================================

import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';
import 'dart:math' as math;

import '../../config/theme.dart';
import '../../models/insight.dart';
import '../../providers/auth_provider.dart';
import '../../providers/insight_provider.dart';

/// Detailed readiness score screen.
///
/// Features to implement:
/// - Large animated gauge/speedometer showing score
/// - Score breakdown by category
/// - Trend chart showing score over time
/// - Comparison to previous period
/// - Key factors affecting score
/// - Quick tips for improvement
/// - Share readiness score option
class ReadinessScreen extends StatefulWidget {
  const ReadinessScreen({super.key});

  @override
  State<ReadinessScreen> createState() => _ReadinessScreenState();
}

class _ReadinessScreenState extends State<ReadinessScreen>
    with SingleTickerProviderStateMixin {
  // ---------------------------------------------------------------------------
  // State Variables
  // ---------------------------------------------------------------------------

  /// Animation controller for the gauge.
  late AnimationController _gaugeController;

  /// Animation for the gauge needle.
  late Animation<double> _gaugeAnimation;

  /// Selected period for analysis.
  int _selectedPeriod = 30;

  // ---------------------------------------------------------------------------
  // Lifecycle Methods
  // ---------------------------------------------------------------------------

  @override
  void initState() {
    super.initState();

    // Initialize gauge animation
    _gaugeController = AnimationController(
      duration: const Duration(milliseconds: 1500),
      vsync: this,
    );

    _gaugeAnimation = Tween<double>(
      begin: 0,
      end: 1,
    ).animate(CurvedAnimation(
      parent: _gaugeController,
      curve: Curves.elasticOut,
    ));

    // Load data and start animation
    WidgetsBinding.instance.addPostFrameCallback((_) {
      _loadReadinessData();
    });
  }

  @override
  void dispose() {
    _gaugeController.dispose();
    super.dispose();
  }

  // ---------------------------------------------------------------------------
  // Data Loading
  // ---------------------------------------------------------------------------

  /// Load readiness score data.
  ///
  /// TODO: Implement the following:
  /// 1. Load current readiness score
  /// 2. Load historical data for trend
  /// 3. Start gauge animation
  Future<void> _loadReadinessData() async {
    final insightProvider = context.read<InsightProvider>();
    final authProvider = context.read<AuthProvider>();

    if (authProvider.user != null) {
      await insightProvider.loadReadinessScore(
        authProvider.user!.id,
        periodDays: _selectedPeriod,
      );

      // Start gauge animation after data loads
      _gaugeController.forward(from: 0);
    }
  }

  // ---------------------------------------------------------------------------
  // Build Methods
  // ---------------------------------------------------------------------------

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Readiness Score'),
        leading: IconButton(
          icon: const Icon(Icons.arrow_back),
          onPressed: () => context.pop(),
        ),
        actions: [
          IconButton(
            icon: const Icon(Icons.share),
            onPressed: _shareReadinessScore,
            tooltip: 'Share',
          ),
        ],
      ),
      body: Consumer<InsightProvider>(
        builder: (context, insightProvider, child) {
          if (insightProvider.isLoading && insightProvider.readinessScore == null) {
            return const Center(
              child: CircularProgressIndicator(),
            );
          }

          final score = insightProvider.readinessScore;

          if (score == null) {
            return _buildEmptyState();
          }

          return RefreshIndicator(
            onRefresh: _loadReadinessData,
            child: SingleChildScrollView(
              physics: const AlwaysScrollableScrollPhysics(),
              padding: const EdgeInsets.all(16),
              child: Column(
                children: [
                  // Period selector
                  _buildPeriodSelector(),
                  const SizedBox(height: 24),

                  // Main gauge
                  _buildGaugeSection(score),
                  const SizedBox(height: 32),

                  // Score label and trend
                  _buildScoreLabelSection(score),
                  const SizedBox(height: 32),

                  // Key factors
                  _buildKeyFactorsSection(score),
                  const SizedBox(height: 24),

                  // Improvement tips
                  _buildImprovementTips(score),
                  const SizedBox(height: 24),

                  // Score breakdown
                  _buildScoreBreakdown(),
                  const SizedBox(height: 32),
                ],
              ),
            ),
          );
        },
      ),
    );
  }

  /// Build period selector.
  Widget _buildPeriodSelector() {
    return Row(
      mainAxisAlignment: MainAxisAlignment.center,
      children: [
        _buildPeriodChip(7, '7 Days'),
        const SizedBox(width: 8),
        _buildPeriodChip(30, '30 Days'),
        const SizedBox(width: 8),
        _buildPeriodChip(90, '90 Days'),
      ],
    );
  }

  /// Build a period chip.
  Widget _buildPeriodChip(int days, String label) {
    final isSelected = _selectedPeriod == days;

    return FilterChip(
      label: Text(label),
      selected: isSelected,
      onSelected: (_) {
        setState(() => _selectedPeriod = days);
        _loadReadinessData();
      },
      selectedColor: AppTheme.primaryColor.withOpacity(0.2),
      checkmarkColor: AppTheme.primaryColor,
    );
  }

  /// Build the main gauge section.
  ///
  /// TODO: Implement the following:
  /// - Animated semi-circular gauge
  /// - Score displayed in center
  /// - Color gradient based on score
  /// - Animated needle or fill
  Widget _buildGaugeSection(ReadinessScore score) {
    return AnimatedBuilder(
      animation: _gaugeAnimation,
      builder: (context, child) {
        return Column(
          children: [
            // Gauge widget
            SizedBox(
              width: 280,
              height: 180,
              child: CustomPaint(
                painter: _GaugePainter(
                  score: score.score,
                  animationValue: _gaugeAnimation.value,
                ),
                child: Center(
                  child: Padding(
                    padding: const EdgeInsets.only(top: 40),
                    child: Column(
                      mainAxisAlignment: MainAxisAlignment.center,
                      children: [
                        Text(
                          '${(score.score * _gaugeAnimation.value).round()}',
                          style: Theme.of(context).textTheme.displayLarge?.copyWith(
                                fontWeight: FontWeight.bold,
                                color: AppTheme.getReadinessColor(score.score),
                              ),
                        ),
                        Text(
                          'out of 100',
                          style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                                color: Colors.grey[600],
                              ),
                        ),
                      ],
                    ),
                  ),
                ),
              ),
            ),
          ],
        );
      },
    );
  }

  /// Build the score label section.
  Widget _buildScoreLabelSection(ReadinessScore score) {
    return Column(
      children: [
        // Label
        Container(
          padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 12),
          decoration: BoxDecoration(
            color: AppTheme.getReadinessColor(score.score).withOpacity(0.1),
            borderRadius: BorderRadius.circular(30),
          ),
          child: Text(
            score.label,
            style: Theme.of(context).textTheme.titleLarge?.copyWith(
                  color: AppTheme.getReadinessColor(score.score),
                  fontWeight: FontWeight.bold,
                ),
          ),
        ),
        const SizedBox(height: 16),

        // Trend indicator
        if (score.changeFromPrevious != null) ...[
          Row(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              Icon(
                score.isImproving
                    ? Icons.trending_up
                    : score.isDeclining
                        ? Icons.trending_down
                        : Icons.trending_flat,
                color: score.isImproving
                    ? AppTheme.successColor
                    : score.isDeclining
                        ? AppTheme.errorColor
                        : Colors.grey,
                size: 24,
              ),
              const SizedBox(width: 8),
              Text(
                '${score.changeFromPrevious! > 0 ? '+' : ''}${score.changeFromPrevious} points from previous period',
                style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                      color: score.isImproving
                          ? AppTheme.successColor
                          : score.isDeclining
                              ? AppTheme.errorColor
                              : Colors.grey[600],
                    ),
              ),
            ],
          ),
        ],
      ],
    );
  }

  /// Build key factors section.
  Widget _buildKeyFactorsSection(ReadinessScore score) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(20),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'Key Factors',
              style: Theme.of(context).textTheme.titleMedium?.copyWith(
                    fontWeight: FontWeight.bold,
                  ),
            ),
            const SizedBox(height: 16),

            // Top strength
            if (score.topStrength != null)
              _buildFactorItem(
                icon: Icons.thumb_up,
                color: AppTheme.successColor,
                title: 'Top Strength',
                value: score.topStrength!,
              ),

            const SizedBox(height: 12),

            // Top weakness
            if (score.topWeakness != null)
              _buildFactorItem(
                icon: Icons.priority_high,
                color: AppTheme.warningColor,
                title: 'Needs Improvement',
                value: score.topWeakness!,
              ),
          ],
        ),
      ),
    );
  }

  /// Build a factor item.
  Widget _buildFactorItem({
    required IconData icon,
    required Color color,
    required String title,
    required String value,
  }) {
    return Row(
      children: [
        Container(
          width: 40,
          height: 40,
          decoration: BoxDecoration(
            color: color.withOpacity(0.1),
            borderRadius: BorderRadius.circular(8),
          ),
          child: Icon(icon, color: color, size: 20),
        ),
        const SizedBox(width: 16),
        Expanded(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                title,
                style: Theme.of(context).textTheme.bodySmall?.copyWith(
                      color: Colors.grey[600],
                    ),
              ),
              Text(
                value,
                style: Theme.of(context).textTheme.titleSmall?.copyWith(
                      fontWeight: FontWeight.w600,
                    ),
              ),
            ],
          ),
        ),
      ],
    );
  }

  /// Build improvement tips section.
  Widget _buildImprovementTips(ReadinessScore score) {
    if (score.recommendation == null) {
      return const SizedBox.shrink();
    }

    return Card(
      color: AppTheme.primaryColor.withOpacity(0.05),
      child: Padding(
        padding: const EdgeInsets.all(20),
        child: Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Container(
              width: 40,
              height: 40,
              decoration: BoxDecoration(
                color: AppTheme.primaryColor.withOpacity(0.1),
                borderRadius: BorderRadius.circular(8),
              ),
              child: const Icon(
                Icons.lightbulb,
                color: AppTheme.primaryColor,
                size: 20,
              ),
            ),
            const SizedBox(width: 16),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    'Recommendation',
                    style: Theme.of(context).textTheme.titleSmall?.copyWith(
                          fontWeight: FontWeight.bold,
                        ),
                  ),
                  const SizedBox(height: 4),
                  Text(
                    score.recommendation!,
                    style: Theme.of(context).textTheme.bodyMedium,
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }

  /// Build score breakdown section.
  ///
  /// TODO: Implement the following:
  /// - Breakdown by skill category
  /// - Progress bars for each category
  /// - Historical comparison
  Widget _buildScoreBreakdown() {
    // Placeholder categories - in real implementation, these would come from API
    final categories = [
      _CategoryScore('Lane Discipline', 85, AppTheme.successColor),
      _CategoryScore('Observation', 72, AppTheme.primaryColor),
      _CategoryScore('Speed Control', 68, AppTheme.primaryColor),
      _CategoryScore('Mirror Checks', 60, AppTheme.warningColor),
      _CategoryScore('Signaling', 55, AppTheme.warningColor),
    ];

    return Card(
      child: Padding(
        padding: const EdgeInsets.all(20),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'Score Breakdown',
              style: Theme.of(context).textTheme.titleMedium?.copyWith(
                    fontWeight: FontWeight.bold,
                  ),
            ),
            const SizedBox(height: 8),
            Text(
              'Performance by category',
              style: Theme.of(context).textTheme.bodySmall?.copyWith(
                    color: Colors.grey[600],
                  ),
            ),
            const SizedBox(height: 20),

            ...categories.map((cat) => _buildCategoryProgress(cat)),
          ],
        ),
      ),
    );
  }

  /// Build a category progress bar.
  Widget _buildCategoryProgress(_CategoryScore category) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 16),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Text(
                category.name,
                style: Theme.of(context).textTheme.bodyMedium,
              ),
              Text(
                '${category.score}%',
                style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                      fontWeight: FontWeight.bold,
                      color: category.color,
                    ),
              ),
            ],
          ),
          const SizedBox(height: 8),
          LinearProgressIndicator(
            value: category.score / 100,
            backgroundColor: Colors.grey[200],
            valueColor: AlwaysStoppedAnimation<Color>(category.color),
            minHeight: 8,
            borderRadius: BorderRadius.circular(4),
          ),
        ],
      ),
    );
  }

  /// Build empty state.
  Widget _buildEmptyState() {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(32),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(
              Icons.speed,
              size: 80,
              color: Colors.grey[400],
            ),
            const SizedBox(height: 24),
            Text(
              'No Readiness Data',
              style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                    fontWeight: FontWeight.bold,
                  ),
            ),
            const SizedBox(height: 8),
            Text(
              'Complete some driving lessons to calculate your readiness score.',
              style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                    color: Colors.grey[600],
                  ),
              textAlign: TextAlign.center,
            ),
          ],
        ),
      ),
    );
  }

  // ---------------------------------------------------------------------------
  // Actions
  // ---------------------------------------------------------------------------

  /// Share readiness score.
  ///
  /// TODO: Implement the following:
  /// 1. Generate shareable image or text
  /// 2. Use share_plus package to share
  void _shareReadinessScore() {
    final score = context.read<InsightProvider>().readinessScore;
    if (score == null) return;

    // TODO: Implement sharing functionality
    ScaffoldMessenger.of(context).showSnackBar(
      const SnackBar(
        content: Text('Share functionality coming soon!'),
      ),
    );
  }
}

// =============================================================================
// Helper Classes
// =============================================================================

/// Custom painter for the gauge.
class _GaugePainter extends CustomPainter {
  final int score;
  final double animationValue;

  _GaugePainter({
    required this.score,
    required this.animationValue,
  });

  @override
  void paint(Canvas canvas, Size size) {
    final center = Offset(size.width / 2, size.height);
    final radius = size.width / 2 - 20;

    // Draw background arc
    final backgroundPaint = Paint()
      ..color = Colors.grey[200]!
      ..style = PaintingStyle.stroke
      ..strokeWidth = 20
      ..strokeCap = StrokeCap.round;

    canvas.drawArc(
      Rect.fromCircle(center: center, radius: radius),
      math.pi,
      math.pi,
      false,
      backgroundPaint,
    );

    // Draw score arc with gradient
    final scoreAngle = math.pi * (score / 100) * animationValue;
    final scoreColor = AppTheme.getReadinessColor(score);

    final scorePaint = Paint()
      ..color = scoreColor
      ..style = PaintingStyle.stroke
      ..strokeWidth = 20
      ..strokeCap = StrokeCap.round;

    canvas.drawArc(
      Rect.fromCircle(center: center, radius: radius),
      math.pi,
      scoreAngle,
      false,
      scorePaint,
    );

    // Draw tick marks
    final tickPaint = Paint()
      ..color = Colors.grey[400]!
      ..style = PaintingStyle.stroke
      ..strokeWidth = 2;

    for (var i = 0; i <= 10; i++) {
      final angle = math.pi + (math.pi * i / 10);
      final innerRadius = radius - 25;
      final outerRadius = radius + 5;

      final start = Offset(
        center.dx + innerRadius * math.cos(angle),
        center.dy + innerRadius * math.sin(angle),
      );
      final end = Offset(
        center.dx + outerRadius * math.cos(angle),
        center.dy + outerRadius * math.sin(angle),
      );

      canvas.drawLine(start, end, tickPaint);
    }
  }

  @override
  bool shouldRepaint(_GaugePainter oldDelegate) {
    return oldDelegate.score != score ||
        oldDelegate.animationValue != animationValue;
  }
}

/// Category score data class.
class _CategoryScore {
  final String name;
  final int score;
  final Color color;

  _CategoryScore(this.name, this.score, this.color);
}
