# DoS攻击检测与防护指南

## 1. DoS攻击概述

DoS（Denial of Service）拒绝服务攻击是工业互联网中最常见的攻击类型之一。攻击者通过发送大量请求或恶意数据包，耗尽目标系统的资源，导致正常服务无法响应。

## 2. DoS攻击类型

### 2.1 流量型攻击

**特征**:
- 网络带宽被大量占用
- network_in_kb 和 network_out_kb 指标急剧上升
- packet_rate 异常增高

**检测规则**:
```
IF network_in_kb > 1000 AND packet_rate > 800 THEN alert("疑似流量型DoS攻击")
```

### 2.2 资源耗尽型攻击

**特征**:
- CPU使用率持续高位
- 内存使用率异常
- 响应时间显著增加

**检测规则**:
```
IF cpu_usage > 85 AND avg_response_time_ms > 500 THEN alert("疑似资源耗尽攻击")
```

### 2.3 应用层DoS攻击

**特征**:
- 服务访问次数异常
- 特定API被频繁调用
- 认证失败次数增加

**检测规则**:
```
IF service_access_count > 10 AND failed_auth_attempts > 5 THEN alert("疑似应用层DoS攻击")
```

## 3. IoT设备DoS攻击特征

### 3.1 智能传感器(sensor)

| 指标 | 正常范围 | 攻击特征 |
|------|----------|----------|
| cpu_usage | 10-40% | > 60% |
| packet_rate | 100-400 | > 700 |
| avg_response_time_ms | 50-200ms | > 400ms |

### 3.2 智能摄像头(camera)

| 指标 | 正常范围 | 攻击特征 |
|------|----------|----------|
| cpu_usage | 30-70% | > 85% |
| network_out_kb | 500-1000 | > 1400 |
| packet_rate | 200-600 | > 900 |

### 3.3 恒温器(thermostat)

| 指标 | 正常范围 | 攻击特征 |
|------|----------|----------|
| cpu_usage | 20-50% | > 75% |
| memory_usage | 30-60% | > 80% |
| avg_response_time_ms | 100-300ms | > 450ms |

### 3.4 智能灯(smart_light)

| 指标 | 正常范围 | 攻击特征 |
|------|----------|----------|
| cpu_usage | 10-35% | > 55% |
| packet_rate | 50-300 | > 600 |
| service_access_count | 1-5 | > 8 |

## 4. 检测算法

### 4.1 阈值检测法

```python
def detect_dos_threshold(record):
    score = 0
    if record['cpu_usage'] > 80:
        score += 2
    if record['packet_rate'] > 750:
        score += 2
    if record['avg_response_time_ms'] > 400:
        score += 1
    if record['network_in_kb'] > 1200:
        score += 1
    return "Anomaly_DoS" if score >= 4 else "Normal"
```

### 4.2 统计异常检测

基于历史数据计算均值和标准差，当指标偏离超过3个标准差时判定为异常。

### 4.3 机器学习检测

使用随机森林、XGBoost等算法，基于多维特征进行分类检测。

## 5. 防护措施

### 5.1 网络层防护

- 部署防火墙和入侵检测系统(IDS)
- 配置流量限制和速率控制
- 启用SYN Cookie防护

### 5.2 应用层防护

- 实施API速率限制
- 配置连接数限制
- 启用验证码机制

### 5.3 设备层防护

- 定期更新固件
- 禁用不必要的服务
- 配置强认证机制

## 6. 响应流程

1. **检测**: 自动化监控系统发现异常
2. **确认**: 安全人员确认攻击类型
3. **隔离**: 隔离受影响设备或网络段
4. **缓解**: 启用防护措施，过滤恶意流量
5. **恢复**: 恢复正常服务
6. **复盘**: 分析攻击来源，完善防护策略
