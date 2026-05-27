"""数据初始化脚本 - 插入测试电站、设备和发电量数据"""
import random
import sys
import os
from datetime import date, timedelta

sys.path.insert(0, os.path.dirname(__file__))

from backend.database import get_db, init_db


def insert_test_data():
    init_db()
    conn = get_db()
    cursor = conn.cursor()

    # 清空旧数据
    cursor.execute("DELETE FROM power_generation_records")
    cursor.execute("DELETE FROM reports")
    cursor.execute("DELETE FROM devices")
    cursor.execute("DELETE FROM power_stations")

    # 插入电站
    stations = [
        ("阳光光伏电站", "北京市朝阳区新能源产业园", 5000),
        ("蓝天光伏电站", "上海市浦东新区光伏基地", 8000),
        ("绿能光伏电站", "深圳市南山区科技园", 3000),
    ]
    cursor.executemany(
        "INSERT INTO power_stations (name, address, capacity_kW) VALUES (?, ?, ?)", stations
    )

    # 插入设备
    devices = [
        # 电站1
        (1, "1号逆变器", "逆变器", "500kW", "正常"),
        (1, "2号逆变器", "逆变器", "500kW", "正常"),
        (1, "3号逆变器", "逆变器", "500kW", "故障"),
        (1, "1号光伏组件组串", "光伏组件", "1000kW", "正常"),
        (1, "2号光伏组件组串", "光伏组件", "1000kW", "正常"),
        (1, "1号变压器", "变压器", "2000kVA", "正常"),
        (1, "1号电表", "电表", "-", "维护中"),
        # 电站2
        (2, "1号逆变器", "逆变器", "800kW", "正常"),
        (2, "2号逆变器", "逆变器", "800kW", "正常"),
        (2, "3号逆变器", "逆变器", "800kW", "正常"),
        (2, "1号光伏组件组串", "光伏组件", "2000kW", "故障"),
        (2, "2号光伏组件组串", "光伏组件", "2000kW", "正常"),
        (2, "1号变压器", "变压器", "3000kVA", "正常"),
        (2, "2号变压器", "变压器", "3000kVA", "正常"),
        # 电站3
        (3, "1号逆变器", "逆变器", "300kW", "正常"),
        (3, "2号逆变器", "逆变器", "300kW", "维护中"),
        (3, "1号光伏组件组串", "光伏组件", "800kW", "正常"),
        (3, "1号变压器", "变压器", "1000kVA", "正常"),
    ]
    cursor.executemany(
        "INSERT INTO devices (station_id, name, type, capacity, status) VALUES (?, ?, ?, ?, ?)",
        devices,
    )

    # 插入发电量数据（近60天）
    today = date.today()
    records = []
    device_capacities = {}
    for d in devices:
        device_id = devices.index(d) + 1
        status = d[4]
        cap_str = d[3]
        try:
            cap = float(cap_str.replace("kW", "").replace("kVA", "").strip())
        except ValueError:
            cap = 100
        device_capacities[device_id] = (cap, status)

    for day_offset in range(60):
        d = today - timedelta(days=day_offset)
        for device_id, (cap, status) in device_capacities.items():
            if status == "故障":
                base = cap * random.uniform(0, 0.1)
            elif status == "维护中":
                base = cap * random.uniform(0, 0.3)
            else:
                # Simulate realistic daily generation (6-8 hours peak sun)
                base = cap * random.uniform(3, 6)
            records.append((device_id, d.isoformat(), round(base, 2)))

    cursor.executemany(
        "INSERT INTO power_generation_records (device_id, date, power_kWh) VALUES (?, ?, ?)",
        records,
    )

    conn.commit()
    conn.close()
    print(f"数据初始化完成：{len(stations)} 个电站，{len(devices)} 台设备，{len(records)} 条发电记录")


if __name__ == "__main__":
    insert_test_data()
