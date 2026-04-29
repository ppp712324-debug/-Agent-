from __future__ import annotations

import argparse
import json
import re
import textwrap
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Tuple


# =========================
# Data models
# =========================

@dataclass
class ProjectInput:
    project_name: str
    scenario: str
    target_users: List[str]
    pain_points: List[str]
    requirements: List[str]
    current_status: str
    error_logs: List[str] = field(default_factory=list)
    constraints: List[str] = field(default_factory=list)
    expected_metrics: Dict[str, str] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ProjectInput":
        required = [
            "project_name",
            "scenario",
            "target_users",
            "pain_points",
            "requirements",
            "current_status",
        ]
        missing = [k for k in required if k not in data]
        if missing:
            raise ValueError(f"缺少必要字段: {', '.join(missing)}")
        return cls(
            project_name=str(data["project_name"]),
            scenario=str(data["scenario"]),
            target_users=list(data["target_users"]),
            pain_points=list(data["pain_points"]),
            requirements=list(data["requirements"]),
            current_status=str(data["current_status"]),
            error_logs=list(data.get("error_logs", [])),
            constraints=list(data.get("constraints", [])),
            expected_metrics=dict(data.get("expected_metrics", {})),
        )


@dataclass
class PlanResult:
    core_problem: str
    module_split: List[str]
    workflow: List[str]
    milestones: List[str]
    success_metrics: Dict[str, str]
    planner_summary: str


@dataclass
class DebugItem:
    symptom: str
    possible_cause: str
    fix: str
    verify: str


@dataclass
class DebugResult:
    items: List[DebugItem]
    optimization_suggestions: List[str]
    debug_summary: str


@dataclass
class MaterialResult:
    form_answer: str
    business_plan: str
    ppt_outline: str
    defense_script: str
    material_summary: str


@dataclass
class ReviewResult:
    issues_found: List[str]
    polished_form_answer: str
    final_checklist: List[str]
    review_summary: str


@dataclass
class RunResult:
    project_input: Dict[str, Any]
    plan: Dict[str, Any]
    debug: Dict[str, Any]
    materials: Dict[str, Any]
    review: Dict[str, Any]
    memory: List[Dict[str, str]]


# =========================
# Utility helpers
# =========================


def bulletize(items: List[str], prefix: str = "- ") -> str:
    return "\n".join(f"{prefix}{item}" for item in items)


class MemoryBus:
    def __init__(self) -> None:
        self.logs: List[Dict[str, str]] = []

    def add(self, agent: str, content: str) -> None:
        self.logs.append({"agent": agent, "content": content.strip()})

    def export(self) -> List[Dict[str, str]]:
        return self.logs


# =========================
# Agent definitions
# =========================


