#!/usr/bin/env python3
import asyncio
import json
import subprocess

async def test_mcp():
    proc = await asyncio.create_subprocess_exec(
        'node', 'dist/hybrid-server.js',
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        cwd='/app/auto-mcp-upload/data/28574',
        env={'MCP_MODE': 'stdio'}
    )
    
    # Send initialize request
    init_request = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {
                "name": "test-client",
                "version": "1.0.0"
            }
        }
    }
    
    proc.stdin.write((json.dumps(init_request) + '\n').encode())
    await proc.stdin.drain()
    
    # Read response
    line = await proc.stdout.readline()
    response = json.loads(line.decode())
    print(f"Initialize response: {response}")
    
    # Send tools/list request
    tools_request = {
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/list",
        "params": {}
    }
    
    proc.stdin.write((json.dumps(tools_request) + '\n').encode())
    await proc.stdin.drain()
    
    # Read response
    line = await proc.stdout.readline()
    response = json.loads(line.decode())
    
    if 'result' in response and 'tools' in response['result']:
        tools = response['result']['tools']
        print(f"✅ 成功获取工具列表: {len(tools)} 个工具")
        print(f"前5个工具:")
        for tool in tools[:5]:
            print(f"  - {tool['name']}: {tool.get('description', 'No description')}")
        return True
    else:
        print(f"❌ 获取工具列表失败: {response}")
        return False
    
    proc.terminate()

if __name__ == '__main__':
    success = asyncio.run(test_mcp())
    exit(0 if success else 1)