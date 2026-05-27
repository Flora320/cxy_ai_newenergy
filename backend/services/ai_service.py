import os
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage


def get_llm():
    return ChatAnthropic(
        model=os.getenv("ANTHROPIC_MODEL", "mimo-v2.5-pro"),
        anthropic_api_key=os.getenv("ANTHROPIC_AUTH_TOKEN", ""),
        base_url=os.getenv("ANTHROPIC_BASE_URL", "https://api.xiaomimimo.com/anthropic"),
        max_tokens=4096,
    )


def generate_report(station_name: str, report_type: str, start_date: str, end_date: str,
                     devices: list[dict], power_data: list[dict]) -> str:
    device_lines = []
    for d in devices:
        device_lines.append(f"- {d['name']}（{d['type']}，容量：{d['capacity']}，状态：{d['status']}）")

    power_lines = []
    for p in power_data:
        power_lines.append(f"  {p['date']}: {p['power_kWh']:.1f} kWh")

    prompt = f"""你是一位专业的光伏电站运维工程师，请根据以下数据生成一份{report_type}。

## 电站信息
电站名称：{station_name}
报告周期：{start_date} 至 {end_date}

## 设备状态
总设备数：{len(devices)}
正常运行：{sum(1 for d in devices if d['status'] == '正常')}
故障设备：{sum(1 for d in devices if d['status'] == '故障')}
维护中：{sum(1 for d in devices if d['status'] == '维护中')}

设备明细：
{chr(10).join(device_lines) if device_lines else '暂无设备数据'}

## 发电量数据
{chr(10).join(power_lines) if power_lines else '暂无发电量数据'}

## 报告要求
请生成结构化的运维报告，包含以下章节：
1. 【报告概览】简要总结本报告周期的整体情况
2. 【设备运行状态】分析设备运行情况，重点关注故障和维护设备
3. 【发电量分析】分析发电量趋势，计算总发电量、日均发电量，评估发电效率
4. 【问题与风险】列出当前存在的问题和潜在风险
5. 【运维建议】给出具体的运维建议和改进措施

请用专业但易懂的语言撰写，适合电站管理人员阅读。"""

    llm = get_llm()
    messages = [
        SystemMessage(content="你是一位专业的光伏电站运维分析专家，擅长生成运维报告。"),
        HumanMessage(content=prompt),
    ]
    response = llm.invoke(messages)
    # response.content may be a string or a list of content blocks
    if isinstance(response.content, list):
        return "".join(
            block.get("text", "") if isinstance(block, dict) else str(block)
            for block in response.content
        )
    return response.content


def chat_with_ai(question: str, station_name: str | None = None,
                  recent_reports: list[str] | None = None) -> str:
    context_parts = []
    if station_name:
        context_parts.append(f"当前电站：{station_name}")
    if recent_reports:
        context_parts.append("以下是近期的运维报告摘要：")
        for i, r in enumerate(recent_reports[:3], 1):
            context_parts.append(f"报告{i}（截取前500字）：{r[:500]}")

    context = "\n".join(context_parts) if context_parts else "暂无电站上下文信息。"

    llm = get_llm()
    messages = [
        SystemMessage(content=f"你是一位专业的光伏电站运维助手，可以回答关于光伏电站运维的问题。\n\n当前上下文：\n{context}"),
        HumanMessage(content=question),
    ]
    response = llm.invoke(messages)
    if isinstance(response.content, list):
        return "".join(
            block.get("text", "") if isinstance(block, dict) else str(block)
            for block in response.content
        )
    return response.content
