"""
Session quality and evolution metrics
会话质量和进化指标评估
"""

from dataclasses import dataclass, field
from typing import Any


@dataclass
class SessionQualityMetrics:
    """会话质量指标"""
    
    session_id: str = ""
    timestamp: str = ""
    
    # 基础指标
    duration_seconds: int = 0  # 会话时长
    message_count: int = 0  # 消息数量
    user_message_count: int = 0  # 用户消息数
    assistant_message_count: int = 0  # AI消息数
    
    # 质量指标 (0-1)
    completeness_score: float = 0.0  # 解答完整性
    accuracy_score: float = 0.0  # 答案准确性
    clarity_score: float = 0.0  # 讲解清晰度
    engagement_score: float = 0.0  # 学生参与度
    
    # 学习指标
    knowledge_points_covered: list[str] = field(default_factory=list)  # 覆盖的知识点
    error_patterns_identified: list[str] = field(default_factory=list)  # 识别的错误模式
    improvement_suggestions: list[str] = field(default_factory=list)  # 改进建议
    
    # 综合评分
    overall_quality_score: float = 0.0
    
    def calculate_overall_score(self) -> float:
        """计算综合质量评分"""
        weights = {
            "completeness": 0.25,
            "accuracy": 0.30,
            "clarity": 0.25,
            "engagement": 0.20,
        }
        
        self.overall_quality_score = (
            self.completeness_score * weights["completeness"] +
            self.accuracy_score * weights["accuracy"] +
            self.clarity_score * weights["clarity"] +
            self.engagement_score * weights["engagement"]
        )
        
        return self.overall_quality_score
    
    def to_dict(self) -> dict[str, Any]:
        """转换为字典"""
        return {
            "session_id": self.session_id,
            "timestamp": self.timestamp,
            "duration_seconds": self.duration_seconds,
            "message_count": self.message_count,
            "user_message_count": self.user_message_count,
            "assistant_message_count": self.assistant_message_count,
            "completeness_score": self.completeness_score,
            "accuracy_score": self.accuracy_score,
            "clarity_score": self.clarity_score,
            "engagement_score": self.engagement_score,
            "knowledge_points_covered": self.knowledge_points_covered,
            "error_patterns_identified": self.error_patterns_identified,
            "improvement_suggestions": self.improvement_suggestions,
            "overall_quality_score": self.calculate_overall_score(),
        }


@dataclass
class EvolutionMetrics:
    """进化效果指标"""
    
    timestamp: str = ""
    
    # 策略效果
    strategy_version: int = 0
    strategy_name: str = ""
    
    # A/B 测试结果
    control_group_score: float = 0.0  # 对照组得分
    experimental_group_score: float = 0.0  # 实验组得分
    improvement_percentage: float = 0.0  # 提升百分比
    
    # 统计显著性
    sample_size_control: int = 0
    sample_size_experimental: int = 0
    p_value: float = 1.0  # p值，<0.05 表示显著
    is_significant: bool = False
    
    # 学生反馈
    student_satisfaction: float = 0.0  # 学生满意度 (0-1)
    knowledge_mastery: float = 0.0  # 知识掌握度 (0-1)
    problem_solving_speed: float = 0.0  # 解题速度提升
    
    # 系统指标
    avg_session_duration: float = 0.0  # 平均会话时长
    avg_messages_per_session: float = 0.0  # 平均每会话消息数
    tool_usage_efficiency: float = 0.0  # 工具使用效率
    
    def calculate_improvement(self) -> None:
        """计算改进百分比"""
        if self.control_group_score > 0:
            self.improvement_percentage = (
                (self.experimental_group_score - self.control_group_score) / 
                self.control_group_score * 100
            )
        
        # 判断统计显著性（简化版）
        if self.sample_size_control >= 10 and self.sample_size_experimental >= 10:
            # 实际应该使用 t-test，这里简化处理
            if abs(self.improvement_percentage) > 5:  # 5% 以上的改进
                self.is_significant = True
    
    def to_dict(self) -> dict[str, Any]:
        """转换为字典"""
        self.calculate_improvement()
        return {
            "timestamp": self.timestamp,
            "strategy_version": self.strategy_version,
            "strategy_name": self.strategy_name,
            "control_group_score": self.control_group_score,
            "experimental_group_score": self.experimental_group_score,
            "improvement_percentage": self.improvement_percentage,
            "sample_size_control": self.sample_size_control,
            "sample_size_experimental": self.sample_size_experimental,
            "p_value": self.p_value,
            "is_significant": self.is_significant,
            "student_satisfaction": self.student_satisfaction,
            "knowledge_mastery": self.knowledge_mastery,
            "problem_solving_speed": self.problem_solving_speed,
            "avg_session_duration": self.avg_session_duration,
            "avg_messages_per_session": self.avg_messages_per_session,
            "tool_usage_efficiency": self.tool_usage_efficiency,
        }
