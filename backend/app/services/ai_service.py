# =============================================================================
# AI Service - Google Gemini Integration
# =============================================================================
# This module provides AI-powered summary and insight generation using
# Google's Gemini API. It includes a rule-based fallback for offline use.
#
# Features:
#   - Generate personalized driving insights
#   - Create practice recommendations
#   - Summarize performance trends
#   - Rule-based fallback when AI unavailable
#
# Usage:
#   service = AIService()
#   summary = await service.generate_summary(analysis_data)
# =============================================================================

import logging
from typing import Dict, Any, List, Optional

from app.config import settings


# Configure logging
logger = logging.getLogger(__name__)


# =============================================================================
# Try to import Google Generative AI
# =============================================================================

try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False
    logger.warning("google-generativeai not installed. Using rule-based fallback.")


class AIService:
    """
    Service for AI-powered insight generation.

    Uses Google Gemini API for generating personalized driving insights
    and recommendations. Falls back to rule-based generation when the
    API is unavailable or fails.

    Example:
        >>> service = AIService()
        >>> result = await service.generate_summary({
        ...     "readiness_score": 72,
        ...     "weaknesses": [{"area": "lane_change", "count": 5}],
        ...     "strengths": [{"area": "mirror_checks"}],
        ... })
        >>> print(result["summary_text"])
    """

    def __init__(self):
        """
        Initialize the AI service.

        Configures the Gemini API if available and API key is set.
        """
        self.gemini_configured = False

        if GEMINI_AVAILABLE and settings.GEMINI_API_KEY:
            try:
                genai.configure(api_key=settings.GEMINI_API_KEY)
                # Use gemini-2.5-flash (latest fast model)
                self.model = genai.GenerativeModel('gemini-2.5-flash')
                self.gemini_configured = True
                logger.info("Gemini AI configured successfully with gemini-2.5-flash")
            except Exception as e:
                logger.error(f"Failed to configure Gemini: {e}")
                self.gemini_configured = False

    async def generate_summary(
        self,
        analysis_data: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Generate an AI summary of driving performance.

        Attempts to use Gemini API first, falls back to rule-based
        generation if unavailable.

        Args:
            analysis_data: Analysis data from ReadinessService including:
                - readiness_score: Current score (0-100)
                - lesson_count: Number of lessons analyzed
                - total_mistakes: Total mistake count
                - weaknesses: List of weak areas
                - strengths: List of strong areas
                - trend: Improvement trend

        Returns:
            dict: Generated content including:
                - summary_text: Narrative summary
                - strengths: Formatted strength points
                - weaknesses: Formatted weakness points
                - recommendations: Practice recommendations
        """
        if self.gemini_configured:
            try:
                logger.info("Attempting to generate insights with Gemini AI...")
                result = await self._generate_with_gemini(analysis_data)
                logger.info("Successfully generated insights with Gemini AI")
                return result
            except Exception as e:
                logger.error(f"Gemini generation failed: {e}", exc_info=True)
                # Fall through to rule-based

        # Use rule-based fallback
        logger.info("Using rule-based fallback for insight generation")
        return self._generate_rule_based(analysis_data)

    async def _generate_with_gemini(
        self,
        analysis_data: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Generate summary using Google Gemini API.

        Args:
            analysis_data: Analysis data for summarization.

        Returns:
            dict: AI-generated summary content.
        """
        # Build the prompt
        prompt = self._build_prompt(analysis_data)

        # Generate response
        response = self.model.generate_content(prompt)

        # Parse the response
        return self._parse_gemini_response(response.text, analysis_data)

    def _build_prompt(self, data: Dict[str, Any]) -> str:
        """
        Build the prompt for Gemini.

        Args:
            data: Analysis data.

        Returns:
            str: Formatted prompt string.
        """
        weaknesses_text = "\n".join([
            f"- {w.get('area', 'Unknown')}: {w.get('count', 0)} mistakes, avg severity {w.get('avg_severity', 3)}"
            for w in data.get("weaknesses", [])
        ]) or "No significant weaknesses identified"

        strengths_text = "\n".join([
            f"- {s.get('area', 'Unknown')}"
            for s in data.get("strengths", [])
        ]) or "Building foundational skills"

        return f"""You are a driving instructor AI assistant. Based on the following student performance data, generate a helpful and encouraging summary.

STUDENT PERFORMANCE DATA:
- Readiness Score: {data.get('readiness_score', 50)}/100
- Lessons Completed: {data.get('lesson_count', 0)}
- Total Mistakes: {data.get('total_mistakes', 0)}
- Trend: {data.get('trend', 'stable')}

AREAS NEEDING IMPROVEMENT:
{weaknesses_text}

STRONG AREAS:
{strengths_text}

Please provide:
1. A brief encouraging summary paragraph (3-4 sentences) about their overall progress
2. 2-3 specific, actionable recommendations for improvement
3. Focus on being constructive and motivating

Format your response as:
SUMMARY:
[Your summary paragraph]

RECOMMENDATIONS:
1. [First recommendation]
2. [Second recommendation]
3. [Third recommendation if applicable]
"""

    def _parse_gemini_response(
        self,
        response_text: str,
        data: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Parse Gemini's response into structured data.

        Args:
            response_text: Raw response from Gemini.
            data: Original analysis data.

        Returns:
            dict: Structured summary content.
        """
        # Default values
        summary_text = response_text
        recommendations = []

        # Try to extract sections
        if "SUMMARY:" in response_text:
            parts = response_text.split("RECOMMENDATIONS:")
            summary_section = parts[0].replace("SUMMARY:", "").strip()
            summary_text = summary_section

            if len(parts) > 1:
                rec_section = parts[1].strip()
                # Extract numbered recommendations
                lines = rec_section.split("\n")
                for line in lines:
                    line = line.strip()
                    if line and (line[0].isdigit() or line.startswith("-")):
                        # Remove numbering/bullets
                        rec = line.lstrip("0123456789.-) ").strip()
                        if rec:
                            recommendations.append({
                                "text": rec,
                                "priority": "medium",
                            })

        # Ensure we have recommendations
        if not recommendations:
            recommendations = self._generate_default_recommendations(data)

        return {
            "summary_text": summary_text,
            "strengths": data.get("strengths", []),
            "weaknesses": data.get("weaknesses", []),
            "recommendations": recommendations[:3],  # Limit to 3
        }

    def _generate_rule_based(
        self,
        data: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Generate summary using rule-based templates.

        This is the fallback when Gemini is unavailable.

        Args:
            data: Analysis data.

        Returns:
            dict: Rule-based summary content.
        """
        score = data.get("readiness_score", 50)
        lesson_count = data.get("lesson_count", 0)
        total_mistakes = data.get("total_mistakes", 0)
        weaknesses = data.get("weaknesses", [])
        strengths = data.get("strengths", [])
        trend = data.get("trend", "stable")

        # Generate summary text based on score
        summary_text = self._generate_summary_text(
            score, lesson_count, total_mistakes, trend
        )

        # Generate recommendations
        recommendations = self._generate_default_recommendations(data)

        # Format strengths and weaknesses
        formatted_strengths = [
            {
                "area": s.get("area", "Unknown"),
                "note": s.get("note", "Good performance in this area"),
            }
            for s in strengths
        ]

        formatted_weaknesses = [
            {
                "area": w.get("area", "Unknown"),
                "count": w.get("count", 0),
                "avg_severity": w.get("avg_severity", 3),
                "note": f"Made {w.get('count', 0)} mistakes in this area",
            }
            for w in weaknesses
        ]

        return {
            "summary_text": summary_text,
            "strengths": formatted_strengths,
            "weaknesses": formatted_weaknesses,
            "recommendations": recommendations,
        }

    def _generate_summary_text(
        self,
        score: int,
        lesson_count: int,
        total_mistakes: int,
        trend: str,
    ) -> str:
        """
        Generate summary text based on performance metrics.

        Args:
            score: Readiness score.
            lesson_count: Number of lessons.
            total_mistakes: Total mistakes made.
            trend: Improvement trend.

        Returns:
            str: Summary paragraph.
        """
        # Determine performance level
        if score >= 90:
            level = "excellent"
            outlook = "You're demonstrating exam-ready skills."
        elif score >= 75:
            level = "good"
            outlook = "You're making great progress toward exam readiness."
        elif score >= 60:
            level = "progressing"
            outlook = "Continue practicing to build confidence."
        elif score >= 40:
            level = "developing"
            outlook = "Focus on the key areas identified below."
        else:
            level = "building foundations"
            outlook = "Regular practice will help build your skills."

        # Trend commentary
        trend_text = ""
        if trend == "improving":
            trend_text = " Your recent lessons show improvement, which is encouraging!"
        elif trend == "declining":
            trend_text = " Focus on maintaining consistency in your practice."
        elif trend == "stable":
            trend_text = " Your performance is consistent."

        # Build summary
        if lesson_count == 0:
            return "No lessons recorded yet. Start logging your driving practice to receive personalized insights and track your progress toward exam readiness."

        mistakes_per_lesson = total_mistakes / lesson_count if lesson_count > 0 else 0

        summary = (
            f"Based on your {lesson_count} recorded lesson{'s' if lesson_count != 1 else ''}, "
            f"your current readiness level is {level} with a score of {score}/100. "
            f"{outlook}{trend_text} "
        )

        if mistakes_per_lesson > 3:
            summary += "There are some areas that need focused attention."
        elif mistakes_per_lesson > 1:
            summary += "You're making steady progress with room for refinement."
        else:
            summary += "Keep up the excellent work!"

        return summary

    def _generate_default_recommendations(
        self,
        data: Dict[str, Any],
    ) -> List[Dict[str, str]]:
        """
        Generate default recommendations based on analysis.

        Args:
            data: Analysis data.

        Returns:
            List of recommendation dictionaries.
        """
        recommendations = []
        weaknesses = data.get("weaknesses", [])
        score = data.get("readiness_score", 50)

        # Recommendations based on weaknesses
        for weakness in weaknesses[:2]:
            area = weakness.get("area", "")
            rec = self._get_recommendation_for_area(area)
            if rec:
                recommendations.append(rec)

        # Add general recommendation based on score
        if score < 50:
            recommendations.append({
                "text": "Practice basic maneuvers in a quiet area before moving to busier roads",
                "priority": "high",
                "related_area": "general",
            })
        elif score < 75:
            recommendations.append({
                "text": "Increase practice frequency to build muscle memory and confidence",
                "priority": "medium",
                "related_area": "general",
            })
        else:
            recommendations.append({
                "text": "Practice in varied conditions (different times, weather) to build adaptability",
                "priority": "low",
                "related_area": "general",
            })

        return recommendations[:3]

    def _get_recommendation_for_area(
        self,
        area: str,
    ) -> Optional[Dict[str, str]]:
        """
        Get specific recommendation for a weakness area.

        Args:
            area: Name of the weakness area.

        Returns:
            Recommendation dictionary or None.
        """
        recommendations_map = {
            "Lane Change": {
                "text": "Practice lane changes on multi-lane roads. Focus on mirror checks, blind spot awareness, and smooth steering",
                "priority": "high",
                "related_area": "lane_change",
            },
            "Speed Control": {
                "text": "Pay attention to speed limit signs and use cruise control when appropriate. Practice maintaining consistent speeds",
                "priority": "high",
                "related_area": "speed_control",
            },
            "Following Distance": {
                "text": "Use the 3-second rule: pick a fixed point and count 3 seconds after the car ahead passes it",
                "priority": "high",
                "related_area": "following_distance",
            },
            "Turn Signals": {
                "text": "Make signaling automatic: always signal before any direction change, at least 100 feet ahead",
                "priority": "medium",
                "related_area": "signaling",
            },
            "Mirror Checks": {
                "text": "Develop a regular scanning pattern: check mirrors every 5-8 seconds, especially before any maneuver",
                "priority": "medium",
                "related_area": "mirror_checks",
            },
            "Right of Way": {
                "text": "Review right-of-way rules for intersections. When in doubt, yield to avoid accidents",
                "priority": "high",
                "related_area": "right_of_way",
            },
            "Hazard Perception": {
                "text": "Scan far ahead (12-15 seconds) to identify potential hazards early. Practice commentary driving",
                "priority": "high",
                "related_area": "hazard_perception",
            },
            "Parking Maneuvers": {
                "text": "Practice parallel and reverse parking in empty lots. Use reference points to guide your positioning",
                "priority": "medium",
                "related_area": "parking",
            },
            "Junction Observation": {
                "text": "At junctions, do a complete check: look left-right-left, check for pedestrians, and wait for a safe gap",
                "priority": "high",
                "related_area": "observation",
            },
            "Road Positioning": {
                "text": "Stay centered in your lane. Use lane markings as guides and maintain consistent distance from curb",
                "priority": "medium",
                "related_area": "positioning",
            },
        }

        return recommendations_map.get(area)
