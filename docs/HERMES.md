# HERMES 自进化系统

## 📖 简介

HERMES（**H**ierarchical **E**volutionary **R**einforcement learning for **M**ulti-agent **E**volution **S**ystem）是 MathClaw 的分层进化强化学习多智能体系统。

该系统使 MathClaw 能够：
- 🔍 **自我反思** - 自动分析会话质量，识别改进点
- 🧪 **策略进化** - 通过 A/B 测试优化教学策略
- 📊 **数据驱动** - 基于真实学习数据持续改进
- 🤖 **多智能体协作** - 支持多个专业 Agent 协同进化

## 🏗️ 架构组成

```
mathclaw/evolution/
├── __init__.py              # 模块初始化
├── store.py                 # 数据存储管理
├── metrics.py               # 评估指标定义
└── self_reflection.py       # 自我反思引擎
```

### 核心组件

#### 1. EvolutionStore (`store.py`)
负责持久化存储进化相关数据：
- `reflections.json` - 自我反思记录
- `strategies.json` - 策略版本历史
- `experiments.json` - A/B 实验记录
- `metrics.json` - 评估指标数据

#### 2. Metrics (`metrics.py`)
定义了两类核心指标：

**SessionQualityMetrics** - 会话质量指标
- 完整性评分 (completeness_score)
- 准确性评分 (accuracy_score)
- 清晰度评分 (clarity_score)
- 参与度评分 (engagement_score)
- 综合质量评分 (overall_quality_score)

**EvolutionMetrics** - 进化效果指标
- A/B 测试结果对比
- 统计显著性检验
- 学生满意度追踪
- 知识掌握度评估

#### 3. SelfReflectionEngine (`self_reflection.py`)
核心反思引擎，提供：
- 会话质量自动评估
- 改进领域识别
- 进化假设生成
- 反思摘要统计

## 🚀 使用方式

### 自动触发

HERMES 系统已集成到 Agent Loop 中，会在以下情况自动触发：

1. **会话完成后** - 当会话消息数 ≥ 4 条时
2. **后台运行** - 不阻塞正常响应
3. **异步处理** - 作为后台任务执行

```python
# 在 agent/loop.py 中自动调用
if len(session.messages) >= 4:
    self._schedule_background(
        self._reflect_on_completed_session(session.session_key)
    )
```

### 手动调用

```python
from pathlib import Path
from mathclaw.evolution.self_reflection import SelfReflectionEngine

workspace = Path("./workspace")
engine = SelfReflectionEngine(workspace)

# 对指定会话进行反思
reflection = await engine.reflect_on_session("session_id_here")

# 获取反思摘要
summary = engine.get_reflection_summary(days=7)
print(f"总反思次数: {summary['total_reflections']}")
print(f"主要改进领域: {summary['top_improvement_areas']}")
```

### API 访问

控制台提供了三个 HERMES 相关的 API 端点：

#### 1. 获取反思记录
```bash
GET /api/hermes/reflections?limit=10
```

返回示例：
```json
{
  "reflections": [
    {
      "id": "reflection_1",
      "session_id": "web:mathclaw-console:xxx",
      "timestamp": "2026-04-10T15:00:00",
      "quality_metrics": {...},
      "improvement_areas": [...],
      "evolution_hypotheses": [...]
    }
  ],
  "count": 10
}
```

#### 2. 获取进化统计
```bash
GET /api/hermes/stats
```

返回示例：
```json
{
  "stats": {
    "total_reflections": 42,
    "total_strategies": 5,
    "active_strategies": 3,
    "total_experiments": 8,
    "running_experiments": 2
  },
  "summary": {
    "total_sessions": 35,
    "avg_quality_score": 0.78,
    "avg_student_satisfaction": 0.82,
    "avg_knowledge_mastery": 0.75
  }
}
```

#### 3. 获取指标详情
```bash
GET /api/hermes/metrics?days=7
```

返回最近 7 天的平均指标。

## 📊 评估维度

### 会话质量评分算法

综合质量评分采用加权平均：

```python
overall_score = (
    completeness * 0.25 +  # 完整性权重 25%
    accuracy * 0.30 +      # 准确性权重 30%
    clarity * 0.25 +       # 清晰度权重 25%
    engagement * 0.20      # 参与度权重 20%
)
```

### 各维度评估方法

**完整性 (Completeness)**
- 是否有明确结论 (+0.5)
- 步骤数量是否充足 (+0.15~0.3)
- 会话长度是否合理 (+0.2)

