# API Tester and Monitor

A comprehensive tool for testing REST APIs, monitoring performance, validating responses, and generating detailed reports with load testing capabilities.

## Features

### 🧪 API Testing
- **Single Endpoint Testing**: Test individual API endpoints
- **Test Suite Execution**: Run comprehensive test suites from JSON/YAML files
- **Parallel Testing**: Execute multiple tests concurrently for faster results
- **Response Validation**: Validate status codes, response times, and content
- **JSON Schema Validation**: Verify response structure and data types

### 📊 Performance Monitoring
- **Continuous Monitoring**: Monitor endpoints at regular intervals
- **Real-time Metrics**: Track response times and availability
- **Load Testing**: Simulate concurrent users and measure performance
- **Performance Analytics**: Calculate statistics and identify bottlenecks

### 📋 Comprehensive Reporting
- **Multiple Formats**: Console, JSON, CSV, and HTML reports
- **Detailed Statistics**: Success rates, response times, error analysis
- **Visual Reports**: HTML reports with charts and metrics
- **Export Options**: Save results for further analysis

### 🔧 Advanced Features
- **Retry Logic**: Automatic retries with exponential backoff
- **Session Management**: Persistent connections and cookie handling
- **Custom Headers**: Support for authentication and custom headers
- **SSL Configuration**: Flexible SSL verification options
- **Error Handling**: Comprehensive error reporting and recovery

## Installation

### Requirements
```bash
pip install requests
```

### Optional Dependencies
For YAML test suites:
```bash
pip install pyyaml
```

## Usage

### Single Endpoint Testing
```bash
# Basic GET request
python api_tester.py --url https://api.example.com/users

# POST request with JSON data
python api_tester.py --url https://api.example.com/users --method POST --json '{"name": "John", "email": "john@example.com"}'

# With custom headers
python api_tester.py --url https://api.example.com/protected --headers '{"Authorization": "Bearer token123"}'
```

### Test Suite Execution
```bash
# Run test suite sequentially
python api_tester.py --test-suite api_tests.json

# Run tests in parallel
python api_tester.py --test-suite api_tests.json --parallel --max-workers 10

# Generate HTML report
python api_tester.py --test-suite api_tests.json --report html --output test_report.html
```

### API Monitoring
```bash
# Monitor endpoint every 30 seconds for 1 hour
python api_tester.py --monitor https://api.example.com/health --interval 30 --duration 3600

# Monitor with custom headers
python api_tester.py --monitor https://api.example.com/status --headers '{"X-API-Key": "key123"}'
```

### Load Testing
```bash
# Load test with 50 concurrent users for 5 minutes
python api_tester.py --load-test https://api.example.com/api --users 50 --duration 300

# Load test with custom method and headers
python api_tester.py --load-test https://api.example.com/search --method POST --users 20 --duration 120
```

## Test Suite Format

### JSON Test Suite Example
```json
{
  "name": "API Test Suite",
  "description": "Comprehensive API testing",
  "base_url": "https://api.example.com",
  "endpoints": [
    {
      "name": "Get Users",
      "url": "https://api.example.com/users",
      "method": "GET",
      "headers": {
        "Accept": "application/json"
      },
      "validation": {
        "status_code": 200,
        "max_response_time": 2.0,
        "json_schema": {
          "required_fields": ["users", "total"],
          "field_types": {
            "total": "int",
            "users": "list"
          }
        }
      }
    },
    {
      "name": "Create User",
      "url": "https://api.example.com/users",
      "method": "POST",
      "headers": {
        "Content-Type": "application/json",
        "Authorization": "Bearer token123"
      },
      "json": {
        "name": "Test User",
        "email": "test@example.com"
      },
      "validation": {
        "status_code": [201, 200],
        "max_response_time": 3.0,
        "contains": ["id", "created_at"]
      }
    }
  ]
}
```

### YAML Test Suite Example
```yaml
name: "API Test Suite"
description: "Comprehensive API testing"
base_url: "https://api.example.com"

endpoints:
  - name: "Health Check"
    url: "https://api.example.com/health"
    method: "GET"
    validation:
      status_code: 200
      max_response_time: 1.0
      contains:
        - "status"
        - "healthy"
        
  - name: "User Authentication"
    url: "https://api.example.com/auth/login"
    method: "POST"
    headers:
      Content-Type: "application/json"
    json:
      username: "testuser"
      password: "testpass"
    validation:
      status_code: 200
      json_schema:
        required_fields:
          - "token"
          - "expires_in"
        field_types:
          token: "str"
          expires_in: "int"
```

## Command Line Options

### Main Operations
- `--url URL`: Test a single URL
- `--test-suite FILE`: Run test suite from JSON/YAML file
- `--monitor URL`: Monitor endpoint continuously
- `--load-test URL`: Perform load testing

