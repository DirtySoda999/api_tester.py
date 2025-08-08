#!/usr/bin/env python3
"""
Advanced API Tester and Monitor
A comprehensive tool for testing REST APIs, monitoring performance,
validating responses, and generating detailed reports.

Author: Sodamade Tools Collection
Version: 1.0.0
"""

import argparse
import json
import time
import sys
import os
import csv
import statistics
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import urljoin, urlparse
import threading
import queue
from concurrent.futures import ThreadPoolExecutor, as_completed

try:
    import requests
    from requests.adapters import HTTPAdapter
    from requests.packages.urllib3.util.retry import Retry
except ImportError:
    print("❌ Required package 'requests' not found. Install with: pip install requests")
    sys.exit(1)

try:
    import yaml
except ImportError:
    yaml = None

class APITestResult:
    """Container for API test results"""
    
    def __init__(self, url, method, status_code, response_time, success, error=None, response_data=None):
        self.url = url
        self.method = method
        self.status_code = status_code
        self.response_time = response_time
        self.success = success
        self.error = error
        self.response_data = response_data
        self.timestamp = datetime.now()
        
    def to_dict(self):
        return {
            'url': self.url,
            'method': self.method,
            'status_code': self.status_code,
            'response_time_ms': round(self.response_time * 1000, 2),
            'success': self.success,
            'error': self.error,
            'timestamp': self.timestamp.isoformat(),
            'response_data': self.response_data
        }

