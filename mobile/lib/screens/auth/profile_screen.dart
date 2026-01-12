// =============================================================================
// Profile Screen
// =============================================================================
// User profile view and edit screen. Allows users to view their profile
// information, update their name, license type, and experience level.
// Also provides logout functionality.
// =============================================================================

import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';

import '../../config/constants.dart';
import '../../config/routes.dart';
import '../../config/theme.dart';
import '../../providers/auth_provider.dart';

/// Profile screen for viewing and editing user information.
///
/// Features to implement:
/// - Display user avatar/initials
/// - Show and edit user name
/// - Select license type (manual/automatic)
/// - Select experience level (beginner/intermediate/advanced)
/// - Display account creation date
/// - Logout button with confirmation dialog
/// - Delete account option (future enhancement)
class ProfileScreen extends StatefulWidget {
  const ProfileScreen({super.key});

  @override
  State<ProfileScreen> createState() => _ProfileScreenState();
}

class _ProfileScreenState extends State<ProfileScreen> {
  // ---------------------------------------------------------------------------
  // State Variables
  // ---------------------------------------------------------------------------

  /// Form key for validation.
  final _formKey = GlobalKey<FormState>();

  /// Controller for name text field.
  late TextEditingController _nameController;

  /// Currently selected license type.
  LicenseType? _selectedLicenseType;

  /// Currently selected experience level.
  ExperienceLevel? _selectedExperienceLevel;

  /// Whether the form is in edit mode.
  bool _isEditing = false;

  /// Whether a save operation is in progress.
  bool _isSaving = false;

  // ---------------------------------------------------------------------------
  // Lifecycle Methods
  // ---------------------------------------------------------------------------

  @override
  void initState() {
    super.initState();
    _nameController = TextEditingController();

    // Initialize form values from current user data
    WidgetsBinding.instance.addPostFrameCallback((_) {
      _loadUserData();
    });
  }

  @override
  void dispose() {
    _nameController.dispose();
    super.dispose();
  }

  // ---------------------------------------------------------------------------
  // Data Loading
  // ---------------------------------------------------------------------------

  /// Load current user data into form fields.
  void _loadUserData() {
    final user = context.read<AuthProvider>().user;
    if (user != null) {
      setState(() {
        _nameController.text = user.name;
        _selectedLicenseType = user.licenseType;
        _selectedExperienceLevel = user.experienceLevel;
      });
    }
  }

  // ---------------------------------------------------------------------------
  // Actions
  // ---------------------------------------------------------------------------

  /// Toggle edit mode.
  void _toggleEditMode() {
    setState(() {
      _isEditing = !_isEditing;
      if (!_isEditing) {
        // Reset form to current values when canceling edit
        _loadUserData();
      }
    });
  }

  /// Save profile changes.
  ///
  /// TODO: Implement the following:
  /// 1. Validate form fields
  /// 2. Call AuthProvider.updateProfile() with new values
  /// 3. Show success/error feedback
  /// 4. Exit edit mode on success
  Future<void> _saveProfile() async {
    if (!_formKey.currentState!.validate()) return;

    setState(() => _isSaving = true);

    try {
      final authProvider = context.read<AuthProvider>();

      final success = await authProvider.updateProfile(
        name: _nameController.text.trim(),
        licenseType: _selectedLicenseType?.value,
        experienceLevel: _selectedExperienceLevel?.value,
      );

      if (mounted) {
        if (success) {
          setState(() => _isEditing = false);
          ScaffoldMessenger.of(context).showSnackBar(
            const SnackBar(
              content: Text('Profile updated successfully'),
              backgroundColor: AppTheme.successColor,
            ),
          );
        } else {
          ScaffoldMessenger.of(context).showSnackBar(
            SnackBar(
              content: Text(authProvider.error ?? 'Failed to update profile'),
              backgroundColor: AppTheme.errorColor,
            ),
          );
        }
      }
    } finally {
      if (mounted) {
        setState(() => _isSaving = false);
      }
    }
  }

