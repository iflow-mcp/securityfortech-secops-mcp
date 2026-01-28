#!/usr/bin/env python3
import subprocess
import json

# 启动MCP服务器
proc = subprocess.Popen(
    ['python3', 'main.py'],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True,
    cwd='/app/auto-mcp-upload/data/1681'
)

# 发送初始化请求
init_request = {
    'jsonrpc': '2.0',
    'id': 1,
    'method': 'initialize',
    'params': {
        'protocolVersion': '2024-11-05',
        'capabilities': {},
        'clientInfo': {
            'name': 'test',
            'version': '1.0'
        }
    }
}

proc.stdin.write(json.dumps(init_request) + '\n')
proc.stdin.flush()

# 读取初始化响应
response = proc.stdout.readline()
print("Initialize response:", response[:200])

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
proc.stdin.write(json.dumps(list_tools) + '\n')
proc.stdin.flush()

# 读取工具列表
response = proc.stdout.readline()
print("Tools list response:", response[:1000])

try:
    data = json.loads(response)
    if 'result' in data and 'tools' in data['result']:
        tools = data['result']['tools']
        print(f"\n✅ Successfully found {len(tools)} tools!")
        for tool in tools:
            print(f"  - {tool.get('name', 'unknown')}")
except Exception as e:
    print(f"Error parsing response: {e}")

proc.terminate()
proc.wait()