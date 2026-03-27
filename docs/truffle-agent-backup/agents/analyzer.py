#!/usr/bin/env python3
"""
Analyzer Agent: Comparative analysis and scoring
Part of the UNCHAINED multi-agent orchestrator
"""

from typing import Dict, List, Any


class AnalyzerAgent:
    """
    Compares supplier options across multiple dimensions.
    
    Responsibilities:
    - Score each option (quality 40%, price 30%, speed 20%, cert 10%)
    - Rank by score
    - Identify trade-offs
    """
    
    def __init__(self):
        print("✓ Analyzer initialized")
    
    def compare(self, options: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Analyze and rank supplier options.
        
        Args:
            options: List of supplier matches from Scanner
        
        Returns:
            Dict with:
                - ranked_options: Sorted list with scores
                - analysis: Summary of best value, quality, speed
        """
        if not options:
            return {
                "ranked_options": [],
                "analysis": {
                    "best_value": None,
                    "best_quality": None,
                    "fastest": None
                }
            }
        
        # Calculate scores
        scored_options = []
        for opt in options:
            score = self._calculate_score(opt, options)
            scored_opt = opt.copy()
            scored_opt["score"] = score
            scored_opt["trade_offs"] = self._identify_tradeoffs(opt, options)
            scored_options.append(scored_opt)
        
        # Sort by score (highest first)
        ranked = sorted(scored_options, key=lambda x: x["score"], reverse=True)
        
        # Analysis summary
        analysis = {
            "best_value": ranked[0]["supplier"],  # Highest score
            "best_quality": max(options, key=lambda x: x["quality_rating"])["supplier"],
            "fastest": min(options, key=lambda x: x["delivery_days"])["supplier"],
            "cheapest": min(options, key=lambda x: x["total_cost"])["supplier"]
        }
        
        return {
            "ranked_options": ranked,
            "analysis": analysis
        }
    
    def _calculate_score(self, option: Dict[str, Any], all_options: List[Dict[str, Any]]) -> float:
        """
        Calculate weighted score for an option.
        
        Formula:
            score = quality_score * 0.4 +
                    price_score * 0.3 +
                    speed_score * 0.2 +
                    cert_score * 0.1
        
        Where each component is normalized 0-1 (higher = better)
        """
        # Extract values
        quality = option["quality_rating"]  # 0-5
        price = option["total_cost"]
        delivery_days = option["delivery_days"]
        certification = option.get("certification", "None")
        
        # Normalize quality (0-5 scale → 0-1)
        quality_score = quality / 5.0
        
        # Normalize price (lower is better, invert)
        prices = [o["total_cost"] for o in all_options]
        min_price = min(prices)
        max_price = max(prices)
        if max_price > min_price:
            price_score = 1 - ((price - min_price) / (max_price - min_price))
        else:
            price_score = 1.0  # All same price
        
        # Normalize delivery speed (lower days = better)
        delivery_days_list = [o["delivery_days"] for o in all_options]
        min_days = min(delivery_days_list)
        max_days = max(delivery_days_list)
        if max_days > min_days:
            speed_score = 1 - ((delivery_days - min_days) / (max_days - min_days))
        else:
            speed_score = 1.0  # All same speed
        
        # Certification bonus (binary)
        cert_score = 1.0 if certification and certification != "None" else 0.0
        
        # Weighted sum
        total_score = (
            quality_score * 0.4 +
            price_score * 0.3 +
            speed_score * 0.2 +
            cert_score * 0.1
        )
        
        return round(total_score, 3)
    
    def _identify_tradeoffs(self, option: Dict[str, Any], all_options: List[Dict[str, Any]]) -> str:
        """
        Identify key trade-offs vs other options.
        
        Returns a human-readable string like:
        "Lower quality (-0.3 vs Morra) but €32 cheaper"
        """
        # Find best quality option
        best_quality = max(all_options, key=lambda x: x["quality_rating"])
        best_quality_diff = option["quality_rating"] - best_quality["quality_rating"]
        
        # Find cheapest option
        cheapest = min(all_options, key=lambda x: x["total_cost"])
        price_diff = option["total_cost"] - cheapest["total_cost"]
        
        # Find fastest option
        fastest = min(all_options, key=lambda x: x["delivery_days"])
        speed_diff = option["delivery_days"] - fastest["delivery_days"]
        
        trade_offs = []
        
        # Quality trade-off
        if best_quality_diff < -0.1:
            trade_offs.append(
                f"Lower quality ({best_quality_diff:.1f} vs {best_quality['supplier']})"
            )
        elif best_quality_diff > 0.1:
            trade_offs.append(
                f"Higher quality (+{best_quality_diff:.1f} vs others)"
            )
        
        # Price trade-off
        if price_diff > 5:
            trade_offs.append(f"€{int(price_diff)} more expensive")
        elif price_diff < -5:
            trade_offs.append(f"€{int(abs(price_diff))} cheaper")
        
        # Speed trade-off
        if speed_diff > 0:
            trade_offs.append(f"{speed_diff} day(s) slower delivery")
        elif speed_diff < 0:
            trade_offs.append(f"{abs(speed_diff)} day(s) faster")
        
        if not trade_offs:
            return "Well balanced option"
        
        return ", ".join(trade_offs)