class RequirementPlannerAgent:
    name = "RequirementPlannerAgent"

    def run(self, data: ProjectInput, memory: MemoryBus) -> PlanResult:
        modules = self._infer_modules(data)
        workflow = [
            "输入比赛要求、场景需求和当前开发状态",
            "拆解为硬件控制、平台接入、巡逻策略、告警展示、材料输出五类任务",
            "按优先级先完成设备接入与基础运动控制，再联调巡逻与告警逻辑",
            "将调试记录沉淀为答辩亮点与项目材料",
            "输出表单填写内容、商业计划书摘要、PPT 大纲与答辩稿",
        ]
        milestones = [
            "完成需求拆解与模块划分",
            "完成 OpenHarmony 小车底盘控制与基础循迹",
            "完成 MQTT / IoTDA 平台接入与数据上报",
            "完成异常告警、巡逻展示与演示脚本",
            "完成计划书、PPT、答辩稿的统一输出与审查",
        ]
        metrics = self._infer_metrics(data)
        core_problem = (
            f"{data.project_name} 需要同时解决 {', '.join(data.pain_points[:3])} 等问题，"
            "但学生项目通常面临开发时间紧、调试成本高、文档交付压力大的挑战。"
        )
        planner_summary = (
            "已形成从需求拆解、功能开发、调试优化到材料生成的闭环方案，"
            "后续各 Agent 将围绕该方案协同执行。"
        )
        result = PlanResult(
            core_problem=core_problem,
            module_split=modules,
            workflow=workflow,
            milestones=milestones,
            success_metrics=metrics,
            planner_summary=planner_summary,
        )
        memory.add(self.name, planner_summary)
        return result

    def _infer_modules(self, data: ProjectInput) -> List[str]:
        modules = [
            "需求分析与任务拆解模块",
            "运动控制与巡逻路径模块",
            "MQTT / IoTDA 接入模块",
            "告警与状态展示模块",
            "商业计划书 / PPT / 答辩稿生成模块",
            "评审优化与一致性检查模块",
        ]
        text = " ".join(data.requirements + data.pain_points + data.constraints + data.error_logs)
        if any(k in text.lower() for k in ["camera", "视频", "图像", "识别"]):
            modules.insert(3, "视觉识别与多模态感知模块")
        return modules

    def _infer_metrics(self, data: ProjectInput) -> Dict[str, str]:
        defaults = {
            "方案整理耗时": "缩短约 60%",
            "调试排错效率": "提升约 50%",
            "材料产出效率": "提升约 70%",
            "术语与逻辑一致性": "明显提升",
        }
        defaults.update(data.expected_metrics)
        return defaults


class DebugOptimizationAgent:
    name = "DebugOptimizationAgent"

    def run(self, data: ProjectInput, plan: PlanResult, memory: MemoryBus) -> DebugResult:
        items: List[DebugItem] = []
        if data.error_logs:
            for log in data.error_logs:
                items.extend(self._analyze_log(log))
        else:
            items = self._default_debug_items(data)

        suggestions = [
            "把硬件控制、云平台接入、业务逻辑三部分拆成独立函数，降低联调时的耦合度。",
            "为每一次参数修改记录“现象—原因—改动—验证结果”，便于复盘和答辩展示。",
            "对 MQTT 鉴权参数、topic、设备 ID、密钥单独做配置文件，避免硬编码出错。",
            "为循迹逻辑增加阈值打印和状态灯提示，方便现场定位红外传感器触发状态。",
        ]
        debug_summary = "已完成问题识别、原因分析、修复建议和验证路径设计，可直接作为“调试优化 Agent”成果展示。"
        result = DebugResult(
            items=items,
            optimization_suggestions=suggestions,
            debug_summary=debug_summary,
        )
        memory.add(self.name, debug_summary)
        return result

    def _analyze_log(self, log: str) -> List[DebugItem]:
        lower = log.lower()
        findings: List[DebugItem] = []

        if any(k in lower for k in ["mqtt", "clientid", "password", "鉴权", "topic"]):
            findings.append(
                DebugItem(
                    symptom=log,
                    possible_cause="MQTT 鉴权参数、ClientID 拼接格式、topic 路径或设备密钥填写错误。",
                    fix="逐项核对设备 ID、设备密钥、ClientID、用户名、topic；将连接参数单独抽到配置文件并打印连接前参数。",
                    verify="使用 MQTT 测试工具先独立验证连接与消息收发，再接回小车程序。",
                )
            )

        if any(k in lower for k in ["循迹", "trace", "红外", "轮子依旧前进", "不会循迹"]):
            findings.append(
                DebugItem(
                    symptom=log,
                    possible_cause="红外传感器状态读取到了，但控制逻辑中未根据状态切换电机动作；或左右电机控制引脚映射错误。",
                    fix="打印左右传感器值与电机执行分支；检查 GPIO 映射、L9110S 接线、左右轮前进/停止/转向逻辑是否对应。",
                    verify="分别用黑线、白底、手遮挡测试左右传感器，并观察日志是否进入左转/右转/停止分支。",
                )
            )

        if any(k in lower for k in ["iotda", "设备影子", "属性", "上报失败", "连接失败"]):
            findings.append(
                DebugItem(
                    symptom=log,
                    possible_cause="物模型定义与上报字段不一致，或设备未正确绑定到产品、实例地址填写错误。",
                    fix="检查产品、设备、物模型字段名与 payload 是否一致；确认接入地址、端口、实例区域与文档配置完全匹配。",
                    verify="先用平台测试工具确认属性上报成功，再在代码中逐步恢复完整 payload。",
                )
            )

        if not findings:
            findings.append(
                DebugItem(
                    symptom=log,
                    possible_cause="当前日志未命中预设规则，可能是时序问题、串口输出不足或外设接线异常。",
                    fix="补充更细的阶段性日志，并将硬件连接、供电、电机驱动和传感器阈值逐一排查。",
                    verify="将问题最小化：仅保留一个功能模块运行，逐步恢复其他模块观察异常复现点。",
                )
            )
        return findings

    def _default_debug_items(self, data: ProjectInput) -> List[DebugItem]:
        return [
            DebugItem(
                symptom="项目初期通常存在功能联调困难、问题定位耗时长。",
                possible_cause="硬件控制、平台接入与业务逻辑未分层，修改一个模块会影响整体联调。",
                fix="采用模块化设计，把运动控制、云接入、材料输出分离，逐模块验证。",
                verify="分别执行底盘控制测试、平台消息测试、材料生成测试，确认每层可独立运行。",
            )
        ]


