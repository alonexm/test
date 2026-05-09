# DoS 攻击检测与防护指南

## 概述

拒绝服务攻击（Denial of Service, DoS）是工业互联网面临的主要威胁之一。攻击者通过发送大量请求或恶意数据包，使目标设备或系统无法正常提供服务。

## DoS 攻击类型

### 1. 流量型攻击

#### UDP Flood
- **原理**: 发送大量 UDP 数据包淹没目标
- **日志特征**:
  ```
  network_in_kb: 突增至正常值 10 倍以上
  packet_rate: > 900
  cpu_usage: 持续 > 70%
  ```

#### ICMP Flood
- **原理**: 利用 ping 请求消耗带宽
- **日志特征**:
  ```
  network_in_kb: 异常升高
  avg_response_time_ms: 显著延长
  ```

### 2. 协议型攻击

#### SYN Flood
- **原理**: 发送大量半开连接请求
- **日志特征**:
  ```
  failed_auth_attempts: 持续增加
  service_access_count: 异常升高
  memory_usage: 因连接表满而升高
  ```

#### Slowloris
- **原理**: 保持大量慢速连接
- **日志特征**:
  ```
  avg_response_time_ms: > 400ms
  service_access_count: 异常但流量不高
  ```

### 3. 应用层攻击

#### HTTP Flood
- **原理**: 发送大量 HTTP 请求
- **日志特征**:
  ```
  service_access_count: 异常升高
  cpu_usage: > 80%
  正常流量中夹杂恶意请求
  ```

## 检测规则

### 基于阈值的检测

```python
# DoS 检测规则示例
def detect_dos(record):
    rules = []
    
    # 规则1: 高数据包速率
    if record['packet_rate'] > 800:
        rules.append("HIGH_PACKET_RATE")
    
    # 规则2: 网络流量异常
    if record['network_in_kb'] > 1200 or record['network_out_kb'] > 1400:
        rules.append("ABNORMAL_TRAFFIC")
    
    # 规则3: CPU 过载
    if record['cpu_usage'] > 85:
        rules.append("CPU_OVERLOAD")
    
    # 规则4: 响应时间过长
    if record['avg_response_time_ms'] > 450:
        rules.append("HIGH_LATENCY")
    
    return len(rules) >= 2  # 满足2条以上判定为 DoS
```

### 基于行为的检测

| 指标 | 正常范围 | DoS 特征 |
|------|----------|----------|
| packet_rate | 100-600 | > 800 |
| network_in_kb | 50-800 | > 1200 |
| cpu_usage | 10-60% | > 80% |
| avg_response_time_ms | 20-300 | > 400 |

## 防护措施

### 1. 网络层防护

- **流量清洗**: 部署 DDoS 清洗设备
- **速率限制**: 设置入站流量阈值
- **黑名单**: 自动封禁异常 IP
- **负载均衡**: 分散攻击流量

### 2. 应用层防护

- **连接限制**: 限制单 IP 连接数
- **请求过滤**: 过滤恶意请求特征
- **验证码**: 对可疑请求增加人机验证
- **限流策略**: 实施 API 限流

### 3. 设备层防护

- **资源隔离**: 关键服务独立部署
- **看门狗**: 设置自动重启机制
- **降级策略**: 攻击时自动降级非核心功能

## 应急响应流程

1. **检测告警** → 系统自动识别 DoS 特征
2. **初步确认** → 运维人员确认攻击类型
3. **启动防护** → 激活清洗、限流策略
4. **持续监控** → 观察攻击态势变化
5. **恢复服务** → 攻击结束后恢复正常配置
6. **事后分析** → 分析攻击来源和模式，优化防护

## 典型案例分析

### 案例：sensor_9 DoS 攻击事件

**时间**: 2025-06-20 12:51:58

**日志记录**:
| 字段 | 值 | 判断 |
|------|-----|------|
| device_id | sensor_9 | - |
| packet_rate | 769 | 接近阈值 |
| cpu_usage | 68.6% | 升高 |
| avg_response_time_ms | 66.81 | 正常 |
| label | Anomaly_DoS | 确认攻击 |

**分析**: 该传感器遭受中等强度 DoS 攻击，数据包速率接近阈值，CPU 使用率升高但尚未过载，响应时间暂未受影响，属于攻击早期阶段。

**建议措施**: 立即启用流量过滤，监控攻击态势升级情况。
