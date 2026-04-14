"""
Evolution data storage and management
进化数据存储和管理
"""

import json
from pathlib import Path
from datetime import datetime
from typing import Any


class EvolutionStore:
    """进化数据存储管理器"""
    
    def __init__(self, workspace: Path):
        self.workspace = workspace
        self.evolution_dir = workspace / "evolution"
        self.evolution_dir.mkdir(parents=True, exist_ok=True)
        
        # 初始化数据文件
        self.reflections_file = self.evolution_dir / "reflections.json"
        self.strategies_file = self.evolution_dir / "strategies.json"
        self.experiments_file = self.evolution_dir / "experiments.json"
        self.metrics_file = self.evolution_dir / "metrics.json"
        
        # 确保文件存在
        for file_path in [
            self.reflections_file,
            self.strategies_file,
            self.experiments_file,
            self.metrics_file,
        ]:
            if not file_path.exists():
                self._write_json(file_path, [])
    
    def _read_json(self, file_path: Path) -> list[dict]:
        """读取 JSON 文件"""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return []
    
    def _write_json(self, file_path: Path, data: list[dict]) -> None:
        """写入 JSON 文件"""
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2, default=str)
    
    def save_reflection(self, reflection: dict[str, Any]) -> None:
        """保存反思记录"""
        reflections = self._read_json(self.reflections_file)
        reflection["timestamp"] = reflection.get("timestamp", datetime.now().isoformat())
        reflection["id"] = reflection.get("id", f"reflection_{len(reflections) + 1}")
        reflections.append(reflection)
        self._write_json(self.reflections_file, reflections)
    
    def get_recent_reflections(self, limit: int = 10) -> list[dict]:
        """获取最近的反思记录"""
        reflections = self._read_json(self.reflections_file)
        return reflections[-limit:]
    
    def save_strategy(self, strategy: dict[str, Any]) -> None:
        """保存策略版本"""
        strategies = self._read_json(self.strategies_file)
        strategy["timestamp"] = strategy.get("timestamp", datetime.now().isoformat())
        strategy["version"] = strategy.get("version", len(strategies) + 1)
        strategy["status"] = strategy.get("status", "active")  # active, testing, deprecated
        strategies.append(strategy)
        self._write_json(self.strategies_file, strategies)
    
    def get_active_strategies(self) -> list[dict]:
        """获取当前激活的策略"""
        strategies = self._read_json(self.strategies_file)
        return [s for s in strategies if s.get("status") == "active"]
    
    def save_experiment(self, experiment: dict[str, Any]) -> None:
        """保存实验记录"""
        experiments = self._read_json(self.experiments_file)
        experiment["timestamp"] = experiment.get("timestamp", datetime.now().isoformat())
        experiment["id"] = experiment.get("id", f"exp_{len(experiments) + 1}")
        experiment["status"] = experiment.get("status", "running")  # running, completed, failed
        experiments.append(experiment)
        self._write_json(self.experiments_file, experiments)
    
    def update_experiment_status(self, experiment_id: str, status: str, results: dict = None) -> None:
        """更新实验状态"""
        experiments = self._read_json(self.experiments_file)
        for exp in experiments:
            if exp.get("id") == experiment_id:
                exp["status"] = status
                if results:
                    exp["results"] = results
                exp["completed_at"] = datetime.now().isoformat()
                break
        self._write_json(self.experiments_file, experiments)
    
    def get_running_experiments(self) -> list[dict]:
        """获取运行中的实验"""
        experiments = self._read_json(self.experiments_file)
        return [e for e in experiments if e.get("status") == "running"]
    
    def save_metrics(self, metrics: dict[str, Any]) -> None:
        """保存评估指标"""
        all_metrics = self._read_json(self.metrics_file)
        metrics["timestamp"] = metrics.get("timestamp", datetime.now().isoformat())
        all_metrics.append(metrics)
        self._write_json(self.metrics_file, all_metrics)
    
    def get_metrics_summary(self, days: int = 7) -> dict[str, Any]:
        """获取指标摘要"""
        all_metrics = self._read_json(self.metrics_file)
        if not all_metrics:
            return {}
        
        # 计算平均值
        recent = all_metrics[-days * 10:]  # 假设每天最多10条记录
        if not recent:
            return {}
        
        summary = {
            "total_sessions": len(recent),
            "avg_quality_score": sum(m.get("quality_score", 0) for m in recent) / len(recent),
            "avg_student_satisfaction": sum(m.get("student_satisfaction", 0) for m in recent) / len(recent),
            "avg_knowledge_mastery": sum(m.get("knowledge_mastery", 0) for m in recent) / len(recent),
        }
        
        return summary
    
    def get_evolution_stats(self) -> dict[str, Any]:
        """获取进化统计信息"""
        return {
            "total_reflections": len(self._read_json(self.reflections_file)),
            "total_strategies": len(self._read_json(self.strategies_file)),
            "active_strategies": len(self.get_active_strategies()),
            "total_experiments": len(self._read_json(self.experiments_file)),
            "running_experiments": len(self.get_running_experiments()),
        }
