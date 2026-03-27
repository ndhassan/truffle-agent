#!/usr/bin/env python3
"""
Orchestrator Agent: Multi-agent workflow coordinator
UNCHAINED Hackathon 2026 - Truffle Marketplace Demo

SequentialAgent pattern: Coordinates Scanner → Analyzer → Recommender

Usage:
    python orchestrator.py "Find best price for 100g black truffle, Turin delivery"
"""

import os
import sys
import json
from typing import Dict, Any
import google.generativeai as genai

from agents import ScannerAgent, AnalyzerAgent, RecommenderAgent


class OrchestratorAgent:
    """
    Coordinates the multi-agent workflow for truffle marketplace queries.
    
    Flow:
        User Query
            ↓
        Parse (this agent)
            ↓
        Scanner (search suppliers)
            ↓
        Analyzer (score & rank)
            ↓
        Recommender (select & explain)
            ↓
        Final Response
    """
    
    def __init__(self, model_name: str = "gemini-1.5-flash"):
        """
        Initialize orchestrator and sub-agents.
        
        Args:
            model_name: Gemini model for query parsing
        """
        # Initialize Gemini for query parsing
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY environment variable not set")
        
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(model_name)
        
        # Initialize sub-agents
        self.scanner = ScannerAgent()
        self.analyzer = AnalyzerAgent()
        self.recommender = RecommenderAgent(model_name)
        
        print(f"✓ Orchestrator initialized with {model_name}")
        print("✓ All agents ready\n")
    
    def process_query(self, user_query: str) -> Dict[str, Any]:
        """
        Process a natural language query through the full agent pipeline.
        
        Args:
            user_query: Natural language request
        
        Returns:
            Final recommendation with explanation and alternatives
        """
        print(f"🔍 Query: {user_query}\n")
        
        # Step 1: Parse query into structured data
        print("Step 1/4: Parsing query...")
        parsed = self._parse_query(user_query)
        print(f"✓ Extracted:")
        print(f"  Species: {parsed.get('species', 'any')}")
        print(f"  Quantity: {parsed.get('quantity_g')}g")
        print(f"  Location: {parsed.get('delivery_location')}")
        print(f"  Urgency: {parsed.get('urgency', 'flexible')}")
        if parsed.get("max_budget"):
            print(f"  Budget: €{parsed['max_budget']}")
        print(f"  Quality preference: {parsed.get('quality_preference', 'balanced')}")
        print()
        
        # Step 2: Search suppliers
        print("Step 2/4: Scanning suppliers...")
        matches = self.scanner.search(parsed)
        print(f"✓ Found {len(matches)} matching suppliers")
        print()
        
        if not matches:
            return {
                "error": "No suppliers found matching criteria",
                "suggestion": "Try different species, higher budget, or longer delivery time",
                "query": parsed
            }
        
        # Step 3: Analyze and rank
        print("Step 3/4: Analyzing options...")
        analysis = self.analyzer.compare(matches)
        print(f"✓ Ranked {len(analysis['ranked_options'])} options")
        print(f"  Best value: {analysis['analysis']['best_value']}")
        print(f"  Best quality: {analysis['analysis']['best_quality']}")
        print(f"  Fastest: {analysis['analysis']['fastest']}")
        print()
        
        # Step 4: Recommend with explanation
        print("Step 4/4: Generating recommendation...")
        recommendation = self.recommender.select(analysis, parsed)
        print("✓ Recommendation ready\n")
        
        # Add metadata
        recommendation["query"] = parsed
        recommendation["matches_found"] = len(matches)
        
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
- delivery_location: city or region (if not specified, use "Italy")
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
        
        try:
            response = self.model.generate_content(prompt)
            
            # Parse JSON from response
            text = response.text.strip()
            if "```json" in text:
                text = text.split("```json")[1].split("```")[0].strip()
            elif "```" in text:
                text = text.split("```")[1].split("```")[0].strip()
            
            parsed = json.loads(text)
            return parsed
            
        except (json.JSONDecodeError, Exception) as e:
            print(f"Warning: Failed to parse query: {e}")
            # Return sensible defaults
            return {
                "species": "any",
                "quantity_g": 100,
                "delivery_location": "Italy",
                "urgency": "flexible",
                "max_budget": None,
                "quality_preference": "balanced"
            }
    
    def format_output(self, result: Dict[str, Any]) -> str:
        """Format final result for human reading."""
        if "error" in result:
            output = f"\n❌ {result['error']}\n"
            output += f"💡 Suggestion: {result['suggestion']}\n"
            return output
        
        rec = result["recommendation"]
        
        output = "\n" + "="*70 + "\n"
        output += "🏆 RECOMMENDATION\n"
        output += "="*70 + "\n\n"
        
        output += f"Supplier:      {rec['supplier']}\n"
        output += f"Product:       {rec['species']}\n"
        output += f"Origin:        {rec['origin']}\n"
        output += f"Price:         €{rec['total_cost']}\n"
        output += f"Delivery:      {rec['delivery_days']} day(s) to {result['query']['delivery_location']}\n"
        output += f"Quality:       {rec['quality_rating']}/5 ({rec.get('reviews_count', 0)} reviews)\n"
        output += f"Certification: {rec.get('certification', 'N/A')}\n"
        output += f"Score:         {rec.get('score', 'N/A')}\n"
        
        output += f"\n📌 Why this choice:\n{result['why']}\n"
        
        if result.get("alternatives"):
            output += f"\n💡 Alternatives:\n"
            for alt in result["alternatives"]:
                output += f"  • {alt['supplier']} (€{alt['cost']}, {alt['delivery_days']} days)\n"
                output += f"    {alt['reason']}\n"
        
        output += f"\n📞 {result.get('next_steps', 'Contact supplier to order')}\n"
        
        output += "\n" + "="*70 + "\n"
        
        return output


def main():
    """CLI entry point."""
    if len(sys.argv) < 2:
        print("Usage: python orchestrator.py \"<query>\"")
        print("\nExamples:")
        print('  python orchestrator.py "Find best price for 100g black truffle, Turin delivery"')
        print('  python orchestrator.py "Highest quality white truffle, 50g, Milan, budget €400"')
        print('  python orchestrator.py "Cheapest black truffle, 200g, Barcelona"')
        sys.exit(1)
    
    query = " ".join(sys.argv[1:])
    
    try:
        # Initialize orchestrator
        orchestrator = OrchestratorAgent()
        
        # Process query
        result = orchestrator.process_query(query)
        
        # Display result
        print(orchestrator.format_output(result))
        
        # Save full details
        output_file = "orchestrator-result.json"
        with open(output_file, "w") as f:
            json.dump(result, f, indent=2)
        print(f"💾 Full details saved to {output_file}\n")
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
