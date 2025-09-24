#!/bin/bash

# Agno + Mistral-Small Test Suite Runner
# This script runs all 11 tests sequentially

echo "🚀 Starting Agno + Mistral-Small Test Suite"
echo "=============================================="

# Set API key
export MISTRAL_API_KEY="REDACTED_MISTRAL_KEY"

# Activate virtual environment
source test1/venv/bin/activate

echo ""
echo "📊 Running Test 1: Latency Per Tool Call And Token Usage per tool"
echo "=================================================================="
cd test1
python test_agent_agno.py
cd ..

echo ""
echo "📊 Running Test 2: Latency Per Task And Tokens Per Task"
echo "======================================================="
cd test2
python test_agent_agno.py
cd ..

echo ""
echo "📊 Running Test 3: Latency Per Request"
echo "======================================"
cd test3
python test_agent_agno.py
cd ..

echo ""
echo "📊 Running Test 4: AgentOps"
echo "==========================="
cd test4
python test_agent_agno.py
cd ..

echo ""
echo "📊 Running Test 5: Agent Success Rate And Task Completion Rate"
echo "=============================================================="
cd test5
python test_agent_agno.py
cd ..

echo ""
echo "📊 Running Test 6: Goal Adherence"
echo "================================="
cd test6
python test_agent_agno.py
cd ..

echo ""
echo "📊 Running Test 7: Output Format Success Rate"
echo "============================================="
cd test7
python test_agent_agno.py
cd ..

echo ""
echo "📊 Running Test 8: Tool Selection Accuracy"
echo "=========================================="
cd test8
python test_agent_agno.py
cd ..

echo ""
echo "📊 Running Test 9: Tool Success Rate"
echo "===================================="
cd test9
python test_agent_agno.py
cd ..

echo ""
echo "📊 Running Test 10: Number of API Calls"
echo "======================================="
cd test10
python test_agent_agno.py
cd ..

echo ""
echo "📊 Running Test 11: Number of Interactions Between Agents"
echo "=========================================================="
cd test11
python test_agent_agno.py
cd ..

echo ""
echo "🎉 All 11 tests completed!"
echo "=========================="

