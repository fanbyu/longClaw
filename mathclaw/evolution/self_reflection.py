"""
Self-reflection engine for HERMES evolution system
HERMES 进化系统的自我反思引擎
"""

import json
from pathlib import Path
from datetime import datetime
from typing import Any
from loguru import logger

from .store import EvolutionStore
from .metrics import SessionQualityMetrics


class SelfReflectionEngine:
    """
    自我反思引擎
    
    负责分析会话质量，识别改进点，生成进化假设
    """
    
    def __init__(self, workspace: Path):
        self.workspace = workspace
        self.store = EvolutionStore(workspace)
        self.sessions_dir = workspace / "sessions"
        
    async def reflect_on_session(self, session_id: str) -> dict[str, Any]:
        """
        对单次会话进行反思
        
        Args:
            session_id: 会话ID
            
        Returns:
            反思结果
        """
        logger.info(f"Starting reflection on session: {session_id}")
        
        # 1. 加载会话数据
        session_data = self._load_session(session_id)
        if not session_data:
            logger.warning(f"Session not found: {session_id}")
            return {"error": "Session not found"}
        
        # 2. 评估会话质量
        quality_metrics = self._evaluate_session_quality(session_data)
        
        # 3. 识别改进领域
        improvement_areas = self._identify_improvement_areas(session_data, quality_metrics)
        
        # 4. 生成进化假设
        evolution_hypotheses = self._generate_evolution_hypotheses(
            session_data, quality_metrics, improvement_areas
        )
        
        # 5. 保存反思结果
        reflection = {
            "session_id": session_id,
            "quality_metrics": quality_metrics.to_dict(),
            "improvement_areas": improvement_areas,
            "evolution_hypotheses": evolution_hypotheses,
            "timestamp": datetime.now().isoformat(),
        }
        
        self.store.save_reflection(reflection)
        self.store.save_metrics(quality_metrics.to_dict())
        
        logger.info(f"Reflection completed for session: {session_id}")
        return reflection
    
    def _load_session(self, session_id: str) -> list[dict] | None:
        """加载会话数据"""
        # 查找会话文件
        session_files = list(self.sessions_dir.glob(f"*{session_id}*.jsonl"))
        if not session_files:
            return None
        
        messages = []
        try:
            with open(session_files[0], "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        messages.append(json.loads(line))
        except Exception as e:
            logger.error(f"Error loading session: {e}")
            return None
        
        return messages
    
    def _evaluate_session_quality(self, session_data: list[dict]) -> SessionQualityMetrics:
        """
        评估会话质量
        
        基于多个维度进行评分：
        - 完整性：是否完整解答了问题
        - 准确性：答案是否正确
        - 清晰度：讲解是否清晰易懂
        - 参与度：学生是否积极参与
        """
        metrics = SessionQualityMetrics(
            session_id="unknown",
            timestamp=datetime.now().isoformat(),
        )
        
        if not session_data:
            return metrics
        
        # 基础统计
        metrics.message_count = len(session_data)
        metrics.user_message_count = sum(
            1 for msg in session_data if msg.get("role") == "user"
        )
        metrics.assistant_message_count = sum(
            1 for msg in session_data if msg.get("role") == "assistant"
        )
        
        # 估算时长（基于消息数量）
        metrics.duration_seconds = metrics.message_count * 30  # 假设每条消息平均30秒
        
        # 评估各个维度
        metrics.completeness_score = self._assess_completeness(session_data)
        metrics.accuracy_score = self._assess_accuracy(session_data)
        metrics.clarity_score = self._assess_clarity(session_data)
        metrics.engagement_score = self._assess_engagement(session_data)
        
        # 提取知识点和错误模式
        metrics.knowledge_points_covered = self._extract_knowledge_points(session_data)
        metrics.error_patterns_identified = self._identify_error_patterns(session_data)
        metrics.improvement_suggestions = self._generate_suggestions(session_data)
        
        return metrics
    
    def _assess_completeness(self, session_data: list[dict]) -> float:
        """评估解答完整性 (0-1)"""
        # 简单启发式：检查是否有明确的结论
        has_conclusion = False
        for msg in reversed(session_data):
            if msg.get("role") == "assistant":
                content = msg.get("content", "").lower()
                if any(keyword in content for keyword in [
                    "综上所述", "总结", "因此", "所以", "答案是", 
                    "in conclusion", "therefore", "the answer is"
                ]):
                    has_conclusion = True
                    break
        
        # 检查步骤数
        step_count = sum(
            1 for msg in session_data
            if msg.get("role") == "assistant" and 
            any(marker in msg.get("content", "") for marker in ["步骤", "step", "首先", "然后"])
        )
        
        score = 0.0
        if has_conclusion:
            score += 0.5
        if step_count >= 3:
            score += 0.3
        elif step_count >= 1:
            score += 0.15
        
        # 根据消息数量调整
        if len(session_data) >= 6:
            score += 0.2
        
        return min(score, 1.0)
    
    def _assess_accuracy(self, session_data: list[dict]) -> float:
        """评估答案准确性 (0-1)"""
        # 简化版：检查是否有自我修正
        has_correction = False
        for i, msg in enumerate(session_data):
            if msg.get("role") == "assistant" and i > 0:
                content = msg.get("content", "").lower()
                if any(keyword in content for keyword in [
                    "纠正", "更正", "抱歉", "让我重新", 
                    "correction", "sorry", "let me reconsider"
                ]):
                    has_correction = True
                    break
        
        # 有自我修正是好事，但也可能意味着初始不准确
        # 这里简化处理，假设有修正说明在追求准确
        base_score = 0.7 if has_correction else 0.8
        
        # 如果会话很长，可能存在问题
        if len(session_data) > 20:
            base_score -= 0.1
        
        return max(min(base_score, 1.0), 0.0)
    
    def _assess_clarity(self, session_data: list[dict]) -> float:
        """评估讲解清晰度 (0-1)"""
        # 检查是否使用了结构化表达
        has_structure = False
        has_examples = False
        has_formulas = False
        
        for msg in session_data:
            if msg.get("role") == "assistant":
                content = msg.get("content", "")
                
                # 检查结构化标记
                if any(marker in content for marker in ["1.", "2.", "第一步", "第二步", "- ", "* "]):
                    has_structure = True
                
                # 检查是否有示例
                if any(keyword in content.lower() for keyword in ["例如", "比如", "example", "for instance"]):
                    has_examples = True
                
                # 检查是否有公式
                if "$" in content or "\\(" in content:
                    has_formulas = True
        
        score = 0.0
        if has_structure:
            score += 0.4
        if has_examples:
            score += 0.3
        if has_formulas:
            score += 0.3
        
        return min(score, 1.0)
    
    def _assess_engagement(self, session_data: list[dict]) -> float:
        """评估学生参与度 (0-1)"""
        if not session_data:
            return 0.0
        
        user_messages = [msg for msg in session_data if msg.get("role") == "user"]
        assistant_messages = [msg for msg in session_data if msg.get("role") == "assistant"]
        
        if not user_messages or not assistant_messages:
            return 0.0
        
        # 计算交互轮次
        interaction_ratio = len(user_messages) / len(assistant_messages)
        
        # 理想的互动比例在 0.8-1.2 之间
        if 0.8 <= interaction_ratio <= 1.2:
            engagement = 0.9
        elif 0.5 <= interaction_ratio <= 1.5:
            engagement = 0.7
        else:
            engagement = 0.5
        
        # 检查学生是否提出追问
        follow_up_count = sum(
            1 for msg in user_messages
            if any(keyword in msg.get("content", "").lower() for keyword in [
                "为什么", "怎么", "如何", "如果", "要是",
                "why", "how", "what if"
            ])
        )
        
        if follow_up_count > 0:
            engagement = min(engagement + 0.1, 1.0)
        
        return engagement
    
    def _extract_knowledge_points(self, session_data: list[dict]) -> list[str]:
        """提取涉及的知识点"""
        knowledge_keywords = {
            "函数": ["函数", "定义域", "值域", "单调性", "奇偶性"],
            "二次方程": ["二次方程", "求根公式", "判别式", "韦达定理"],
            "三角函数": ["sin", "cos", "tan", "三角函数", "正弦", "余弦"],
            "数列": ["等差", "等比", "数列", "通项", "求和"],
            "概率": ["概率", "排列", "组合", "期望", "方差"],
            "几何": ["三角形", "圆", "平行", "垂直", "相似"],
        }
        
        all_content = " ".join(msg.get("content", "") for msg in session_data)
        identified_points = []
        
        for category, keywords in knowledge_keywords.items():
            if any(keyword in all_content for keyword in keywords):
                identified_points.append(category)
        
        return identified_points
    
    def _identify_error_patterns(self, session_data: list[dict]) -> list[str]:
        """识别错误模式"""
        error_patterns = []
        
        for msg in session_data:
            content = msg.get("content", "").lower()
            
            if any(keyword in content for keyword in [
                "容易错", "注意", "陷阱", "常见错误",
                "common mistake", "be careful", "trap"
            ]):
                error_patterns.append("概念理解陷阱")
            
            if any(keyword in content for keyword in [
                "计算错误", "算错", "粗心",
                "calculation error", "careless"
            ]):
                error_patterns.append("计算失误")
            
            if any(keyword in content for keyword in [
                "分类讨论", "分情况", "临界点",
                "case analysis", "critical point"
            ]):
                error_patterns.append("分类讨论遗漏")
        
        # 去重
        return list(set(error_patterns))
    
    def _generate_suggestions(self, session_data: list[dict]) -> list[str]:
        """生成改进建议"""
        suggestions = []
        
        # 基于会话特征生成建议
        user_messages = [msg for msg in session_data if msg.get("role") == "user"]
        
        if len(user_messages) > 5:
            suggestions.append("考虑增加引导性问题，减少学生的困惑")
        
        # 检查是否有未解答的问题
        last_user_msg = ""
        for msg in reversed(session_data):
            if msg.get("role") == "user":
                last_user_msg = msg.get("content", "")
                break
        
        if last_user_msg and "?" in last_user_msg:
            # 检查最后一条AI消息是否回答了问题
            last_ai_msg = ""
            for msg in reversed(session_data):
                if msg.get("role") == "assistant":
                    last_ai_msg = msg.get("content", "")
                    break
            
            if len(last_ai_msg) < 50:  # 回复太短可能没回答清楚
                suggestions.append("确保充分回答学生的最后一个问题")
        
        if not suggestions:
            suggestions.append("当前表现良好，继续保持")
        
        return suggestions
    
    def _identify_improvement_areas(
        self, 
        session_data: list[dict], 
        quality_metrics: SessionQualityMetrics
    ) -> list[dict[str, Any]]:
        """识别需要改进的领域"""
        areas = []
        
        # 基于质量评分识别弱点
        if quality_metrics.completeness_score < 0.6:
            areas.append({
                "area": "解答完整性",
                "current_score": quality_metrics.completeness_score,
                "target_score": 0.8,
                "suggestion": "增加解题步骤的详细程度，确保有明确的结论",
                "priority": "high",
            })
        
        if quality_metrics.clarity_score < 0.6:
            areas.append({
                "area": "讲解清晰度",
                "current_score": quality_metrics.clarity_score,
                "target_score": 0.8,
                "suggestion": "使用更多结构化表达和具体示例",
                "priority": "high",
            })
        
        if quality_metrics.engagement_score < 0.6:
            areas.append({
                "area": "学生参与度",
                "current_score": quality_metrics.engagement_score,
                "target_score": 0.8,
                "suggestion": "增加互动性提问，引导学生思考",
                "priority": "medium",
            })
        
        # 基于错误模式
        if quality_metrics.error_patterns_identified:
            areas.append({
                "area": "错误预防",
                "patterns": quality_metrics.error_patterns_identified,
                "suggestion": "针对常见错误增加预警和检查步骤",
                "priority": "medium",
            })
        
        return areas
    
    def _generate_evolution_hypotheses(
        self,
        session_data: list[dict],
        quality_metrics: SessionQualityMetrics,
        improvement_areas: list[dict],
    ) -> list[dict[str, Any]]:
        """生成进化假设"""
        hypotheses = []
        
        # 基于改进领域生成假设
        for area in improvement_areas:
            if area["area"] == "解答完整性":
                hypotheses.append({
                    "type": "prompt_enhancement",
                    "description": "在系统提示中强调'必须给出明确结论'",
                    "expected_impact": "提高解答完整性评分 15-20%",
                    "confidence": 0.7,
                    "test_method": "A/B 测试对比有无结论提示的效果",
                })
            
            elif area["area"] == "讲解清晰度":
                hypotheses.append({
                    "type": "strategy_adjustment",
                    "description": "采用'先框架后细节'的讲解策略",
                    "expected_impact": "提高清晰度评分 20-25%",
                    "confidence": 0.75,
                    "test_method": "对比传统讲解和结构化讲解的学生反馈",
                })
            
            elif area["area"] == "学生参与度":
                hypotheses.append({
                    "type": "interaction_pattern",
                    "description": "每讲解2-3个步骤后插入引导性问题",
                    "expected_impact": "提高学生参与度 25-30%",
                    "confidence": 0.65,
                    "test_method": "测量学生追问次数和会话时长",
                })
        
        # 基于知识点覆盖
        if quality_metrics.knowledge_points_covered:
            for kp in quality_metrics.knowledge_points_covered[:2]:  # 只关注前2个
                hypotheses.append({
                    "type": "knowledge_specialization",
                    "description": f"针对'{kp}'创建专门的讲解模板",
                    "expected_impact": f"提高'{kp}'相关问题的解答质量",
                    "confidence": 0.6,
                    "test_method": "收集同类题目的解答效果对比",
                })
        
        return hypotheses
    
    def get_reflection_summary(self, days: int = 7) -> dict[str, Any]:
        """获取反思摘要"""
        recent_reflections = self.store.get_recent_reflections(limit=days * 5)
        metrics_summary = self.store.get_metrics_summary(days=days)
        evolution_stats = self.store.get_evolution_stats()
        
        return {
            "period_days": days,
            "total_reflections": len(recent_reflections),
            "metrics_summary": metrics_summary,
            "evolution_stats": evolution_stats,
            "top_improvement_areas": self._aggregate_improvement_areas(recent_reflections),
            "recent_hypotheses": self._aggregate_hypotheses(recent_reflections),
        }
    
    def _aggregate_improvement_areas(self, reflections: list[dict]) -> list[dict]:
        """聚合改进领域"""
        area_counts = {}
        for ref in reflections:
            for area in ref.get("improvement_areas", []):
                area_name = area.get("area", "unknown")
                if area_name not in area_counts:
                    area_counts[area_name] = {"count": 0, "avg_score": 0, "suggestions": []}
                area_counts[area_name]["count"] += 1
                area_counts[area_name]["suggestions"].append(area.get("suggestion", ""))
        
        # 排序并返回前5个
        sorted_areas = sorted(
            area_counts.items(),
            key=lambda x: x[1]["count"],
            reverse=True
        )[:5]
        
        return [
            {
                "area": name,
                "frequency": data["count"],
                "common_suggestions": list(set(data["suggestions"]))[:3],
            }
            for name, data in sorted_areas
        ]
    
    def _aggregate_hypotheses(self, reflections: list[dict]) -> list[dict]:
        """聚合进化假设"""
        all_hypotheses = []
        for ref in reflections:
            all_hypotheses.extend(ref.get("evolution_hypotheses", []))
        
        # 按类型分组
        type_counts = {}
        for hyp in all_hypotheses:
            hyp_type = hyp.get("type", "unknown")
            if hyp_type not in type_counts:
                type_counts[hyp_type] = 0
            type_counts[hyp_type] += 1
        
        return [
            {"type": t, "count": c, "percentage": c / len(all_hypotheses) * 100 if all_hypotheses else 0}
            for t, c in sorted(type_counts.items(), key=lambda x: x[1], reverse=True)
        ]