class MaterialGenerationAgent:
    name = "MaterialGenerationAgent"

    def run(self, data: ProjectInput, plan: PlanResult, debug: DebugResult, memory: MemoryBus) -> MaterialResult:
        form_answer = self._build_form_answer(data, plan, debug)
        business_plan = self._build_business_plan(data, plan, debug)
        ppt_outline = self._build_ppt_outline(data, plan, debug)
        defense_script = self._build_defense_script(data, plan, debug)
        material_summary = "已生成表单填写内容、商业计划书摘要、PPT 大纲和答辩稿，可直接继续润色或拆分为正式文档。"
        result = MaterialResult(
            form_answer=form_answer,
            business_plan=business_plan,
            ppt_outline=ppt_outline,
            defense_script=defense_script,
            material_summary=material_summary,
        )
        memory.add(self.name, material_summary)
        return result

    def _build_form_answer(self, data: ProjectInput, plan: PlanResult, debug: DebugResult) -> str:
        metrics = "；".join([f"{k}{v}" for k, v in plan.success_metrics.items()])
        debug_chain = "问题识别—原因推理—修复建议—测试验证"
        return textwrap.dedent(
            f"""
            我围绕“{data.project_name}”项目搭建了一套轻量级多 Agent 协同工作流，重点解决 {"、".join(data.pain_points[:3])} 等问题。整个系统由需求分析 Agent、调试优化 Agent、材料生成 Agent 和评审优化 Agent 组成：首先，需求分析 Agent 根据比赛要求、应用场景和当前开发状态，将任务拆解为 {"、".join(plan.module_split[:5])} 等模块，并给出优先级和阶段目标；其次，调试优化 Agent 针对 MQTT / IoTDA 接入、循迹控制、参数配置和日志异常等问题，按照“{debug_chain}”的长链路方式持续迭代，降低了嵌入式与物联网联调成本；然后，材料生成 Agent 基于开发过程自动输出表单内容、商业计划书、PPT 大纲和答辩稿，并统一项目术语、技术路线和场景价值；最后，评审优化 Agent 从评委视角检查逻辑完整性、创新点表达和成果量化情况，避免材料前后不一致。通过该流程，我将 {metrics}，实现了从项目构思、开发调试到参赛交付的完整闭环。
            """
        ).strip()

    def _build_business_plan(self, data: ProjectInput, plan: PlanResult, debug: DebugResult) -> str:
        return textwrap.dedent(
            f"""
            # {data.project_name} 商业计划书摘要

            ## 1. 项目概述
            {data.project_name} 面向 {data.scenario} 场景，服务对象包括：{"、".join(data.target_users)}。项目目标是通过智能巡逻、状态上报与异常提醒，提升场景管理效率与安全保障能力。

            ## 2. 核心痛点
            {bulletize(data.pain_points)}

            ## 3. 解决方案
            项目采用多 Agent 协同闭环：
            {bulletize(plan.module_split)}

            ## 4. 调试优化机制
            {bulletize([f"{i+1}. {item.possible_cause} 修复：{item.fix}" for i, item in enumerate(debug.items[:4])])}

            ## 5. 创新点
            - 把学生项目中分散的“开发、调试、材料整理”整合为一个统一闭环。
            - 将调试过程沉淀为可复用的知识链路，方便复盘和答辩展示。
            - 材料输出与技术开发共享同一套项目信息源，降低前后不一致风险。

            ## 6. 预期成果
            {bulletize([f"{k}：{v}" for k, v in plan.success_metrics.items()])}
            """
        ).strip()

    def _build_ppt_outline(self, data: ProjectInput, plan: PlanResult, debug: DebugResult) -> str:
        pages = [
            f"1. 封面：{data.project_name}",
            "2. 场景痛点：为什么需要智能巡逻机器人",
            "3. 产品定位与目标用户",
            "4. 系统总体架构：多 Agent + 小车 + 云平台",
            "5. 核心功能：巡逻、上报、告警、展示",
            "6. 调试优化流程：问题识别—原因分析—修复—验证",
            "7. 多 Agent 协同流程闭环",
            "8. 商业价值与应用前景",
            "9. 成果展示与效率提升数据",
            "10. 总结与答辩致谢",
        ]
        return "# PPT 大纲\n\n" + bulletize(pages)

    def _build_defense_script(self, data: ProjectInput, plan: PlanResult, debug: DebugResult) -> str:
        return textwrap.dedent(
            f"""
            各位评委老师大家好，我汇报的项目是《{data.project_name}》。

            本项目主要面向 {data.scenario} 场景，针对 {"、".join(data.pain_points[:3])} 等问题，设计了一套集巡逻执行、云端接入与材料交付于一体的智能化方案。

            在项目实施过程中，我们没有把 AI 仅仅用于写文档，而是搭建了一个多 Agent 协同闭环。首先，需求分析 Agent 负责拆解比赛要求和产品功能；其次，调试优化 Agent 专门处理 MQTT、IoTDA、循迹控制和日志异常等问题；然后，材料生成 Agent 自动输出商业计划书、PPT 与答辩稿；最后，评审优化 Agent 从评委视角检查逻辑、创新点和结果量化表达。

            这种方式的核心价值在于把原本分散的开发、调试和展示工作连接起来，使项目形成真正的闭环。通过这套流程，我们在方案整理、调试排错和材料产出方面都获得了明显提升，也让项目表达更加完整统一。

            我的汇报结束，谢谢各位老师。
            """
        ).strip()


