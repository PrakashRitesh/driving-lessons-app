// =============================================================================
// Create Lesson Screen
// =============================================================================
// Form screen for creating a new driving lesson. Captures initial lesson
// details and optionally starts GPS tracking immediately.
// =============================================================================

import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';

import '../../config/constants.dart';
import '../../config/theme.dart';
import '../../providers/lesson_provider.dart';
import '../../providers/location_provider.dart';

/// Screen for creating a new driving lesson.
///
/// Features to implement:
/// - Instructor name input (optional)
/// - Date and time picker (defaults to now)
/// - Tags selection (predefined + custom)
/// - Notes input (optional)
/// - Option to start GPS tracking immediately
/// - Location permission request if tracking enabled
/// - Create and navigate to active lesson screen
class CreateLessonScreen extends StatefulWidget {
  const CreateLessonScreen({super.key});

  @override
  State<CreateLessonScreen> createState() => _CreateLessonScreenState();
}

class _CreateLessonScreenState extends State<CreateLessonScreen> {
  // ---------------------------------------------------------------------------
  // State Variables
  // ---------------------------------------------------------------------------

  /// Form key for validation.
  final _formKey = GlobalKey<FormState>();

  /// Controller for instructor name.
  final _instructorController = TextEditingController();

  /// Controller for notes.
  final _notesController = TextEditingController();

  /// Selected start date/time.
  DateTime _startTime = DateTime.now();

  /// Selected tags.
  final List<String> _selectedTags = [];

  /// Whether to start GPS tracking immediately.
  bool _startTracking = true;

  /// Whether creation is in progress.
  bool _isCreating = false;

  // ---------------------------------------------------------------------------
  // Lifecycle Methods
  // ---------------------------------------------------------------------------

  @override
  void dispose() {
    _instructorController.dispose();
    _notesController.dispose();
    super.dispose();
  }

  // ---------------------------------------------------------------------------
  // Form Actions
  // ---------------------------------------------------------------------------

