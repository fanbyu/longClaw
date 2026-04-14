# HERMES 自进化系统 - 快速开始指南

## ✅ 已完成的功能

### 1. 核心模块
- ✅ `mathclaw/evolution/` 目录创建
- ✅ EvolutionStore 数据存储系统
- ✅ SessionQualityMetrics 会话质量评估
- ✅ EvolutionMetrics 进化效果指标
- ✅ SelfReflectionEngine 自我反思引擎

### 2. 集成到系统
- ✅ Agent Loop 自动触发反思（会话 ≥ 4 条消息）
- ✅ 后台异步执行，不阻塞响应
- ✅ 控制台 API 端点（3个）

### 3. 测试验证
- ✅ 所有单元测试通过
- ✅ 数据持久化正常
- ✅ API 接口可用

---

## 🚀 立即体验

### 方法 1：通过 CLI 对话触发

1. **打开终端**，运行：
```bash
.\.venv\Scripts\python.exe -m mathclaw.cli chat
```

2. **进行至少 4 轮对话**，例如：
```
你: 请讲解二次函数的顶点式
AI: [回答]
你: 能举个例子吗？
AI: [回答]
你: 如果 a<0 会怎样？
AI: [回答]
你: 谢谢，我明白了
AI: [回答]
```

3. **会话结束后**，HERMES 会自动在后台进行反思

4. **查看反思结果**：
```bash
# 访问 API
curl http://localhost:6006/api/hermes/reflections?limit=5
```

### 方法 2：通过网页控制台

1. **打开浏览器**访问：http://localhost:6006

2. **在解题工作台中进行对话**（至少 4 条消息）

3. **对话完成后**，系统自动触发反思

4. **查看进化数据**（需要前端页面支持，目前可通过 API 查看）：
   - 反思记录: `http://localhost:6006/api/hermes/reflections`
   - 统计数据: `http://localhost:6006/api/hermes/stats`
   - 指标详情: `http://localhost:6006/api/hermes/metrics?days=7`

### 方法 3：运行测试脚本

```bash
.\.venv\Scripts\python.exe test_hermes.py
```

这会创建模拟数据并验证所有功能。

---

## 📊 查看 HERMES 数据

### 查看反思记录

```powershell
# PowerShell
Invoke-RestMethod -Uri "http://localhost:6006/api/hermes/reflections?limit=3" | ConvertTo-Json -Depth 5
```

返回示例：
```json
{
  "reflections": [
    {
      "id": "reflection_1",
      "session_id": "web:mathclaw-console:xxx",
      "timestamp": "2026-04-10T15:00:00",
      "quality_metrics": {
        "overall_quality_score": 0.82,
        "completeness_score": 0.8,
        "accuracy_score": 0.9,
        "clarity_score": 0.75,
        "engagement_score": 0.85
      },
      "improvement_areas": [
        {
          "area": "讲解清晰度",
          "current_score": 0.75,
          "target_score": 0.9,
          "suggestion": "使用更多结构化表达和具体示例",
          "priority": "high"
        }
      ],
      "evolution_hypotheses": [
        {
          "type": "strategy_adjustment",
          "description": "采用'先框架后细节'的讲解策略",
          "expected_impact": "提高清晰度评分 20-25%",
          "confidence": 0.75
        }
      ]
    }
  ],
  "count": 1
}
```

### 查看统计摘要

```powershell
Invoke-RestMethod -Uri "http://localhost:6006/api/hermes/stats" | ConvertTo-Json -Depth 3
```

返回示例：
```json
{
  "stats": {
    "total_reflections": 5,
    "total_strategies": 1,
    "active_strategies": 1,
    "total_experiments": 0,
    "running_experiments": 0
  },
  "summary": {
    "total_sessions": 5,
    "avg_quality_score": 0.79,
    "avg_student_satisfaction": 0.0,
    "avg_knowledge_mastery": 0.0
  }
}
```

### 直接查看数据文件

所有数据存储在 `workspace/evolution/` 目录：

