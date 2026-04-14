# HARNESS 自适应系统

## 📖 简介

HARNESS（**H**ierarchical **A**daptive **R**einforcement learning for **N**ested **E**volutionary **S**ystems）是 MathClaw 的分层自适应强化学习嵌套进化系统。

作为 HERMES 的增强模块，HARNESS 提供**实时自适应能力**，在对话进行中动态监测和调整教学策略。

### HERMES vs HARNESS

| 特性 | HERMES | HARNESS |
|------|--------|---------|
| **时机** | 会话后反思 | 会话中适应 |
| **方式** | 离线批处理 | 在线实时监测 |
| **粒度** | 会话级别 | 多粒度（消息/会话/主题/长期） |
| **重点** | 历史数据分析 | 即时干预和预测 |
| **作用** | 长期策略优化 | 短期质量保障 |

**两者互补**：HERMES 负责宏观策略进化，HARNESS 负责微观实时调整。

---

## 🏗️ 架构组成

```
mathclaw/evolution/harness/
├── __init__.py                    # 模块初始化
├── adaptive_controller.py         # 自适应控制器（核心）
└── multi_granularity.py           # 多粒度分析器
```

### 核心组件

#### 1. AdaptiveController (`adaptive_controller.py`)

**功能：**
- 🔍 实时质量监测 - 每 N 条消息评估一次
- 😕 困惑信号检测 - 识别学生的困惑迹象
- 🔄 动态策略切换 - 根据情况即时调整
- ⚡ 即时干预机制 - 在问题恶化前主动干预

**检测维度：**
- 关键词匹配（"不懂"、"为什么"等）
- 重复提问模式
- 简短负面反馈
- 响应质量指标

**调整策略库：**
```python
{
    "low_clarity": "增强清晰度模式",
    "student_confused": "详细讲解模式",
    "low_engagement": "互动增强模式",
    "repetitive_errors": "错误预防模式"
}
```

#### 2. MultiGranularityAnalyzer (`multi_granularity.py`)

**四级分析粒度：**

1. **Message-level（消息级）**
   - 单条回复质量评估
   - 相关性、清晰度、完整性、结构性

2. **Session-level（会话级）**
   - 单次对话效果分析
   - 复用 HERMES 反思结果

3. **Topic-level（主题级）**
   - 特定知识点掌握情况
   - 学习趋势分析
   - 顽固难点识别

4. **Long-term-level（长期级）**
   - 整体学习轨迹
   - 学习风格推断
   - 能力发展图谱

---

## 🚀 使用方式

### 自动触发

HARNESS 已集成到 Agent Loop 中，会自动运行：

1. **实时监测** - 每 3 条消息检查一次会话质量
2. **困惑检测** - 识别学生的困惑信号
3. **自动调整** - 发现问题时触发相应策略

```python
# 在 agent/loop.py 中自动调用
if current_message_count >= 2:
    adjustment = await self.harness_controller.monitor_and_adapt(
        session.session_key,
        current_message_count,
        recent_messages
    )
```

### 手动调用

```python
from pathlib import Path
from mathclaw.evolution.harness.adaptive_controller import AdaptiveController
from mathclaw.evolution.harness.multi_granularity import MultiGranularityAnalyzer

workspace = Path("./workspace")

# 自适应控制器
controller = AdaptiveController(workspace)
adjustment = await controller.monitor_and_adapt(
    session_id="web:mathclaw-console:xxx",
    message_count=6,
    recent_messages=[...]
)

# 多粒度分析器
analyzer = MultiGranularityAnalyzer(workspace)

# 消息级分析
msg_analysis = await analyzer.analyze_message_level(message)

# 综合分析
comprehensive = await analyzer.comprehensive_analysis(
    session_id="xxx",
    topic="二次函数",
    student_id="default"
)
```

### API 访问

控制台提供了两个 HARNESS 相关的 API 端点：

#### 1. 获取调整统计
```bash
GET /api/harness/adjustments
```

