# 多 Agent 协同 + 调试优化 + 材料生成（完整演示版）

这是一个**可直接运行的 Python 演示项目**，用于展示你在比赛表单里可以写的：

- 多 Agent 协同完成项目闭环
- 调试优化 Agent 处理嵌入式 / 物联网接入问题
- 材料生成 Agent 自动产出表单、商业计划书摘要、PPT 大纲、答辩稿
- 评审优化 Agent 从评委视角检查表述

## 1. 运行环境
- Python 3.10+
- 无第三方依赖，开箱即用

## 2. 运行方式
```bash
python multi_agent_demo.py --input sample_input.json --output outputs
```

## 3. 输出文件
运行后会在 `outputs/` 目录生成：

- `04_form_answer.txt`：可直接粘贴到表单第 04 题
- `business_plan.md`：商业计划书摘要
- `ppt_outline.md`：PPT 大纲
- `defense_script.md`：答辩稿
- `debug_report.md`：调试优化报告
- `review_report.md`：评审优化建议
- `run_result.json`：完整结构化结果

## 4. 你怎么改成自己的项目
主要改 `sample_input.json` 里的内容：

- `project_name`
- `scenario`
- `pain_points`
- `requirements`
- `error_logs`
- `expected_metrics`

## 5. 适合你的使用方式
你现在做的是校园/社区安全巡逻机器人，建议你：

1. 先按默认输入跑一次，看看输出风格
2. 把自己的真实报错和真实开发进度替换进去
3. 用生成的 `04_form_answer.txt` 填表
4. 用 `ppt_outline.md` 和 `defense_script.md` 继续扩展比赛材料

## 6. 注意
这套代码是**可运行的工作流演示版**，核心优势是：

- 结构清晰
- 逻辑完整
- 便于你在比赛里展示“我不是只用 AI 写文档，而是用 AI 串起开发、调试、交付全流程”
