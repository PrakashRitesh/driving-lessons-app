# =============================================================================
# Application Constants Module
# =============================================================================
# This module defines application-wide constants including enumerations,
# default values, and reference data. These constants are used throughout
# the application to ensure consistency and type safety.
#
# Key Constants:
#   - MISTAKE_CATEGORIES: Predefined driving mistake categories
#   - LicenseType: Enum for license types (manual/automatic)
#   - ExperienceLevel: Enum for driver experience levels
#   - SegmentType: Enum for road segment classification
#
# Design Note:
#   Mistake categories are designed to be extensible. New categories can be
#   added to the database without code changes. The MISTAKE_CATEGORIES list
#   here serves as the default seed data.
# =============================================================================

from enum import Enum
from typing import List, TypedDict


# =============================================================================
# Enumerations
# =============================================================================

class LicenseType(str, Enum):
    """
    Enumeration of supported driving license types.

    This affects which mistake categories are relevant for a user.
    For example, clutch control is only applicable to manual licenses.
    """
    MANUAL = "manual"
    AUTOMATIC = "automatic"


class ExperienceLevel(str, Enum):
    """
    Enumeration of driver experience levels.

    Used to adjust expectations and scoring based on the driver's
    experience. Beginners may receive more lenient scoring.
    """
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


class SegmentType(str, Enum):
    """
    Enumeration of road segment types.

    Used to classify route segments based on driving conditions.
    Classification is typically based on speed thresholds and
    road characteristics.
    """
    HIGHWAY = "highway"    # High-speed roads (typically > 80 km/h)
    CITY = "city"          # Urban roads (typically < 50 km/h)
    UNKNOWN = "unknown"    # Unclassified segments


class SeverityLevel(int, Enum):
    """
    Enumeration of mistake severity levels.

    Severity affects the readiness score calculation:
    - MINOR: Small issues that don't affect safety
    - MODERATE: Issues that could become problems
    - SIGNIFICANT: Notable mistakes requiring attention
    - MAJOR: Serious mistakes affecting safety
    - CRITICAL: Dangerous mistakes requiring immediate correction
    """
    MINOR = 1
    MODERATE = 2
    SIGNIFICANT = 3
    MAJOR = 4
    CRITICAL = 5


# =============================================================================
# Mistake Category Type Definition
# =============================================================================

class MistakeCategory(TypedDict):
    """
    Type definition for a mistake category.

    Attributes:
        name: Unique identifier for the category (snake_case)
        display_name: Human-readable name for UI display
        description: Detailed description of the mistake type
        is_manual_only: True if only applicable to manual transmission
        default_severity: Suggested default severity (1-5)
    """
    name: str
    display_name: str
    description: str
    is_manual_only: bool
    default_severity: int


# =============================================================================
# Default Mistake Categories
# =============================================================================
# These categories are used to seed the database and provide defaults.
# New categories can be added to the database at any time without code changes.
# =============================================================================

MISTAKE_CATEGORIES: List[MistakeCategory] = [
    {
        "name": "lane_change",
        "display_name": "Lane Change",
        "description": "Improper lane changing including failing to check blind spots, not signaling, or cutting off other vehicles",
        "is_manual_only": False,
        "default_severity": 3,
    },
    {
        "name": "speed_control",
        "display_name": "Speed Control",
        "description": "Driving too fast or too slow for road conditions, speed limits, or traffic flow",
        "is_manual_only": False,
        "default_severity": 3,
    },
    {
        "name": "following_distance",
        "display_name": "Following Distance",
        "description": "Tailgating or maintaining insufficient gap from the vehicle ahead",
        "is_manual_only": False,
        "default_severity": 4,
    },
    {
        "name": "signaling",
        "display_name": "Turn Signals",
        "description": "Missing, late, or incorrect use of turn signals when changing lanes or turning",
        "is_manual_only": False,
        "default_severity": 2,
    },
    {
        "name": "mirror_checks",
        "display_name": "Mirror Checks",
        "description": "Insufficient or missing mirror checks before maneuvers",
        "is_manual_only": False,
        "default_severity": 3,
    },
    {
        "name": "right_of_way",
        "display_name": "Right of Way",
        "description": "Failing to yield appropriately at intersections, crosswalks, or merging situations",
        "is_manual_only": False,
        "default_severity": 4,
    },
    {
        "name": "gear_selection",
        "display_name": "Gear Selection",
        "description": "Choosing wrong gear for the driving situation (too high or too low)",
        "is_manual_only": True,
        "default_severity": 2,
    },
    {
        "name": "clutch_control",
        "display_name": "Clutch Control",
        "description": "Poor clutch management including stalling, jerky starts, or riding the clutch",
        "is_manual_only": True,
        "default_severity": 2,
    },
    {
        "name": "brake_usage",
        "display_name": "Brake Usage",
        "description": "Harsh braking, late braking, or insufficient braking for the situation",
        "is_manual_only": False,
        "default_severity": 3,
    },
    {
        "name": "hazard_perception",
        "display_name": "Hazard Perception",
        "description": "Late recognition of potential hazards including pedestrians, cyclists, or road conditions",
        "is_manual_only": False,
        "default_severity": 4,
    },
    {
        "name": "parking",
        "display_name": "Parking Maneuvers",
        "description": "Issues with parallel parking, reverse parking, or bay parking",
        "is_manual_only": False,
        "default_severity": 2,
    },
    {
        "name": "observation",
        "display_name": "Junction Observation",
        "description": "Poor observation at junctions, roundabouts, or intersections",
        "is_manual_only": False,
        "default_severity": 4,
    },
    {
        "name": "positioning",
        "display_name": "Road Positioning",
        "description": "Incorrect lane position, drifting, or poor positioning for turns",
        "is_manual_only": False,
        "default_severity": 3,
    },
    {
        "name": "steering",
        "display_name": "Steering Control",
        "description": "Over-steering, under-steering, or erratic steering movements",
        "is_manual_only": False,
        "default_severity": 3,
    },
]


# =============================================================================
# Readiness Score Constants
# =============================================================================
# These constants define the parameters for calculating the readiness score.
# =============================================================================

# Base score that gets reduced by mistakes
READINESS_BASE_SCORE = 100

# Penalty multipliers per severity level (severity: points deducted)
SEVERITY_PENALTIES = {
    1: 2,   # Minor mistakes: -2 points each
    2: 4,   # Moderate: -4 points each
    3: 6,   # Significant: -6 points each
    4: 8,   # Major: -8 points each
    5: 10,  # Critical: -10 points each
}

# Penalty for repeating same mistake category (applied after 3rd occurrence)
REPEATED_CATEGORY_PENALTY = 5

# Bonus for showing improvement trend
IMPROVEMENT_BONUS = 5

# Minimum and maximum possible scores
MIN_READINESS_SCORE = 0
MAX_READINESS_SCORE = 100

# Number of recent lessons to consider for trend analysis
TREND_LESSON_COUNT = 5


# =============================================================================
# Segment Classification Thresholds
# =============================================================================
# Speed thresholds for classifying road segments (in km/h)
# =============================================================================

HIGHWAY_SPEED_THRESHOLD = 80  # Speeds above this are considered highway
CITY_SPEED_THRESHOLD = 50     # Speeds below this are considered city


# =============================================================================
# API Pagination Defaults
# =============================================================================

DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100


# =============================================================================
# GPS Tracking Constants
# =============================================================================

# Minimum interval between GPS points (in seconds)
GPS_MIN_INTERVAL = 2

# Maximum allowed gap between GPS points before considering route broken
GPS_MAX_GAP_SECONDS = 60
