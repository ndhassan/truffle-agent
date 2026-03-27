#!/usr/bin/env python3
"""
Scanner Agent: Supplier database search and inventory check
Part of the UNCHAINED multi-agent orchestrator
"""

import json
from typing import Dict, List, Any


class ScannerAgent:
    """
    Searches supplier database and returns matching listings.
    
    Responsibilities:
    - Load supplier data
    - Filter by species, stock, location
    - Calculate costs (price + shipping)
    - Return top matches sorted by price
    """
    
    def __init__(self, data_path: str = None):
        """
        Initialize with supplier data.
        
        Args:
            data_path: Path to suppliers JSON file (optional, uses mock if not provided)
        """
        self.suppliers = self._load_suppliers(data_path)
        print(f"✓ Scanner initialized with {len(self.suppliers)} suppliers")
    
    def _load_suppliers(self, data_path: str = None) -> List[Dict[str, Any]]:
        """Load supplier data from JSON or use mock data."""
        if data_path:
            try:
                with open(data_path) as f:
                    data = json.load(f)
                    return data.get("suppliers", [])
            except (FileNotFoundError, json.JSONDecodeError) as e:
                print(f"Warning: Failed to load {data_path}: {e}")
                print("Falling back to mock data")
        
        # Mock supplier data (aligned with foundation-agent.py)
        return [
            {
                "name": "Urbani Tartufi",
                "inventory": [
                    {
                        "product_id": "TR-U001",
                        "species": "Tuber melanosporum",
                        "origin": "Norcia, Umbria",
                        "price_per_kg": 980,
                        "available_weight_g": 1200,
                        "in_stock": True
                    }
                ],
                "delivery": {
                    "typical_days": {"Italy": 1, "Europe": 2, "Worldwide": 5},
                    "free_shipping_threshold": 200
                },
                "rating": {
                    "overall": 4.6,
                    "reviews_count": 834
                },
                "certification": "DOP Norcia"
            },
            {
                "name": "Tartufi Morra",
                "inventory": [
                    {
                        "product_id": "TR-M002",
                        "species": "Tuber melanosporum",
                        "origin": "Alba, Piedmont",
                        "price_per_kg": 1300,
                        "available_weight_g": 850,
                        "in_stock": True
                    },
                    {
                        "product_id": "TR-M005",
                        "species": "Tuber magnatum",
                        "origin": "Alba, Piedmont",
                        "price_per_kg": 7200,
                        "available_weight_g": 120,
                        "in_stock": True
                    }
                ],
                "delivery": {
                    "typical_days": {"Italy": 1, "Europe": 3, "Worldwide": 7},
                    "free_shipping_threshold": 300
                },
                "rating": {
                    "overall": 4.9,
                    "reviews_count": 1247
                },
                "certification": "DOP Piedmont"
            },
            {
                "name": "Plantin Truffes",
                "inventory": [
                    {
                        "product_id": "TR-P003",
                        "species": "Tuber melanosporum",
                        "origin": "Périgord, France",
                        "price_per_kg": 1150,
                        "available_weight_g": 2000,
                        "in_stock": True
                    }
                ],
                "delivery": {
                    "typical_days": {"France": 1, "Europe": 2, "Worldwide": 6},
                    "free_shipping_threshold": 250
                },
                "rating": {
                    "overall": 4.7,
                    "reviews_count": 612
                },
                "certification": "IGP Périgord"
            },
            {
                "name": "Arotz Truffes",
                "inventory": [
                    {
                        "product_id": "TR-A004",
                        "species": "Tuber melanosporum",
                        "origin": "Navarra, Spain",
                        "price_per_kg": 820,
                        "available_weight_g": 1500,
                        "in_stock": True
                    }
                ],
                "delivery": {
                    "typical_days": {"Spain": 1, "Europe": 3, "Worldwide": 8},
                    "free_shipping_threshold": 150
                },
                "rating": {
                    "overall": 4.3,
                    "reviews_count": 289
                },
                "certification": "DOP Navarra"
            }
        ]
    
    def search(self, criteria: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Search for suppliers matching criteria.
        
        Args:
            criteria: Dict with keys:
                - species (str): e.g. "Tuber melanosporum"
                - quantity_g (int): grams needed
                - delivery_location (str): city/country
                - urgency (str): optional
                - max_budget (float): optional
        
        Returns:
            List of matching options, sorted by total cost (cheapest first)
        """
        results = []
        species = criteria.get("species", "any")
        quantity_g = criteria.get("quantity_g", 100)
        location = criteria.get("delivery_location", "Italy")
        
        for supplier in self.suppliers:
            for item in supplier["inventory"]:
                # Match criteria
                if not self._matches(item, species, quantity_g):
                    continue
                
                # Calculate cost
                total_cost = self._calculate_cost(
                    item, 
                    quantity_g, 
                    supplier["delivery"],
                    location
                )
                
                # Build result
                results.append({
                    "supplier": supplier["name"],
                    "product_id": item["product_id"],
                    "species": item["species"],
                    "origin": item["origin"],
                    "price_per_kg": item["price_per_kg"],
                    "quantity_available_g": item["available_weight_g"],
                    "total_cost": total_cost,
                    "delivery_days": self._get_delivery_days(supplier["delivery"], location),
                    "quality_rating": supplier["rating"]["overall"],
                    "reviews_count": supplier["rating"]["reviews_count"],
                    "certification": supplier.get("certification", "None")
                })
        
        # Sort by total cost (cheapest first)
        results.sort(key=lambda x: x["total_cost"])
        
        # Return top 5
        return results[:5]
    
    def _matches(self, item: Dict[str, Any], species: str, quantity_g: int) -> bool:
        """Check if item matches search criteria."""
        # Species match
        if species != "any" and item["species"] != species:
            return False
        
        # Stock availability
        if not item.get("in_stock", False):
            return False
        
        # Sufficient quantity
        if item.get("available_weight_g", 0) < quantity_g:
            return False
        
        return True
    
    def _calculate_cost(
        self, 
        item: Dict[str, Any], 
        quantity_g: int,
        delivery_info: Dict[str, Any],
        location: str
    ) -> float:
        """Calculate total cost including shipping."""
        # Base cost
        base_cost = (item["price_per_kg"] * quantity_g) / 1000
        
        # Shipping (simplified - check if over free threshold)
        free_threshold = delivery_info.get("free_shipping_threshold", 200)
        shipping_cost = 0 if base_cost >= free_threshold else 15  # €15 flat rate
        
        return round(base_cost + shipping_cost, 2)
    
    def _get_delivery_days(self, delivery_info: Dict[str, Any], location: str) -> int:
        """Get estimated delivery days for location."""
        typical_days = delivery_info.get("typical_days", {})
        
        # Try exact match first
        if location in typical_days:
            return typical_days[location]
        
        # Country-level fallback
        if "Italy" in location:
            return typical_days.get("Italy", 2)
        elif "France" in location:
            return typical_days.get("France", 2)
        elif "Spain" in location:
            return typical_days.get("Spain", 2)
        else:
            return typical_days.get("Europe", 3)