  /// Show logout confirmation dialog.
  ///
  /// TODO: Implement the following:
  /// 1. Show confirmation dialog
  /// 2. On confirm, call AuthProvider.logout()
  /// 3. Navigate to login screen
  Future<void> _showLogoutDialog() async {
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Logout'),
        content: const Text('Are you sure you want to logout?'),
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
            child: const Text('Logout'),
          ),
        ],
      ),
    );

    if (confirmed == true && mounted) {
      await context.read<AuthProvider>().logout();
      if (mounted) {
        context.go(Routes.login);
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
        title: const Text('Profile'),
        actions: [
          // Edit/Cancel button
          IconButton(
            icon: Icon(_isEditing ? Icons.close : Icons.edit),
            onPressed: _toggleEditMode,
            tooltip: _isEditing ? 'Cancel' : 'Edit',
          ),
        ],
      ),
      body: Consumer<AuthProvider>(
        builder: (context, authProvider, child) {
          final user = authProvider.user;

          if (user == null) {
            // User data not loaded - show loading or redirect
            return const Center(
              child: CircularProgressIndicator(),
            );
          }

          return SingleChildScrollView(
            padding: const EdgeInsets.all(24),
            child: Form(
              key: _formKey,
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  // User avatar section
                  _buildAvatarSection(user.name),
                  const SizedBox(height: 32),

                  // Profile form fields
                  _buildNameField(),
                  const SizedBox(height: 16),

                  _buildEmailField(user.email),
                  const SizedBox(height: 16),

                  _buildLicenseTypeDropdown(),
                  const SizedBox(height: 16),

                  _buildExperienceLevelDropdown(),
                  const SizedBox(height: 24),

                  // Account info section
                  _buildAccountInfoSection(user.createdAt),
                  const SizedBox(height: 32),

                  // Save button (visible only in edit mode)
                  if (_isEditing) ...[
                    ElevatedButton(
                      onPressed: _isSaving ? null : _saveProfile,
                      child: _isSaving
                          ? const SizedBox(
                              height: 20,
                              width: 20,
                              child: CircularProgressIndicator(
                                strokeWidth: 2,
                                valueColor: AlwaysStoppedAnimation<Color>(
                                  Colors.white,
                                ),
                              ),
                            )
                          : const Text('Save Changes'),
                    ),
                    const SizedBox(height: 16),
                  ],

                  // Logout button
                  OutlinedButton.icon(
                    onPressed: _showLogoutDialog,
                    icon: const Icon(Icons.logout),
                    label: const Text('Logout'),
                    style: OutlinedButton.styleFrom(
                      foregroundColor: AppTheme.errorColor,
                      side: const BorderSide(color: AppTheme.errorColor),
                    ),
                  ),
                ],
              ),
            ),
          );
        },
      ),
    );
  }

  /// Build the user avatar section with initials.
  ///
  /// TODO: Future enhancement - support profile picture upload
  Widget _buildAvatarSection(String name) {
    // Get initials from name
    final initials = name
        .split(' ')
        .take(2)
        .map((part) => part.isNotEmpty ? part[0].toUpperCase() : '')
        .join();

    return Center(
      child: Column(
        children: [
          // Avatar circle with initials
          CircleAvatar(
            radius: 50,
            backgroundColor: AppTheme.primaryColor,
            child: Text(
              initials,
              style: const TextStyle(
                fontSize: 32,
                fontWeight: FontWeight.bold,
                color: Colors.white,
              ),
            ),
          ),
          const SizedBox(height: 16),
          // Name display
          Text(
            name,
            style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                  fontWeight: FontWeight.bold,
                ),
          ),
        ],
      ),
    );
  }

  /// Build the name text field.
  Widget _buildNameField() {
    return TextFormField(
      controller: _nameController,
      enabled: _isEditing,
      decoration: const InputDecoration(
        labelText: 'Name',
        prefixIcon: Icon(Icons.person_outlined),
      ),
      validator: (value) {
        if (value == null || value.trim().isEmpty) {
          return 'Name is required';
        }
        if (value.trim().length < 2) {
          return 'Name must be at least 2 characters';
        }
        return null;
      },
    );
  }

  /// Build the email display field (read-only).
  Widget _buildEmailField(String email) {
    return TextFormField(
      initialValue: email,
      enabled: false,
      decoration: const InputDecoration(
        labelText: 'Email',
        prefixIcon: Icon(Icons.email_outlined),
        helperText: 'Email cannot be changed',
      ),
    );
  }

  /// Build the license type dropdown.
  ///
  /// TODO: Implement the following:
  /// - Dropdown with Manual and Automatic options
  /// - Update _selectedLicenseType on change
  Widget _buildLicenseTypeDropdown() {
    return DropdownButtonFormField<LicenseType>(
      value: _selectedLicenseType,
      decoration: const InputDecoration(
        labelText: 'License Type',
        prefixIcon: Icon(Icons.car_rental),
      ),
      items: LicenseType.values.map((type) {
        return DropdownMenuItem(
          value: type,
          child: Text(type.label),
        );
      }).toList(),
      onChanged: _isEditing
          ? (value) => setState(() => _selectedLicenseType = value)
          : null,
    );
  }

  /// Build the experience level dropdown.
  ///
  /// TODO: Implement the following:
  /// - Dropdown with Beginner, Intermediate, Advanced options
  /// - Update _selectedExperienceLevel on change
  Widget _buildExperienceLevelDropdown() {
    return DropdownButtonFormField<ExperienceLevel>(
      value: _selectedExperienceLevel,
      decoration: const InputDecoration(
        labelText: 'Experience Level',
        prefixIcon: Icon(Icons.trending_up),
      ),
      items: ExperienceLevel.values.map((level) {
        return DropdownMenuItem(
          value: level,
          child: Text(level.label),
        );
      }).toList(),
      onChanged: _isEditing
          ? (value) => setState(() => _selectedExperienceLevel = value)
          : null,
    );
  }

  /// Build the account info section showing creation date.
  Widget _buildAccountInfoSection(DateTime? createdAt) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'Account Information',
              style: Theme.of(context).textTheme.titleMedium?.copyWith(
                    fontWeight: FontWeight.bold,
                  ),
            ),
            const SizedBox(height: 12),
            Row(
              children: [
                const Icon(Icons.calendar_today, size: 20, color: Colors.grey),
                const SizedBox(width: 8),
                Text(
                  'Member since: ${_formatDate(createdAt)}',
                  style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                        color: Colors.grey[600],
                      ),
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }

  /// Format date for display.
  String _formatDate(DateTime? date) {
    if (date == null) return 'Unknown';
    return '${date.day}/${date.month}/${date.year}';
  }
}