```powershell
# 查看反思记录
Get-Content workspace/evolution/reflections.json | ConvertFrom-Json | ConvertTo-Json -Depth 5

# 查看策略
Get-Content workspace/evolution/strategies.json

# 查看实验
Get-Content workspace/evolution/experiments.json

# 查看指标
Get-Content workspace/evolution/metrics.json
```

---

## 🔍 理解输出

### 质量评分解读

| 评分范围 | 含义 | 建议 |
|---------|------|------|
| 0.9-1.0 | 优秀 | 保持当前策略 |
| 0.7-0.9 | 良好 | 小幅优化 |
| 0.5-0.7 | 一般 | 需要改进 |
| < 0.5 | 较差 | 重点优化 |

### 改进领域优先级

- **high**: 立即关注，显著影响学习效果
- **medium**: 计划改进，中等影响
- **low**: 可选优化，轻微影响

### 进化假设置信度

- **0.8-1.0**: 高置信度，建议优先测试
- **0.6-0.8**: 中等置信度，值得尝试
- **0.4-0.6**: 低置信度，谨慎实验
- **< 0.4**: 需更多数据验证

---

## 💡 实用技巧

### 1. 加速数据积累

如果你想快速看到 HERMES 的效果：

```python
# 运行这个脚本生成模拟数据
python -c "
from pathlib import Path
from mathclaw.evolution.store import EvolutionStore
import json

store = EvolutionStore(Path('./workspace'))

# 添加多条模拟反思
for i in range(10):
    store.save_reflection({
        'session_id': f'test_session_{i}',
        'quality_metrics': {
            'overall_quality_score': 0.7 + i * 0.02,
            'completeness_score': 0.75,
            'accuracy_score': 0.8,
            'clarity_score': 0.7,
            'engagement_score': 0.75
        },
        'improvement_areas': [],
        'evolution_hypotheses': []
    })

print('Added 10 mock reflections')
"
```

### 2. 重置 HERMES 数据

如果想从头开始：

```powershell
# 删除进化数据
Remove-Item workspace/evolution/*.json
```

### 3. 监控后台任务

查看日志中的 HERMES 活动：

```
2026-04-10 15:11:23.423 | DEBUG | mathclaw.agent.loop:_reflect_on_completed_session - HERMES: Starting self-reflection for session web:mathclaw-console:xxx
2026-04-10 15:11:25.100 | INFO  | mathclaw.agent.loop:_reflect_on_completed_session - HERMES: Self-reflection completed for session web:mathclaw-console:xxx
```

---

## 🎯 下一步行动

### 立即可做
1. ✅ 进行几次对话，观察自动反思
2. ✅ 查看 API 返回的数据
3. ✅ 理解质量评分的含义

### 短期规划（1-2周）
- [ ] 在前端添加 HERMES 监控面板
- [ ] 实现策略版本管理
- [ ] 添加 A/B 测试框架

### 中期规划（1-2月）
- [ ] 自动化策略进化
- [ ] 多智能体协作
- [ ] 强化学习集成

---

## ❓ 常见问题

### Q: 为什么没有看到反思记录？
A: 确保会话至少有 4 条消息（2轮对话）。少于 4 条不会触发反思。

### Q: 反思会影响响应速度吗？
A: 不会。反思在后台异步执行，不影响用户看到的响应时间。

### Q: 如何禁用 HERMES？
A: 目前默认启用。如需禁用，可在 `agent/loop.py` 中注释掉反射调用代码。

### Q: 数据会占用很多空间吗？
A: 每条反思约 1-2KB。即使每天 100 次会话，一年也只需约 50MB。

### Q: 可以手动触发反思吗？
A: 可以，使用 Python API：
```python
from mathclaw.evolution.self_reflection import SelfReflectionEngine
engine = SelfReflectionEngine(Path("./workspace"))
await engine.reflect_on_session("your_session_id")
```

---

## 📚 相关文档

- [HERMES 完整文档](./HERMES.md)
- [MathClaw 主文档](../README.md)
- [API 参考](../docs/API.md)

---

**祝你使用愉快！** 🎉

如有问题或建议，欢迎反馈。
