# AI Summary Generation Approach

## Overview

The Driving Lessons app uses AI to generate personalized insights and recommendations for driving students. This document describes the approach, implementation, and fallback mechanisms.

## Architecture

```
┌─────────────────┐     ┌──────────────────┐     ┌───────────────────┐
│  Analysis Data  │────▶│   AI Service     │────▶│  Insight Response │
│  (from Readiness)│     │ (Gemini/Fallback)│     │  (Structured)     │
└─────────────────┘     └──────────────────┘     └───────────────────┘
```

## Google Gemini Integration

### Configuration

The service uses Google Generative AI (Gemini Pro model):

```python
import google.generativeai as genai

genai.configure(api_key=settings.GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-pro')
```

### Prompt Engineering

The prompt is structured to provide context and request specific output format:

```
You are a driving instructor AI assistant. Based on the following
student performance data, generate a helpful and encouraging summary.

STUDENT PERFORMANCE DATA:
- Readiness Score: 72/100
- Lessons Completed: 8
- Total Mistakes: 15
- Trend: improving

AREAS NEEDING IMPROVEMENT:
- Lane Change: 5 mistakes, avg severity 3.2
- Speed Control: 4 mistakes, avg severity 2.8

STRONG AREAS:
- Mirror Checks
- Parking Maneuvers

Please provide:
1. A brief encouraging summary paragraph (3-4 sentences)
2. 2-3 specific, actionable recommendations for improvement
3. Focus on being constructive and motivating

Format your response as:
SUMMARY:
[Your summary paragraph]

RECOMMENDATIONS:
1. [First recommendation]
2. [Second recommendation]
3. [Third recommendation if applicable]
```

### Response Parsing

The AI response is parsed into structured components:

1. **Summary Text**: The narrative paragraph
2. **Recommendations**: Extracted as a list with priority levels
3. **Strengths/Weaknesses**: Passed through from analysis data

## Rule-Based Fallback

When Gemini is unavailable (API down, no key, error), a rule-based system generates insights:

### Summary Generation

Based on readiness score ranges:

| Score | Level | Summary Template |
|-------|-------|-----------------|
| 90+ | Excellent | "You're demonstrating exam-ready skills..." |
| 75-89 | Good | "You're making great progress toward exam readiness..." |
| 60-74 | Progressing | "Continue practicing to build confidence..." |
| 40-59 | Developing | "Focus on the key areas identified below..." |
| <40 | Building | "Regular practice will help build your skills..." |

### Recommendation Generation

Specific recommendations are mapped to weakness categories:

```python
recommendations_map = {
    "Lane Change": {
        "text": "Practice lane changes on multi-lane roads. Focus on
                 mirror checks, blind spot awareness, and smooth steering",
        "priority": "high",
    },
    "Speed Control": {
        "text": "Pay attention to speed limit signs and use cruise
                 control when appropriate. Practice maintaining
                 consistent speeds",
        "priority": "high",
    },
    # ... more mappings
}
```

### Fallback Order

1. Attempt Gemini API call
2. If error, log and fall through
3. Use rule-based generation
4. Return structured response

## Output Structure

```json
{
    "summary_text": "Based on your 8 recorded lessons, your current
                    readiness level is developing with a score of 72/100.
                    You're making steady progress with room for refinement.",
    "strengths": [
        {
            "area": "Mirror Checks",
            "note": "Excellent consistency in mirror usage"
        }
    ],
    "weaknesses": [
        {
            "area": "Lane Change",
            "count": 5,
            "avg_severity": 3.2,
            "note": "Made 5 mistakes in this area"
        }
    ],
    "recommendations": [
        {
            "text": "Practice lane changes on multi-lane roads...",
            "priority": "high",
            "related_area": "lane_change"
        }
    ]
}
```

## Privacy Considerations

1. **No PII to AI**: Only aggregated statistics are sent to Gemini
2. **No location data**: GPS coordinates are not included in prompts
3. **Secure transport**: All API calls use HTTPS
4. **Local fallback**: Can operate without external AI

## Performance

- Gemini API calls typically complete in 1-3 seconds
- Rule-based fallback is near-instant
- Results are cached for 24 hours to reduce API calls

## Error Handling

```python
async def generate_summary(self, analysis_data):
    if self.gemini_configured:
        try:
            return await self._generate_with_gemini(analysis_data)
        except Exception as e:
            logger.error(f"Gemini generation failed: {e}")
            # Fall through to rule-based

    return self._generate_rule_based(analysis_data)
```

## Extending the AI

### Adding New Insight Types

1. Update the prompt template
2. Add parsing logic for new sections
3. Add fallback rules for the new type

### Custom Models

The service can be extended to use other LLMs:

```python
class AIService:
    def __init__(self):
        if USE_OPENAI:
            self.model = OpenAIModel()
        elif USE_GEMINI:
            self.model = GeminiModel()
        else:
            self.model = RuleBasedModel()
```

## Testing

### Mock AI Responses

For testing, mock the AI service:

```python
@pytest.fixture
def mock_ai_service():
    service = AIService()
    service.gemini_configured = False  # Force fallback
    return service
```

### Validate Fallback

Ensure rule-based always produces valid output:

```python
def test_fallback_always_returns_valid():
    service = AIService()
    service.gemini_configured = False

    result = service._generate_rule_based({
        "readiness_score": 50,
        "weaknesses": [],
        "strengths": [],
    })

    assert "summary_text" in result
    assert isinstance(result["recommendations"], list)
```

## Code Reference

- Implementation: `app/services/ai_service.py`
- Configuration: `app/config.py` (GEMINI_API_KEY)
- Usage: `app/routers/insights.py`
