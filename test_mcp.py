#!/usr/bin/env python3
"""Simple MCP client test script"""
import subprocess
import sys
import json
import time

def test_mcp_server():
    """Test MCP server by initializing and listing tools"""
    print("Starting MCP server...")

    # 启动MCP服务器
    proc = subprocess.Popen(
        [sys.executable, '-m', 'secops-mcp'],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        bufsize=1
    )

    try:
        # 等待服务器启动
        time.sleep(1)

        # 发送初始化请求
        init_request = {
            'jsonrpc': '2.0',
            'id': 1,
            'method': 'initialize',
            'params': {
                'protocolVersion': '2024-11-05',
                'capabilities': {},
                'clientInfo': {
                    'name': 'test-client',
                    'version': '1.0.0'
                }
            }
        }

        print("Sending initialize request...")
        proc.stdin.write(json.dumps(init_request) + '\n')
        proc.stdin.flush()

        # 读取响应（使用非阻塞方式）
        import select
        ready, _, _ = select.select([proc.stdout], [], [], 5)
        if ready:
            response = proc.stdout.readline()
            print(f"Initialize response: {response[:200]}...")

        # 发送initialized通知
        initialized = {
            'jsonrpc': '2.0',
            'method': 'notifications/initialized'
        }
        proc.stdin.write(json.dumps(initialized) + '\n')
        proc.stdin.flush()

        # 列出工具
        list_tools = {
            'jsonrpc': '2.0',
            'id': 2,
            'method': 'tools/list'
        }
        print("Sending tools/list request...")
        proc.stdin.write(json.dumps(list_tools) + '\n')
        proc.stdin.flush()

        # 读取工具列表
        ready, _, _ = select.select([proc.stdout], [], [], 5)
        if ready:
            response = proc.stdout.readline()
            print(f"Tools list response: {response[:500]}...")
            try:
                data = json.loads(response)
                if 'result' in data and 'tools' in data['result']:
                    tools = data['result']['tools']
                    print(f"\n✅ Successfully found {len(tools)} tools!")
                    for tool in tools[:5]:  # 只显示前5个工具
                        print(f"  - {tool.get('name', 'unknown')}: {tool.get('description', 'no description')[:80]}...")
                    if len(tools) > 5:
                        print(f"  ... and {len(tools) - 5} more tools")
                    return True
            except json.JSONDecodeError as e:
                print(f"Failed to parse JSON: {e}")

        print("❌ Failed to get tools list")
        return False

    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()

if __name__ == '__main__':
    success = test_mcp_server()
    sys.exit(0 if success else 1)