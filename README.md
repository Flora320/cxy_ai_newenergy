# 光伏电站运维智能报告系统

基于 AI 的光伏电站运维智能报告生成系统，通过小米 MiMo 大模型实现数据自动分析与报告生成。

## 技术栈

- **后端**: Python 3.10+ / FastAPI / LangChain
- **前端**: HTML + CSS + JavaScript + Chart.js
- **数据库**: SQLite
- **AI 模型**: 小米 MiMo (兼容 Anthropic 协议)

## 快速开始

### 1. 环境配置

复制环境变量模板并填入 API Key：

```bash
cp .env.example .env
```

编辑 `.env` 文件，填入你的小米 MiMo API Key：

```
ANTHROPIC_BASE_URL=https://api.xiaomimimo.com/anthropic
ANTHROPIC_AUTH_TOKEN=your_mimo_api_key_here
ANTHROPIC_MODEL=mimo-v2.5-pro
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 初始化测试数据

```bash
python init_data.py
```

### 4. 启动服务

```bash
python main.py
```

服务启动后访问：
- 前端页面: http://localhost:8000
- API 文档: http://localhost:8000/docs

## 功能模块

### 报告生成
- 支持日报、周报、月报三种类型
- AI 自动分析设备状态和发电量数据
- 生成包含设备概览、故障分析、发电量趋势、运维建议的结构化报告

### 设备监控
- 设备状态概览卡片（总数/正常/故障/维护中）
- 设备状态列表，状态用颜色区分

### 发电量趋势
- 近 30 天发电量折线图
- 支持按电站查看

### 智能问答
- 基于 AI 的运维问答助手
- 可选择电站上下文，结合历史报告回答问题

## API 接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/stations` | 电站列表 |
| GET | `/api/stations/{id}` | 电站详情 |
| GET | `/api/stations/{id}/devices` | 设备列表 |
| GET | `/api/stations/{id}/devices/status` | 设备状态统计 |
| GET | `/api/stations/{id}/power-trend` | 发电量趋势 |
| POST | `/api/reports/generate` | 生成报告 |
| GET | `/api/reports` | 报告列表 |
| GET | `/api/reports/{id}` | 报告详情 |
| POST | `/api/chat` | 智能问答 |

## 目录结构

```
cxy_ai_newenergy/
├── main.py                 # FastAPI 入口
├── init_data.py            # 数据初始化脚本
├── requirements.txt        # Python 依赖
├── .env.example            # 环境变量模板
├── backend/
│   ├── database.py         # 数据库连接与初始化
│   ├── models.py           # Pydantic 数据模型
│   ├── routes/
│   │   ├── stations.py     # 电站路由
│   │   ├── devices.py      # 设备路由
│   │   ├── reports.py      # 报告路由
│   │   └── chat.py         # 问答路由
│   └── services/
│       ├── ai_service.py   # LangChain + MiMo 集成
│       └── data_service.py # 数据查询服务
└── frontend/
    ├── index.html          # 主页面
    ├── style.css           # 样式
    └── app.js              # 前端逻辑
```
