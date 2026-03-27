#!/usr/bin/env python3
"""
Recommender Agent: Final decision and explanation generation
Part of the UNCHAINED multi-agent orchestrator
"""

import os
from typing import Dict, List, Any
import google.generativeai as genai


class RecommenderAgent:
    """
    Selects best match and generates human-friendly explanation.
    
    Responsibilities:
    - Apply user preferences to ranked options
    - Generate natural language explanation
    - Provide alternatives
    """
    
    def __init__(self, model_name: str = "gemini-1.5-flash"):
        """
        Initialize with Gemini model for explanation generation.
        
        Args:
            model_name: Gemini model to use
        """
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY environment variable not set")
        
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(model_name)
        print(f"✓ Recommender initialized with {model_name}")
    
    def select(
        self, 
        analysis: Dict[str, Any], 
        user_prefs: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Select best recommendation based on analysis and user preferences.
        
        Args:
            analysis: Output from AnalyzerAgent (ranked_options + analysis)
            user_prefs: User preferences (urgency, budget, quality_preference)
        
        Returns:
            Dict with:
                - recommendation: Selected option with full details
                - why: Explanation text
                - alternatives: List of other good options
        """
        ranked_options = analysis.get("ranked_options", [])
        
        if not ranked_options:
            return {
                "error": "No options available",
                "suggestion": "Try broadening search criteria"
            }
        
        # Apply user preference filters
        candidates = self._filter_by_preferences(ranked_options, user_prefs)
        
        if not candidates:
            # Fallback to top-ranked if filters eliminate everything
            candidates = ranked_options
        
        # Pick top candidate
        recommendation = candidates[0]
        
        # Generate explanation using Gemini
        explanation = self._generate_explanation(
            recommendation, 
            candidates[1:3] if len(candidates) > 1 else [],
            user_prefs
        )
        
        return {
            "recommendation": recommendation,
            "why": explanation["reason"],
            "alternatives": explanation.get("alternatives", []),
            "next_steps": f"Contact: {recommendation['supplier']}"
        }
    
    def _filter_by_preferences(
        self, 
        options: List[Dict[str, Any]], 
        prefs: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Filter and re-sort options based on user preferences.
        """
        filtered = options.copy()
        
        # Urgency filter
        urgency = prefs.get("urgency", "flexible")
        if urgency == "same_day":
            filtered = [o for o in filtered if o["delivery_days"] <= 0]
        elif urgency == "within_24h":
            filtered = [o for o in filtered if o["delivery_days"] <= 1]
        elif urgency == "within_week":
            filtered = [o for o in filtered if o["delivery_days"] <= 7]
        
        # Budget filter
        max_budget = prefs.get("max_budget")
        if max_budget:
            filtered = [o for o in filtered if o["total_cost"] <= max_budget]
        
        # Quality preference re-sort
        quality_pref = prefs.get("quality_preference", "balanced")
        if quality_pref == "premium":
            # Prioritize quality rating over score
            filtered = sorted(filtered, key=lambda x: x["quality_rating"], reverse=True)
        elif quality_pref == "budget":
            # Prioritize price over score
            filtered = sorted(filtered, key=lambda x: x["total_cost"])
        # else: keep default score-based ranking
        
        return filtered
    
    def _generate_explanation(
        self,
        recommendation: Dict[str, Any],
        alternatives: List[Dict[str, Any]],
        user_prefs: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Use Gemini to generate natural language explanation.
        """
        # Build context
        rec_summary = (
            f"{recommendation['supplier']}: €{recommendation['total_cost']}, "
            f"{recommendation['delivery_days']} day(s), "
            f"{recommendation['quality_rating']}/5 quality, "
            f"Score: {recommendation.get('score', 'N/A')}"
        )
        
        alt_summaries = [
            f"{alt['supplier']}: €{alt['total_cost']}, "
            f"{alt['delivery_days']} day(s), "
            f"{alt['quality_rating']}/5 quality"
            for alt in alternatives
        ]
        
        prompt = f"""
You are a truffle purchasing advisor. Explain why this recommendation is best.

User Request:
- Species: {user_prefs.get('species', 'any')}
- Quantity: {user_prefs.get('quantity_g')}g
- Location: {user_prefs.get('delivery_location')}
- Urgency: {user_prefs.get('urgency', 'flexible')}
- Quality preference: {user_prefs.get('quality_preference', 'balanced')}

Recommendation:
{rec_summary}
Trade-offs: {recommendation.get('trade_offs', 'Well balanced')}

Other options considered:
{chr(10).join(f"- {s}" for s in alt_summaries) if alt_summaries else "None"}

Provide:
1. Brief reason (1-2 sentences) why this is the best choice
2. Suggest 1 alternative if user wants a different trade-off

Keep it concise and natural. Focus on the key deciding factors.

Return plain text (no JSON).
"""
        
        try:
            response = self.model.generate_content(prompt)
            explanation_text = response.text.strip()
            
            # Parse alternatives from response (simple heuristic)
            # For demo, just use the passed alternatives
            formatted_alternatives = []
            for alt in alternatives[:1]:  # Take top alternative
                formatted_alternatives.append({
                    "supplier": alt["supplier"],
                    "reason": alt.get("trade_offs", "Different trade-off"),
                    "cost": alt["total_cost"],
                    "delivery_days": alt["delivery_days"]
                })
            
            return {
                "reason": explanation_text,
                "alternatives": formatted_alternatives
            }
            
        except Exception as e:
            print(f"Warning: Gemini explanation failed: {e}")
            # Fallback to template
            return {
                "reason": (
                    f"Best balance of price (€{recommendation['total_cost']}), "
                    f"quality ({recommendation['quality_rating']}/5), "
                    f"and delivery ({recommendation['delivery_days']} day(s))."
                ),
                "alternatives": [
                    {
                        "supplier": alt["supplier"],
                        "reason": alt.get("trade_offs", "Different trade-off"),
                        "cost": alt["total_cost"],
                        "delivery_days": alt["delivery_days"]
                    }
                    for alt in alternatives[:1]
                ]
            }
