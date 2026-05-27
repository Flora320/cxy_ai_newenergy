from backend.database import get_db


def get_stations() -> list[dict]:
    conn = get_db()
    rows = conn.execute("SELECT * FROM power_stations ORDER BY id").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_station(station_id: int) -> dict | None:
    conn = get_db()
    row = conn.execute("SELECT * FROM power_stations WHERE id = ?", (station_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def get_devices_by_station(station_id: int) -> list[dict]:
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM devices WHERE station_id = ? ORDER BY id", (station_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_device_status_summary(station_id: int) -> dict:
    devices = get_devices_by_station(station_id)
    return {
        "total_devices": len(devices),
        "normal_devices": sum(1 for d in devices if d["status"] == "正常"),
        "fault_devices": sum(1 for d in devices if d["status"] == "故障"),
        "maintenance_devices": sum(1 for d in devices if d["status"] == "维护中"),
        "devices": devices,
    }


def get_power_trend(station_id: int, days: int = 30) -> list[dict]:
    conn = get_db()
    rows = conn.execute("""
        SELECT pgr.date, SUM(pgr.power_kWh) as power_kWh
        FROM power_generation_records pgr
        JOIN devices d ON pgr.device_id = d.id
        WHERE d.station_id = ?
        GROUP BY pgr.date
        ORDER BY pgr.date DESC
        LIMIT ?
    """, (station_id, days)).fetchall()
    conn.close()
    return [dict(r) for r in reversed(rows)]


def save_report(station_id: int, report_type: str, start_date: str,
                end_date: str, content: str) -> int:
    conn = get_db()
    cursor = conn.execute(
        "INSERT INTO reports (station_id, report_type, start_date, end_date, content) VALUES (?, ?, ?, ?, ?)",
        (station_id, report_type, start_date, end_date, content),
    )
    report_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return report_id


def get_report(report_id: int) -> dict | None:
    conn = get_db()
    row = conn.execute("SELECT * FROM reports WHERE id = ?", (report_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def get_reports(station_id: int | None = None, report_type: str | None = None) -> list[dict]:
    conn = get_db()
    query = "SELECT * FROM reports WHERE 1=1"
    params = []
    if station_id:
        query += " AND station_id = ?"
        params.append(station_id)
    if report_type:
        query += " AND report_type = ?"
        params.append(report_type)
    query += " ORDER BY created_at DESC"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]
