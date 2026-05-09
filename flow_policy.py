#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
flow_policy.py  —  ONOS 子网隔离策略脚本

用法（在 Ubuntu 上运行）：
  python3 flow_policy.py apply    # 下发隔离 DROP 流表
  python3 flow_policy.py delete   # 清除隔离流表
  python3 flow_policy.py status   # 查看已安装的隔离规则数量

策略：
  ✗  10.1 <-> 10.2/10.3/10.4   相互隔离（DROP）
  ✗  10.2 <-> 10.1/10.3/10.4   相互隔离（DROP）
  ✗  10.3 <-> 10.1/10.2/10.4   相互隔离（DROP）
  ✗  10.4 <-> 10.1/10.2/10.3   相互隔离（DROP）
  ✓  10.5 运维管理子网           可访问所有子网（fwd app 正常转发）
  ✓  同子网内部 10.X.x.x         互通（fwd app 正常转发）

前提：ONOS fwd app 已激活（负责实际转发，本脚本只加高优先级 DROP 规则）
"""

import json
import sys
import base64
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

# ─────────────────────── 配置 ───────────────────────
ONOS     = 'http://localhost:8181/onos/v1'
AUTH     = 'Basic ' + base64.b64encode(b'onos:rocks').decode()
PRIORITY = 30000   # 高于 fwd app 默认优先级(10)，DROP 规则生效

# 需要互相隔离的子网对（双向）
# 10.5.x.x 管理子网不在此列，所以不会被 DROP
BLOCKED_PAIRS = [
    ('10.1.0.0/16', '10.2.0.0/16'), ('10.2.0.0/16', '10.1.0.0/16'),
    ('10.1.0.0/16', '10.3.0.0/16'), ('10.3.0.0/16', '10.1.0.0/16'),
    ('10.1.0.0/16', '10.4.0.0/16'), ('10.4.0.0/16', '10.1.0.0/16'),
    ('10.2.0.0/16', '10.3.0.0/16'), ('10.3.0.0/16', '10.2.0.0/16'),
    ('10.2.0.0/16', '10.4.0.0/16'), ('10.4.0.0/16', '10.2.0.0/16'),
    ('10.3.0.0/16', '10.4.0.0/16'), ('10.4.0.0/16', '10.3.0.0/16'),
]
# ────────────────────────────────────────────────────


def http(method, path, data=None):
    """通用 ONOS REST 请求"""
    url  = ONOS + path
    body = json.dumps(data).encode('utf-8') if data is not None else None
    r    = Request(url, data=body, method=method)
    r.add_header('Authorization', AUTH)
    r.add_header('Accept',        'application/json')
    if body is not None:
        r.add_header('Content-Type', 'application/json')
    try:
        resp = urlopen(r, timeout=15)
        raw  = resp.read()
        return json.loads(raw.decode('utf-8')) if raw else {}
    except HTTPError as e:
        print('  [HTTP %d] %s' % (e.code, e.read()[:300].decode('utf-8', errors='replace')))
        return None
    except URLError as e:
        print('  [URLError] %s' % e.reason)
        return None


def get_devices():
    """获取所有 OpenFlow 交换机的 deviceId"""
    r = http('GET', '/devices')
    if not r:
        return []
    return [d['id'] for d in r.get('devices', [])]


def drop_rule(device_id, src_ip, dst_ip):
    """构造一条 IPv4 DROP 规则"""
    return {
        'priority':    PRIORITY,
        'timeout':     0,
        'isPermanent': True,
        'deviceId':    device_id,
        'treatment':   {'instructions': [{'type': 'NOACTION'}]},
        'selector': {
            'criteria': [
                {'type': 'ETH_TYPE', 'ethType': '0x0800'},  # IPv4
                {'type': 'IPV4_SRC', 'ip': src_ip},
                {'type': 'IPV4_DST', 'ip': dst_ip},
            ]
        }
    }


def apply_policy():
    devices = get_devices()
    if not devices:
        print('[ERROR] 没有找到任何交换机，请确认 ONOS 已启动且 Mininet 已连接。')
        return

    print('发现 %d 台交换机: %s' % (len(devices), ', '.join(devices)))

    flows = [
        drop_rule(dev, src, dst)
        for dev in devices
        for src, dst in BLOCKED_PAIRS
    ]

    total = len(flows)
    print('准备下发 %d 条 DROP 规则（%d 台设备 × %d 条隔离对）...' % (
        total, len(devices), len(BLOCKED_PAIRS)))

    # 分批提交，每批 50 条
    BATCH = 50
    done  = 0
    for i in range(0, total, BATCH):
        batch = flows[i:i + BATCH]
        r = http('POST', '/flows', {'flows': batch})
        if r is not None:
            done += len(batch)
            print('  已提交 %d / %d' % (done, total))
        else:
            print('  [WARN] 第 %d 批次提交失败，继续尝试...' % (i // BATCH + 1))

    print()
    print('策略已生效：')
    print('  ✗  10.1 <-> 10.2/10.3/10.4  隔离')
    print('  ✗  10.2 <-> 10.1/10.3/10.4  隔离')
    print('  ✗  10.3 <-> 10.1/10.2/10.4  隔离')
    print('  ✗  10.4 <-> 10.1/10.2/10.3  隔离')
    print('  ✓  10.5 运维管理子网         可访问所有子网')
    print('  ✓  同子网内部                互通')
    print()
    print('验证命令：py run_ping_test(net)')


def delete_policy():
    devices = get_devices()
    if not devices:
        print('[ERROR] 没有找到任何交换机。')
        return

    print('正在从 %d 台交换机上删除优先级 %d 的规则...' % (len(devices), PRIORITY))
    deleted = 0
    for dev in devices:
        r = http('GET', '/flows/' + dev)
        if not r:
            continue
        for flow in r.get('flows', []):
            if flow.get('priority') == PRIORITY:
                fid = flow.get('id')
                if fid:
                    http('DELETE', '/flows/%s/%s' % (dev, fid))
                    deleted += 1

    print('已删除 %d 条隔离流表规则。' % deleted)
    print('（fwd app 的转发规则不受影响，所有子网将恢复互通）')


def show_status():
    devices = get_devices()
    if not devices:
        print('[ERROR] 没有找到任何交换机。')
        return

    total = 0
    for dev in devices:
        r = http('GET', '/flows/' + dev)
        if not r:
            continue
        n = sum(1 for f in r.get('flows', []) if f.get('priority') == PRIORITY)
        if n:
            print('  %s: %d 条隔离规则' % (dev, n))
            total += n

    if total == 0:
        print('当前没有隔离规则（优先级 %d）。' % PRIORITY)
    else:
        print('共 %d 条隔离规则（优先级 %d）。' % (total, PRIORITY))
    print()
    print('预期应有: %d 台设备 × %d 条 = %d 条' % (
        len(devices), len(BLOCKED_PAIRS), len(devices) * len(BLOCKED_PAIRS)))


CMD = {
    'apply':  apply_policy,
    'delete': delete_policy,
    'status': show_status,
}

if __name__ == '__main__':
    if len(sys.argv) < 2 or sys.argv[1] not in CMD:
        print('用法: python3 flow_policy.py [apply|delete|status]')
        sys.exit(1)
    CMD[sys.argv[1]]()