### Request Configuration
- `--method METHOD`: HTTP method (default: GET)
- `--headers JSON`: Custom headers as JSON string
- `--data DATA`: Request body data
- `--json JSON`: JSON request body
- `--params JSON`: URL parameters as JSON

### Testing Options
- `--parallel`: Run tests in parallel
- `--max-workers N`: Maximum parallel workers (default: 5)
- `--timeout N`: Request timeout in seconds (default: 30)
- `--retries N`: Number of retries (default: 3)
- `--no-ssl-verify`: Disable SSL certificate verification

### Monitoring Options
- `--interval N`: Monitoring interval in seconds (default: 60)
- `--duration N`: Monitoring duration in seconds (default: 3600)

### Load Testing Options
- `--users N`: Concurrent users for load testing (default: 10)

### Reporting Options
- `--report FORMAT`: Report format (console, json, csv, html)
- `--output FILE`: Output file for report
- `--quiet`: Minimal output

## Validation Rules

### Status Code Validation
```json
{
  "validation": {
    "status_code": 200,           // Exact match
    "status_code": [200, 201]     // Multiple acceptable codes
  }
}
```

### Response Time Validation
```json
{
  "validation": {
    "max_response_time": 2.0      // Maximum response time in seconds
  }
}
```

### Content Validation
```json
{
  "validation": {
    "contains": ["success", "data"]  // Required text in response
  }
}
```

### JSON Schema Validation
```json
{
  "validation": {
    "json_schema": {
      "required_fields": ["id", "name", "email"],
      "field_types": {
        "id": "int",
        "name": "str",
        "email": "str",
        "active": "bool"
      }
    }
  }
}
```

## Examples

### Basic API Testing Workflow
```bash
# 1. Test single endpoint
python api_tester.py --url https://jsonplaceholder.typicode.com/posts/1

# 2. Test with validation
python api_tester.py --url https://jsonplaceholder.typicode.com/posts \
  --headers '{"Accept": "application/json"}' \
  --report json --output posts_test.json

# 3. Monitor API health
python api_tester.py --monitor https://jsonplaceholder.typicode.com/posts/1 \
  --interval 10 --duration 300
```

### Load Testing Workflow
```bash
# 1. Baseline test
python api_tester.py --url https://api.example.com/search --method GET

# 2. Light load test
python api_tester.py --load-test https://api.example.com/search \
  --users 10 --duration 60

# 3. Heavy load test
python api_tester.py --load-test https://api.example.com/search \
  --users 100 --duration 300 --report html --output load_test.html
```

### Comprehensive Test Suite
```bash
# 1. Create test suite file (api_tests.json)
# 2. Run full test suite
python api_tester.py --test-suite api_tests.json --parallel

# 3. Generate detailed report
python api_tester.py --test-suite api_tests.json \
  --report html --output comprehensive_report.html

# 4. Export results for analysis
python api_tester.py --test-suite api_tests.json \
  --report csv --output test_results.csv
```

### Authentication Testing
```bash
# Test with Bearer token
python api_tester.py --url https://api.example.com/protected \
  --headers '{"Authorization": "Bearer eyJhbGciOiJIUzI1NiIs..."}'

# Test with API key
python api_tester.py --url https://api.example.com/data \
  --headers '{"X-API-Key": "your-api-key-here"}'

# Test login endpoint
python api_tester.py --url https://api.example.com/auth/login \
  --method POST \
  --json '{"username": "user", "password": "pass"}'
```

## Report Formats

### Console Report
```
============================================================
📊 API TEST REPORT
============================================================

📈 SUMMARY
Total Tests: 25
Successful: 23 (92.0%)
Failed: 2

⏱️  PERFORMANCE
Average Response Time: 245ms
Median Response Time: 198ms
Min Response Time: 89ms
Max Response Time: 1205ms

📋 STATUS CODES
200: 23 requests
404: 1 requests
500: 1 requests
```

### JSON Report Structure
```json
{
  "summary": {
    "total_tests": 25,
    "successful_tests": 23,
    "failed_tests": 2,
    "success_rate": 92.0,
    "generated_at": "2024-01-15T10:30:00"
  },
  "results": [
    {
      "url": "https://api.example.com/users",
      "method": "GET",
      "status_code": 200,
      "response_time_ms": 245.67,
      "success": true,
      "error": null,
      "timestamp": "2024-01-15T10:29:45",
      "response_data": {...}
    }
  ]
}
```

### HTML Report Features
- **Visual Dashboard**: Summary metrics with color-coded status
- **Interactive Tables**: Sortable results with filtering
- **Performance Charts**: Response time distribution
- **Error Analysis**: Detailed failure breakdown
- **Export Options**: Print-friendly and shareable

## Performance Optimization