  /// Create the lesson and optionally start tracking.
  ///
  /// TODO: Implement the following:
  /// 1. Validate form
  /// 2. If tracking enabled, check location permissions
  /// 3. Get current location for start_location
  /// 4. Call LessonProvider.createLesson()
  /// 5. Navigate to active lesson screen or lesson detail
  Future<void> _createLesson() async {
    if (!_formKey.currentState!.validate()) return;

    setState(() => _isCreating = true);

    try {
      final lessonProvider = context.read<LessonProvider>();
      final locationProvider = context.read<LocationProvider>();

      Map<String, dynamic>? startLocation;

      // Get current location if tracking is enabled
      if (_startTracking) {
        final hasPermission = await locationProvider.checkPermissions();

        if (!hasPermission && mounted) {
          ScaffoldMessenger.of(context).showSnackBar(
            SnackBar(
              content: Text(locationProvider.error ?? 'Location permission required'),
              backgroundColor: AppTheme.errorColor,
            ),
          );
          setState(() => _isCreating = false);
          return;
        }

        // Get current position for start location
        final position = locationProvider.currentPosition;
        if (position != null) {
          startLocation = {
            'type': 'Point',
            'coordinates': [position.longitude, position.latitude],
          };
        }
      }

      // Create the lesson
      final lesson = await lessonProvider.createLesson(
        instructorName: _instructorController.text.trim().isNotEmpty
            ? _instructorController.text.trim()
            : null,
        startTime: _startTime,
        startLocation: startLocation,
        notes: _notesController.text.trim().isNotEmpty
            ? _notesController.text.trim()
            : null,
        tags: _selectedTags.isNotEmpty ? _selectedTags : null,
      );

      if (lesson != null && mounted) {
        if (_startTracking) {
          // Start tracking and navigate to active lesson screen
          await locationProvider.startTracking();
          context.go('/lessons/${lesson.id}/active');
        } else {
          // Navigate to lesson detail screen
          context.go('/lessons/${lesson.id}');
        }
      } else if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(lessonProvider.error ?? 'Failed to create lesson'),
            backgroundColor: AppTheme.errorColor,
          ),
        );
      }
    } finally {
      if (mounted) {
        setState(() => _isCreating = false);
      }
    }
  }

  /// Show date and time picker.
  ///
  /// TODO: Implement the following:
  /// 1. Show date picker
  /// 2. Show time picker
  /// 3. Update _startTime with selected values
  Future<void> _selectDateTime() async {
    // Show date picker
    final date = await showDatePicker(
      context: context,
      initialDate: _startTime,
      firstDate: DateTime.now().subtract(const Duration(days: 365)),
      lastDate: DateTime.now().add(const Duration(days: 1)),
    );

    if (date == null || !mounted) return;

    // Show time picker
    final time = await showTimePicker(
      context: context,
      initialTime: TimeOfDay.fromDateTime(_startTime),
    );

    if (time == null || !mounted) return;

    // Combine date and time
    setState(() {
      _startTime = DateTime(
        date.year,
        date.month,
        date.day,
        time.hour,
        time.minute,
      );
    });
  }

  /// Toggle a tag selection.
  void _toggleTag(String tag) {
    setState(() {
      if (_selectedTags.contains(tag)) {
        _selectedTags.remove(tag);
      } else {
        _selectedTags.add(tag);
      }
    });
  }

  // ---------------------------------------------------------------------------
  // Build Methods
  // ---------------------------------------------------------------------------

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('New Lesson'),
        leading: IconButton(
          icon: const Icon(Icons.close),
          onPressed: () => context.pop(),
        ),
      ),
      body: Form(
        key: _formKey,
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(24),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              // Instructions
              _buildInstructionsCard(),
              const SizedBox(height: 24),

              // Instructor name field
              _buildInstructorField(),
              const SizedBox(height: 16),

              // Date and time picker
              _buildDateTimeField(),
              const SizedBox(height: 24),

              // Tags selection
              _buildTagsSection(),
              const SizedBox(height: 24),

              // Notes field
              _buildNotesField(),
              const SizedBox(height: 24),

              // GPS tracking toggle
              _buildTrackingToggle(),
              const SizedBox(height: 32),

              // Create button
              _buildCreateButton(),
            ],
          ),
        ),
      ),
    );
  }

  /// Build instructions card.
  Widget _buildInstructionsCard() {
    return Card(
      color: AppTheme.primaryColor.withOpacity(0.1),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Row(
          children: [
            Icon(
              Icons.info_outline,
              color: AppTheme.primaryColor,
            ),
            const SizedBox(width: 16),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    'Start a New Lesson',
                    style: Theme.of(context).textTheme.titleSmall?.copyWith(
                          fontWeight: FontWeight.bold,
                          color: AppTheme.primaryColor,
                        ),
                  ),
                  const SizedBox(height: 4),
                  Text(
                    'Fill in the details below to start tracking your driving lesson.',
                    style: Theme.of(context).textTheme.bodySmall?.copyWith(
                          color: Colors.grey[700],
                        ),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }

  /// Build instructor name input field.
  Widget _buildInstructorField() {
    return TextFormField(
      controller: _instructorController,
      textCapitalization: TextCapitalization.words,
      decoration: const InputDecoration(
        labelText: 'Instructor Name (Optional)',
        hintText: 'Enter instructor name',
        prefixIcon: Icon(Icons.person_outline),
      ),
    );
  }

  /// Build date and time picker field.
  Widget _buildDateTimeField() {
    return InkWell(
      onTap: _selectDateTime,
      borderRadius: BorderRadius.circular(12),
      child: InputDecorator(
        decoration: const InputDecoration(
          labelText: 'Start Time',
          prefixIcon: Icon(Icons.schedule),
        ),
        child: Row(
          mainAxisAlignment: MainAxisAlignment.spaceBetween,
          children: [
            Text(
              _formatDateTime(_startTime),
              style: Theme.of(context).textTheme.bodyLarge,
            ),
            const Icon(Icons.arrow_drop_down, color: Colors.grey),
          ],
        ),
      ),
    );
  }

  /// Build tags selection section.
  ///
  /// TODO: Implement the following:
  /// - Display predefined tags as chips
  /// - Allow multiple selection
  /// - Option to add custom tags
  Widget _buildTagsSection() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          'Tags (Optional)',
          style: Theme.of(context).textTheme.titleMedium?.copyWith(
                fontWeight: FontWeight.w600,
              ),
        ),
        const SizedBox(height: 8),
        Text(
          'Select tags that describe this lesson',
          style: Theme.of(context).textTheme.bodySmall?.copyWith(
                color: Colors.grey[600],
              ),
        ),
        const SizedBox(height: 12),
        Wrap(
          spacing: 8,
          runSpacing: 8,
          children: LessonTags.predefined.map((tag) {
            final isSelected = _selectedTags.contains(tag);
            return FilterChip(
              label: Text(_formatTagLabel(tag)),
              selected: isSelected,
              onSelected: (_) => _toggleTag(tag),
              selectedColor: AppTheme.primaryColor.withOpacity(0.2),
              checkmarkColor: AppTheme.primaryColor,
            );
          }).toList(),
        ),
      ],
    );
  }

  /// Format tag label for display (convert snake_case to Title Case).
  String _formatTagLabel(String tag) {
    return tag.split('_').map((word) {
      return word[0].toUpperCase() + word.substring(1);
    }).join(' ');
  }

  /// Build notes input field.
  Widget _buildNotesField() {
    return TextFormField(
      controller: _notesController,
      maxLines: 3,
      decoration: const InputDecoration(
        labelText: 'Notes (Optional)',
        hintText: 'Add any notes about this lesson...',
        alignLabelWithHint: true,
        prefixIcon: Padding(
          padding: EdgeInsets.only(bottom: 48),
          child: Icon(Icons.notes),
        ),
      ),
    );
  }

  /// Build GPS tracking toggle.
  ///
  /// TODO: Implement the following:
  /// - Toggle switch for GPS tracking
  /// - Info text explaining what tracking does
  /// - Warning if tracking is disabled
  Widget _buildTrackingToggle() {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        children: [
                          Icon(
                            Icons.gps_fixed,
                            size: 20,
                            color: _startTracking
                                ? AppTheme.primaryColor
                                : Colors.grey,
                          ),
                          const SizedBox(width: 8),
                          Text(
                            'GPS Tracking',
                            style: Theme.of(context).textTheme.titleMedium?.copyWith(
                                  fontWeight: FontWeight.w600,
                                ),
                          ),
                        ],
                      ),
                      const SizedBox(height: 4),
                      Text(
                        'Track your route and speed during the lesson',
                        style: Theme.of(context).textTheme.bodySmall?.copyWith(
                              color: Colors.grey[600],
                            ),
                      ),
                    ],
                  ),
                ),
                Switch(
                  value: _startTracking,
                  onChanged: (value) => setState(() => _startTracking = value),
                  activeColor: AppTheme.primaryColor,
                ),
              ],
            ),
            if (_startTracking) ...[
              const SizedBox(height: 12),
              Container(
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(
                  color: AppTheme.successColor.withOpacity(0.1),
                  borderRadius: BorderRadius.circular(8),
                ),
                child: Row(
                  children: [
                    Icon(
                      Icons.check_circle_outline,
                      size: 16,
                      color: AppTheme.successColor,
                    ),
                    const SizedBox(width: 8),
                    Expanded(
                      child: Text(
                        'GPS tracking will start when you create the lesson',
                        style: Theme.of(context).textTheme.bodySmall?.copyWith(
                              color: AppTheme.successColor,
                            ),
                      ),
                    ),
                  ],
                ),
              ),
            ] else ...[
              const SizedBox(height: 12),
              Container(
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(
                  color: AppTheme.warningColor.withOpacity(0.1),
                  borderRadius: BorderRadius.circular(8),
                ),
                child: Row(
                  children: [
                    Icon(
                      Icons.warning_amber_outlined,
                      size: 16,
                      color: AppTheme.warningColor,
                    ),
                    const SizedBox(width: 8),
                    Expanded(
                      child: Text(
                        'Without GPS tracking, route and speed data will not be recorded',
                        style: Theme.of(context).textTheme.bodySmall?.copyWith(
                              color: Colors.grey[700],
                            ),
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ],
        ),
      ),
    );
  }

  /// Build create lesson button.
  Widget _buildCreateButton() {
    return ElevatedButton.icon(
      onPressed: _isCreating ? null : _createLesson,
      icon: _isCreating
          ? const SizedBox(
              height: 20,
              width: 20,
              child: CircularProgressIndicator(
                strokeWidth: 2,
                valueColor: AlwaysStoppedAnimation<Color>(Colors.white),
              ),
            )
          : Icon(_startTracking ? Icons.play_arrow : Icons.add),
      label: Text(
        _startTracking ? 'Start Lesson' : 'Create Lesson',
      ),
      style: ElevatedButton.styleFrom(
        padding: const EdgeInsets.symmetric(vertical: 16),
      ),
    );
  }

  // ---------------------------------------------------------------------------
  // Utility Methods
  // ---------------------------------------------------------------------------

  /// Format date and time for display.
  String _formatDateTime(DateTime dateTime) {
    final now = DateTime.now();
    final today = DateTime(now.year, now.month, now.day);
    final date = DateTime(dateTime.year, dateTime.month, dateTime.day);

    String dateStr;
    if (date == today) {
      dateStr = 'Today';
    } else if (date == today.subtract(const Duration(days: 1))) {
      dateStr = 'Yesterday';
    } else {
      dateStr = '${dateTime.day}/${dateTime.month}/${dateTime.year}';
    }

    final hour = dateTime.hour.toString().padLeft(2, '0');
    final minute = dateTime.minute.toString().padLeft(2, '0');

    return '$dateStr at $hour:$minute';
  }
}
