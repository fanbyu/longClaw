"""
HARNESS Adaptive Controller
HARNESS 自适应控制器

提供对话过程中的实时监测和动态调整能力
作为 HERMES 的补充，在会话进行中即时优化
"""

import asyncio
from pathlib import Path
from datetime import datetime
from typing import Any, Optional
from loguru import logger

from ..store import EvolutionStore


class AdaptiveController:
    """
    实时自适应控制器
    
    核心功能：
    1. 实时质量监测 - 每 N 条消息评估一次会话质量
    2. 困惑信号检测 - 识别学生的困惑迹象
    3. 动态策略切换 - 根据情况即时调整讲解策略
    4. 即时干预机制 - 在问题恶化前主动干预
    
    与 HERMES 的区别：
    - HERMES: 会话后反思（离线、批处理）
    - HARNESS: 会话中适应（在线、实时）
    """
    
    def __init__(self, workspace: Path):
        self.workspace = workspace
        self.store = EvolutionStore(workspace)
        
        # 配置参数
        self.monitoring_interval = 3  # 每3条消息检查一次
        self.quality_threshold = 0.6  # 质量警戒阈值
        self.confusion_keywords = [
            "不懂", "不明白", "为什么", "能再解释", 
            "什么意思", " confused", "don't understand",
            "can you explain", "what does"
        ]
        
        # 调整策略库
        self.adjustment_strategies = {
            "low_clarity": {
                "name": "增强清晰度模式",
                "actions": [
                    "增加结构化标记（步骤1、2、3）",
                    "添加具体示例",
                    "使用类比说明"
                ],
                "priority": "high"
            },
            "student_confused": {
                "name": "详细讲解模式",
                "actions": [
                    "放慢节奏，分步讲解",
                    "增加检查点确认理解",
                    "提供更多背景知识"
                ],
                "priority": "critical"
            },
            "low_engagement": {
                "name": "互动增强模式",
                "actions": [
                    "插入引导性问题",
                    "邀请学生参与推导",
                    "设置小挑战"
                ],
                "priority": "medium"
            },
            "repetitive_errors": {
                "name": "错误预防模式",
                "actions": [
                    "强调常见陷阱",
                    "增加验证步骤",
                    "提供对比案例"
                ],
                "priority": "high"
            }
        }
        
        # 运行时状态
        self.active_adjustments: dict[str, list[dict]] = {}  # session_id -> adjustments
        
    async def monitor_and_adapt(self, session_id: str, 
                                message_count: int,
                                recent_messages: list[dict]) -> Optional[dict]:
        """
        监测会话并在需要时进行调整
        
        Args:
            session_id: 会话ID
            message_count: 当前消息数量
            recent_messages: 最近的消息列表
            
        Returns:
            如果有调整则返回调整信息，否则返回 None
        """
        # 只在特定间隔检查，避免过度频繁
        if message_count % self.monitoring_interval != 0:
            return None
        
        logger.debug(f"HARNESS: Monitoring session {session_id} at message {message_count}")
        
        try:
            # 1. 检测困惑信号
            confusion_detected = self._detect_confusion_signals(recent_messages)
            
            # 2. 评估当前质量
            quality_metrics = await self._assess_current_quality(recent_messages)
            
            # 3. 决定是否需要调整
            adjustment = None
            
            if confusion_detected:
                # 检测到困惑，立即干预
                adjustment = await self._trigger_immediate_adjustment(
                    session_id, 
                    "student_confused",
                    quality_metrics
                )
                
            elif quality_metrics.get("overall_quality", 1.0) < self.quality_threshold:
                # 质量低于阈值，触发调整
                issue_type = self._identify_quality_issue(quality_metrics)
                adjustment = await self._trigger_immediate_adjustment(
                    session_id,
                    issue_type,
                    quality_metrics
                )
            
            if adjustment:
                logger.info(f"HARNESS: Applied adjustment to session {session_id}: "
                          f"{adjustment['strategy_name']}")
                # 记录调整历史
                self._record_adjustment(session_id, adjustment)
            
            return adjustment
            
        except Exception as e:
            logger.warning(f"HARNESS: Monitoring failed for session {session_id}: {e}")
            return None
    
    def _detect_confusion_signals(self, messages: list[dict]) -> bool:
        """
        检测学生困惑信号
        
        检测维度：
        1. 关键词匹配
        2. 重复提问模式
        3. 简短负面反馈
        """
        if not messages:
            return False
        
        # 检查最近的用户消息
        user_messages = [
            msg for msg in messages[-5:]  # 只看最近5条
            if msg.get("role") == "user"
        ]
        
        for msg in user_messages:
            content = msg.get("content", "").lower()
            
            # 关键词检测
            if any(keyword in content for keyword in self.confusion_keywords):
                logger.debug(f"HARNESS: Confusion keyword detected in message")
                return True
            
            # 重复提问检测（相似内容多次出现）
            if len(user_messages) >= 3:
                similar_count = sum(
                    1 for other_msg in user_messages[:-1]
                    if self._similarity_score(content, other_msg.get("content", "")) > 0.7
                )
                if similar_count >= 2:
                    logger.debug(f"HARNESS: Repetitive questioning detected")
                    return True
            
            # 简短负面反馈
            if len(content) < 10 and any(word in content for word in ["不对", "错了", "wrong", "no"]):
                logger.debug(f"HARNESS: Negative feedback detected")
                return True
        
        return False
    
    def _similarity_score(self, text1: str, text2: str) -> float:
        """计算文本相似度（简化版）"""
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())
        
        if not words1 or not words2:
            return 0.0
        
        intersection = words1 & words2
        union = words1 | words2
        
        return len(intersection) / len(union)
    
    async def _assess_current_quality(self, recent_messages: list[dict]) -> dict:
        """
        评估当前会话质量
        
        基于最近的消息快速评估，不需要完整分析
        """
        if not recent_messages:
            return {"overall_quality": 0.5}
        
        # 简化的质量评估
        user_msgs = [m for m in recent_messages if m.get("role") == "user"]
        assistant_msgs = [m for m in recent_messages if m.get("role") == "assistant"]
        
        if not assistant_msgs:
            return {"overall_quality": 0.5}
        
        # 评估指标
        metrics = {
            "response_length": self._assess_response_length(assistant_msgs),
            "structure_presence": self._check_structure(assistant_msgs),
            "example_usage": self._check_examples(assistant_msgs),
            "interaction_balance": self._assess_interaction_balance(user_msgs, assistant_msgs)
        }
        
        # 综合评分
        overall = (
            metrics["response_length"] * 0.2 +
            metrics["structure_presence"] * 0.3 +
            metrics["example_usage"] * 0.25 +
            metrics["interaction_balance"] * 0.25
        )
        
        metrics["overall_quality"] = overall
        
        return metrics
    
    def _assess_response_length(self, assistant_msgs: list[dict]) -> float:
        """评估回复长度是否合适"""
        if not assistant_msgs:
            return 0.5
        
        avg_length = sum(len(m.get("content", "")) for m in assistant_msgs) / len(assistant_msgs)
        
        # 理想长度：200-1000字符
        if 200 <= avg_length <= 1000:
            return 1.0
        elif 100 <= avg_length <= 1500:
            return 0.7
        else:
            return 0.4
    
    def _check_structure(self, assistant_msgs: list[dict]) -> float:
        """检查是否有结构化表达"""
        if not assistant_msgs:
            return 0.0
        
        structured_count = 0
        for msg in assistant_msgs:
            content = msg.get("content", "")
            if any(marker in content for marker in ["步骤", "首先", "然后", "1.", "2.", "- "]):
                structured_count += 1
        
        return structured_count / len(assistant_msgs)
    
    def _check_examples(self, assistant_msgs: list[dict]) -> float:
        """检查是否使用了示例"""
        if not assistant_msgs:
            return 0.0
        
        example_count = 0
        for msg in assistant_msgs:
            content = msg.get("content", "").lower()
            if any(keyword in content for keyword in ["例如", "比如", "example", "for instance"]):
                example_count += 1
        
        return min(example_count / len(assistant_msgs), 1.0)
    
    def _assess_interaction_balance(self, user_msgs: list, assistant_msgs: list) -> float:
        """评估交互平衡性"""
        if not assistant_msgs:
            return 0.5
        
        ratio = len(user_msgs) / len(assistant_msgs) if assistant_msgs else 0
        
        # 理想比例：0.8-1.2
        if 0.8 <= ratio <= 1.2:
            return 1.0
        elif 0.5 <= ratio <= 1.5:
            return 0.7
        else:
            return 0.4
    
    def _identify_quality_issue(self, quality_metrics: dict) -> str:
        """识别主要质量问题"""
        if quality_metrics.get("structure_presence", 1.0) < 0.5:
            return "low_clarity"
        
        if quality_metrics.get("interaction_balance", 1.0) < 0.5:
            return "low_engagement"
        
        return "low_clarity"  # 默认
    
    async def _trigger_immediate_adjustment(self, session_id: str,
                                           issue_type: str,
                                           quality_metrics: dict) -> dict:
        """
        触发即时调整
        
        Returns:
            调整指令字典
        """
        strategy = self.adjustment_strategies.get(issue_type, self.adjustment_strategies["low_clarity"])
        
        adjustment = {
            "session_id": session_id,
            "timestamp": datetime.now().isoformat(),
            "issue_type": issue_type,
            "strategy_name": strategy["name"],
            "actions": strategy["actions"],
            "priority": strategy["priority"],
            "quality_metrics": quality_metrics,
            "applied": True
        }
        
        return adjustment
    
    def _record_adjustment(self, session_id: str, adjustment: dict) -> None:
        """记录调整历史"""
        if session_id not in self.active_adjustments:
            self.active_adjustments[session_id] = []
        
        self.active_adjustments[session_id].append(adjustment)
        
        # 保持历史记录不过长
        if len(self.active_adjustments[session_id]) > 20:
            self.active_adjustments[session_id] = self.active_adjustments[session_id][-20:]
    
    def get_session_adjustments(self, session_id: str) -> list[dict]:
        """获取会话的调整历史"""
        return self.active_adjustments.get(session_id, [])
    
    def clear_session_adjustments(self, session_id: str) -> None:
        """清除会话的调整历史"""
        if session_id in self.active_adjustments:
            del self.active_adjustments[session_id]
    
    def get_adjustment_statistics(self) -> dict:
        """获取调整统计信息"""
        total_sessions = len(self.active_adjustments)
        total_adjustments = sum(len(adj) for adj in self.active_adjustments.values())
        
        # 按类型统计
        type_counts = {}
        for adjustments in self.active_adjustments.values():
            for adj in adjustments:
                issue_type = adj.get("issue_type", "unknown")
                type_counts[issue_type] = type_counts.get(issue_type, 0) + 1
        
        return {
            "total_sessions_monitored": total_sessions,
            "total_adjustments_made": total_adjustments,
            "avg_adjustments_per_session": total_adjustments / total_sessions if total_sessions > 0 else 0,
            "adjustment_types": type_counts
        }