返回示例：
```json
{
  "total_sessions_monitored": 15,
  "total_adjustments_made": 8,
  "avg_adjustments_per_session": 0.53,
  "adjustment_types": {
    "student_confused": 3,
    "low_clarity": 4,
    "low_engagement": 1
  }
}
```

#### 2. 获取多粒度分析
```bash
GET /api/harness/analysis?topic=二次函数&student_id=default
```

返回示例：
```json
{
  "timestamp": "2026-04-10T15:20:00",
  "analyses": {
    "session": {...},
    "topic": {
      "granularity": "topic",
      "topic": "二次函数",
      "period_days": 30,
      "total_sessions": 5,
      "average_quality": 0.78,
      "trend": "improving",
      "common_issues": ["讲解清晰度", "互动不足"]
    },
    "long_term": {
      "granularity": "long_term",
      "student_id": "default",
      "period_days": 90,
      "total_sessions_analyzed": 25,
      "average_quality": 0.75,
      "learning_style": "interactive_learner",
      "progress_summary": {
        "early_period_avg": 0.68,
        "recent_period_avg": 0.82,
        "improvement_percentage": 20.6,
        "trend": "positive"
      }
    }
  },
  "recommendations": [
    "当前学习状态良好，继续保持"
  ]
}
```

---

## 📊 核心算法

### 困惑信号检测

```python
检测维度：
1. 关键词匹配
   - 中文："不懂"、"不明白"、"为什么"、"能再解释"
   - 英文："confused"、"don't understand"、"can you explain"

2. 重复提问模式
   - 计算文本相似度 > 0.7
   - 连续 2+ 次相似提问

3. 简短负面反馈
   - 长度 < 10 字符
   - 包含："不对"、"错了"、"wrong"、"no"
```

### 质量评估模型

**消息级质量评分：**
```python
overall_quality = (
    relevance * 0.3 +      # 相关性 30%
    clarity * 0.3 +        # 清晰度 30%
    completeness * 0.2 +   # 完整性 20%
    structure * 0.2        # 结构性 20%
)
```

**各维度评估方法：**

- **相关性**：是否包含回答性语言
- **清晰度**：结构化标记、示例、公式使用
- **完整性**：是否有结论、长度是否合适
- **结构性**：段落分隔、列表使用

### 学习风格推断

```python
基于互动参与度：
- interactive_learner（互动型）: 高 engagement > 60%
- independent_learner（独立型）: 低 engagement < 30%
- balanced_learner（平衡型）: 中等 engagement 30-60%
```

---

## 🎯 调整策略详解

### 1. 增强清晰度模式 (low_clarity)

**触发条件：** 结构评分 < 0.5

**执行动作：**
- ✅ 增加结构化标记（步骤1、2、3）
- ✅ 添加具体示例
- ✅ 使用类比说明

**预期效果：** 清晰度提升 20-30%

### 2. 详细讲解模式 (student_confused)

**触发条件：** 检测到困惑信号

**执行动作：**
- ✅ 放慢节奏，分步讲解
- ✅ 增加检查点确认理解
- ✅ 提供更多背景知识

**优先级：** Critical（最高）

### 3. 互动增强模式 (low_engagement)

**触发条件：** 交互平衡评分 < 0.5

**执行动作：**
- ✅ 插入引导性问题
- ✅ 邀请学生参与推导
- ✅ 设置小挑战

**预期效果：** 参与度提升 25-35%

### 4. 错误预防模式 (repetitive_errors)

**触发条件：** 识别到重复错误模式

**执行动作：**
- ✅ 强调常见陷阱
- ✅ 增加验证步骤
- ✅ 提供对比案例

**应用场景：** 学生在同一类型问题上反复出错

---

## 📈 监控与可视化

### 查看实时调整

```powershell
# PowerShell
Invoke-RestMethod "http://localhost:6006/api/harness/adjustments"
```

### 查看综合分析

