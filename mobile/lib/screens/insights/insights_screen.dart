// =============================================================================
// Insights Screen
// =============================================================================
// AI-generated insights dashboard showing performance analysis, strengths,
// weaknesses, and personalized recommendations.
// =============================================================================

import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';

import '../../config/routes.dart';
import '../../config/theme.dart';
import '../../models/insight.dart';
import '../../providers/auth_provider.dart';
import '../../providers/insight_provider.dart';

/// AI Insights dashboard screen.
///
/// Features to implement:
/// - Readiness score summary card
/// - Strengths and weaknesses lists
/// - AI-generated summary text
/// - Practice recommendations
/// - Insight history with trends
/// - Regenerate insight button
/// - Period selection (7/30/90 days)
class InsightsScreen extends StatefulWidget {
  const InsightsScreen({super.key});

  @override
  State<InsightsScreen> createState() => _InsightsScreenState();
}

class _InsightsScreenState extends State<InsightsScreen> {
  // ---------------------------------------------------------------------------
  // State Variables
  // ---------------------------------------------------------------------------

  /// Selected analysis period in days.
  int _selectedPeriod = 30;

  /// Whether insights are being generated.
  bool _isGenerating = false;

  // ---------------------------------------------------------------------------
  // Lifecycle Methods
  // ---------------------------------------------------------------------------

  @override
  void initState() {
    super.initState();
    // Load initial insights
    WidgetsBinding.instance.addPostFrameCallback((_) {
      _loadInsights();
    });
  }

  // ---------------------------------------------------------------------------
  // Data Loading
  // ---------------------------------------------------------------------------

  /// Load or generate insights.
  ///
  /// TODO: Implement the following:
  /// 1. Load existing insights from InsightProvider
  /// 2. If no insights exist, prompt user to generate
  /// 3. Handle loading and error states
  Future<void> _loadInsights() async {
    final insightProvider = context.read<InsightProvider>();
    final authProvider = context.read<AuthProvider>();

    if (authProvider.user != null) {
      await insightProvider.loadInsightHistory(authProvider.user!.id);
    }
  }

