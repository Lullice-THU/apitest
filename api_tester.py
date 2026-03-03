#!/usr/bin/env python3
"""
API Tester - API批量测试工具
"""

import argparse
import json
import time
import requests
import yaml
from typing import Dict, List, Optional
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed


class APITester:
    def __init__(self, timeout: int = 10):
        self.timeout = timeout
        self.results = []
    
    def test_endpoint(self, name: str, url: str, method: str = 'GET',
                     expected_status: int = 200, headers: Dict = None,
                     data: Dict = None) -> Dict:
        """测试单个端点"""
        start_time = time.time()
        
        try:
            if method.upper() == 'GET':
                response = requests.get(url, headers=headers, timeout=self.timeout)
            elif method.upper() == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=self.timeout)
            elif method.upper() == 'PUT':
                response = requests.put(url, json=data, headers=headers, timeout=self.timeout)
            elif method.upper() == 'DELETE':
                response = requests.delete(url, headers=headers, timeout=self.timeout)
            else:
                return {'name': name, 'success': False, 'error': f'不支持的方法: {method}'}
            
            elapsed = (time.time() - start_time) * 1000  # ms
            success = response.status_code == expected_status
            
            return {
                'name': name,
                'url': url,
                'method': method,
                'status_code': response.status_code,
                'expected_status': expected_status,
                'success': success,
                'response_time_ms': round(elapsed, 2),
                'response_size': len(response.content),
                'timestamp': datetime.now().isoformat()
            }
            
        except requests.exceptions.Timeout:
            return {
                'name': name,
                'success': False,
                'error': 'Timeout',
                'response_time_ms': (time.time() - start_time) * 1000
            }
        except Exception as e:
            return {
                'name': name,
                'success': False,
                'error': str(e),
                'response_time_ms': (time.time() - start_time) * 1000
            }
    
    def batch_test(self, endpoints: List[Dict], parallel: int = 1) -> List[Dict]:
        """批量测试"""
        results = []
        
        if parallel <= 1:
            for ep in endpoints:
                result = self.test_endpoint(
                    name=ep.get('name', ep['url']),
                    url=ep['url'],
                    method=ep.get('method', 'GET'),
                    expected_status=ep.get('expected_status', 200),
                    headers=ep.get('headers'),
                    data=ep.get('data')
                )
                results.append(result)
                self.print_result(result)
        else:
            with ThreadPoolExecutor(max_workers=parallel) as executor:
                futures = {
                    executor.submit(
                        self.test_endpoint,
                        name=ep.get('name', ep['url']),
                        url=ep['url'],
                        method=ep.get('method', 'GET'),
                        expected_status=ep.get('expected_status', 200),
                        headers=ep.get('headers'),
                        data=ep.get('data')
                    ): ep for ep in endpoints
                }
                
                for future in as_completed(futures):
                    result = future.result()
                    results.append(result)
                    self.print_result(result)
        
        return results
    
    def print_result(self, result: Dict):
        """打印结果"""
        status = '✅' if result.get('success') else '❌'
        name = result.get('name', 'Unknown')
        
        if result.get('success'):
            print(f"{status} {name} | {result.get('status_code')} | {result.get('response_time_ms')}ms")
        else:
            error = result.get('error', 'Unknown error')
            print(f"{status} {name} | {error}")
    
    def print_summary(self, results: List[Dict]):
        """打印汇总"""
        total = len(results)
        success = sum(1 for r in results if r.get('success'))
        failed = total - success
        
        avg_time = sum(r.get('response_time_ms', 0) for r in results) / total if total > 0 else 0
        
        print(f"""
{'='*50}
📊 测试汇总
{'='*50}
总计: {total}
成功: {success} ✅
失败: {failed} ❌
平均响应时间: {avg_time:.2f}ms
{'='*50}
""")


def load_config(config_path: str) -> List[Dict]:
    """加载配置文件"""
    with open(config_path, 'r') as f:
        if config_path.endswith('.yaml') or config_path.endswith('.yml'):
            config = yaml.safe_load(f)
        else:
            config = json.load(f)
    
    return config.get('endpoints', [])


def main():
    parser = argparse.ArgumentParser(description='API Tester - API批量测试工具')
    parser.add_argument('--url', '-u', help='测试URL')
    parser.add_argument('--method', '-m', default='GET', help='请求方法')
    parser.add_argument('--expected-status', '-s', type=int, default=200, help='期望状态码')
    parser.add_argument('--config', '-c', help='配置文件(YAML/JSON)')
    parser.add_argument('--timeout', '-t', type=int, default=10, help='超时时间(秒)')
    parser.add_argument('--parallel', '-p', type=int, default=1, help='并发数')
    parser.add_argument('--output', '-o', help='输出文件(JSON)')
    
    args = parser.parse_args()
    
    tester = APITester(timeout=args.timeout)
    
    # 获取端点列表
    endpoints = []
    
    if args.config:
        endpoints = load_config(args.config)
    elif args.url:
        endpoints = [{
            'name': args.url,
            'url': args.url,
            'method': args.method,
            'expected_status': args.expected_status
        }]
    else:
        print("Error: 请提供 --url 或 --config")
        return
    
    # 执行测试
    print(f"开始测试 {len(endpoints)} 个端点...\n")
    results = tester.batch_test(endpoints, parallel=args.parallel)
    
    # 打印汇总
    tester.print_summary(results)
    
    # 保存结果
    if args.output:
        with open(args.output, 'w') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        print(f"结果已保存到 {args.output}")


if __name__ == '__main__':
    main()
