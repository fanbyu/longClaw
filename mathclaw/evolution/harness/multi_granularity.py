"""
HARNESS Multi-Granularity Analyzer
HARNESS 多粒度分析器

在四个粒度级别进行分析：
1. Message-level (消息级) - 单条回复质量
2. Session-level (会话级) - 单次对话效果  
3. Topic-level (主题级) - 特定知识点的掌握情况
4. Long-term-level (长期级) - 整体学习进展
"""

from pathlib import Path
from datetime import datetime, timedelta
from typing import Any
from loguru import logger

from ..store import EvolutionStore


class MultiGranularityAnalyzer:
    """
    多粒度分析器
    
    提供从微观到宏观的全方位分析能力
    """
    
    def __init__(self, workspace: Path):
        self.workspace = workspace
        self.store = EvolutionStore(workspace)
        self.sessions_dir = workspace / "sessions"
        
    async def analyze_message_level(self, message: dict, 
                                   context: dict = None) -> dict:
        """
        消息级别分析
        
        评估单条回复的质量：
        - 相关性
        - 清晰度
        - 准确性
        - 完整性
        """
        if not message or message.get("role") != "assistant":
            return {"quality": 0.0, "issues": ["Not an assistant message"]}
        
        content = message.get("content", "")
        
        analysis = {
            "granularity": "message",
            "timestamp": datetime.now().isoformat(),
            "metrics": {
                "relevance": self._assess_relevance(content, context),
                "clarity": self._assess_clarity(content),
                "completeness": self._assess_completeness(content),
                "structure": self._assess_structure(content)
            }
        }
        
        # 综合评分
        metrics = analysis["metrics"]
        analysis["overall_quality"] = (
            metrics["relevance"] * 0.3 +
            metrics["clarity"] * 0.3 +
            metrics["completeness"] * 0.2 +
            metrics["structure"] * 0.2
        )
        
        # 识别问题
        analysis["issues"] = self._identify_message_issues(analysis["metrics"])
        
        return analysis
    
    def _assess_relevance(self, content: str, context: dict = None) -> float:
        """评估相关性"""
        if not content:
            return 0.0
        
        # 简化版：检查是否有实质内容
        if len(content) < 20:
            return 0.3
        
        # 检查是否包含回答性语言
        answer_indicators = ["是", "不是", "可以", "应该", "因为", "所以", 
                           "yes", "no", "because", "therefore"]
        has_answer = any(indicator in content.lower() for indicator in answer_indicators)
        
        return 0.8 if has_answer else 0.5
    
    def _assess_clarity(self, content: str) -> float:
        """评估清晰度"""
        if not content:
            return 0.0
        
        score = 0.0
        
        # 检查结构化标记
        if any(marker in content for marker in ["步骤", "首先", "然后", "1.", "2."]):
            score += 0.4
        
        # 检查示例
        if any(keyword in content.lower() for keyword in ["例如", "比如", "example"]):
            score += 0.3
        
        # 检查公式（数学场景）
        if "$" in content or "\\(" in content:
            score += 0.3
        
        return min(score, 1.0)
    
    def _assess_completeness(self, content: str) -> float:
        """评估完整性"""
        if not content:
            return 0.0
        
        # 检查是否有结论
        conclusion_keywords = ["综上所述", "总结", "因此", "答案是", 
                              "in conclusion", "the answer is"]
        has_conclusion = any(kw in content.lower() for kw in conclusion_keywords)
        
        # 检查长度
        length_score = min(len(content) / 500, 1.0)  # 理想长度500字符
        
        return (0.6 if has_conclusion else 0.3) + (length_score * 0.4)
    
    def _assess_structure(self, content: str) -> float:
        """评估结构性"""
        if not content:
            return 0.0
        
        # 检查段落分隔
        paragraphs = content.split("\n\n")
        paragraph_score = min(len(paragraphs) / 3, 1.0)  # 理想3个段落
        
        # 检查列表
        list_markers = content.count("- ") + content.count("* ") + content.count("1.")
        list_score = min(list_markers / 3, 1.0)
        
        return (paragraph_score + list_score) / 2
    
    def _identify_message_issues(self, metrics: dict) -> list[str]:
        """识别消息级别的问题"""
        issues = []
        
        if metrics["relevance"] < 0.5:
            issues.append("回复可能不够相关")
        
        if metrics["clarity"] < 0.5:
            issues.append("表达不够清晰，建议增加结构化")
        
        if metrics["completeness"] < 0.5:
            issues.append("回答可能不完整")
        
        if metrics["structure"] < 0.3:
            issues.append("缺乏结构化组织")
        
        return issues
    
    async def analyze_session_level(self, session_id: str) -> dict:
        """
        会话级别分析
        
        复用 HERMES 的反思结果，但提供更实时的视图
        """
        # 获取最近的反思记录
        reflections = self.store.get_recent_reflections(limit=1)
        
        if not reflections:
            return {
                "granularity": "session",
                "session_id": session_id,
                "status": "no_reflection_yet",
                "message": "会话尚未完成或未达到反思阈值"
            }
        
        latest_reflection = reflections[0]
        
        return {
            "granularity": "session",
            "session_id": session_id,
            "timestamp": datetime.now().isoformat(),
            "quality_metrics": latest_reflection.get("quality_metrics", {}),
            "improvement_areas": latest_reflection.get("improvement_areas", []),
            "adjustments_applied": self._get_session_adjustments_count(session_id)
        }
    
    def _get_session_adjustments_count(self, session_id: str) -> int:
        """获取会话中应用的调整次数"""
        # 这里需要从 AdaptiveController 获取，暂时返回0
        return 0
    
    async def analyze_topic_level(self, topic: str, days: int = 30) -> dict:
        """
        主题级别分析
        
        分析学生在特定知识点上的表现趋势
        """
        # 获取相关的反思记录
        reflections = self.store.get_recent_reflections(limit=days * 5)
        
        # 过滤出涉及该主题的记录
        topic_reflections = [
            ref for ref in reflections
            if topic in str(ref.get("quality_metrics", {}).get("knowledge_points_covered", []))
        ]
        
        if not topic_reflections:
            return {
                "granularity": "topic",
                "topic": topic,
                "period_days": days,
                "status": "no_data",
                "message": f"最近{days}天内没有关于'{topic}'的学习记录"
            }
        
        # 计算趋势
        quality_scores = [
            ref.get("quality_metrics", {}).get("overall_quality_score", 0)
            for ref in topic_reflections
        ]
        
        avg_quality = sum(quality_scores) / len(quality_scores) if quality_scores else 0
        
        # 简单趋势分析
        if len(quality_scores) >= 2:
            first_half = quality_scores[:len(quality_scores)//2]
            second_half = quality_scores[len(quality_scores)//2:]
            
            trend = "improving" if sum(second_half) > sum(first_half) else "declining"
        else:
            trend = "insufficient_data"
        
        return {
            "granularity": "topic",
            "topic": topic,
            "period_days": days,
            "total_sessions": len(topic_reflections),
            "average_quality": round(avg_quality, 2),
            "trend": trend,
            "common_issues": self._aggregate_topic_issues(topic_reflections)
        }
    
    def _aggregate_topic_issues(self, reflections: list[dict]) -> list[str]:
        """聚合主题相关的常见问题"""
        issue_counts = {}
        
        for ref in reflections:
            for area in ref.get("improvement_areas", []):
                issue = area.get("area", "")
                if issue:
                    issue_counts[issue] = issue_counts.get(issue, 0) + 1
        
        # 返回最常见的问题
        sorted_issues = sorted(issue_counts.items(), key=lambda x: x[1], reverse=True)
        return [issue for issue, count in sorted_issues[:5]]
    
    async def analyze_long_term_level(self, student_id: str = "default", 
                                     days: int = 90) -> dict:
        """
        长期级别分析
        
        分析学生的整体学习轨迹和发展趋势
        """
        # 获取所有反思记录
        all_reflections = self.store.get_recent_reflections(limit=days * 10)
        
        if not all_reflections:
            return {
                "granularity": "long_term",
                "student_id": student_id,
                "period_days": days,
                "status": "no_data",
                "message": "没有足够的历史数据"
            }
        
        # 计算整体趋势
        quality_scores = [
            ref.get("quality_metrics", {}).get("overall_quality_score", 0)
            for ref in all_reflections
        ]
        
        avg_quality = sum(quality_scores) / len(quality_scores) if quality_scores else 0
        
        # 分析改进领域分布
        all_improvement_areas = []
        for ref in all_reflections:
            all_improvement_areas.extend(ref.get("improvement_areas", []))
        
        area_distribution = {}
        for area in all_improvement_areas:
            area_name = area.get("area", "unknown")
            area_distribution[area_name] = area_distribution.get(area_name, 0) + 1
        
        # 学习风格分析（简化版）
        learning_style = self._infer_learning_style(all_reflections)
        
        return {
            "granularity": "long_term",
            "student_id": student_id,
            "period_days": days,
            "total_sessions_analyzed": len(all_reflections),
            "average_quality": round(avg_quality, 2),
            "learning_style": learning_style,
            "top_improvement_areas": dict(
                sorted(area_distribution.items(), key=lambda x: x[1], reverse=True)[:5]
            ),
            "progress_summary": self._generate_progress_summary(quality_scores)
        }
    
    def _infer_learning_style(self, reflections: list[dict]) -> str:
        """推断学习风格"""
        # 基于互动模式推断
        high_engagement_count = sum(
            1 for ref in reflections
            if ref.get("quality_metrics", {}).get("engagement_score", 0) > 0.8
        )
        
        ratio = high_engagement_count / len(reflections) if reflections else 0
        
        if ratio > 0.6:
            return "interactive_learner"  # 互动型学习者
        elif ratio < 0.3:
            return "independent_learner"  # 独立型学习者
        else:
            return "balanced_learner"  # 平衡型学习者
    
    def _generate_progress_summary(self, quality_scores: list[float]) -> dict:
        """生成进步摘要"""
        if len(quality_scores) < 2:
            return {"status": "insufficient_data"}
        
        # 分段比较
        quarter = len(quality_scores) // 4
        if quarter == 0:
            quarter = 1
        
        recent_avg = sum(quality_scores[-quarter:]) / quarter
        early_avg = sum(quality_scores[:quarter]) / quarter
        
        improvement = ((recent_avg - early_avg) / early_avg * 100) if early_avg > 0 else 0
        
        return {
            "early_period_avg": round(early_avg, 2),
            "recent_period_avg": round(recent_avg, 2),
            "improvement_percentage": round(improvement, 1),
            "trend": "positive" if improvement > 5 else ("negative" if improvement < -5 else "stable")
        }
    
    async def comprehensive_analysis(self, session_id: str = None,
                                    topic: str = None,
                                    student_id: str = "default") -> dict:
        """
        综合分析
        
        整合所有粒度的分析结果
        """
        results = {
            "timestamp": datetime.now().isoformat(),
            "analyses": {}
        }
        
        # 会话级分析
        if session_id:
            results["analyses"]["session"] = await self.analyze_session_level(session_id)
        
        # 主题级分析
        if topic:
            results["analyses"]["topic"] = await self.analyze_topic_level(topic)
        
        # 长期级分析
        results["analyses"]["long_term"] = await self.analyze_long_term_level(student_id)
        
        # 生成综合建议
        results["recommendations"] = self._generate_comprehensive_recommendations(results["analyses"])
        
        return results
    
    def _generate_comprehensive_recommendations(self, analyses: dict) -> list[str]:
        """生成综合建议"""
        recommendations = []
        
        # 基于长期分析
        long_term = analyses.get("long_term", {})
        if long_term.get("average_quality", 0) < 0.7:
            recommendations.append("整体教学质量有待提升，建议系统性优化讲解策略")
        
        if long_term.get("progress_summary", {}).get("trend") == "negative":
            recommendations.append("近期学习效果呈下降趋势，需要及时调整教学方法")
        
        # 基于主题分析
        topic_analysis = analyses.get("topic", {})
        if topic_analysis.get("trend") == "declining":
            recommendations.append(f"主题'{topic_analysis.get('topic')}'的学习效果下降，建议加强该领域的教学")
        
        if not recommendations:
            recommendations.append("当前学习状态良好，继续保持")
        
        return recommendations
