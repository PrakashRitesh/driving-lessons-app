// =============================================================================
// Application Routes Configuration
// =============================================================================
// This file defines all navigation routes using GoRouter.
// It handles authentication-based redirects and deep linking.
// =============================================================================

import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';

import '../providers/auth_provider.dart';
import '../screens/auth/login_screen.dart';
import '../screens/auth/signup_screen.dart';
import '../screens/auth/profile_screen.dart';
import '../screens/home/home_screen.dart';
import '../screens/lessons/lessons_list_screen.dart';
import '../screens/lessons/lesson_detail_screen.dart';
import '../screens/lessons/create_lesson_screen.dart';
import '../screens/lessons/active_lesson_screen.dart';
import '../screens/mistakes/add_mistake_screen.dart';
import '../screens/map/route_map_screen.dart';
import '../screens/insights/insights_screen.dart';
import '../screens/insights/readiness_screen.dart';

/// Route path constants.
class Routes {
  Routes._();

  // Auth routes
  static const String login = '/login';
  static const String signup = '/signup';
  static const String profile = '/profile';

  // Main routes
  static const String home = '/';
  static const String lessons = '/lessons';
  static const String lessonDetail = '/lessons/:id';
  static const String createLesson = '/lessons/create';
  static const String activeLesson = '/lessons/:id/active';
  static const String addMistake = '/lessons/:id/mistakes/add';

  // Map routes
  static const String routeMap = '/lessons/:id/map';

  // Insights routes
  static const String insights = '/insights';
  static const String readiness = '/readiness';
}

/// Application router configuration.
class AppRouter {
  AppRouter._();

  static final _rootNavigatorKey = GlobalKey<NavigatorState>();

  /// The main router instance.
  static final router = GoRouter(
    navigatorKey: _rootNavigatorKey,
    initialLocation: Routes.home,
    debugLogDiagnostics: true,

    // Redirect based on authentication state
    redirect: (context, state) {
      final authProvider = context.read<AuthProvider>();
      final isLoggedIn = authProvider.isAuthenticated;
      final isAuthRoute = state.matchedLocation == Routes.login ||
          state.matchedLocation == Routes.signup;

      // If not logged in and not on auth route, redirect to login
      if (!isLoggedIn && !isAuthRoute) {
        return Routes.login;
      }

      // If logged in and on auth route, redirect to home
      if (isLoggedIn && isAuthRoute) {
        return Routes.home;
      }

      // No redirect needed
      return null;
    },

    // Route definitions
    routes: [
      // -----------------------------------------------------------------------
      // Authentication Routes
      // -----------------------------------------------------------------------
      GoRoute(
        path: Routes.login,
        name: 'login',
        builder: (context, state) => const LoginScreen(),
      ),
      GoRoute(
        path: Routes.signup,
        name: 'signup',
        builder: (context, state) => const SignupScreen(),
      ),
      GoRoute(
        path: Routes.profile,
        name: 'profile',
        builder: (context, state) => const ProfileScreen(),
      ),

      // -----------------------------------------------------------------------
      // Main Routes (with bottom navigation shell)
      // -----------------------------------------------------------------------
      ShellRoute(
        builder: (context, state, child) {
          return MainShell(child: child);
        },
        routes: [
          // Home/Dashboard
          GoRoute(
            path: Routes.home,
            name: 'home',
            builder: (context, state) => const HomeScreen(),
          ),

          // Lessons list
          GoRoute(
            path: Routes.lessons,
            name: 'lessons',
            builder: (context, state) => const LessonsListScreen(),
          ),

          // Insights
          GoRoute(
            path: Routes.insights,
            name: 'insights',
            builder: (context, state) => const InsightsScreen(),
          ),

          // Readiness
          GoRoute(
            path: Routes.readiness,
            name: 'readiness',
            builder: (context, state) => const ReadinessScreen(),
          ),
        ],
      ),

      // -----------------------------------------------------------------------
      // Lesson Detail Routes (outside shell for full screen)
      // -----------------------------------------------------------------------
      GoRoute(
        path: Routes.createLesson,
        name: 'createLesson',
        builder: (context, state) => const CreateLessonScreen(),
      ),
      GoRoute(
        path: '/lessons/:id',
        name: 'lessonDetail',
        builder: (context, state) {
          final lessonId = state.pathParameters['id']!;
          return LessonDetailScreen(lessonId: lessonId);
        },
        routes: [
          // Active lesson tracking
          GoRoute(
            path: 'active',
            name: 'activeLesson',
            builder: (context, state) {
              final lessonId = state.pathParameters['id']!;
              return ActiveLessonScreen(lessonId: lessonId);
            },
          ),
          // Add mistake to lesson
          GoRoute(
            path: 'mistakes/add',
            name: 'addMistake',
            builder: (context, state) {
              final lessonId = state.pathParameters['id']!;
              return AddMistakeScreen(lessonId: lessonId);
            },
          ),
          // View route map
          GoRoute(
            path: 'map',
            name: 'routeMap',
            builder: (context, state) {
              final lessonId = state.pathParameters['id']!;
              return RouteMapScreen(lessonId: lessonId);
            },
          ),
        ],
      ),
    ],

    // Error page
    errorBuilder: (context, state) => Scaffold(
      appBar: AppBar(title: const Text('Error')),
      body: Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            const Icon(Icons.error_outline, size: 64, color: Colors.red),
            const SizedBox(height: 16),
            Text(
              'Page not found',
              style: Theme.of(context).textTheme.headlineSmall,
            ),
            const SizedBox(height: 8),
            Text(state.error?.message ?? 'Unknown error'),
            const SizedBox(height: 24),
            ElevatedButton(
              onPressed: () => context.go(Routes.home),
              child: const Text('Go Home'),
            ),
          ],
        ),
      ),
    ),
  );
}

