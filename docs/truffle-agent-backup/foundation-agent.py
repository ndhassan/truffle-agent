#!/usr/bin/env python3
"""
Foundation Agent: Single Gemini Agent with Google Search
UNCHAINED Hackathon 2026 - Truffle Marketplace Demo

This is the foundation for the multi-agent system.
Tests core capabilities: Gemini API, Google Search integration, structured output.

Usage:
    python foundation-agent.py "Find best price for 100g black truffle, Turin delivery"
"""

import os
import sys
import json
from typing import Dict, List, Any
import google.generativeai as genai

# Configuration
GEMINI_MODEL = "gemini-1.5-flash"  # Fast + cheap for demo
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not GOOGLE_API_KEY:
    print("Error: GOOGLE_API_KEY environment variable not set")
    print("Set it with: export GOOGLE_API_KEY='your-key-here'")
    sys.exit(1)

# Configure Gemini
genai.configure(api_key=GOOGLE_API_KEY)


class TruffleAgent:
    """Single agent that handles truffle marketplace queries."""
    
    def __init__(self):
        self.model = genai.GenerativeModel(GEMINI_MODEL)
        print(f"✓ Initialized Gemini {GEMINI_MODEL}")
    
    def process_query(self, user_query: str) -> Dict[str, Any]:
        """
        Process a natural language query about truffle purchasing.
        
        Returns structured recommendation.
        """
        print(f"\n🔍 Processing query: {user_query}")
        
        # Step 1: Parse the query
        parsed = self._parse_query(user_query)
        print(f"✓ Parsed request:")
        print(f"  Species: {parsed.get('species', 'any')}")
        print(f"  Quantity: {parsed.get('quantity_g', '?')}g")
        print(f"  Location: {parsed.get('delivery_location', '?')}")
        print(f"  Urgency: {parsed.get('urgency', 'flexible')}")
        
        # Step 2: Search suppliers (for now, use the mock data from MET-14)
        # In full implementation, this would call Google Search API
        matches = self._search_suppliers(parsed)
        print(f"✓ Found {len(matches)} supplier matches")
        
        # Step 3: Analyze and recommend
        recommendation = self._recommend(matches, parsed)
        
        return recommendation
    
    def _parse_query(self, query: str) -> Dict[str, Any]:
        """
        Use Gemini to parse natural language query into structured data.
        """
        prompt = f"""
Extract truffle purchase details from this query. Return ONLY valid JSON.

Query: "{query}"

Extract:
- species: "Tuber melanosporum" (black winter), "Tuber magnatum" (white), "Tuber aestivum" (summer), "Tuber uncinatum" (burgundy), or "any"
- quantity_g: number in grams (if not specified, use 100)
- delivery_location: city or region
- urgency: "same_day", "within_24h", "within_week", or "flexible"
- max_budget: number in euros (if mentioned), otherwise null
- quality_preference: "premium", "balanced", or "budget"

Return JSON format:
{{
  "species": "...",
  "quantity_g": ...,
  "delivery_location": "...",
  "urgency": "...",
  "max_budget": ...,
  "quality_preference": "..."
}}
"""
        
        response = self.model.generate_content(prompt)
        
        # Parse JSON from response
        try:
            # Extract JSON from markdown code blocks if present
            text = response.text.strip()
            if "```json" in text:
                text = text.split("```json")[1].split("```")[0].strip()
            elif "```" in text:
                text = text.split("```")[1].split("```")[0].strip()
            
            parsed = json.loads(text)
            return parsed
        except (json.JSONDecodeError, IndexError) as e:
            print(f"Warning: Failed to parse Gemini response as JSON: {e}")
            print(f"Raw response: {response.text}")
            # Return default structure
            return {
                "species": "any",
                "quantity_g": 100,
                "delivery_location": "Italy",
                "urgency": "flexible",
                "max_budget": None,
                "quality_preference": "balanced"
            }
    
    def _search_suppliers(self, criteria: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Search for suppliers matching criteria.
        
        For foundation demo, returns mock data.
        Full implementation would use Google Search API or load from JSON.
        """
        # Mock supplier data (simplified from MET-14)
        mock_suppliers = [
            {
                "supplier": "Urbani Tartufi",
                "product_id": "TR-U001",
                "species": "Tuber melanosporum",
                "origin": "Norcia, Umbria",
                "price_per_kg": 980,
                "quantity_available_g": 1200,
                "delivery_days": 1,
                "quality_rating": 4.6,
                "certification": "DOP Norcia",
                "in_stock": True
            },
            {
                "supplier": "Tartufi Morra",
                "product_id": "TR-M002",
                "species": "Tuber melanosporum",
                "origin": "Alba, Piedmont",
                "price_per_kg": 1300,
                "quantity_available_g": 850,
                "delivery_days": 1,
                "quality_rating": 4.9,
                "certification": "DOP Piedmont",
                "in_stock": True
            },
            {
                "supplier": "Plantin Truffes",
                "product_id": "TR-P003",
                "species": "Tuber melanosporum",
                "origin": "Périgord, France",
                "price_per_kg": 1150,
                "quantity_available_g": 2000,
                "delivery_days": 2,
                "quality_rating": 4.7,
                "certification": "IGP Périgord",
                "in_stock": True
            },
            {
                "supplier": "Arotz Truffes",
                "product_id": "TR-A004",
                "species": "Tuber melanosporum",
                "origin": "Navarra, Spain",
                "price_per_kg": 820,
                "quantity_available_g": 1500,
                "delivery_days": 3,
                "quality_rating": 4.3,
                "certification": "DOP Navarra",
                "in_stock": True
            },
            {
                "supplier": "Tartufi Morra",
                "product_id": "TR-M005",
                "species": "Tuber magnatum",
                "origin": "Alba, Piedmont",
                "price_per_kg": 7200,
                "quantity_available_g": 120,
                "delivery_days": 1,
                "quality_rating": 5.0,
                "certification": "DOP Alba",
                "in_stock": True
            }
        ]
        
        # Filter by species if specified
        species = criteria.get("species", "any")
        if species != "any":
            mock_suppliers = [s for s in mock_suppliers if s["species"] == species]
        
        # Filter by availability
        quantity_needed = criteria.get("quantity_g", 100)
        mock_suppliers = [
            s for s in mock_suppliers 
            if s["in_stock"] and s["quantity_available_g"] >= quantity_needed
        ]
        
        # Calculate total cost for each
        for supplier in mock_suppliers:
            supplier["total_cost"] = round(
                (supplier["price_per_kg"] * quantity_needed / 1000), 2
            )
        
        # Sort by total cost
        mock_suppliers.sort(key=lambda x: x["total_cost"])
        
        return mock_suppliers[:5]  # Return top 5
    
    def _recommend(self, options: List[Dict[str, Any]], user_prefs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Use Gemini to analyze options and generate recommendation.
        """
        if not options:
            return {
                "error": "No suppliers found matching criteria",
                "suggestion": "Try expanding search (different species, higher budget, longer delivery time)"
            }
        
        # Prepare options summary for Gemini
        options_summary = "\n".join([
            f"{i+1}. {opt['supplier']} - €{opt['total_cost']} - {opt['delivery_days']} days - Quality: {opt['quality_rating']}/5 - {opt['certification']}"
            for i, opt in enumerate(options)
        ])
        
        prompt = f"""
You are a truffle purchasing advisor. Analyze these supplier options and recommend the best choice.

User Request:
- Species: {user_prefs.get('species', 'any')}
- Quantity: {user_prefs.get('quantity_g')}g
- Location: {user_prefs.get('delivery_location')}
- Urgency: {user_prefs.get('urgency', 'flexible')}
- Budget: {user_prefs.get('max_budget', 'not specified')}
- Quality preference: {user_prefs.get('quality_preference', 'balanced')}

Available Options:
{options_summary}

Scoring criteria:
- Quality: 40% (higher rating = better)
- Price: 30% (lower price = better)
- Delivery speed: 20% (faster = better)
- Certification: 10% (DOP/IGP = bonus)

Provide:
1. Top recommendation (which option number and why)
2. Brief explanation (1-2 sentences)
3. One alternative if the user wants to trade off differently

Return as JSON:
{{
  "recommended_option": 1,
  "supplier_name": "...",
  "total_cost": ...,
  "delivery_days": ...,
  "quality_rating": ...,
  "reason": "...",
  "alternative": {{
    "option": 2,
    "supplier_name": "...",
    "reason": "..."
  }}
}}
"""
        
        response = self.model.generate_content(prompt)
        
        # Parse response
        try:
            text = response.text.strip()
            if "```json" in text:
                text = text.split("```json")[1].split("```")[0].strip()
            elif "```" in text:
                text = text.split("```")[1].split("```")[0].strip()
            
            recommendation = json.loads(text)
            
            # Enrich with full details from the recommended option
            recommended_idx = recommendation.get("recommended_option", 1) - 1
            if 0 <= recommended_idx < len(options):
                full_details = options[recommended_idx]
                recommendation["details"] = full_details
            
            return recommendation
            
        except (json.JSONDecodeError, IndexError) as e:
            print(f"Warning: Failed to parse recommendation: {e}")
            # Fallback: just return the first option
            best = options[0]
            return {
                "recommended_option": 1,
                "supplier_name": best["supplier"],
                "total_cost": best["total_cost"],
                "delivery_days": best["delivery_days"],
                "quality_rating": best["quality_rating"],
                "reason": f"Best value at €{best['total_cost']} with {best['delivery_days']}-day delivery",
                "details": best
            }
    
    def format_output(self, recommendation: Dict[str, Any]) -> str:
        """Format recommendation for human reading."""
        if "error" in recommendation:
            return f"\n❌ {recommendation['error']}\n💡 {recommendation['suggestion']}\n"
        
        output = "\n" + "="*60 + "\n"
        output += "🏆 RECOMMENDATION\n"
        output += "="*60 + "\n\n"
        
        output += f"Supplier: {recommendation['supplier_name']}\n"
        output += f"Price: €{recommendation['total_cost']}\n"
        output += f"Delivery: {recommendation['delivery_days']} day(s)\n"
        output += f"Quality: {recommendation['quality_rating']}/5\n"
        
        if "details" in recommendation:
            details = recommendation["details"]
            output += f"Origin: {details.get('origin', 'N/A')}\n"
            output += f"Certification: {details.get('certification', 'N/A')}\n"
        
        output += f"\nWhy: {recommendation['reason']}\n"
        
        if "alternative" in recommendation and recommendation["alternative"]:
            alt = recommendation["alternative"]
            output += f"\n📌 Alternative: {alt.get('supplier_name', alt.get('option', '?'))}\n"
            output += f"   Reason: {alt.get('reason', 'Different trade-off')}\n"
        
        output += "\n" + "="*60 + "\n"
        
        return output


def main():
    """CLI entry point."""
    if len(sys.argv) < 2:
        print("Usage: python foundation-agent.py \"<query>\"")
        print("Example: python foundation-agent.py \"Find best price for 100g black truffle, Turin delivery\"")
        sys.exit(1)
    
    query = " ".join(sys.argv[1:])
    
    # Initialize agent
    agent = TruffleAgent()
    
    # Process query
    result = agent.process_query(query)
    
    # Display result
    print(agent.format_output(result))
    
    # Also save as JSON
    output_file = "recommendation.json"
    with open(output_file, "w") as f:
        json.dump(result, f, indent=2)
    print(f"💾 Full details saved to {output_file}\n")


if __name__ == "__main__":
    main()