**准确性 (Accuracy)**
- 是否有自我修正机制
- 会话长度异常检测
- 基础分 0.7-0.8

**清晰度 (Clarity)**
- 结构化表达 (+0.4)
- 具体示例 (+0.3)
- 数学公式使用 (+0.3)

**参与度 (Engagement)**
- 交互轮次比例 (理想 0.8-1.2)
- 学生追问次数 (+0.1)

## 🔬 A/B 测试框架

### 创建实验

```python
from mathclaw.evolution.store import EvolutionStore

store = EvolutionStore(Path("./workspace"))

experiment = {
    "name": "test_clarity_improvement",
    "description": "测试清晰度改进策略",
    "control_group": "standard_prompt_v1",
    "experimental_group": "enhanced_prompt_v2",
    "status": "running"
}

store.save_experiment(experiment)
```

### 更新实验结果

```python
store.update_experiment_status(
    experiment_id="exp_1",
    status="completed",
    results={
        "control_score": 0.70,
        "experimental_score": 0.85,
        "improvement": "21.4%",
        "is_significant": True
    }
)
```

## 🎯 进化假设类型

系统会自动生成以下类型的进化假设：

### 1. Prompt Enhancement (提示词增强)
- 修改系统提示词
- 增加特定约束条件
- 优化输出格式要求

### 2. Strategy Adjustment (策略调整)
- 改变讲解顺序
- 调整互动频率
- 优化工具使用时机

### 3. Interaction Pattern (交互模式)
- 插入引导性问题
- 增加检查点确认
- 调整反馈节奏

### 4. Knowledge Specialization (知识专业化)
- 创建知识点专用模板
- 针对特定题型的策略
- 领域专家 Agent 孵化

## 📈 监控与可视化

### 查看进化进度

访问控制台 API 或直接在浏览器中打开：

```
http://localhost:6006/api/hermes/stats
http://localhost:6006/api/hermes/reflections?limit=20
```

### 关键指标看板

建议监控的核心指标：
- 平均会话质量评分趋势
- 学生满意度变化
- 知识掌握度提升
- 活跃策略数量
- 正在进行的实验数

## 🔧 配置选项

在 `config.json` 中添加 HERMES 配置（未来版本）：

```json
{
  "hermes": {
    "enabled": true,
    "auto_reflection": true,
    "min_session_messages": 4,
    "reflection_interval_hours": 24,
    "ab_test_min_samples": 10,
    "evolution_threshold": 0.75,
    "max_concurrent_experiments": 3
  }
}
```

## 🧪 测试

运行测试套件验证系统功能：

```bash
python test_hermes.py
```

预期输出：
```
============================================================
HERMES Evolution System - Test Suite
============================================================
[Test 1] Initializing EvolutionStore...
✓ EvolutionStore initialized successfully
...
All tests passed! ✓
============================================================
```

## 🚧 未来规划

### 阶段 2：策略进化引擎
- [ ] 自动创建策略变体
- [ ] A/B 测试自动化框架
- [ ] 策略效果统计分析
- [ ] 最优策略自动选择

### 阶段 3：多智能体协作
- [ ] 专家 Agent 孵化机制
- [ ] 智能路由分配
- [ ] 跨 Agent 知识共享
- [ ] 协作效果评估

### 阶段 4：强化学习集成
- [ ] 奖励函数设计
- [ ] 策略梯度优化
- [ ] 在线学习能力
- [ ] 迁移学习支持

## 📝 数据文件说明

所有进化数据存储在 `workspace/evolution/` 目录下：

```
workspace/evolution/
├── reflections.json    # 自我反思记录（每次会话后生成）
├── strategies.json     # 策略版本历史（包含状态标记）
├── experiments.json    # A/B 实验记录（含测试结果）
└── metrics.json        # 评估指标时间序列
```

### 数据安全

- ✅ 所有数据本地存储
- ✅ 不包含敏感个人信息
- ✅ 可随时删除重置
- ✅ 支持数据导出备份

## 🤝 贡献指南

欢迎为 HERMES 系统贡献新功能：

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'Add amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 开启 Pull Request

## 📄 许可证

HERMES 系统与 MathClaw 一样，采用 MIT 许可证。

---

**注意**: HERMES 系统目前处于 v1.0 阶段，核心自我反思功能已完成，策略进化和多智能体协作功能将在后续版本中逐步实现。
