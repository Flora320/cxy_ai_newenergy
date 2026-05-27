const API = "";
let stations = [];
let powerChart = null;

// === Init ===
document.addEventListener("DOMContentLoaded", async () => {
    await loadStations();
    initDateDefaults();
    bindEvents();
    loadDeviceStatus();
    loadPowerTrend();
});

async function loadStations() {
    const res = await fetch(`${API}/api/stations`);
    stations = await res.json();
    populateSelect("station-select", stations);
    populateSelect("filter-station", stations, true);
    populateSelect("chat-station", stations, true);
}

function populateSelect(id, data, includeEmpty = false) {
    const sel = document.getElementById(id);
    sel.innerHTML = "";
    if (includeEmpty) {
        const opt = document.createElement("option");
        opt.value = "";
        opt.textContent = "全部电站";
        sel.appendChild(opt);
    }
    data.forEach((s) => {
        const opt = document.createElement("option");
        opt.value = s.id;
        opt.textContent = s.name;
        sel.appendChild(opt);
    });
}

function initDateDefaults() {
    const today = new Date();
    const thirtyDaysAgo = new Date(today);
    thirtyDaysAgo.setDate(today.getDate() - 30);
    document.getElementById("end-date").value = fmt(today);
    document.getElementById("start-date").value = fmt(thirtyDaysAgo);
}

function fmt(d) {
    return d.toISOString().split("T")[0];
}

// === Events ===
function bindEvents() {
    // Nav
    document.querySelectorAll(".nav-link").forEach((link) => {
        link.addEventListener("click", (e) => {
            e.preventDefault();
            const page = link.dataset.page;
            document.querySelectorAll(".nav-link").forEach((l) => l.classList.remove("active"));
            link.classList.add("active");
            document.querySelectorAll(".page").forEach((p) => p.classList.remove("active"));
            document.getElementById(`page-${page}`).classList.add("active");
            if (page === "history") loadReportList();
            if (page === "chat") initChat();
        });
    });

    // Station change -> reload data
    document.getElementById("station-select").addEventListener("change", () => {
        loadDeviceStatus();
        loadPowerTrend();
    });

    // Generate report
    document.getElementById("btn-generate").addEventListener("click", generateReport);

    // Filter reports
    document.getElementById("btn-filter").addEventListener("click", loadReportList);

    // Chat
    document.getElementById("btn-send").addEventListener("click", sendChat);
    document.getElementById("chat-input").addEventListener("keydown", (e) => {
        if (e.key === "Enter") sendChat();
    });
}

// === Device Status ===
async function loadDeviceStatus() {
    const stationId = document.getElementById("station-select").value;
    if (!stationId) return;

    const res = await fetch(`${API}/api/stations/${stationId}/devices/status`);
    const data = await res.json();

    document.getElementById("stat-total").textContent = data.total_devices;
    document.getElementById("stat-normal").textContent = data.normal_devices;
    document.getElementById("stat-fault").textContent = data.fault_devices;
    document.getElementById("stat-maintenance").textContent = data.maintenance_devices;

    const tbody = document.getElementById("device-table-body");
    tbody.innerHTML = data.devices
        .map(
            (d) => `
        <tr>
            <td>${d.name}</td>
            <td>${d.type}</td>
            <td>${d.capacity || "-"}</td>
            <td><span class="status-badge ${d.status}">${d.status}</span></td>
            <td>${d.updated_at || "-"}</td>
        </tr>`
        )
        .join("");
}

// === Power Trend ===
async function loadPowerTrend() {
    const stationId = document.getElementById("station-select").value;
    if (!stationId) return;

    const res = await fetch(`${API}/api/stations/${stationId}/power-trend?days=30`);
    const data = await res.json();

    const labels = data.map((d) => d.date);
    const values = data.map((d) => d.power_kWh);

    if (powerChart) powerChart.destroy();

    const ctx = document.getElementById("power-chart").getContext("2d");
    powerChart = new Chart(ctx, {
        type: "line",
        data: {
            labels,
            datasets: [
                {
                    label: "日发电量 (kWh)",
                    data: values,
                    borderColor: "#1890ff",
                    backgroundColor: "rgba(24,144,255,0.08)",
                    fill: true,
                    tension: 0.3,
                    pointRadius: 3,
                    pointHoverRadius: 6,
                },
            ],
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: true, position: "top" },
                tooltip: {
                    callbacks: {
                        label: (ctx) => `${ctx.parsed.y.toLocaleString()} kWh`,
                    },
                },
            },
            scales: {
                x: {
                    grid: { display: false },
                    ticks: { maxTicksLimit: 10 },
                },
                y: {
                    beginAtZero: true,
                    ticks: {
                        callback: (v) => v.toLocaleString(),
                    },
                },
            },
        },
    });
}

