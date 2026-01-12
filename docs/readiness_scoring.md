# Readiness Scoring Algorithm

## Overview

The readiness score is a 0-100 metric that estimates how prepared a driving student is for their driving exam. It's calculated based on lesson history, mistake patterns, and improvement trends.

## Formula

```
Readiness Score = Base Score - Severity Penalty - Category Penalty + Trend Adjustment
```

Where:
- **Base Score**: 100 (starting point)
- **Severity Penalty**: Points deducted based on mistake severity
- **Category Penalty**: Additional penalty for repeated mistakes in same category
- **Trend Adjustment**: Bonus/penalty based on improvement trend

## Severity Penalty

Each mistake deducts points based on its severity level:

| Severity Level | Label | Points Deducted |
|---------------|-------|-----------------|
| 1 | Minor | -2 points |
| 2 | Moderate | -4 points |
| 3 | Significant | -6 points |
| 4 | Major | -8 points |
| 5 | Critical | -10 points |

**Example**: 3 minor mistakes (1×3) + 2 major mistakes (4×2) = -6 + -16 = -22 points

## Category Penalty

If a student makes the same type of mistake repeatedly (more than 3 times in the analysis period), an additional penalty is applied:

```
Category Penalty = (Occurrences - 3) × 5 points
```

**Example**: If a student made 6 "lane change" mistakes:
- Penalty = (6 - 3) × 5 = 15 additional points deducted

This encourages focusing on problem areas rather than just overall improvement.

## Trend Adjustment

The algorithm compares recent performance to earlier performance within the analysis period:

1. Split lessons into two halves: recent and earlier
2. Calculate average mistakes per lesson for each half
3. Compare the averages:

| Trend | Change | Adjustment |
|-------|--------|------------|
| Improving | 20%+ fewer mistakes | +5 points |
| Stable | Less than 20% change | 0 points |
| Declining | 20%+ more mistakes | -5 points |

## Score Clamping

The final score is clamped to the valid range:
- Minimum: 0
- Maximum: 100

## Score Interpretation

| Score Range | Label | Interpretation |
|-------------|-------|----------------|
| 90-100 | Excellent | Ready for exam |
| 75-89 | Good | Almost ready, minor improvements needed |
| 60-74 | Progressing | More practice recommended |
| 40-59 | Developing | Focus on weak areas |
| 0-39 | Beginner | Continue practicing fundamentals |

## Analysis Period

By default, the algorithm analyzes the last 30 days of lessons. This can be adjusted:
- Minimum: 7 days
- Maximum: 365 days

## Example Calculation

**Student Profile**:
- 8 lessons in the past 30 days
- 12 total mistakes:
  - 4 minor (severity 1)
  - 5 moderate (severity 2)
  - 2 significant (severity 3)
  - 1 major (severity 4)
- 5 mistakes in "lane change" category
- Trend: 30% improvement (recent lessons have fewer mistakes)

**Calculation**:
```
Base Score:      100

Severity Penalty:
  - Minor: 4 × 2 = 8
  - Moderate: 5 × 4 = 20
  - Significant: 2 × 6 = 12
  - Major: 1 × 8 = 8
  Total: -48

Category Penalty:
  - Lane change (5 occurrences): (5-3) × 5 = -10

Trend Adjustment:
  - 30% improvement: +5

Final Score = 100 - 48 - 10 + 5 = 47

Result: 47/100 (Developing)
```

## Strengths and Weaknesses

The algorithm also identifies:

**Weaknesses** (areas needing improvement):
- Categories with 2+ mistakes
- Sorted by mistake count and average severity
- Top 3 are highlighted

**Strengths** (areas of good performance):
- Categories with 0-1 mistakes
- Categories where the user performs better than average
- Top 3 are highlighted

## Implementation Notes

1. **No lessons = 50 score**: If a user has no lessons in the period, a neutral score of 50 is returned.

2. **No mistakes = 100 score**: Perfect performance results in full marks.

3. **Recency matters**: More recent mistakes have slightly more weight due to the trend calculation.

4. **Extensibility**: New factors can be added to the formula (e.g., lesson duration weight, weather conditions).

## Code Reference

The scoring logic is implemented in:
- Backend: `app/services/readiness_service.py`
- Constants: `app/utils/constants.py`

Key functions:
- `calculate_readiness()`: Main scoring function
- `_calculate_severity_penalty()`: Compute severity-based deductions
- `_calculate_category_penalty()`: Compute repeat-offense penalty
- `_calculate_trend_adjustment()`: Compute trend bonus/penalty
