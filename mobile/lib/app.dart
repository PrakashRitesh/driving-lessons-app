// =============================================================================
// Application Configuration
// =============================================================================
// This file contains the MaterialApp configuration including theme,
// navigation, and global app settings.
// =============================================================================

import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import 'config/routes.dart';
import 'config/theme.dart';
import 'providers/auth_provider.dart';

/// The root widget of the Driving Lessons application.
///
/// This widget sets up:
/// - MaterialApp with navigation
/// - App theme
/// - Authentication state listener for routing
class DrivingLessonsApp extends StatefulWidget {
  const DrivingLessonsApp({super.key});

  @override
  State<DrivingLessonsApp> createState() => _DrivingLessonsAppState();
}

class _DrivingLessonsAppState extends State<DrivingLessonsApp> {
  @override
  void initState() {
    super.initState();
    // Check authentication status on app start
    WidgetsBinding.instance.addPostFrameCallback((_) {
      context.read<AuthProvider>().checkAuthStatus();
    });
  }

  @override
  Widget build(BuildContext context) {
    return MaterialApp.router(
      // App metadata
      title: 'Driving Lessons',
      debugShowCheckedModeBanner: false,

      // Theme configuration
      theme: AppTheme.lightTheme,
      darkTheme: AppTheme.darkTheme,
      themeMode: ThemeMode.system,

      // Navigation configuration using GoRouter
      routerConfig: AppRouter.router,
    );
  }
}
