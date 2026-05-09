import csv


def csv_to_markdown(csv_path, md_path):
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        rows = list(reader)

    header = rows[0]
    data = rows[1:]

    with open(md_path, "w", encoding="utf-8") as f:
        # 写入标题和概述
        f.write("# IoT 设备监控数据集（完整版）\n\n")
        f.write(f"**总记录数**: {len(data)} 条\n\n")
        f.write("## 字段说明\n\n")
        f.write("| 字段名 | 描述 |\n")
        f.write("|--------|------|\n")
        field_descriptions = {
            "timestamp": "记录时间戳",
            "device_id": "设备唯一标识",
            "device_type": "设备类型 (thermostat/smart/sensor/camera)",
            "cpu_usage": "CPU 使用率 (%)",
            "memory_usage": "内存使用率 (%)",
            "network_in_kb": "网络输入流量 (KB)",
            "network_out_kb": "网络输出流量 (KB)",
            "packet_rate": "数据包速率",
            "avg_response_time_ms": "平均响应时间 (ms)",
            "service_access_count": "服务访问次数",
            "failed_auth_attempts": "失败认证尝试次数",
            "is_encrypted": "是否加密 (0=否, 1=是)",
            "geo_location_variation": "地理位置变化",
            "label": "标签 (Normal/Anomaly_DoS/Anomaly_Injection)",
        }
        for h in header:
            desc = field_descriptions.get(h, h)
            f.write(f"| {h} | {desc} |\n")

        f.write("\n## 完整数据\n\n")

        # 写入表头
        f.write("| " + " | ".join(header) + " |\n")
        f.write("|" + "|".join(["---"] * len(header)) + "|\n")

        # 写入数据行
        for row in data:
            f.write("| " + " | ".join(row) + " |\n")

        print(f"转换完成！共 {len(data)} 条记录已写入 {md_path}")


if __name__ == "__main__":
    import os

    script_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(script_dir, "data.csv")
    md_path = os.path.join(script_dir, "data_full.md")
    csv_to_markdown(csv_path, md_path)
