import sys
import os
# 将当前文件所在目录加入环境变量，兼容 Mininet exec 模式下 __file__ 不存在的情况
sys.path.append(os.getcwd())

from mininet.topo import Topo
from mininet.node import OVSSwitch
from functools import partial

class ElderlyHomeTopo( Topo ):
    def __init__( self ):
        "Extended elderly home topo with clearer business roles."

        Topo.__init__( self )

        ######### 网络设备定义 #########

        # 核心交换机：双核心冗余，互联后共同汇聚所有业务子网
        core_switch   = self.addSwitch( 's1' )  # 核心交换机 A
        core_switch_b = self.addSwitch( 's0' )  # 核心交换机 B（冗余备份）

        # 业务接入交换机（清晰体现养老院场景）
        call_switch = self.addSwitch( 's2' )      # 紧急呼叫子网
        common_switch = self.addSwitch( 's3' )    # 普通上网子网
        health_switch = self.addSwitch( 's4' )    # 健康监测子网
        security_switch = self.addSwitch( 's5' )  # 安防监控子网
        manage_switch = self.addSwitch( 's6' )    # 运维管理子网

        # 紧急呼叫子网（10.1.x.x）：床头呼叫器 + 呼叫平台服务器
        call_switch_1 = self.addSwitch( 's21' )  # 紧急呼叫子网交换机 一层
        call_switch_2 = self.addSwitch( 's22' )  # 紧急呼叫子网交换机 二层
        call_switch_3 = self.addSwitch( 's23' )  # 紧急呼叫子网交换机 三层
        call_switch_4 = self.addSwitch( 's24' )  # 紧急呼叫子网交换机 四层
        call_switch_5 = self.addSwitch( 's25' )  # 紧急呼叫子网交换机 五层
        call_server = self.addHost( 'cs1', ip='10.1.0.254/8' )  # 呼叫平台服务器
        # 一层 床头呼叫器（10.1.1.x）
        call_host_1_1 = self.addHost( 'c11', ip='10.1.1.2/8' )
        call_host_1_2 = self.addHost( 'c12', ip='10.1.1.3/8' )
        call_host_1_3 = self.addHost( 'c13', ip='10.1.1.4/8' )
        # 二层 床头呼叫器（10.1.2.x）
        call_host_2_1 = self.addHost( 'c21', ip='10.1.2.2/8' )
        call_host_2_2 = self.addHost( 'c22', ip='10.1.2.3/8' )
        call_host_2_3 = self.addHost( 'c23', ip='10.1.2.4/8' )
        # 三层 床头呼叫器（10.1.3.x）
        call_host_3_1 = self.addHost( 'c31', ip='10.1.3.2/8' )
        call_host_3_2 = self.addHost( 'c32', ip='10.1.3.3/8' )
        call_host_3_3 = self.addHost( 'c33', ip='10.1.3.4/8' )
        # 四层 床头呼叫器（10.1.4.x）
        call_host_4_1 = self.addHost( 'c41', ip='10.1.4.2/8' )
        call_host_4_2 = self.addHost( 'c42', ip='10.1.4.3/8' )
        call_host_4_3 = self.addHost( 'c43', ip='10.1.4.4/8' )
        # 五层 床头呼叫器（10.1.5.x）
        call_host_5_1 = self.addHost( 'c51', ip='10.1.5.2/8' )
        call_host_5_2 = self.addHost( 'c52', ip='10.1.5.3/8' )
        call_host_5_3 = self.addHost( 'c53', ip='10.1.5.4/8' )

        
        # 普通上网子网（10.2.x.x）：老人/家属终端 + 访客 WiFi AP
        wifi_ap = self.addHost( 'ap1', ip='10.2.1.254/8' )
        common_host1 = self.addHost( 'o1', ip='10.2.1.2/8' )
        common_host2 = self.addHost( 'o2', ip='10.2.1.3/8' )
        common_host3 = self.addHost( 'o3', ip='10.2.1.4/8' )
        

        # 健康监测子网（10.3.x.x）：体征设备 + 健康数据平台
        health_switch_1 = self.addSwitch( 's31' )  # 健康监测子网交换机 一层
        health_switch_2 = self.addSwitch( 's32' )  # 健康监测子网交换机 二层
        health_switch_3 = self.addSwitch( 's33' )  # 健康监测子网交换机 三层
        health_switch_4 = self.addSwitch( 's34' )  # 健康监测子网交换机 四层
        health_switch_5 = self.addSwitch( 's35' )  # 健康监测子网交换机 五层
        health_db = self.addHost( 'db1', ip='10.3.0.254/8' )    # 健康数据数据库服务器
        health_server = self.addHost( 'hs1', ip='10.3.1.10/8' ) # 健康数据平台服务器
        # 一层 体征设备（10.3.1.x）
        health_host_1_1 = self.addHost( 'h11', ip='10.3.1.2/8' )
        health_host_1_2 = self.addHost( 'h12', ip='10.3.1.3/8' )
        health_host_1_3 = self.addHost( 'h13', ip='10.3.1.4/8' )
        # 二层 体征设备（10.3.2.x）
        health_host_2_1 = self.addHost( 'h21', ip='10.3.2.2/8' )
        health_host_2_2 = self.addHost( 'h22', ip='10.3.2.3/8' )
        health_host_2_3 = self.addHost( 'h23', ip='10.3.2.4/8' )
        # 三层 体征设备（10.3.3.x）
        health_host_3_1 = self.addHost( 'h31', ip='10.3.3.2/8' )
        health_host_3_2 = self.addHost( 'h32', ip='10.3.3.3/8' )
        health_host_3_3 = self.addHost( 'h33', ip='10.3.3.4/8' )
        # 四层 体征设备（10.3.4.x）
        health_host_4_1 = self.addHost( 'h41', ip='10.3.4.2/8' )
        health_host_4_2 = self.addHost( 'h42', ip='10.3.4.3/8' )
        health_host_4_3 = self.addHost( 'h43', ip='10.3.4.4/8' )
        # 五层 体征设备（10.3.5.x）
        health_host_5_1 = self.addHost( 'h51', ip='10.3.5.2/8' )
        health_host_5_2 = self.addHost( 'h52', ip='10.3.5.3/8' )
        health_host_5_3 = self.addHost( 'h53', ip='10.3.5.4/8' )


        # 安防监控子网（10.4.x.x）：摄像头 + 录像服务器 + 门禁终端
        security_switch_0 = self.addSwitch( 's40' )  # 安防监控子网交换机 外层
        security_switch_1 = self.addSwitch( 's41' )  # 安防监控子网交换机 一层
        security_switch_2 = self.addSwitch( 's42' )  # 安防监控子网交换机 二层
        security_switch_3 = self.addSwitch( 's43' )  # 安防监控子网交换机 三层
        security_switch_4 = self.addSwitch( 's44' )  # 安防监控子网交换机 四层
        security_switch_5 = self.addSwitch( 's45' )  # 安防监控子网交换机 五层
        nvr_server = self.addHost( 'nvr1', ip='10.4.0.253/8' ) # 录像服务器
        door_ctrl = self.addHost( 'door1', ip='10.4.0.254/8' ) # 门禁控制终端
        # 外部摄像头（10.4.0.x）
        camera_0_1 = self.addHost( 'v1', ip='10.4.0.2/8' )
        camera_0_2 = self.addHost( 'v2', ip='10.4.0.3/8' )
        camera_0_3 = self.addHost( 'v3', ip='10.4.0.4/8' )
        # 一层摄像头（10.4.1.x）
        camera_1_1 = self.addHost( 'v11', ip='10.4.1.2/8' )
        camera_1_2 = self.addHost( 'v12', ip='10.4.1.3/8' )
        camera_1_3 = self.addHost( 'v13', ip='10.4.1.4/8' )
        # 二层摄像头（10.4.2.x）
        camera_2_1 = self.addHost( 'v21', ip='10.4.2.2/8' )
        camera_2_2 = self.addHost( 'v22', ip='10.4.2.3/8' )
        camera_2_3 = self.addHost( 'v23', ip='10.4.2.4/8' )
        # 三层摄像头（10.4.3.x）
        camera_3_1 = self.addHost( 'v31', ip='10.4.3.2/8' )
        camera_3_2 = self.addHost( 'v32', ip='10.4.3.3/8' )
        camera_3_3 = self.addHost( 'v33', ip='10.4.3.4/8' )
        # 四层摄像头（10.4.4.x）
        camera_4_1 = self.addHost( 'v41', ip='10.4.4.2/8' )
        camera_4_2 = self.addHost( 'v42', ip='10.4.4.3/8' )
        camera_4_3 = self.addHost( 'v43', ip='10.4.4.4/8' )
        # 五层摄像头（10.4.5.x）
        camera_5_1 = self.addHost( 'v51', ip='10.4.5.2/8' )
        camera_5_2 = self.addHost( 'v52', ip='10.4.5.3/8' )
        camera_5_3 = self.addHost( 'v53', ip='10.4.5.4/8' )

        # 运维管理子网（10.5.x.x）：运维主机 + 监控/日志服务器
        admin_host = self.addHost( 'm1', ip='10.5.1.2/8' )
        monitor_server = self.addHost( 'mon1', ip='10.5.1.10/8' )
        log_server = self.addHost( 'log1', ip='10.5.1.20/8' )


        ######## 连接关系定义 #########

        # 两台核心交换机互联（核心互联链路）
        self.addLink( core_switch, core_switch_b )

        # 核心交换机与各业务交换机互联（双上联，每台业务交换机同时连接两台核心）
        self.addLink( core_switch,   call_switch )
        self.addLink( core_switch_b, call_switch )
        self.addLink( core_switch,   common_switch )
        self.addLink( core_switch_b, common_switch )
        self.addLink( core_switch,   health_switch )
        self.addLink( core_switch_b, health_switch )
        self.addLink( core_switch,   security_switch )
        self.addLink( core_switch_b, security_switch )
        self.addLink( core_switch,   manage_switch )
        self.addLink( core_switch_b, manage_switch )

        # 连接紧急呼叫子网
        # 连接子交换机和服务器
        self.addLink( call_switch, call_switch_1 )
        self.addLink( call_switch, call_switch_2 )
        self.addLink( call_switch, call_switch_3 )
        self.addLink( call_switch, call_switch_4 )
        self.addLink( call_switch, call_switch_5 )
        self.addLink( call_switch, call_server )
        # 子交换机连接终端
        self.addLink( call_host_1_1, call_switch_1 )
        self.addLink( call_host_1_2, call_switch_1 )
        self.addLink( call_host_1_3, call_switch_1 )
        self.addLink( call_host_2_1, call_switch_2 )
        self.addLink( call_host_2_2, call_switch_2 )
        self.addLink( call_host_2_3, call_switch_2 )
        self.addLink( call_host_3_1, call_switch_3 )
        self.addLink( call_host_3_2, call_switch_3 )
        self.addLink( call_host_3_3, call_switch_3 )
        self.addLink( call_host_4_1, call_switch_4 )
        self.addLink( call_host_4_2, call_switch_4 )
        self.addLink( call_host_4_3, call_switch_4 )
        self.addLink( call_host_5_1, call_switch_5 )
        self.addLink( call_host_5_2, call_switch_5 )
        self.addLink( call_host_5_3, call_switch_5 )


        # 连接普通上网子网
        self.addLink( common_host1, common_switch )
        self.addLink( common_host2, common_switch )
        self.addLink( common_host3, common_switch )
        self.addLink( wifi_ap, common_switch )

        # 连接健康监测子网
        # 连接子交换机和服务器/数据库
        self.addLink( health_switch, health_switch_1 )
        self.addLink( health_switch, health_switch_2 )
        self.addLink( health_switch, health_switch_3 )
        self.addLink( health_switch, health_switch_4 )
        self.addLink( health_switch, health_switch_5 )
        self.addLink( health_switch, health_server )
        self.addLink( health_switch, health_db )
        # 子交换机连接体征设备
        self.addLink( health_host_1_1, health_switch_1 )
        self.addLink( health_host_1_2, health_switch_1 )
        self.addLink( health_host_1_3, health_switch_1 )
        self.addLink( health_host_2_1, health_switch_2 )
        self.addLink( health_host_2_2, health_switch_2 )
        self.addLink( health_host_2_3, health_switch_2 )
        self.addLink( health_host_3_1, health_switch_3 )
        self.addLink( health_host_3_2, health_switch_3 )
        self.addLink( health_host_3_3, health_switch_3 )
        self.addLink( health_host_4_1, health_switch_4 )
        self.addLink( health_host_4_2, health_switch_4 )
        self.addLink( health_host_4_3, health_switch_4 )
        self.addLink( health_host_5_1, health_switch_5 )
        self.addLink( health_host_5_2, health_switch_5 )
        self.addLink( health_host_5_3, health_switch_5 )

        # 连接安防监控子网
        # 连接外层交换机和核心交换机
        self.addLink( security_switch_0, security_switch )
        self.addLink( security_switch_1, security_switch )
        self.addLink( security_switch_2, security_switch )
        self.addLink( security_switch_3, security_switch )
        self.addLink( security_switch_4, security_switch )
        self.addLink( security_switch_5, security_switch )
        self.addLink( nvr_server, security_switch )
        self.addLink( door_ctrl, security_switch )
        # 外层交换机连接摄像头
        self.addLink( camera_0_1, security_switch_0 )
        self.addLink( camera_0_2, security_switch_0 )
        self.addLink( camera_0_3, security_switch_0 )
        # 一层交换机连接摄像头
        self.addLink( camera_1_1, security_switch_1 )
        self.addLink( camera_1_2, security_switch_1 )
        self.addLink( camera_1_3, security_switch_1 )
        # 二层交换机连接摄像头
        self.addLink( camera_2_1, security_switch_2 )
        self.addLink( camera_2_2, security_switch_2 )
        self.addLink( camera_2_3, security_switch_2 )
        # 三层交换机连接摄像头
        self.addLink( camera_3_1, security_switch_3 )
        self.addLink( camera_3_2, security_switch_3 )
        self.addLink( camera_3_3, security_switch_3 )
        # 四层交换机连接摄像头
        self.addLink( camera_4_1, security_switch_4 )
        self.addLink( camera_4_2, security_switch_4 )
        self.addLink( camera_4_3, security_switch_4 )
        # 五层交换机连接摄像头
        self.addLink( camera_5_1, security_switch_5 )
        self.addLink( camera_5_2, security_switch_5 )  
        self.addLink( camera_5_3, security_switch_5 )      

        # 连接运维管理子网
        self.addLink( admin_host, manage_switch )
        self.addLink( monitor_server, manage_switch )
        self.addLink( log_server, manage_switch )