class APITester:
    """Advanced API testing and monitoring tool"""
    
    def __init__(self, timeout=30, retries=3, verify_ssl=True):
        self.timeout = timeout
        self.verify_ssl = verify_ssl
        self.session = self.create_session(retries)
        self.results = []
        
    def create_session(self, retries):
        """Create requests session with retry strategy"""
        session = requests.Session()
        
        retry_strategy = Retry(
            total=retries,
            status_forcelist=[429, 500, 502, 503, 504],
            method_whitelist=["HEAD", "GET", "OPTIONS"],
            backoff_factor=1
        )
        
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        
        return session
        
    def make_request(self, url, method='GET', headers=None, data=None, json_data=None, params=None):
        """Make HTTP request and measure performance"""
        start_time = time.time()
        
        try:
            response = self.session.request(
                method=method.upper(),
                url=url,
                headers=headers,
                data=data,
                json=json_data,
                params=params,
                timeout=self.timeout,
                verify=self.verify_ssl
            )
            
            end_time = time.time()
            response_time = end_time - start_time
            
            # Try to parse JSON response
            try:
                response_data = response.json()
            except (ValueError, json.JSONDecodeError):
                response_data = response.text[:1000] if response.text else None
                
            success = 200 <= response.status_code < 400
            
            result = APITestResult(
                url=url,
                method=method.upper(),
                status_code=response.status_code,
                response_time=response_time,
                success=success,
                response_data=response_data
            )
            
            return result
            
        except requests.exceptions.RequestException as e:
            end_time = time.time()
            response_time = end_time - start_time
            
            result = APITestResult(
                url=url,
                method=method.upper(),
                status_code=0,
                response_time=response_time,
                success=False,
                error=str(e)
            )
            
            return result
            
    def test_endpoint(self, endpoint_config):
        """Test a single API endpoint with configuration"""
        url = endpoint_config.get('url')
        method = endpoint_config.get('method', 'GET')
        headers = endpoint_config.get('headers', {})
        data = endpoint_config.get('data')
        json_data = endpoint_config.get('json')
        params = endpoint_config.get('params')
        
        result = self.make_request(
            url=url,
            method=method,
            headers=headers,
            data=data,
            json_data=json_data,
            params=params
        )
        
        # Validate response if validation rules provided
        if 'validation' in endpoint_config:
            validation_result = self.validate_response(result, endpoint_config['validation'])
            if not validation_result['valid']:
                result.success = False
                result.error = f"Validation failed: {validation_result['errors']}"
                
        self.results.append(result)
        return result
        
    def validate_response(self, result, validation_rules):
        """Validate API response against rules"""
        errors = []
        
        # Status code validation
        if 'status_code' in validation_rules:
            expected_status = validation_rules['status_code']
            if isinstance(expected_status, list):
                if result.status_code not in expected_status:
                    errors.append(f"Status code {result.status_code} not in expected {expected_status}")
            else:
                if result.status_code != expected_status:
                    errors.append(f"Status code {result.status_code} != expected {expected_status}")
                    
        # Response time validation
        if 'max_response_time' in validation_rules:
            max_time = validation_rules['max_response_time']
            if result.response_time > max_time:
                errors.append(f"Response time {result.response_time:.2f}s > max {max_time}s")
                
        # JSON schema validation
        if 'json_schema' in validation_rules and isinstance(result.response_data, dict):
            schema = validation_rules['json_schema']
            schema_errors = self.validate_json_schema(result.response_data, schema)
            errors.extend(schema_errors)
            
        # Content validation
        if 'contains' in validation_rules:
            content = str(result.response_data)
            for required_text in validation_rules['contains']:
                if required_text not in content:
                    errors.append(f"Response does not contain '{required_text}'")
                    
        return {
            'valid': len(errors) == 0,
            'errors': errors
        }
        
    def validate_json_schema(self, data, schema):
        """Basic JSON schema validation"""
        errors = []
        
        if 'required_fields' in schema:
            for field in schema['required_fields']:
                if field not in data:
                    errors.append(f"Required field '{field}' missing")
                    
        if 'field_types' in schema:
            for field, expected_type in schema['field_types'].items():
                if field in data:
                    actual_type = type(data[field]).__name__
                    if actual_type != expected_type:
                        errors.append(f"Field '{field}' type {actual_type} != expected {expected_type}")
                        
        return errors
        
    def load_test_suite(self, file_path):
        """Load test suite from JSON or YAML file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                if file_path.endswith('.yaml') or file_path.endswith('.yml'):
                    if yaml is None:
                        raise ImportError("PyYAML not installed. Install with: pip install pyyaml")
                    return yaml.safe_load(f)
                else:
                    return json.load(f)
        except Exception as e:
            raise Exception(f"Failed to load test suite: {str(e)}")
            
    def run_test_suite(self, test_suite, parallel=False, max_workers=5):
        """Run a complete test suite"""
        endpoints = test_suite.get('endpoints', [])
        
        if parallel and len(endpoints) > 1:
            return self.run_parallel_tests(endpoints, max_workers)
        else:
            return self.run_sequential_tests(endpoints)
            
    def run_sequential_tests(self, endpoints):
        """Run tests sequentially"""
        results = []
        
        for i, endpoint in enumerate(endpoints, 1):
            print(f"\r🧪 Testing endpoint {i}/{len(endpoints)}: {endpoint.get('name', endpoint.get('url'))}", end='', flush=True)
            result = self.test_endpoint(endpoint)
            results.append(result)
            
        print()  # New line after progress
        return results
        
    def run_parallel_tests(self, endpoints, max_workers):
        """Run tests in parallel"""
        results = []
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_endpoint = {executor.submit(self.test_endpoint, endpoint): endpoint for endpoint in endpoints}
            
            completed = 0
            for future in as_completed(future_to_endpoint):
                completed += 1
                print(f"\r🧪 Completed {completed}/{len(endpoints)} tests", end='', flush=True)
                
                try:
                    result = future.result()
                    results.append(result)
                except Exception as e:
                    endpoint = future_to_endpoint[future]
                    error_result = APITestResult(
                        url=endpoint.get('url', 'unknown'),
                        method=endpoint.get('method', 'GET'),
                        status_code=0,
                        response_time=0,
                        success=False,
                        error=str(e)
                    )
                    results.append(error_result)
                    
        print()  # New line after progress
        return results
        
    def monitor_endpoint(self, url, method='GET', interval=60, duration=3600, headers=None):
        """Monitor endpoint continuously"""
        start_time = time.time()
        end_time = start_time + duration
        
        print(f"🔍 Monitoring {url} every {interval}s for {duration/60:.1f} minutes")
        print("Press Ctrl+C to stop monitoring\n")
        
        try:
            while time.time() < end_time:
                result = self.make_request(url, method, headers)
                
                status_icon = "✅" if result.success else "❌"
                print(f"{status_icon} {datetime.now().strftime('%H:%M:%S')} | "
                      f"Status: {result.status_code} | "
                      f"Time: {result.response_time*1000:.0f}ms")
                
                if result.error:
                    print(f"   Error: {result.error}")
                    
                self.results.append(result)
                
                time.sleep(interval)
                
        except KeyboardInterrupt:
            print("\n⏹️  Monitoring stopped by user")
            
    def load_test(self, url, method='GET', concurrent_users=10, duration=60, headers=None):
        """Perform load testing"""
        print(f"🚀 Load testing {url} with {concurrent_users} concurrent users for {duration}s")
        
        results_queue = queue.Queue()
        stop_event = threading.Event()
        
        def worker():
            while not stop_event.is_set():
                result = self.make_request(url, method, headers)
                results_queue.put(result)
                time.sleep(0.1)  # Small delay to prevent overwhelming
                
        # Start worker threads
        threads = []
        for _ in range(concurrent_users):
            thread = threading.Thread(target=worker)
            thread.daemon = True
            thread.start()
            threads.append(thread)
            
        # Run for specified duration
        time.sleep(duration)
        stop_event.set()
        
        # Collect results
        load_results = []
        while not results_queue.empty():
            try:
                result = results_queue.get_nowait()
                load_results.append(result)
                self.results.append(result)
            except queue.Empty:
                break
                
        return load_results
        
    def generate_report(self, output_format='console', output_file=None):
        """Generate test report"""
        if not self.results:
            print("❌ No test results to report")
            return
            
        if output_format == 'console':
            self.print_console_report()
        elif output_format == 'json':
            self.save_json_report(output_file)
        elif output_format == 'csv':
            self.save_csv_report(output_file)
        elif output_format == 'html':
            self.save_html_report(output_file)
            
    def print_console_report(self):
        """Print detailed console report"""
        print("\n" + "="*60)
        print("📊 API TEST REPORT")
        print("="*60)
        
        # Summary statistics
        total_tests = len(self.results)
        successful_tests = sum(1 for r in self.results if r.success)
        failed_tests = total_tests - successful_tests
        success_rate = (successful_tests / total_tests * 100) if total_tests > 0 else 0
        
        response_times = [r.response_time for r in self.results if r.response_time > 0]
        
        print(f"\n📈 SUMMARY")
        print(f"Total Tests: {total_tests}")
        print(f"Successful: {successful_tests} ({success_rate:.1f}%)")
        print(f"Failed: {failed_tests}")
        
        if response_times:
            print(f"\n⏱️  PERFORMANCE")
            print(f"Average Response Time: {statistics.mean(response_times)*1000:.0f}ms")
            print(f"Median Response Time: {statistics.median(response_times)*1000:.0f}ms")
            print(f"Min Response Time: {min(response_times)*1000:.0f}ms")
            print(f"Max Response Time: {max(response_times)*1000:.0f}ms")
            
        # Status code distribution
        status_codes = {}
        for result in self.results:
            code = result.status_code
            status_codes[code] = status_codes.get(code, 0) + 1
            
        print(f"\n📋 STATUS CODES")
        for code, count in sorted(status_codes.items()):
            print(f"{code}: {count} requests")
            
        # Failed requests details
        failed_results = [r for r in self.results if not r.success]
        if failed_results:
            print(f"\n❌ FAILED REQUESTS ({len(failed_results)})")
            for result in failed_results[:10]:  # Show first 10 failures
                print(f"• {result.method} {result.url}")
                if result.error:
                    print(f"  Error: {result.error}")
                else:
                    print(f"  Status: {result.status_code}")
                    
            if len(failed_results) > 10:
                print(f"  ... and {len(failed_results) - 10} more failures")
                
    def save_json_report(self, output_file):
        """Save report as JSON"""
        if not output_file:
            output_file = f"api_test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            
        report_data = {
            'summary': {
                'total_tests': len(self.results),
                'successful_tests': sum(1 for r in self.results if r.success),
                'failed_tests': sum(1 for r in self.results if not r.success),
                'success_rate': (sum(1 for r in self.results if r.success) / len(self.results) * 100) if self.results else 0,
                'generated_at': datetime.now().isoformat()
            },
            'results': [result.to_dict() for result in self.results]
        }
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)
            
        print(f"✅ JSON report saved to {output_file}")
        
    def save_csv_report(self, output_file):
        """Save report as CSV"""
        if not output_file:
            output_file = f"api_test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            
        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([
                'Timestamp', 'URL', 'Method', 'Status Code', 
                'Response Time (ms)', 'Success', 'Error'
            ])
            
            for result in self.results:
                writer.writerow([
                    result.timestamp.isoformat(),
                    result.url,
                    result.method,
                    result.status_code,
                    round(result.response_time * 1000, 2),
                    result.success,
                    result.error or ''
                ])
                
        print(f"✅ CSV report saved to {output_file}")
        
    def save_html_report(self, output_file):
        """Save report as HTML"""
        if not output_file:
            output_file = f"api_test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
            
        # Calculate statistics
        total_tests = len(self.results)
        successful_tests = sum(1 for r in self.results if r.success)
        failed_tests = total_tests - successful_tests
        success_rate = (successful_tests / total_tests * 100) if total_tests > 0 else 0
        
        response_times = [r.response_time for r in self.results if r.response_time > 0]
        avg_response_time = statistics.mean(response_times) * 1000 if response_times else 0
        
        html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>API Test Report</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        .header {{ background: #f4f4f4; padding: 20px; border-radius: 5px; }}
        .summary {{ display: flex; gap: 20px; margin: 20px 0; }}
        .metric {{ background: #e9f5ff; padding: 15px; border-radius: 5px; text-align: center; flex: 1; }}
        .metric.success {{ background: #e8f5e8; }}
        .metric.error {{ background: #ffe8e8; }}
        table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
        th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
        th {{ background: #f4f4f4; }}
        .success {{ color: green; }}
        .error {{ color: red; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🧪 API Test Report</h1>
        <p>Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
    </div>
    
    <div class="summary">
        <div class="metric">
            <h3>{total_tests}</h3>
            <p>Total Tests</p>
        </div>
        <div class="metric success">
            <h3>{successful_tests}</h3>
            <p>Successful</p>
        </div>
        <div class="metric error">
            <h3>{failed_tests}</h3>
            <p>Failed</p>
        </div>
        <div class="metric">
            <h3>{success_rate:.1f}%</h3>
            <p>Success Rate</p>
        </div>
        <div class="metric">
            <h3>{avg_response_time:.0f}ms</h3>
            <p>Avg Response Time</p>
        </div>
    </div>
    
    <h2>📋 Test Results</h2>
    <table>
        <tr>
            <th>Timestamp</th>
            <th>Method</th>
            <th>URL</th>
            <th>Status</th>
            <th>Response Time</th>
            <th>Result</th>
            <th>Error</th>
        </tr>
"""
        
        for result in self.results:
            status_class = "success" if result.success else "error"
            result_icon = "✅" if result.success else "❌"
            
            html_content += f"""
        <tr>
            <td>{result.timestamp.strftime('%H:%M:%S')}</td>
            <td>{result.method}</td>
            <td>{result.url}</td>
            <td class="{status_class}">{result.status_code}</td>
            <td>{result.response_time*1000:.0f}ms</td>
            <td class="{status_class}">{result_icon}</td>
            <td>{result.error or ''}</td>
        </tr>
"""
            
        html_content += """
    </table>
</body>
</html>
"""
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(html_content)
            
        print(f"✅ HTML report saved to {output_file}")

