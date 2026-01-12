// =============================================================================
// Add Mistake Screen
// =============================================================================
// Form screen for recording a driving mistake during a lesson. Supports
// category selection, severity rating, and optional notes.
// =============================================================================

import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';

import '../../config/theme.dart';
import '../../models/mistake.dart';
import '../../providers/lesson_provider.dart';
import '../../providers/location_provider.dart';

/// Screen for adding a mistake to a lesson.
///
/// Features to implement:
/// - Category selection with icons
/// - Severity slider (1-5)
/// - Optional description text
/// - Current location auto-capture
/// - Timestamp auto-set
/// - Quick add without leaving active lesson
class AddMistakeScreen extends StatefulWidget {
  /// The ID of the lesson to add the mistake to.
  final String lessonId;

  const AddMistakeScreen({
    super.key,
    required this.lessonId,
  });

  @override
  State<AddMistakeScreen> createState() => _AddMistakeScreenState();
}

class _AddMistakeScreenState extends State<AddMistakeScreen> {
  // ---------------------------------------------------------------------------
  // State Variables
  // ---------------------------------------------------------------------------

  /// Selected mistake category.
  MistakeCategory? _selectedCategory;

  /// Selected severity level (1-5).
  int _severity = 3;

  /// Controller for description text.
  final _descriptionController = TextEditingController();

  /// Whether submission is in progress.
  bool _isSubmitting = false;

  // ---------------------------------------------------------------------------
  // Lifecycle Methods
  // ---------------------------------------------------------------------------

  @override
  void initState() {
    super.initState();
    // Load mistake categories
    WidgetsBinding.instance.addPostFrameCallback((_) {
      _loadCategories();
    });
  }

  @override
  void dispose() {
    _descriptionController.dispose();
    super.dispose();
  }

  // ---------------------------------------------------------------------------
  // Data Loading
  // ---------------------------------------------------------------------------

  /// Load available mistake categories.
  ///
  /// TODO: Implement the following:
  /// 1. Call LessonProvider.loadMistakeCategories()
  /// 2. Handle loading state
  Future<void> _loadCategories() async {
    final lessonProvider = context.read<LessonProvider>();
    await lessonProvider.loadMistakeCategories();
  }

  // ---------------------------------------------------------------------------
  // Actions
  // ---------------------------------------------------------------------------