topos    = { 'elderlyhome': ( lambda: ElderlyHomeTopo() ) }

# 强制锁定 OpenFlow 1.3，防止 ONOS 与 OVS 协商到 OF1.5 导致连接失败
# 启动命令改用：--switch ovs13
# sudo mn --custom bishe2.py --topo elderlyhome --mac --controller=remote,ip=127.0.0.1,port=6653 --switch ovs13 --nat
OVSSwitch13 = partial( OVSSwitch, protocols='OpenFlow13' )
switches    = { 'ovs13': OVSSwitch13 }


def run_ping_test( net ):
    """
    分组 ping 测试，在 mininet CLI 中执行：py run_ping_test(net)
      1. 各子网内部连通性（每个子网取一对代表节点）
      2. 跨子网连通性（各子网代表节点两两互 ping）
      3. 外网连通性（代表节点 ping 8.8.8.8）
    """
    intra_cases = [
        ( 'c11',  'cs1',   '紧急呼叫子网内部  10.1.x.x' ),
        ( 'o1',   'ap1',   '普通上网子网内部  10.2.x.x' ),
        ( 'h11',  'hs1',   '健康监测子网内部  10.3.x.x' ),
        ( 'v11',  'nvr1',  '安防监控子网内部  10.4.x.x' ),
        ( 'm1',   'mon1',  '运维管理子网内部  10.5.x.x' ),
    ]

    reps = [
        ( 'c11',  '紧急呼叫' ),
        ( 'o1',   '普通上网' ),
        ( 'h11',  '健康监测' ),
        ( 'v11',  '安防监控' ),
        ( 'm1',   '运维管理' ),
    ]

    PASS = '\033[92mPASS\033[0m'
    FAIL = '\033[91mFAIL\033[0m'

    print( '\n' + '='*60 )
    print( '【1】子网内部连通性测试' )
    print( '='*60 )
    for src_name, dst_name, desc in intra_cases:
        src = net.get( src_name )
        dst = net.get( dst_name )
        result = src.cmd( 'ping -c 2 -W 1 %s' % dst.IP() )
        ok = ', 0% packet loss' in result
        tag = '[' + PASS + ']' if ok else '[' + FAIL + ']'
        print( '  %s  %s  (%s -> %s %s)' % ( tag, desc, src_name, dst_name, dst.IP() ) )

    print( '\n' + '='*60 )
    print( '【2】跨子网连通性测试' )
    print( '='*60 )
    for i in range( len(reps) ):
        for j in range( i+1, len(reps) ):
            src_name, src_label = reps[i]
            dst_name, dst_label = reps[j]
            src = net.get( src_name )
            dst = net.get( dst_name )
            result = src.cmd( 'ping -c 2 -W 1 %s' % dst.IP() )
            ok = ', 0% packet loss' in result
            tag = '[' + PASS + ']' if ok else '[' + FAIL + ']'
            print( '  %s  %s -> %s  (%s -> %s)' % ( tag, src_label, dst_label, src_name, dst_name ) )

    print( '\n' + '='*60 )
    print( '【3】外网连通性测试' )
    print( '='*60 )
    for src_name, src_label in reps[:2]:
        src = net.get( src_name )
        result = src.cmd( 'ping -c 2 -W 2 8.8.8.8' )
        ok = ', 0% packet loss' in result
        tag = '[' + PASS + ']' if ok else '[' + FAIL + ']'
        print( '  %s  %s (%s) -> 8.8.8.8' % ( tag, src_label, src_name ) )

    print( '\n' + '='*60 + '\n' )

