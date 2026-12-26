# -*- coding: utf-8 -*-
"""启动 Blender GUI（带 MCP 插件）并等待 socket 就绪 —— 本项目的默认操作通道。
用法:
    python scripts/start_blender_mcp.py [blend 路径]
行为:
    1. 端口 9876 已通 -> 直接报告，不重复启动（硬规则：同时只允许 1 个 Blender 进程）
    2. 已有 blender.exe 进程但端口不通 -> 提示手动重启 GUI
    3. 都没有 -> 启动 GUI 打开工程，轮询端口，成功后打印场景信息
"""
import json
import os
import socket
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BLENDER = r'F:\SteamLibrary\steamapps\common\Blender\blender.exe'
BLEND = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'longhua_school.blend')
HOST, PORT = '127.0.0.1', 9876
TIMEOUT = 180


def probe():
    try:
        s = socket.create_connection((HOST, PORT), 3)
        s.settimeout(20)
        s.sendall(json.dumps({'type': 'get_scene_info', 'params': {}}).encode())
        data = s.recv(65536).decode('utf-8', 'ignore')
        s.close()
        return data
    except Exception:
        return None


def blender_running():
    out = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq blender.exe'],
                         capture_output=True, text=True, errors='ignore').stdout
    return 'blender.exe' in out


def main():
    if not os.path.isfile(BLENDER):
        print('Blender not found:', BLENDER)
        return 2
    print('blend:', BLEND, '(exists)' if os.path.isfile(BLEND) else '(MISSING)')
    reply = probe()
    if reply:
        print('MCP already connected on %s:%d' % (HOST, PORT))
        print('REPLY:', reply[:500])
        return 0
    if blender_running():
        print('blender.exe is running but port %d is not answering.' % PORT)
        print('Close that Blender window and re-run this script, or use the')
        print('N-panel > MCP for Blender > Connect to MCP server button.')
        return 3
    print('launching Blender GUI ...')
    kwargs = {}
    if os.name == 'nt' and os.environ.get('LONGHUA_MCP_NOFOCUS') == '1':
        info = subprocess.STARTUPINFO()
        info.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        info.wShowWindow = 7  # SW_SHOWMINNOACTIVE
        kwargs['startupinfo'] = info
    log = os.path.join(ROOT, 'reports', 'blender_session.log')
    with open(log, 'ab', buffering=0) as stream:
        proc = subprocess.Popen([BLENDER, BLEND], close_fds=True, stdin=subprocess.DEVNULL,
                                stdout=stream, stderr=subprocess.STDOUT, **kwargs)
        print('Started Blender PID', proc.pid)
    t0 = time.time()
    while time.time() - t0 < TIMEOUT:
        time.sleep(2)
        if proc.poll() is not None:
            print("Blender exited. See", log)
            return 4
        reply = probe()
        if reply:
            print('MCP connected after %.1fs' % (time.time() - t0))
            print('REPLY:', reply[:500])
            return 0
    print('TIMEOUT after %ds — Blender GUI may still be loading, or the addon server was stopped.' % TIMEOUT)
    return 1


if __name__ == '__main__':
    sys.exit(main())