def main():
    parser = argparse.ArgumentParser(
        description="Advanced API Tester and Monitor",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Test single endpoint
  python api_tester.py --url https://api.example.com/users --method GET
  
  # Run test suite
  python api_tester.py --test-suite api_tests.json --parallel
  
  # Monitor endpoint
  python api_tester.py --monitor https://api.example.com/health --interval 30 --duration 3600
  
  # Load testing
  python api_tester.py --load-test https://api.example.com/api --users 50 --duration 300
  
  # Generate HTML report
  python api_tester.py --url https://api.example.com/test --report html --output report.html
        """
    )
    
    # Main operations
    operation_group = parser.add_mutually_exclusive_group(required=True)
    operation_group.add_argument('--url', help='Single URL to test')
    operation_group.add_argument('--test-suite', help='JSON/YAML file with test suite')
    operation_group.add_argument('--monitor', help='URL to monitor continuously')
    operation_group.add_argument('--load-test', help='URL for load testing')
    
    # Request options
    parser.add_argument('--method', default='GET', help='HTTP method (default: GET)')
    parser.add_argument('--headers', help='JSON string of headers')
    parser.add_argument('--data', help='Request body data')
    parser.add_argument('--json', help='JSON request body')
    parser.add_argument('--params', help='URL parameters as JSON')
    
    # Testing options
    parser.add_argument('--parallel', action='store_true', help='Run tests in parallel')
    parser.add_argument('--max-workers', type=int, default=5, help='Max parallel workers')
    parser.add_argument('--timeout', type=int, default=30, help='Request timeout in seconds')
    parser.add_argument('--retries', type=int, default=3, help='Number of retries')
    parser.add_argument('--no-ssl-verify', action='store_true', help='Disable SSL verification')
    
    # Monitoring options
    parser.add_argument('--interval', type=int, default=60, help='Monitoring interval in seconds')
    parser.add_argument('--duration', type=int, default=3600, help='Monitoring duration in seconds')
    
    # Load testing options
    parser.add_argument('--users', type=int, default=10, help='Concurrent users for load testing')
    
    # Reporting options
    parser.add_argument('--report', choices=['console', 'json', 'csv', 'html'], default='console',
                       help='Report format')
    parser.add_argument('--output', help='Output file for report')
    parser.add_argument('--quiet', action='store_true', help='Minimal output')
    
    args = parser.parse_args()
    
    # Parse JSON arguments
    headers = None
    if args.headers:
        try:
            headers = json.loads(args.headers)
        except json.JSONDecodeError:
            print("❌ Invalid JSON in headers")
            sys.exit(1)
            
    json_data = None
    if args.json:
        try:
            json_data = json.loads(args.json)
        except json.JSONDecodeError:
            print("❌ Invalid JSON in request body")
            sys.exit(1)
            
    params = None
    if args.params:
        try:
            params = json.loads(args.params)
        except json.JSONDecodeError:
            print("❌ Invalid JSON in parameters")
            sys.exit(1)
    
    # Create API tester
    tester = APITester(
        timeout=args.timeout,
        retries=args.retries,
        verify_ssl=not args.no_ssl_verify
    )
    
    try:
        # Single URL test
        if args.url:
            if not args.quiet:
                print(f"🧪 Testing {args.method} {args.url}")
                
            result = tester.make_request(
                url=args.url,
                method=args.method,
                headers=headers,
                data=args.data,
                json_data=json_data,
                params=params
            )
            
            tester.results.append(result)
            
            if not args.quiet:
                status_icon = "✅" if result.success else "❌"
                print(f"{status_icon} Status: {result.status_code} | Time: {result.response_time*1000:.0f}ms")
                if result.error:
                    print(f"Error: {result.error}")
                    
        # Test suite
        elif args.test_suite:
            if not os.path.exists(args.test_suite):
                print(f"❌ Test suite file not found: {args.test_suite}")
                sys.exit(1)
                
            if not args.quiet:
                print(f"📋 Loading test suite: {args.test_suite}")
                
            test_suite = tester.load_test_suite(args.test_suite)
            results = tester.run_test_suite(test_suite, args.parallel, args.max_workers)
            
            if not args.quiet:
                successful = sum(1 for r in results if r.success)
                print(f"\n✅ Completed {len(results)} tests ({successful} successful)")
                
        # Monitoring
        elif args.monitor:
            tester.monitor_endpoint(
                url=args.monitor,
                method=args.method,
                interval=args.interval,
                duration=args.duration,
                headers=headers
            )
            
        # Load testing
        elif args.load_test:
            if not args.quiet:
                print(f"🚀 Starting load test with {args.users} users for {args.duration}s")
                
            load_results = tester.load_test(
                url=args.load_test,
                method=args.method,
                concurrent_users=args.users,
                duration=args.duration,
                headers=headers
            )
            
            if not args.quiet:
                successful = sum(1 for r in load_results if r.success)
                total_requests = len(load_results)
                rps = total_requests / args.duration if args.duration > 0 else 0
                
                print(f"\n📊 Load test completed:")
                print(f"Total requests: {total_requests}")
                print(f"Successful: {successful} ({successful/total_requests*100:.1f}%)")
                print(f"Requests per second: {rps:.1f}")
                
        # Generate report
        if tester.results:
            tester.generate_report(args.report, args.output)
        else:
            print("❌ No results to report")
            
    except KeyboardInterrupt:
        print("\n⏹️  Operation interrupted by user")
        if tester.results:
            print("Generating report for completed tests...")
            tester.generate_report(args.report, args.output)
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        sys.exit(1)

if __name__ == '__main__':
    main()