# === 扩展 Mininet CLI 命令 ====================
from mininet.cli import CLI

def do_runping(self, line):
    """Run custom ping test"""
    run_ping_test(self.mn)

def do_addnode(self, line):
    """Dynamically add a host to a switch: addnode <switch> <host> <ip>"""
    args = line.split()
    if len(args) != 3:
        print("Usage: addnode <switch_name> <host_name> <ip/mask>")
        return
    switch_name, host_name, ip = args
    try:
        import operation
        operation.mininet_add_node_dynamically(self.mn, switch_name, host_name, ip)
    except Exception as e:
        print("Error adding node: %s" % e)

def do_delnode(self, line):
    """Dynamically remove a host from a switch: delnode <switch> <host>"""
    args = line.split()
    if len(args) != 2:
        print("Usage: delnode <switch_name> <host_name>")
        return
    switch_name, host_name = args
    try:
        import operation
        operation.mininet_remove_node_dynamically(self.mn, switch_name, host_name)
    except Exception as e:
        print("Error removing node: %s" % e)

def do_addswitch(self, line):
    """Dynamically open a new OVS switch: addswitch <switch_name>"""
    args = line.split()
    if len(args) != 1:
        print("Usage: addswitch <switch_name>")
        return
    try:
        import operation
        operation.mininet_add_switch_dynamically(self.mn, args[0])
    except Exception as e:
        print("Error adding switch: %s" % e)