class ReviewOptimizationAgent:
    name = "ReviewOptimizationAgent"

    def run(self, data: ProjectInput, plan: PlanResult, materials: MaterialResult, memory: MemoryBus) -> ReviewResult:
        issues = [
            "表单内容不要夸大为企业级大规模落地，学生项目应强调‘轻量级工作流’和‘辅助完成’。",
            "量化结果要尽量用相对提升，如‘缩短约 60%’，避免写无法证明的绝对数据。",
            "PPT、计划书和答辩稿中的项目名称、技术路线、场景描述要完全一致。",
            "答辩时要强调 Agent 不是只会写材料，而是参与了需求拆解、调试优化和交付闭环。",
        ]
        polished = self._polish_form_answer(materials.form_answer)
        checklist = [
            "检查项目名称是否全文统一",
            "检查功能模块与代码实现是否对应",
            "检查 MQTT / IoTDA 参数截图与演示流程是否准备齐全",
            "检查 PPT 页面是否包含场景、架构、功能、调试、成果五部分",
            "检查答辩稿时长是否控制在 3~5 分钟",
        ]
        review_summary = "已完成从评委视角的材料审查与措辞优化，最终版本更适合作为参赛表单与答辩表达。"
        result = ReviewResult(
            issues_found=issues,
            polished_form_answer=polished,
            final_checklist=checklist,
            review_summary=review_summary,
        )
        memory.add(self.name, review_summary)
        return result

    def _polish_form_answer(self, text: str) -> str:
        polished = text
        polished = re.sub(r"重点解决", "主要解决", polished)
        polished = re.sub(r"最后", "最后在交付阶段", polished)
        polished = re.sub(r"完整闭环", "开发—调试—材料生成的完整闭环", polished)
        return polished


