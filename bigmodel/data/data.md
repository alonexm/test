# IoT 设备监控数据集

## 数据概述

本数据集包含 **10,001 条** IoT 设备监控记录，用于异常检测分析。

## 字段说明

| 字段名 | 类型 | 描述 |
|--------|------|------|
| timestamp | datetime | 记录时间戳 |
| device_id | string | 设备唯一标识 |
| device_type | string | 设备类型 |
| cpu_usage | float | CPU 使用率 (%) |
| memory_usage | float | 内存使用率 (%) |
| network_in_kb | int | 网络输入流量 (KB) |
| network_out_kb | int | 网络输出流量 (KB) |
| packet_rate | int | 数据包速率 |
| avg_response_time_ms | float | 平均响应时间 (ms) |
| service_access_count | int | 服务访问次数 |
| failed_auth_attempts | int | 失败认证尝试次数 |
| is_encrypted | int | 是否加密 (0/1) |
| geo_location_variation | float | 地理位置变化 |
| label | string | 标签分类 |

## 设备类型

- **thermostat** - 恒温器
- **smart** (smart_light) - 智能灯
- **sensor** - 传感器
- **camera** - 摄像头

## 标签分类

| 标签 | 描述 |
|------|------|
| Normal | 正常行为 |
| Anomaly_DoS | DoS 攻击异常 |
| Anomaly_Injection | 注入攻击异常 |

## 示例数据

| timestamp | device_id | device_type | cpu_usage | memory_usage | network_in_kb | network_out_kb | packet_rate | avg_response_time_ms | service_access_count | failed_auth_attempts | is_encrypted | geo_location_variation | label |
|-----------|-----------|-------------|-----------|--------------|---------------|----------------|-------------|---------------------|---------------------|---------------------|--------------|----------------------|-------|
| 2025-06-20 12:51:55 | thermostat_38 | thermostat | 66.74 | 75.54 | 77 | 849 | 372 | 419.92 | 2 | 7 | 0 | 18.19 | Normal |
| 2025-06-20 12:51:56 | smart_light_37 | smart | 19.92 | 16.7 | 526 | 1492 | 635 | 32.69 | 3 | 3 | 1 | 2.98 | Normal |
| 2025-06-20 12:51:57 | sensor_1 | sensor | 10.08 | 48.62 | 577 | 923 | 220 | 418.91 | 4 | 10 | 0 | 9.66 | Normal |
| 2025-06-20 12:51:58 | sensor_9 | sensor | 68.6 | 22.46 | 400 | 240 | 769 | 66.81 | 5 | 6 | 1 | 15.0 | Anomaly_DoS |
| 2025-06-20 12:51:59 | smart_light_31 | smart | 50.62 | 48.15 | 104 | 1176 | 605 | 340.41 | 7 | 1 | 1 | 11.21 | Normal |
| 2025-06-20 12:52:00 | smart_light_46 | smart | 50.69 | 59.74 | 1351 | 961 | 789 | 250.53 | 6 | 7 | 1 | 3.6 | Normal |
| 2025-06-20 12:52:01 | smart_light_12 | smart | 49.08 | 21.17 | 705 | 106 | 578 | 157.63 | 8 | 9 | 1 | 7.53 | Normal |
| 2025-06-20 12:52:02 | camera_26 | camera | 83.42 | 45.47 | 1274 | 452 | 454 | 324.16 | 3 | 6 | 0 | 13.15 | Normal |
| 2025-06-20 12:52:03 | sensor_32 | sensor | 33.09 | 46.32 | 44 | 126 | 230 | 407.12 | 6 | 4 | 1 | 17.87 | Anomaly_DoS |
| 2025-06-20 12:52:04 | thermostat_5 | thermostat | 82.38 | 38.1 | 557 | 1255 | 429 | 431.46 | 5 | 6 | 1 | 8.49 | Normal |

## 数据时间范围

- **开始时间**: 2025-06-20 12:51:55
- **数据频率**: 约每秒一条记录

## 用途

该数据集可用于：
- IoT 设备异常行为检测
- DoS 攻击识别
- 注入攻击检测
- 设备性能监控分析