def do_delswitch(self, line):
    """Dynamically close an OVS switch: delswitch <switch_name>"""
    args = line.split()
    if len(args) != 1:
        print("Usage: delswitch <switch_name>")
        return
    try:
        import operation
        operation.mininet_remove_switch_dynamically(self.mn, args[0])
    except Exception as e:
        print("Error removing switch: %s" % e)

def do_addlink(self, line):
    """Dynamically connect two components: addlink <node1> <node2>"""
    args = line.split()
    if len(args) != 2:
        print("Usage: addlink <node1_name> <node2_name>")
        return
    try:
        import operation
        operation.mininet_add_link_dynamically(self.mn, args[0], args[1])
    except Exception as e:
        print("Error adding link: %s" % e)

# 将自定义命令直接原生注册到 Mininet 的 CLI 命令行中
CLI.do_runping = do_runping
CLI.do_addnode = do_addnode
CLI.do_delnode = do_delnode
CLI.do_addswitch = do_addswitch
CLI.do_delswitch = do_delswitch
CLI.do_addlink = do_addlink

# 为了兼容论文中写的 py run_ping_test(net) 指令，将该函数注入到全局内置空间中
try:
    import builtins
except ImportError:
    import __builtin__ as builtins  # 兼容 Python 2 本地环境
builtins.run_ping_test = run_ping_test