```powershell
# 主题级分析
Invoke-RestMethod "http://localhost:6006/api/harness/analysis?topic=二次函数"

# 长期分析
Invoke-RestMethod "http://localhost:6006/api/harness/analysis?student_id=default"
```

### 日志监控

查看 HARNESS 活动日志：

```
2026-04-10 15:20:47.553 | DEBUG | harness.adaptive_controller:_detect_confusion_signals - HARNESS: Confusion keyword detected
2026-04-10 15:20:47.600 | INFO  | harness.adaptive_controller:monitor_and_adapt - HARNESS: Applied real-time adjustment: 详细讲解模式
```

---

## 🔧 配置选项

### 调整监测参数

在 `adaptive_controller.py` 中修改：

```python
self.monitoring_interval = 3  # 每3条消息检查一次
self.quality_threshold = 0.6  # 质量警戒阈值
```

### 自定义困惑关键词

```python
self.confusion_keywords = [
    "不懂", "不明白", "为什么",  # 添加更多...
]
```

### 调整策略权重

```python
# 在 _assess_current_quality 中调整
metrics["overall_quality"] = (
    metrics["response_length"] * 0.2 +      # 修改权重
    metrics["structure_presence"] * 0.3 +
    metrics["example_usage"] * 0.25 +
    metrics["interaction_balance"] * 0.25
)
```

---

## 🧪 测试

运行测试套件：

```bash
python test_harness.py
```

预期输出：
```
============================================================
HARNESS Adaptive System - Test Suite
============================================================
[Test 1] Initializing AdaptiveController...
✓ AdaptiveController initialized successfully
...
All tests passed! ✓
============================================================
```

---

## 🚧 未来规划

### Phase 2: 预测性进化
- [ ] 学习瓶颈预测
- [ ] 知识点难度预判
- [ ] 主动性策略生成

### Phase 3: 迁移学习
- [ ] 跨领域知识迁移
- [ ] 成功策略复用
- [ ] 跨学生经验共享

### Phase 4: 元学习
- [ ] 策略有效性评估
- [ ] 元策略生成
- [ ] 自适应学习率优化

---

## 💡 最佳实践

### 1. 结合 HERMES 使用

```
HERMES（宏观） + HARNESS（微观） = 完整进化系统

HERMES: 会话后反思 → 长期策略优化
HARNESS: 会话中监测 → 即时质量保障
```

### 2. 监控关键指标

重点关注：
- 调整频率（过高可能说明基础策略有问题）
- 困惑检测准确率
- 调整后质量改善程度

### 3. 渐进式优化

建议顺序：
1. 先观察 HARNESS 的检测和调整
2. 根据统计数据优化检测阈值
3. 完善调整策略库
4. 扩展到预测和迁移学习

---

## 📝 数据说明

HARNESS 目前主要在内存中运行，不持久化存储调整历史（未来版本会添加）。

如需查看历史调整，可通过：
```python
controller.get_session_adjustments(session_id)
controller.get_adjustment_statistics()
```

---

## 🤝 与 HERMES 的协作

```mermaid
graph LR
    A[学生消息] --> B[HARNESS 实时监测]
    B --> C{需要调整?}
    C -->|是| D[即时策略调整]
    C -->|否| E[继续对话]
    D --> E
    E --> F[会话结束]
    F --> G[HERMES 反思]
    G --> H[策略进化]
    H --> I[更新基础策略]
    I --> B
```

**协作流程：**
1. HARNESS 在对话中实时监测和调整
2. 会话结束后 HERMES 进行深度反思
3. HERMES 的反思结果用于优化 HARNESS 的基础策略
4. 形成闭环持续改进

---

## 📄 许可证

HARNESS 系统与 MathClaw 一样，采用 MIT 许可证。

---

**注意**: HARNESS 系统目前处于 v1.0 阶段，核心自适应控制和多粒度分析功能已完成，预测性进化和迁移学习功能将在后续版本中逐步实现。