// === Generate Report ===
async function generateReport() {
    const stationId = document.getElementById("station-select").value;
    const reportType = document.getElementById("report-type").value;
    const startDate = document.getElementById("start-date").value;
    const endDate = document.getElementById("end-date").value;

    if (!stationId || !startDate || !endDate) {
        alert("请填写完整信息");
        return;
    }

    document.getElementById("loading").style.display = "flex";
    document.getElementById("report-result-panel").style.display = "none";

    try {
        const res = await fetch(`${API}/api/reports/generate`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                station_id: parseInt(stationId),
                report_type: reportType,
                start_date: startDate,
                end_date: endDate,
            }),
        });

        const data = await res.json();

        if (!res.ok) {
            alert("报告生成失败：" + (data.detail || "未知错误"));
            return;
        }

        document.getElementById("report-content").textContent = data.content;
        document.getElementById("report-result-panel").style.display = "block";
        document.getElementById("report-result-panel").scrollIntoView({ behavior: "smooth" });
    } catch (err) {
        alert("报告生成失败：" + err.message);
    } finally {
        document.getElementById("loading").style.display = "none";
    }
}

// === Report List ===
async function loadReportList() {
    const stationId = document.getElementById("filter-station").value;
    const reportType = document.getElementById("filter-type").value;

    let url = `${API}/api/reports?`;
    if (stationId) url += `station_id=${stationId}&`;
    if (reportType) url += `report_type=${reportType}&`;

    const res = await fetch(url);
    const reports = await res.json();

    const container = document.getElementById("report-list");
    if (reports.length === 0) {
        container.innerHTML = '<p style="color:#999;padding:20px">暂无报告</p>';
        return;
    }

    container.innerHTML = reports
        .map(
            (r) => {
                const stationName = stations.find(s => s.id === r.station_id)?.name || `电站${r.station_id}`;
                return `
        <div class="report-item">
            <div class="report-item-info">
                <h3>${stationName} - ${r.report_type}</h3>
                <p>${r.start_date} 至 ${r.end_date} | 生成时间：${r.created_at || "-"}</p>
            </div>
            <div>
                <button class="btn btn-secondary btn-sm" onclick="previewReport(${r.id})">预览</button>
            </div>
        </div>`;
            }
        )
        .join("");
}

async function previewReport(reportId) {
    const res = await fetch(`${API}/api/reports/${reportId}`);
    const report = await res.json();
    document.getElementById("report-content").textContent = report.content;
    document.getElementById("report-result-panel").style.display = "block";

    // Switch to report page
    document.querySelectorAll(".nav-link").forEach((l) => l.classList.remove("active"));
    document.querySelector('[data-page="report"]').classList.add("active");
    document.querySelectorAll(".page").forEach((p) => p.classList.remove("active"));
    document.getElementById("page-report").classList.add("active");
    document.getElementById("report-result-panel").scrollIntoView({ behavior: "smooth" });
}

// === Chat ===
function initChat() {
    if (document.getElementById("chat-messages").children.length === 0) {
        addChatMsg(
            "ai",
            "您好！我是光伏电站运维智能助手，可以回答关于电站运维的问题。请先选择一个电站（可选），然后输入您的问题。"
        );
    }
}

function addChatMsg(role, text) {
    const div = document.createElement("div");
    div.className = `chat-msg ${role}`;
    div.innerHTML = `<div class="bubble">${escapeHtml(text)}</div>`;
    document.getElementById("chat-messages").appendChild(div);
    div.scrollIntoView({ behavior: "smooth" });
}

function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
}

async function sendChat() {
    const input = document.getElementById("chat-input");
    const question = input.value.trim();
    if (!question) return;

    const stationId = document.getElementById("chat-station").value;
    addChatMsg("user", question);
    input.value = "";

    try {
        const res = await fetch(`${API}/api/chat`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                station_id: stationId ? parseInt(stationId) : null,
                question,
            }),
        });
        const data = await res.json();
        addChatMsg("ai", data.answer);
    } catch (err) {
        addChatMsg("ai", "抱歉，请求失败：" + err.message);
    }
}