# =========================
# Orchestrator
# =========================


class MultiAgentWorkflow:
    def __init__(self) -> None:
        self.planner = RequirementPlannerAgent()
        self.debugger = DebugOptimizationAgent()
        self.materials = MaterialGenerationAgent()
        self.reviewer = ReviewOptimizationAgent()

    def run(self, project_input: ProjectInput) -> RunResult:
        memory = MemoryBus()
        plan = self.planner.run(project_input, memory)
        debug = self.debugger.run(project_input, plan, memory)
        materials = self.materials.run(project_input, plan, debug, memory)
        review = self.reviewer.run(project_input, plan, materials, memory)
        return RunResult(
            project_input=asdict(project_input),
            plan=asdict(plan),
            debug={
                "items": [asdict(item) for item in debug.items],
                "optimization_suggestions": debug.optimization_suggestions,
                "debug_summary": debug.debug_summary,
            },
            materials=asdict(materials),
            review=asdict(review),
            memory=memory.export(),
        )


# =========================
# File writers
# =========================


def save_run_result(run_result: RunResult, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)

    (output_dir / "run_result.json").write_text(
        json.dumps(asdict(run_result), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    materials = run_result.materials
    review = run_result.review
    debug = run_result.debug

    (output_dir / "04_form_answer.txt").write_text(
        review["polished_form_answer"], encoding="utf-8"
    )
    (output_dir / "business_plan.md").write_text(
        materials["business_plan"], encoding="utf-8"
    )
    (output_dir / "ppt_outline.md").write_text(
        materials["ppt_outline"], encoding="utf-8"
    )
    (output_dir / "defense_script.md").write_text(
        materials["defense_script"], encoding="utf-8"
    )

    debug_md = ["# 调试优化报告", ""]
    for idx, item in enumerate(debug["items"], start=1):
        debug_md.extend(
            [
                f"## 问题 {idx}",
                f"- 现象：{item['symptom']}",
                f"- 可能原因：{item['possible_cause']}",
                f"- 修复建议：{item['fix']}",
                f"- 验证方式：{item['verify']}",
                "",
            ]
        )
    debug_md.append("## 通用优化建议")
    debug_md.append(bulletize(debug["optimization_suggestions"]))
    (output_dir / "debug_report.md").write_text("\n".join(debug_md), encoding="utf-8")

    review_md = ["# 评审优化报告", "## 发现的问题", bulletize(review["issues_found"]), "", "## 最终检查清单", bulletize(review["final_checklist"])]
    (output_dir / "review_report.md").write_text("\n".join(review_md), encoding="utf-8")


# =========================
# CLI
# =========================


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="多 Agent 协同 + 调试优化 + 材料生成演示程序")
    parser.add_argument("--input", required=True, help="输入 JSON 文件路径")
    parser.add_argument("--output", default="outputs", help="输出目录")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    input_path = Path(args.input)
    output_dir = Path(args.output)

    if not input_path.exists():
        raise FileNotFoundError(f"输入文件不存在: {input_path}")

    data = json.loads(input_path.read_text(encoding="utf-8"))
    project_input = ProjectInput.from_dict(data)

    workflow = MultiAgentWorkflow()
    result = workflow.run(project_input)
    save_run_result(result, output_dir)

    print("运行完成。输出文件如下：")
    for path in sorted(output_dir.iterdir()):
        print(f"- {path.name}")


if __name__ == "__main__":
    main()