/// Main shell with bottom navigation.
///
/// Wraps main routes with a consistent bottom navigation bar.
class MainShell extends StatefulWidget {
  final Widget child;

  const MainShell({super.key, required this.child});

  @override
  State<MainShell> createState() => _MainShellState();
}

class _MainShellState extends State<MainShell> {
  int _currentIndex = 0;

  // Map routes to navigation indices
  int _getIndexFromLocation(String location) {
    if (location.startsWith('/lessons')) return 1;
    if (location.startsWith('/insights')) return 2;
    if (location.startsWith('/readiness')) return 2;
    return 0; // Default to home
  }

  void _onTap(int index) {
    setState(() => _currentIndex = index);

    switch (index) {
      case 0:
        context.go(Routes.home);
        break;
      case 1:
        context.go(Routes.lessons);
        break;
      case 2:
        context.go(Routes.insights);
        break;
    }
  }

  @override
  Widget build(BuildContext context) {
    // Update current index based on location
    final location = GoRouterState.of(context).matchedLocation;
    final newIndex = _getIndexFromLocation(location);
    if (newIndex != _currentIndex) {
      WidgetsBinding.instance.addPostFrameCallback((_) {
        if (mounted) setState(() => _currentIndex = newIndex);
      });
    }

    return Scaffold(
      body: widget.child,
      bottomNavigationBar: NavigationBar(
        selectedIndex: _currentIndex,
        onDestinationSelected: _onTap,
        destinations: const [
          NavigationDestination(
            icon: Icon(Icons.home_outlined),
            selectedIcon: Icon(Icons.home),
            label: 'Home',
          ),
          NavigationDestination(
            icon: Icon(Icons.directions_car_outlined),
            selectedIcon: Icon(Icons.directions_car),
            label: 'Lessons',
          ),
          NavigationDestination(
            icon: Icon(Icons.insights_outlined),
            selectedIcon: Icon(Icons.insights),
            label: 'Insights',
          ),
        ],
      ),
    );
  }
}
