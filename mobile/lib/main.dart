// =============================================================================
// Main Application Entry Point
// =============================================================================
// This is the entry point for the Driving Lessons mobile application.
// It initializes providers, services, and navigation before running the app.
//
// The app uses Provider for state management and GoRouter for navigation.
// =============================================================================

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:provider/provider.dart';

import 'app.dart';
import 'providers/auth_provider.dart';
import 'providers/lesson_provider.dart';
import 'providers/location_provider.dart';
import 'providers/insight_provider.dart';
import 'services/api_service.dart';
import 'services/storage_service.dart';

/// Main entry point for the application.
///
/// This function:
/// 1. Ensures Flutter bindings are initialized
/// 2. Sets up system UI preferences
/// 3. Initializes services
/// 4. Wraps the app with providers
/// 5. Runs the application
void main() async {
  // Ensure Flutter bindings are initialized before using platform channels
  WidgetsFlutterBinding.ensureInitialized();

  // Set preferred orientations (portrait only for driving safety)
  await SystemChrome.setPreferredOrientations([
    DeviceOrientation.portraitUp,
    DeviceOrientation.portraitDown,
  ]);

  // Set system UI overlay style
  SystemChrome.setSystemUIOverlayStyle(
    const SystemUiOverlayStyle(
      statusBarColor: Colors.transparent,
      statusBarIconBrightness: Brightness.dark,
      systemNavigationBarColor: Colors.white,
      systemNavigationBarIconBrightness: Brightness.dark,
    ),
  );

  // Initialize storage service
  final storageService = StorageService();
  await storageService.init();

  // Initialize API service with storage for token management
  final apiService = ApiService(storageService: storageService);

  // Run the app with providers
  runApp(
    MultiProvider(
      providers: [
        // API and storage services
        Provider<StorageService>.value(value: storageService),
        Provider<ApiService>.value(value: apiService),

        // Authentication state
        ChangeNotifierProvider<AuthProvider>(
          create: (context) => AuthProvider(
            apiService: apiService,
            storageService: storageService,
          ),
        ),

        // Lesson management state
        ChangeNotifierProxyProvider<AuthProvider, LessonProvider>(
          create: (context) => LessonProvider(apiService: apiService),
          update: (context, auth, previous) =>
              previous ?? LessonProvider(apiService: apiService),
        ),

        // Location tracking state
        ChangeNotifierProvider<LocationProvider>(
          create: (context) => LocationProvider(),
        ),

        // Insights state
        ChangeNotifierProxyProvider<AuthProvider, InsightProvider>(
          create: (context) => InsightProvider(apiService: apiService),
          update: (context, auth, previous) =>
              previous ?? InsightProvider(apiService: apiService),
        ),
      ],
      child: const DrivingLessonsApp(),
    ),
  );
}
