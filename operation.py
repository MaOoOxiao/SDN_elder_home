#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
operation.py  —  软件定义网络核心操作展示 (增删改查网络信息、动态更新拓扑)

此脚本包含两个维度的能力：
1. 终端命令行直接执行：演示通过 ONOS 北向接口对流表进行【增删改查】。
2. Mininet CLI 内部执行：演示 SDN 对底层网络的【动态更新创建】（新增节点/链路无需断网）。

用法 (在普通的 Ubuntu 终端运行 流表管理)：
  python3 operation.py create_flow <deviceId> <src_ip> <dst_ip>
  python3 operation.py get_flows <deviceId>
  python3 operation.py update_flow <deviceId> <flow_id> <new_src> <new_dst>
  python3 operation.py delete_flow <deviceId> <flow_id>
"""

import json
import sys
import base64

try:
    # 兼容 Python 3
    from urllib.request import Request, urlopen
    from urllib.error import HTTPError, URLError
except ImportError:
    # 兼容 Python 2 (Mininet 底层环境)
    from urllib2 import Request, urlopen, HTTPError, URLError

# ─────────────────────── 配置 ───────────────────────
ONOS = 'http://localhost:8181/onos/v1'
if sys.version_info[0] == 3:
    AUTH = 'Basic ' + base64.b64encode(b'onos:rocks').decode('utf-8')
else:
    AUTH = 'Basic ' + base64.b64encode('onos:rocks')

def http(method, path, data=None):
    """通用的 ONOS REST 请求封装"""
    url = ONOS + path
    body = json.dumps(data).encode('utf-8') if data is not None else None
    r = Request(url, data=body, method=method)
    r.add_header('Authorization', AUTH)
    r.add_header('Accept', 'application/json')
    if body is not None:
        r.add_header('Content-Type', 'application/json')
    try:
        resp = urlopen(r, timeout=10)
        raw = resp.read()
        return json.loads(raw.decode('utf-8')) if raw else {}
    except HTTPError as e:
        print("  [HTTP %s] 请求失败" % e.code)
        return None
    except URLError as e:
        print("  [URLError] %s" % e.reason)
        return None

# =====================================================================
#                     1. 流表管理 (CRUD：增删改查)
# =====================================================================

def query_flows(device_id):
    """【查(Read)】 获取指定交换机上的所有流表规则"""
    print("正在查询设备 %s 的流表..." % device_id)
    r = http('GET', '/flows/%s' % device_id)
    if not r or 'flows' not in r:
        print("未找到流表或查询失败。")
        return

    flows = r['flows']
    print("设备 %s 当前共有 %d 条流表。" % (device_id, len(flows)))
    for f in flows:
        if f.get('appId') == 'org.onosproject.rest' or f.get('priority') >= 30000:
            print(" -> [手动管控规则] Flow ID: %s | 优先级: %s | 状态: %s" % (f['id'], f['priority'], f['state']))
            print("    选择器(匹配): %s" % f['selector']['criteria'])
            print("    处理(动作): %s" % f['treatment']['instructions'])
            print("-" * 50)

def create_flow(device_id, src_ip, dst_ip, priority=40000):
    """【增(Create)】 创建一条新的访问控制隔离规则(DROP)"""
    flow_rule = {
        'priority': priority,
        'isPermanent': True,
        'timeout': 0,
        'deviceId': device_id,
        'treatment': {'instructions': [{'type': 'NOACTION'}]}, # NOACTION 在 ONOS 中表示 DROP
        'selector': {
            'criteria': [
                {'type': 'ETH_TYPE', 'ethType': '0x0800'}, # IPv4协议
                {'type': 'IPV4_SRC', 'ip': src_ip},
                {'type': 'IPV4_DST', 'ip': dst_ip},
            ]
        }
    }
    print("正在向设备 %s 下发新增规则：隔离 %s -> %s" % (device_id, src_ip, dst_ip))
    r = http('POST', '/flows', {'flows': [flow_rule]})
    if r is not None:
        print("【成功】新增流表规则已下发至控制器！")

def delete_flow(device_id, flow_id):
    """【删(Delete)】 删除网络设备上特定的流表规则"""
    print("正在删除设备 %s 上的流表规则 (ID: %s)..." % (device_id, flow_id))
    path = '/flows/%s/%s' % (device_id, flow_id)
    # DELETE 请求不返回 JSON body，这里手动处理
    url = ONOS + path
    r = Request(url, method='DELETE')
    r.add_header('Authorization', AUTH)
    try:
        urlopen(r, timeout=10)
        print("【成功】指定的流表规则已被删除！相关网络访问已恢复。")
    except Exception as e:
        print("【失败】删除流表出错: %s" % e)

def update_flow(device_id, flow_id, new_src_ip, new_dst_ip):
    """【改(Update)】 动态更新流表（实际在 SDN 底层体现为删旧建新）"""
    print("正在修改网络策略，更新设备 %s 的规则动作..." % device_id)
    print("步骤1：移除旧的控制规则 (ID: %s)" % flow_id)
    delete_flow(device_id, flow_id)
    
    print("步骤2：应用新的控制规则 (%s -> %s)" % (new_src_ip, new_dst_ip))
    create_flow(device_id, new_src_ip, new_dst_ip, priority=45000)
    print("【成功】网络流表规则更新完毕！")


# =====================================================================
#             2. 软件定义网络 (创建网络、更新网络) 
#            该部分函数需要在 Mininet CLI 内执行
# =====================================================================

def mininet_add_node_dynamically(net, switch_name, new_host_name, new_ip):
    """
    【动态更新网络(Update Network)】
    在不断开整个网络(无需重启 Mininet)的情况下，利用核心代码动态创建并接入新设备。
    """
    try:
        print("\n[SDN动态网络管理] 开始将新终端 %s (IP: %s) 接入到交换机 %s" % (new_host_name, new_ip, switch_name))
        
        switch = net.get(switch_name)
        
        # 1. 以代码化的方式(Infrastructure as Code)动态创建新主机
        new_host = net.addHost(new_host_name, ip=new_ip)
        print("  -> 成功创建虚拟终端: %s" % new_host_name)
        
        # 2. 动态创建软件定义链路
        new_link = net.addLink(new_host, switch)
        print("  -> 成功创建链路: %s <---> %s" % (new_host_name, switch_name))
        
        # 3. 将网卡接口全部通电拉起(尤其是交换机一侧的口，否则流表不认)
        new_link.intf1.ifconfig('up')
        new_link.intf2.ifconfig('up')
        new_link.intf1.config()
        new_host.configDefault()
        
        # 4. 触发 OVS 交换机识别新端口，ONOS感知拓扑变化
        switch.attach(new_link.intf2)
        
        print("\n[成功] 网络动态更新完成！新设备已上线接入网络！")
        print("可以通过命令: %s ping <其他IP> 来验证连通性。\n" % new_host_name)
        
    except Exception as e:
        print("[错误] 动态更新网络失败: %s" % e)

def mininet_remove_node_dynamically(net, switch_name, host_name):
    """
    【动态缩减网络】
    从网络中断开并移除指定的设备。
    """
    try:
        print("\n[SDN动态网络管理] 正在将终端 %s 从交换机 %s 断开..." % (host_name, switch_name))
        
        switch = net.get(switch_name)
        host = net.get(host_name)
        
        # 1. 遍历全局链路，找到连接这俩节点的链路对象
        links_to_del = []
        for link in net.links:
            if (link.intf1.node == host and link.intf2.node == switch) or \
               (link.intf2.node == host and link.intf1.node == switch):
                links_to_del.append(link)
                
        for link in links_to_del:
            # 拔网线前，先将接口断电(down掉)，防止断开瞬间的流表风暴
            link.intf1.ifconfig('down')
            link.intf2.ifconfig('down')
            
            # 判断由谁 attach 的就要由谁 detach
            if link.intf1.node == switch:
                switch.detach(link.intf1)
            else:
                switch.detach(link.intf2)
                
            net.delLink(link)
        
        # 2. 删除主机对象
        net.delHost(host)
        
        print("\n[成功] 网络动态更新完成！设备 %s 已下线！\n" % host_name)
    except Exception as e:
        print("[错误] 动态移除网络失败: %s" % e)

def mininet_add_switch_dynamically(net, switch_name):
    """【动态扩展网络】动态添加新交换机"""
    try:
        print("\n[SDN动态网络管理] 正在动态创建交换机 %s ..." % switch_name)
        # 默认使用 OpenFlow13 协议以兼容控制器
        switch = net.addSwitch(switch_name, protocols='OpenFlow13')
        # 必须显式将新交换机放入 nameToNode 字典中，否则 net.get() 会找不到它
        net.nameToNode[switch_name] = switch
        switch.start(net.controllers)
        
        # 【非常关键的补丁】有时候 Mininet 的控制器列表带不过来，强制它去连本地 6653
        import os
        os.system('ovs-vsctl set-controller %s tcp:127.0.0.1:6653' % switch_name)
        
        print("  -> 成功启动交换机 %s 并使其连接到控制器！" % switch_name)
        print("\n[成功] 接下来您可以通过动态添加链路功能，将其接入现有网络。\n")
    except Exception as e:
        print("[错误] 动态添加交换机失败: %s" % e)

def mininet_remove_switch_dynamically(net, switch_name):
    """【动态缩减网络】动态移除交换机及其所有关联链路"""
    try:
        print("\n[SDN动态网络管理] 正在移除交换机 %s ..." % switch_name)
        switch = net.get(switch_name)
        
        # 查找所有与该交换机关联的链路，安全拆除
        links_to_del = []
        for link in net.links:
            if link.intf1.node == switch or link.intf2.node == switch:
                links_to_del.append(link)
                
        for link in links_to_del:
            # 将该交换机相关的接口物理关闭
            link.intf1.ifconfig('down')
            link.intf2.ifconfig('down')
            net.delLink(link)
            
        # 强制 OVS 底层与控制器断开连接，清空流表
        import os
        os.system('ovs-vsctl del-controller %s' % switch_name)
            
        switch.stop()
        
        # 兼容不同版本的 Mininet：有的版本有 delSwitch，有的没有
        if hasattr(net, 'delSwitch'):
            net.delSwitch(switch)
            
        # 【严谨清理】从全局字典和交换机列表中彻底抹除它的存在
        if switch in net.switches:
            net.switches.remove(switch)
        if switch_name in net.nameToNode:
            del net.nameToNode[switch_name]
            
        print("\n[成功] 交换机 %s 已被彻底拆除！\n" % switch_name)
    except Exception as e:
        print("[错误] 动态移除交换机失败: %s" % e)

def mininet_add_link_dynamically(net, node1_name, node2_name):
    """【灵活连接】动态连线，可用于 交换机<=>主机 或 交换机<=>交换机"""
    try:
        print("\n[SDN动态网络管理] 正在连接 %s <---> %s ..." % (node1_name, node2_name))
        n1 = net.get(node1_name)
        n2 = net.get(node2_name)
        link = net.addLink(n1, n2)
        
        # 核心环节：将该链路对应的物理网卡接口都通电拉起 (ifconfig up)
        link.intf1.ifconfig('up')
        link.intf2.ifconfig('up')
        
        # 智能判断接线端是终端还是交换机，并使其端口立即生效
        for node, intf in [(n1, link.intf1), (n2, link.intf2)]:
            if hasattr(node, 'attach'): # 具有 attach 方法的说明是 OVS 交换机
                node.attach(intf)
            else: # 否则是普通终端主机
                intf.config()
                node.configDefault()
                
        print("\n[成功] %s 与 %s 之间的物理链路创建生效！\n" % (node1_name, node2_name))
    except Exception as e:
        print("[错误] 动态添加链路失败: %s" % e)

# 注册以便在 Mininet CLI 中直接调用
try:
    import builtins
    builtins.add_node = mininet_add_node_dynamically
    builtins.del_node = mininet_remove_node_dynamically
except ImportError:
    pass


# =====================================================================
#                           命令行入口
# =====================================================================
if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("使用说明 (SDN 控制平面流表管理):")
        print("  查: python3 operation.py get_flows <deviceId>")
        print("  增: python3 operation.py create_flow <deviceId> <src_ip/mask> <dst_ip/mask>")
        print("  删: python3 operation.py delete_flow <deviceId> <flow_id>")
        print("  改: python3 operation.py update_flow <deviceId> <old_flow_id> <new_src_ip> <new_dst_ip>")
        print("\n示例:")
        print("  python3 operation.py get_flows of:0000000000000002")
        print("  python3 operation.py create_flow of:0000000000000002 10.1.1.2/32 10.2.1.2/32")
        sys.exit(1)

    cmd = sys.argv[1]
    
    if cmd == 'get_flows' and len(sys.argv) == 3:
        query_flows(sys.argv[2])
    elif cmd == 'create_flow' and len(sys.argv) == 5:
        create_flow(sys.argv[2], sys.argv[3], sys.argv[4])
    elif cmd == 'delete_flow' and len(sys.argv) == 4:
        delete_flow(sys.argv[2], sys.argv[3])
    elif cmd == 'update_flow' and len(sys.argv) == 6:
        update_flow(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5])
    else:
        print("参数错误，请直接运行 python3 operation.py 查看帮助。")

