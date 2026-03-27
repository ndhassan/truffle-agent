#!/bin/bash
# Test script for multi-agent orchestrator
# UNCHAINED Hackathon 2026

echo "🧪 Testing Multi-Agent Orchestrator"
echo "===================================="
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found"
    exit 1
fi

# Check GOOGLE_API_KEY
if [ -z "$GOOGLE_API_KEY" ]; then
    echo "❌ GOOGLE_API_KEY not set"
    echo "Set it with: export GOOGLE_API_KEY='your-key-here'"
    exit 1
fi

echo "✓ Python 3 found"
echo "✓ GOOGLE_API_KEY set"
echo ""

# Test 1: Basic query
echo "Test 1: Basic black truffle search"
echo "-----------------------------------"
python3 orchestrator.py "Find best price for 100g black truffle, Turin delivery"
if [ $? -ne 0 ]; then
    echo "❌ Test 1 failed"
    exit 1
fi
echo ""

# Test 2: Premium quality
echo "Test 2: Premium white truffle"
echo "------------------------------"
python3 orchestrator.py "Highest quality white truffle, 50g, Milan"
if [ $? -ne 0 ]; then
    echo "❌ Test 2 failed"
    exit 1
fi
echo ""

# Test 3: Budget option
echo "Test 3: Budget-conscious search"
echo "--------------------------------"
python3 orchestrator.py "Cheapest black truffle, 200g, Barcelona"
if [ $? -ne 0 ]; then
    echo "❌ Test 3 failed"
    exit 1
fi
echo ""

echo "✅ All tests passed!"
echo ""
echo "Next steps:"
echo "  1. Review generated orchestrator-result.json"
echo "  2. Test with real GOOGLE_API_KEY"
echo "  3. Add FastAPI wrapper (MET-29)"
echo "  4. Prepare demo queries for March 21"
