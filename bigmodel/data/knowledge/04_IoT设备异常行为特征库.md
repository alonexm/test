# IoT 设备异常行为特征库

## 概述

本文档建立了工业互联网常见设备类型的正常行为基线和异常特征库，用于支持异常检测系统的规则配置和机器学习模型训练。

## 设备类型分类

### 1. 恒温器（Thermostat）

#### 正常行为基线

| 指标 | 最小值 | 最大值 | 平均值 | 标准差 |
|------|--------|--------|--------|--------|
| cpu_usage | 10% | 50% | 30% | 10% |
| memory_usage | 20% | 60% | 40% | 12% |
| network_in_kb | 10 | 200 | 80 | 40 |
| network_out_kb | 50 | 400 | 150 | 60 |
| packet_rate | 50 | 300 | 150 | 50 |
| avg_response_time_ms | 50 | 300 | 150 | 50 |

#### 异常特征

| 异常类型 | 特征描述 |
|----------|----------|
| DoS 攻击 | cpu_usage > 70%, packet_rate > 600 |
| 固件异常 | memory_usage 持续 > 80% |
| 通信劫持 | is_encrypted 突然变为 0 |
| 暴力破解 | failed_auth_attempts > 5 |

### 2. 智能灯（Smart Light）

#### 正常行为基线

| 指标 | 最小值 | 最大值 | 平均值 | 标准差 |
|------|--------|--------|--------|--------|
| cpu_usage | 5% | 40% | 20% | 8% |
| memory_usage | 15% | 50% | 30% | 10% |
| network_in_kb | 5 | 150 | 50 | 30 |
| network_out_kb | 10 | 200 | 60 | 35 |
| packet_rate | 30 | 250 | 100 | 40 |
| avg_response_time_ms | 20 | 200 | 80 | 40 |

#### 异常特征

| 异常类型 | 特征描述 |
|----------|----------|
| 僵尸网络感染 | 非工作时间 network_out_kb 异常升高 |
| 命令注入 | service_access_count 突增 |
| 资源耗尽 | cpu_usage > 60% 持续 5 分钟以上 |

### 3. 传感器（Sensor）

#### 正常行为基线

| 指标 | 最小值 | 最大值 | 平均值 | 标准差 |
|------|--------|--------|--------|--------|
| cpu_usage | 5% | 35% | 15% | 6% |
| memory_usage | 10% | 40% | 25% | 8% |
| network_in_kb | 5 | 100 | 30 | 20 |
| network_out_kb | 20 | 300 | 100 | 50 |
| packet_rate | 20 | 200 | 80 | 35 |
| avg_response_time_ms | 10 | 150 | 50 | 30 |

#### 异常特征

| 异常类型 | 特征描述 |
|----------|----------|
| 数据篡改 | 传感数据突变但物理环境无变化 |
| DoS 攻击 | packet_rate > 500 |
| 重放攻击 | 相同数据包重复出现 |

### 4. 摄像头（Camera）

#### 正常行为基线

| 指标 | 最小值 | 最大值 | 平均值 | 标准差 |
|------|--------|--------|--------|--------|
| cpu_usage | 30% | 70% | 50% | 12% |
| memory_usage | 40% | 75% | 55% | 10% |
| network_in_kb | 50 | 500 | 200 | 80 |
| network_out_kb | 200 | 1500 | 600 | 200 |
| packet_rate | 100 | 600 | 300 | 100 |
| avg_response_time_ms | 50 | 400 | 200 | 80 |

#### 异常特征

| 异常类型 | 特征描述 |
|----------|----------|
| 视频劫持 | is_encrypted = 0 且 network_out_kb 异常升高 |
| 未授权访问 | 非白名单 IP 的 service_access_count 增加 |
| 带宽滥用 | network_out_kb > 1800 持续超过 1 分钟 |

## 综合异常评分模型

### 评分公式

```python
def calculate_anomaly_score(record, baseline):
    """
    计算设备异常评分
    返回: 0-100 分，越高越异常
    """
    score = 0
    weights = {
        'cpu_usage': 15,
        'memory_usage': 15,
        'network_in_kb': 10,
        'network_out_kb': 10,
        'packet_rate': 20,
        'avg_response_time_ms': 10,
        'failed_auth_attempts': 15,
        'is_encrypted': 5
    }
    
    for metric, weight in weights.items():
        if metric in record and metric in baseline:
            deviation = abs(record[metric] - baseline[metric]['mean'])
            std = baseline[metric]['std']
            if std > 0:
                z_score = deviation / std
                metric_score = min(z_score / 3 * weight, weight)
                score += metric_score
    
    # is_encrypted 特殊处理
    if record.get('is_encrypted') == 0:
        score += weights['is_encrypted']
    
    return min(score, 100)
```

### 评分等级

| 分数范围 | 风险等级 | 建议操作 |
|----------|----------|----------|
| 0-20 | 正常 | 常规监控 |
| 21-40 | 低风险 | 增加监控频率 |
| 41-60 | 中风险 | 人工审查 |
| 61-80 | 高风险 | 立即告警 |
| 81-100 | 严重 | 自动隔离 |

## 行为序列异常检测

### 时序异常模式

1. **突变模式**: 指标在短时间内大幅变化
2. **渐变模式**: 指标缓慢但持续偏离基线
3. **周期异常**: 正常周期模式被打破
4. **关联异常**: 多个指标同时异常

### 检测窗口配置

| 设备类型 | 检测窗口 | 采样间隔 | 告警阈值 |
|----------|----------|----------|----------|
| thermostat | 5 分钟 | 30 秒 | 连续 3 次异常 |
| smart_light | 3 分钟 | 20 秒 | 连续 2 次异常 |
| sensor | 2 分钟 | 10 秒 | 连续 3 次异常 |
| camera | 5 分钟 | 30 秒 | 连续 2 次异常 |
