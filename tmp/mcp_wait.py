# -*- coding: utf-8 -*-
"""等 Blender MCP socket (localhost:9876) 就绪并做一次 get_scene_info 探测。"""
import socket, json, time, sys

DEADLINE = time.time() + 150
last = None
while time.time() < DEADLINE:
    try:
        s = socket.create_connection(('127.0.0.1', 9876), 3)
        s.settimeout(20)
        s.sendall(json.dumps({'type': 'get_scene_info', 'params': {}}).encode())
        data = s.recv(65536).decode('utf-8', 'ignore')
        s.close()
        print('CONNECTED after %.1fs' % (150 - (DEADLINE - time.time())))
        print('REPLY:', data[:600])
        sys.exit(0)
    except Exception as e:
        last = e
        time.sleep(2)
print('TIMEOUT:', type(last).__name__, last)
sys.exit(1)