  /// Submit the mistake.
  ///
  /// TODO: Implement the following:
  /// 1. Validate category selection
  /// 2. Get current location from LocationProvider
  /// 3. Call LessonProvider.addMistake()
  /// 4. Navigate back on success
  Future<void> _submitMistake() async {
    if (_selectedCategory == null) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('Please select a mistake category'),
          backgroundColor: AppTheme.errorColor,
        ),
      );
      return;
    }

    setState(() => _isSubmitting = true);

    try {
      final lessonProvider = context.read<LessonProvider>();
      final locationProvider = context.read<LocationProvider>();

      // Get current location if available
      Map<String, dynamic>? location;
      final position = locationProvider.currentPosition;
      if (position != null) {
        location = {
          'type': 'Point',
          'coordinates': [position.longitude, position.latitude],
        };
      }

      final mistake = await lessonProvider.addMistake(
        widget.lessonId,
        categoryId: _selectedCategory!.id,
        description: _descriptionController.text.trim().isNotEmpty
            ? _descriptionController.text.trim()
            : null,
        severity: _severity,
        timestamp: DateTime.now(),
        location: location,
      );

      if (mistake != null && mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(
            content: Text('Mistake recorded'),
            backgroundColor: AppTheme.successColor,
          ),
        );
        context.pop();
      } else if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(lessonProvider.error ?? 'Failed to record mistake'),
            backgroundColor: AppTheme.errorColor,
          ),
        );
      }
    } finally {
      if (mounted) {
        setState(() => _isSubmitting = false);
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
        title: const Text('Record Mistake'),
        leading: IconButton(
          icon: const Icon(Icons.close),
          onPressed: () => context.pop(),
        ),
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            // Category selection
            _buildCategorySection(),
            const SizedBox(height: 24),

            // Severity selector
            _buildSeveritySection(),
            const SizedBox(height: 24),

            // Description field
            _buildDescriptionSection(),
            const SizedBox(height: 32),

            // Location info
            _buildLocationInfo(),
            const SizedBox(height: 32),

            // Submit button
            _buildSubmitButton(),
          ],
        ),
      ),
    );
  }

  /// Build the category selection section.
  ///
  /// TODO: Implement the following:
  /// - Grid of category buttons
  /// - Icon for each category
  /// - Highlight selected category
  Widget _buildCategorySection() {
    return Consumer<LessonProvider>(
      builder: (context, lessonProvider, child) {
        final categories = lessonProvider.mistakeCategories;

        return Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'Mistake Category',
              style: Theme.of(context).textTheme.titleLarge?.copyWith(
                    fontWeight: FontWeight.bold,
                  ),
            ),
            const SizedBox(height: 8),
            Text(
              'Select the type of mistake that occurred',
              style: Theme.of(context).textTheme.bodySmall?.copyWith(
                    color: Colors.grey[600],
                  ),
            ),
            const SizedBox(height: 16),

            if (categories.isEmpty)
              _buildLoadingCategories()
            else
              _buildCategoryGrid(categories),
          ],
        );
      },
    );
  }

  /// Build loading state for categories.
  Widget _buildLoadingCategories() {
    return const Center(
      child: Padding(
        padding: EdgeInsets.all(32),
        child: CircularProgressIndicator(),
      ),
    );
  }

  /// Build the category selection grid.
  Widget _buildCategoryGrid(List<MistakeCategory> categories) {
    return GridView.builder(
      shrinkWrap: true,
      physics: const NeverScrollableScrollPhysics(),
      gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
        crossAxisCount: 2,
        childAspectRatio: 2.5,
        crossAxisSpacing: 12,
        mainAxisSpacing: 12,
      ),
      itemCount: categories.length,
      itemBuilder: (context, index) {
        final category = categories[index];
        final isSelected = _selectedCategory?.id == category.id;

        return _buildCategoryCard(category, isSelected);
      },
    );
  }

  /// Build a single category card.
  Widget _buildCategoryCard(MistakeCategory category, bool isSelected) {
    return InkWell(
      onTap: () => setState(() => _selectedCategory = category),
      borderRadius: BorderRadius.circular(12),
      child: Container(
        padding: const EdgeInsets.all(12),
        decoration: BoxDecoration(
          color: isSelected
              ? AppTheme.primaryColor.withOpacity(0.1)
              : Colors.grey[100],
          borderRadius: BorderRadius.circular(12),
          border: Border.all(
            color: isSelected ? AppTheme.primaryColor : Colors.transparent,
            width: 2,
          ),
        ),
        child: Row(
          children: [
            Icon(
              _getCategoryIcon(category.name),
              color: isSelected ? AppTheme.primaryColor : Colors.grey[600],
              size: 24,
            ),
            const SizedBox(width: 8),
            Expanded(
              child: Text(
                category.displayName,
                style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                      fontWeight: isSelected ? FontWeight.bold : FontWeight.normal,
                      color: isSelected ? AppTheme.primaryColor : null,
                    ),
                overflow: TextOverflow.ellipsis,
              ),
            ),
            if (isSelected)
              const Icon(
                Icons.check_circle,
                color: AppTheme.primaryColor,
                size: 20,
              ),
          ],
        ),
      ),
    );
  }

  /// Get icon for a category.
  IconData _getCategoryIcon(String categoryName) {
    // Map category names to icons
    final iconMap = {
      'lane_change': Icons.swap_horiz,
      'following_distance': Icons.social_distance,
      'mirror_check': Icons.remove_red_eye,
      'signal_use': Icons.turn_right,
      'speed_control': Icons.speed,
      'observation': Icons.visibility,
      'steering': Icons.gamepad,
      'braking': Icons.stop,
      'gear_change': Icons.settings,
      'parking': Icons.local_parking,
      'junction': Icons.call_split,
      'roundabout': Icons.rotate_right,
      'hill_start': Icons.landscape,
      'reversing': Icons.undo,
      'emergency_stop': Icons.warning,
    };

    return iconMap[categoryName] ?? Icons.error_outline;
  }

  /// Build the severity selection section.
  ///
  /// TODO: Implement the following:
  /// - Slider or buttons for severity 1-5
  /// - Labels for each severity level
  /// - Color coding for severity
  Widget _buildSeveritySection() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          'Severity',
          style: Theme.of(context).textTheme.titleLarge?.copyWith(
                fontWeight: FontWeight.bold,
              ),
        ),
        const SizedBox(height: 8),
        Text(
          'How serious was this mistake?',
          style: Theme.of(context).textTheme.bodySmall?.copyWith(
                color: Colors.grey[600],
              ),
        ),
        const SizedBox(height: 16),

        // Severity selector
        Row(
          mainAxisAlignment: MainAxisAlignment.spaceBetween,
          children: List.generate(5, (index) {
            final level = index + 1;
            final isSelected = _severity == level;

            return GestureDetector(
              onTap: () => setState(() => _severity = level),
              child: Container(
                width: 56,
                height: 56,
                decoration: BoxDecoration(
                  color: isSelected
                      ? AppTheme.getSeverityColor(level)
                      : Colors.grey[100],
                  borderRadius: BorderRadius.circular(12),
                  border: Border.all(
                    color: isSelected
                        ? AppTheme.getSeverityColor(level)
                        : Colors.grey[300]!,
                    width: 2,
                  ),
                ),
                child: Column(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    Text(
                      level.toString(),
                      style: TextStyle(
                        fontSize: 18,
                        fontWeight: FontWeight.bold,
                        color: isSelected ? Colors.white : Colors.grey[600],
                      ),
                    ),
                  ],
                ),
              ),
            );
          }),
        ),
        const SizedBox(height: 12),

        // Severity label
        Center(
          child: Container(
            padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
            decoration: BoxDecoration(
              color: AppTheme.getSeverityColor(_severity).withOpacity(0.1),
              borderRadius: BorderRadius.circular(20),
            ),
            child: Text(
              _getSeverityLabel(_severity),
              style: TextStyle(
                color: AppTheme.getSeverityColor(_severity),
                fontWeight: FontWeight.bold,
              ),
            ),
          ),
        ),
      ],
    );
  }

  /// Get label for severity level.
  String _getSeverityLabel(int severity) {
    switch (severity) {
      case 1:
        return 'Minor - Small error, easily corrected';
      case 2:
        return 'Moderate - Noticeable but manageable';
      case 3:
        return 'Significant - Required intervention';
      case 4:
        return 'Major - Potentially dangerous';
      case 5:
        return 'Critical - Immediate danger';
      default:
        return 'Unknown';
    }
  }

  /// Build the description input section.
  Widget _buildDescriptionSection() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          'Description (Optional)',
          style: Theme.of(context).textTheme.titleLarge?.copyWith(
                fontWeight: FontWeight.bold,
              ),
        ),
        const SizedBox(height: 8),
        Text(
          'Add any additional notes about this mistake',
          style: Theme.of(context).textTheme.bodySmall?.copyWith(
                color: Colors.grey[600],
              ),
        ),
        const SizedBox(height: 16),
        TextFormField(
          controller: _descriptionController,
          maxLines: 3,
          decoration: const InputDecoration(
            hintText: 'Describe what happened...',
            alignLabelWithHint: true,
          ),
        ),
      ],
    );
  }

  /// Build the location info section.
  Widget _buildLocationInfo() {
    return Consumer<LocationProvider>(
      builder: (context, locationProvider, child) {
        final position = locationProvider.currentPosition;
        final hasLocation = position != null;

        return Card(
          color: hasLocation
              ? AppTheme.successColor.withOpacity(0.1)
              : Colors.grey[100],
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Row(
              children: [
                Icon(
                  hasLocation ? Icons.location_on : Icons.location_off,
                  color: hasLocation ? AppTheme.successColor : Colors.grey[600],
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        hasLocation ? 'Location Available' : 'Location Not Available',
                        style: Theme.of(context).textTheme.titleSmall?.copyWith(
                              fontWeight: FontWeight.w600,
                            ),
                      ),
                      Text(
                        hasLocation
                            ? 'Your current location will be saved with this mistake'
                            : 'Enable GPS tracking to record location',
                        style: Theme.of(context).textTheme.bodySmall?.copyWith(
                              color: Colors.grey[600],
                            ),
                      ),
                    ],
                  ),
                ),
              ],
            ),
          ),
        );
      },
    );
  }

  /// Build the submit button.
  Widget _buildSubmitButton() {
    return ElevatedButton(
      onPressed: _isSubmitting ? null : _submitMistake,
      style: ElevatedButton.styleFrom(
        padding: const EdgeInsets.symmetric(vertical: 16),
      ),
      child: _isSubmitting
          ? const SizedBox(
              height: 20,
              width: 20,
              child: CircularProgressIndicator(
                strokeWidth: 2,
                valueColor: AlwaysStoppedAnimation<Color>(Colors.white),
              ),
            )
          : const Text('Record Mistake'),
    );
  }
}
