"""
Multi-Agent System for Truffle Marketplace
UNCHAINED Hackathon 2026
"""

# Old reference agents (kept for pattern reuse — may fail if pricing_engine.py deleted)
try:
    from .scanner import ScannerAgent
    from .analyzer import AnalyzerAgent
    from .recommender import RecommenderAgent
except ImportError:
    ScannerAgent = None
    AnalyzerAgent = None
    RecommenderAgent = None

# New Order-to-Cash agents
from .order_intake import OrderIntakeAgent
from .invoice_generator import InvoiceGeneratorAgent
from .payment_tracker import PaymentTrackerAgent
from .compliance_checker import ComplianceCheckerAgent
from .anomaly_detector import AnomalyDetectorAgent
from .procurement import ProcurementAgent

__all__ = [
    "OrderIntakeAgent", "InvoiceGeneratorAgent", "PaymentTrackerAgent",
    "ComplianceCheckerAgent", "AnomalyDetectorAgent", "ProcurementAgent",
]
