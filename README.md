# Agno + Mistral-Small Test Suite

This repository contains a comprehensive test suite for the Agno framework with Mistral-Small model, based on the Guardrails IBM test structure. Each test focuses on different aspects of agent performance and monitoring.

## Test Structure

### Test 1: Latency Per Tool Call And Token Usage per tool
**Location**: `test1/`
- **Focus**: Tool-level latency and token consumption tracking
- **Features**: Single query with detailed tool usage metrics
- **Metrics**: Latency per tool call, token usage per tool, tool efficiency

### Test 2: Latency Per Task And Tokens Per Task
**Location**: `test2/`
- **Focus**: Task-level performance analysis
- **Features**: Multiple tasks with comprehensive tracking
- **Metrics**: Average latency per task, tokens per task, task success rate

### Test 3: Latency Per Request
**Location**: `test3/`
- **Focus**: Request-level latency analysis
- **Features**: Statistical analysis of request performance
- **Metrics**: Min/max/avg latency, standard deviation, request success rate

### Test 4: AgentOps
**Location**: `test4/`
- **Focus**: AgentOps monitoring and telemetry
- **Features**: Enhanced observability and session tracking
- **Metrics**: Telemetry events, session replay, monitoring data

### Test 5: Agent Success Rate And Task Completion Rate
**Location**: `test5/`
- **Focus**: Success rate and completion rate analysis
- **Features**: Multi-scenario testing with quality scoring
- **Metrics**: Agent success rate, task completion rate, quality scores

### Test 6: Goal Adherence
**Location**: `test6/`
- **Focus**: Agent ability to follow specific instructions and complete goals
- **Features**: Multiple goal scenarios with adherence scoring
- **Metrics**: Goal adherence rate, instruction compliance, completion accuracy

### Test 7: Output Format Success Rate
**Location**: `test7/`
- **Focus**: Agent ability to follow specific output format requirements
- **Features**: JSON, Markdown, XML, Table, and YAML format testing
- **Metrics**: Format compliance rate, validation success, structure accuracy

### Test 8: Tool Selection Accuracy
**Location**: `test8/`
- **Focus**: Agent ability to select correct tools for different tasks
- **Features**: Various task types requiring different tool usage patterns
- **Metrics**: Tool selection accuracy, appropriateness scoring, efficiency analysis

### Test 9: Tool Success Rate
**Location**: `test9/`
- **Focus**: Success rate of tool executions and their effectiveness
- **Features**: Multiple tool usage scenarios with success evaluation
- **Metrics**: Tool success rate, effectiveness scoring, reliability analysis

### Test 10: Number of API Calls
**Location**: `test10/`
- **Focus**: API call frequency and efficiency tracking
- **Features**: API usage optimization and call pattern analysis
- **Metrics**: API call count, efficiency ratios, optimization opportunities

### Test 11: Number of Interactions Between Agents
**Location**: `test11/`
- **Focus**: Multi-agent communication and coordination patterns
- **Features**: Research, Analysis, and Coordination agent workflows
- **Metrics**: Interaction count, coordination efficiency, multi-agent success

## Quick Start

### Prerequisites
- Python 3.8+
- Mistral API key
- AgentOps API key (optional)

### Setup
1. Clone the repository
2. Navigate to any test folder
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Set your API key:
   ```bash
   export MISTRAL_API_KEY="your_mistral_api_key_here"
   ```
5. Run the test:
   ```bash
   python test_agent_agno.py
   ```

## Test Features

### Common Features Across All Tests
- ✅ Agno framework integration
- ✅ Mistral-Small model
- ✅ Google Search tools
- ✅ AgentOps monitoring
- ✅ Real-time metrics tracking
- ✅ Color-coded output
- ✅ Performance analysis

### Individual Test Features
- **Test 1**: Tool call analysis, streaming responses
- **Test 2**: Multi-task execution, task-level metrics
- **Test 3**: Statistical analysis, request performance
- **Test 4**: Telemetry collection, session monitoring
- **Test 5**: Quality scoring, success rate analysis

## Based on Official Documentation

All tests follow the official [Agno documentation](https://docs.agno.com/introduction) best practices:
- High-performance runtime for multi-agent systems
- Session management and memory
- Tool integration and MCP support
- AgentOS runtime capabilities
- Complete data privacy and security

## Test Results

Each test provides detailed metrics including:
- ⏱️ Latency measurements
- 🔢 Token usage tracking
- 📊 Success rates
- ⚡ Performance metrics
- 🔧 Tool usage analysis
- 📈 Quality scores

## File Structure

```
GR1/
├── test1/                    # Latency Per Tool Call And Token Usage per tool
│   ├── test_agent_agno.py
│   ├── requirements.txt
│   └── README.md
├── test2/                    # Latency Per Task And Tokens Per Task
│   ├── test_agent_agno.py
│   ├── requirements.txt
│   └── README.md
├── test3/                    # Latency Per Request
│   ├── test_agent_agno.py
│   ├── requirements.txt
│   └── README.md
├── test4/                    # AgentOps
│   ├── test_agent_agno.py
│   ├── requirements.txt
│   └── README.md
├── test5/                    # Agent Success Rate And Task Completion Rate
│   ├── test_agent_agno.py
│   ├── requirements.txt
│   └── README.md
├── test6/                    # Goal Adherence
│   ├── test_agent_agno.py
│   ├── requirements.txt
│   └── README.md
├── test7/                    # Output Format Success Rate
│   ├── test_agent_agno.py
│   ├── requirements.txt
│   └── README.md
├── test8/                    # Tool Selection Accuracy
│   ├── test_agent_agno.py
│   ├── requirements.txt
│   └── README.md
├── test9/                    # Tool Success Rate
│   ├── test_agent_agno.py
│   ├── requirements.txt
│   └── README.md
├── test10/                   # Number of API Calls
│   ├── test_agent_agno.py
│   ├── requirements.txt
│   └── README.md
├── test11/                   # Number of Interactions Between Agents
│   ├── test_agent_agno.py
│   ├── requirements.txt
│   └── README.md
├── run_all_tests.sh          # Script to run all 11 tests
└── README.md                 # This file
```

## Contributing

Each test is self-contained and can be run independently. Follow the Agno documentation patterns and ensure all tests maintain consistency with the framework's best practices.

## License

This test suite is based on the Agno framework and follows the official documentation guidelines.