  /// Generate new insights.
  ///
  /// TODO: Implement the following:
  /// 1. Call InsightProvider.generateInsight()
  /// 2. Show loading indicator
  /// 3. Handle errors and display results
  Future<void> _generateInsights({bool force = false}) async {
    setState(() => _isGenerating = true);

    try {
      final insightProvider = context.read<InsightProvider>();

      await insightProvider.generateInsight(
        periodDays: _selectedPeriod,
        forceRegenerate: force,
      );

      if (insightProvider.error != null && mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(insightProvider.error!),
            backgroundColor: AppTheme.errorColor,
          ),
        );
      }
    } finally {
      if (mounted) {
        setState(() => _isGenerating = false);
      }
    }
  }

  // ---------------------------------------------------------------------------
  // Build Methods
  // ---------------------------------------------------------------------------

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Insights'),
        actions: [
          // Refresh button
          IconButton(
            icon: const Icon(Icons.refresh),
            onPressed: _isGenerating ? null : () => _generateInsights(force: true),
            tooltip: 'Regenerate Insights',
          ),
        ],
      ),
      body: Consumer<InsightProvider>(
        builder: (context, insightProvider, child) {
          if (insightProvider.isLoading && insightProvider.latestInsight == null) {
            return const Center(
              child: CircularProgressIndicator(),
            );
          }

          final insight = insightProvider.latestInsight;

          if (insight == null) {
            return _buildEmptyState();
          }

          return RefreshIndicator(
            onRefresh: () => _generateInsights(force: true),
            child: SingleChildScrollView(
              physics: const AlwaysScrollableScrollPhysics(),
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  // Period selector
                  _buildPeriodSelector(),
                  const SizedBox(height: 24),

                  // Readiness score card
                  _buildReadinessCard(insight),
                  const SizedBox(height: 24),

                  // AI Summary
                  _buildAiSummary(insight),
                  const SizedBox(height: 24),

                  // Strengths section
                  _buildStrengthsSection(insight),
                  const SizedBox(height: 24),

                  // Weaknesses section
                  _buildWeaknessesSection(insight),
                  const SizedBox(height: 24),

                  // Recommendations section
                  _buildRecommendationsSection(insight),
                  const SizedBox(height: 24),

                  // Stats summary
                  _buildStatsSummary(insight),
                  const SizedBox(height: 32),
                ],
              ),
            ),
          );
        },
      ),
    );
  }

  /// Build period selector chips.
  Widget _buildPeriodSelector() {
    return Row(
      children: [
        Text(
          'Analysis Period:',
          style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                fontWeight: FontWeight.w600,
              ),
        ),
        const SizedBox(width: 12),
        Expanded(
          child: SingleChildScrollView(
            scrollDirection: Axis.horizontal,
            child: Row(
              children: [
                _buildPeriodChip(7, 'Week'),
                const SizedBox(width: 8),
                _buildPeriodChip(30, 'Month'),
                const SizedBox(width: 8),
                _buildPeriodChip(90, '3 Months'),
              ],
            ),
          ),
        ),
      ],
    );
  }

  /// Build a period selection chip.
  Widget _buildPeriodChip(int days, String label) {
    final isSelected = _selectedPeriod == days;

    return FilterChip(
      label: Text(label),
      selected: isSelected,
      onSelected: (_) {
        setState(() => _selectedPeriod = days);
        _generateInsights();
      },
      selectedColor: AppTheme.primaryColor.withOpacity(0.2),
      checkmarkColor: AppTheme.primaryColor,
    );
  }

  /// Build the readiness score card.
  Widget _buildReadinessCard(Insight insight) {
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
                width: 100,
                height: 100,
                child: Stack(
                  alignment: Alignment.center,
                  children: [
                    CircularProgressIndicator(
                      value: insight.readinessScore / 100,
                      strokeWidth: 10,
                      backgroundColor: Colors.grey[200],
                      valueColor: AlwaysStoppedAnimation<Color>(
                        AppTheme.getReadinessColor(insight.readinessScore),
                      ),
                    ),
                    Column(
                      mainAxisAlignment: MainAxisAlignment.center,
                      children: [
                        Text(
                          '${insight.readinessScore}',
                          style: Theme.of(context).textTheme.headlineMedium?.copyWith(
                                fontWeight: FontWeight.bold,
                              ),
                        ),
                        Text(
                          'out of 100',
                          style: Theme.of(context).textTheme.bodySmall?.copyWith(
                                color: Colors.grey[600],
                              ),
                        ),
                      ],
                    ),
                  ],
                ),
              ),
              const SizedBox(width: 24),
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
                      insight.readinessLabel,
                      style: Theme.of(context).textTheme.titleLarge?.copyWith(
                            color: AppTheme.getReadinessColor(insight.readinessScore),
                            fontWeight: FontWeight.w600,
                          ),
                    ),
                    const SizedBox(height: 8),
                    Text(
                      'Tap for detailed breakdown',
                      style: Theme.of(context).textTheme.bodySmall?.copyWith(
                            color: Colors.grey[600],
                          ),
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

  /// Build the AI-generated summary section.
  Widget _buildAiSummary(Insight insight) {
    if (insight.summaryText == null) {
      return const SizedBox.shrink();
    }

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          children: [
            Icon(Icons.auto_awesome, color: AppTheme.primaryColor, size: 20),
            const SizedBox(width: 8),
            Text(
              'AI Analysis',
              style: Theme.of(context).textTheme.titleLarge?.copyWith(
                    fontWeight: FontWeight.bold,
                  ),
            ),
          ],
        ),
        const SizedBox(height: 12),
        Card(
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Text(
              insight.summaryText!,
              style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                    height: 1.5,
                  ),
            ),
          ),
        ),
      ],
    );
  }

  /// Build the strengths section.
  Widget _buildStrengthsSection(Insight insight) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          children: [
            const Icon(Icons.thumb_up, color: AppTheme.successColor, size: 20),
            const SizedBox(width: 8),
            Text(
              'Strengths',
              style: Theme.of(context).textTheme.titleLarge?.copyWith(
                    fontWeight: FontWeight.bold,
                  ),
            ),
          ],
        ),
        const SizedBox(height: 12),

        if (insight.strengths.isEmpty)
          _buildEmptySection('Keep practicing to identify your strengths!')
        else
          ...insight.strengths.map((item) => _buildStrengthCard(item)),
      ],
    );
  }

  /// Build a strength card.
  Widget _buildStrengthCard(InsightItem item) {
    return Card(
      margin: const EdgeInsets.only(bottom: 8),
      color: AppTheme.successColor.withOpacity(0.05),
      child: ListTile(
        leading: Container(
          width: 40,
          height: 40,
          decoration: BoxDecoration(
            color: AppTheme.successColor.withOpacity(0.2),
            borderRadius: BorderRadius.circular(8),
          ),
          child: const Icon(
            Icons.check_circle,
            color: AppTheme.successColor,
          ),
        ),
        title: Text(
          item.area,
          style: const TextStyle(fontWeight: FontWeight.w600),
        ),
        subtitle: item.note != null ? Text(item.note!) : null,
      ),
    );
  }

  /// Build the weaknesses section.
  Widget _buildWeaknessesSection(Insight insight) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          children: [
            const Icon(Icons.priority_high, color: AppTheme.warningColor, size: 20),
            const SizedBox(width: 8),
            Text(
              'Areas for Improvement',
              style: Theme.of(context).textTheme.titleLarge?.copyWith(
                    fontWeight: FontWeight.bold,
                  ),
            ),
          ],
        ),
        const SizedBox(height: 12),

        if (insight.weaknesses.isEmpty)
          _buildEmptySection('No significant weaknesses identified!')
        else
          ...insight.weaknesses.map((item) => _buildWeaknessCard(item)),
      ],
    );
  }

  /// Build a weakness card.
  Widget _buildWeaknessCard(InsightItem item) {
    return Card(
      margin: const EdgeInsets.only(bottom: 8),
      color: AppTheme.warningColor.withOpacity(0.05),
      child: ListTile(
        leading: Container(
          width: 40,
          height: 40,
          decoration: BoxDecoration(
            color: AppTheme.warningColor.withOpacity(0.2),
            borderRadius: BorderRadius.circular(8),
          ),
          child: Center(
            child: Text(
              '${item.count ?? 0}',
              style: const TextStyle(
                color: AppTheme.warningColor,
                fontWeight: FontWeight.bold,
              ),
            ),
          ),
        ),
        title: Text(
          item.area,
          style: const TextStyle(fontWeight: FontWeight.w600),
        ),
        subtitle: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            if (item.note != null) Text(item.note!),
            if (item.avgSeverity != null)
              Text(
                'Avg severity: ${item.avgSeverity!.toStringAsFixed(1)}',
                style: Theme.of(context).textTheme.bodySmall?.copyWith(
                      color: AppTheme.getSeverityColor(item.avgSeverity!.round()),
                    ),
              ),
          ],
        ),
      ),
    );
  }

  /// Build the recommendations section.
  Widget _buildRecommendationsSection(Insight insight) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          children: [
            const Icon(Icons.lightbulb, color: AppTheme.accentColor, size: 20),
            const SizedBox(width: 8),
            Text(
              'Recommendations',
              style: Theme.of(context).textTheme.titleLarge?.copyWith(
                    fontWeight: FontWeight.bold,
                  ),
            ),
          ],
        ),
        const SizedBox(height: 12),

        if (insight.recommendations.isEmpty)
          _buildEmptySection('Keep practicing to get personalized recommendations!')
        else
          ...insight.recommendations.map((rec) => _buildRecommendationCard(rec)),
      ],
    );
  }

  /// Build a recommendation card.
  Widget _buildRecommendationCard(Recommendation recommendation) {
    final priorityColor = _getPriorityColor(recommendation.priority);

    return Card(
      margin: const EdgeInsets.only(bottom: 8),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Priority indicator
            Container(
              width: 8,
              height: 40,
              decoration: BoxDecoration(
                color: priorityColor,
                borderRadius: BorderRadius.circular(4),
              ),
            ),
            const SizedBox(width: 16),
            // Recommendation text
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    children: [
                      Container(
                        padding: const EdgeInsets.symmetric(
                          horizontal: 8,
                          vertical: 2,
                        ),
                        decoration: BoxDecoration(
                          color: priorityColor.withOpacity(0.1),
                          borderRadius: BorderRadius.circular(4),
                        ),
                        child: Text(
                          recommendation.priority.toUpperCase(),
                          style: TextStyle(
                            color: priorityColor,
                            fontSize: 10,
                            fontWeight: FontWeight.bold,
                          ),
                        ),
                      ),
                      if (recommendation.relatedArea != null) ...[
                        const SizedBox(width: 8),
                        Text(
                          recommendation.relatedArea!,
                          style: Theme.of(context).textTheme.bodySmall?.copyWith(
                                color: Colors.grey[600],
                              ),
                        ),
                      ],
                    ],
                  ),
                  const SizedBox(height: 8),
                  Text(
                    recommendation.text,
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

  /// Get color for priority level.
  Color _getPriorityColor(String priority) {
    switch (priority.toLowerCase()) {
      case 'high':
        return AppTheme.errorColor;
      case 'medium':
        return AppTheme.warningColor;
      case 'low':
        return AppTheme.successColor;
      default:
        return Colors.grey;
    }
  }

  /// Build the stats summary section.
  Widget _buildStatsSummary(Insight insight) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'Analysis Summary',
              style: Theme.of(context).textTheme.titleMedium?.copyWith(
                    fontWeight: FontWeight.bold,
                  ),
            ),
            const SizedBox(height: 16),
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceAround,
              children: [
                _buildStatItem(
                  Icons.book,
                  '${insight.lessonCount}',
                  'Lessons',
                ),
                _buildStatItem(
                  Icons.error_outline,
                  '${insight.totalMistakes}',
                  'Mistakes',
                ),
                _buildStatItem(
                  Icons.date_range,
                  '${_selectedPeriod}d',
                  'Period',
                ),
              ],
            ),
            const SizedBox(height: 12),
            Text(
              'Last updated: ${_formatDate(insight.createdAt)}',
              style: Theme.of(context).textTheme.bodySmall?.copyWith(
                    color: Colors.grey[600],
                  ),
            ),
          ],
        ),
      ),
    );
  }

  /// Build a stat item.
  Widget _buildStatItem(IconData icon, String value, String label) {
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

  /// Build empty section placeholder.
  Widget _buildEmptySection(String message) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Center(
          child: Text(
            message,
            style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                  color: Colors.grey[600],
                  fontStyle: FontStyle.italic,
                ),
            textAlign: TextAlign.center,
          ),
        ),
      ),
    );
  }

  /// Build empty state when no insights exist.
  Widget _buildEmptyState() {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(32),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(
              Icons.insights,
              size: 80,
              color: Colors.grey[400],
            ),
            const SizedBox(height: 24),
            Text(
              'No Insights Yet',
              style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                    fontWeight: FontWeight.bold,
                  ),
            ),
            const SizedBox(height: 8),
            Text(
              'Complete a few driving lessons to generate AI-powered insights about your progress.',
              style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                    color: Colors.grey[600],
                  ),
              textAlign: TextAlign.center,
            ),
            const SizedBox(height: 24),
            ElevatedButton.icon(
              onPressed: _isGenerating ? null : _generateInsights,
              icon: _isGenerating
                  ? const SizedBox(
                      height: 18,
                      width: 18,
                      child: CircularProgressIndicator(
                        strokeWidth: 2,
                        valueColor: AlwaysStoppedAnimation<Color>(Colors.white),
                      ),
                    )
                  : const Icon(Icons.auto_awesome),
              label: Text(_isGenerating ? 'Generating...' : 'Generate Insights'),
            ),
          ],
        ),
      ),
    );
  }

  // ---------------------------------------------------------------------------
  // Utility Methods
  // ---------------------------------------------------------------------------

  /// Format date for display.
  String _formatDate(DateTime date) {
    return '${date.day}/${date.month}/${date.year} at ${date.hour.toString().padLeft(2, '0')}:${date.minute.toString().padLeft(2, '0')}';
  }
}