### Parallel Testing
```bash
# Optimize for speed
python api_tester.py --test-suite large_suite.json \
  --parallel --max-workers 20

# Balance speed and resource usage
python api_tester.py --test-suite api_tests.json \
  --parallel --max-workers 5
```

### Connection Optimization
```bash
# Reduce timeout for faster failure detection
python api_tester.py --url https://slow-api.example.com \
  --timeout 5 --retries 1

# Increase retries for unreliable networks
python api_tester.py --url https://api.example.com \
  --retries 5
```

### Load Testing Best Practices
```bash
# Gradual load increase
python api_tester.py --load-test https://api.example.com \
  --users 10 --duration 60    # Start small

python api_tester.py --load-test https://api.example.com \
  --users 50 --duration 120   # Increase load

python api_tester.py --load-test https://api.example.com \
  --users 100 --duration 300  # Full load test
```

## Troubleshooting

### Common Issues

**Connection timeouts**
```bash
# Increase timeout
python api_tester.py --url https://slow-api.example.com --timeout 60

# Check network connectivity
python api_tester.py --url https://httpbin.org/delay/1
```

**SSL certificate errors**
```bash
# Disable SSL verification (not recommended for production)
python api_tester.py --url https://self-signed.example.com --no-ssl-verify
```

**Authentication failures**
```bash
# Verify token format
python api_tester.py --url https://api.example.com/test \
  --headers '{"Authorization": "Bearer YOUR_TOKEN"}'

# Test authentication endpoint first
python api_tester.py --url https://api.example.com/auth/verify \
  --headers '{"Authorization": "Bearer YOUR_TOKEN"}'
```

**Memory issues during load testing**
```bash
# Reduce concurrent users
python api_tester.py --load-test https://api.example.com \
  --users 20 --duration 300

# Use shorter test duration
python api_tester.py --load-test https://api.example.com \
  --users 50 --duration 60
```

### Debugging Tips

**Verbose output**
```bash
# Remove --quiet flag for detailed output
python api_tester.py --url https://api.example.com/debug

# Save detailed JSON report
python api_tester.py --url https://api.example.com/test \
  --report json --output debug_report.json
```

**Network diagnostics**
```bash
# Test basic connectivity
python api_tester.py --url https://httpbin.org/get

# Test with different methods
python api_tester.py --url https://httpbin.org/post --method POST

# Test headers and data
python api_tester.py --url https://httpbin.org/headers \
  --headers '{"X-Test": "value"}'
```

## Use Cases

### API Development
- **Regression Testing**: Ensure API changes don't break existing functionality
- **Performance Monitoring**: Track API performance during development
- **Integration Testing**: Validate API integrations with external services
- **Documentation Validation**: Verify API documentation accuracy

### Quality Assurance
- **Automated Testing**: Include in CI/CD pipelines
- **Load Testing**: Validate performance under expected load
- **Stress Testing**: Find breaking points and bottlenecks
- **Security Testing**: Validate authentication and authorization

### Operations & Monitoring
- **Health Monitoring**: Continuous API availability monitoring
- **Performance Tracking**: Monitor response times and error rates
- **SLA Validation**: Ensure APIs meet service level agreements
- **Incident Response**: Quickly diagnose API issues

### Business Intelligence
- **API Analytics**: Track API usage patterns and performance
- **Capacity Planning**: Understand resource requirements
- **User Experience**: Monitor API performance impact on users
- **Cost Optimization**: Identify inefficient API usage

## Integration Examples

### CI/CD Pipeline Integration
```yaml
# GitHub Actions example
name: API Tests
on: [push, pull_request]

jobs:
  api-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Setup Python
        uses: actions/setup-python@v2
        with:
          python-version: '3.9'
      - name: Install dependencies
        run: pip install requests pyyaml
      - name: Run API tests
        run: |
          python api_tester.py --test-suite tests/api_tests.json \
            --report json --output test_results.json
      - name: Upload results
        uses: actions/upload-artifact@v2
        with:
          name: api-test-results
          path: test_results.json
```

### Monitoring Script
```python
#!/usr/bin/env python3
# monitor_apis.py
import subprocess
import time
import smtplib
from email.mime.text import MIMEText

def monitor_api():
    result = subprocess.run([
        'python', 'api_tester.py',
        '--url', 'https://api.example.com/health',
        '--report', 'json',
        '--output', 'health_check.json'
    ], capture_output=True, text=True)
    
    if result.returncode != 0:
        send_alert("API monitoring failed")
    
    # Parse results and check for failures
    # Send alerts if needed

if __name__ == '__main__':
    while True:
        monitor_api()
        time.sleep(300)  # Check every 5 minutes
```

---

**Note**: This tool is designed for testing and monitoring APIs in development, staging, and production environments. Always ensure you have permission to test APIs and follow rate limiting guidelines to avoid overwhelming target services.