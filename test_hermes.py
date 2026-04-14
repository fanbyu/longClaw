"""
Test script for HERMES evolution system
测试 HERMES 进化系统
"""

import asyncio
from pathlib import Path
from datetime import datetime


async def test_hermes_system():
    """测试 HERMES 系统的核心功能"""
    
    print("=" * 60)
    print("HERMES Evolution System - Test Suite")
    print("=" * 60)
    
    workspace = Path("./workspace")
    workspace.mkdir(exist_ok=True)
    
    # Test 1: Initialize EvolutionStore
    print("\n[Test 1] Initializing EvolutionStore...")
    from mathclaw.evolution.store import EvolutionStore
    
    store = EvolutionStore(workspace)
    print("✓ EvolutionStore initialized successfully")
    
    # Test 2: Save and retrieve reflections
    print("\n[Test 2] Testing reflection storage...")
    test_reflection = {
        "session_id": "test_session_001",
        "quality_metrics": {
            "overall_quality_score": 0.75,
            "completeness_score": 0.8,
            "accuracy_score": 0.7,
            "clarity_score": 0.75,
            "engagement_score": 0.7,
        },
        "improvement_areas": [
            {
                "area": "解答完整性",
                "current_score": 0.8,
                "target_score": 0.9,
                "suggestion": "增加更多解题步骤",
                "priority": "medium"
            }
        ],
        "evolution_hypotheses": [
            {
                "type": "prompt_enhancement",
                "description": "在提示词中强调详细步骤",
                "expected_impact": "提高完整性评分 10%",
                "confidence": 0.7
            }
        ]
    }
    
    store.save_reflection(test_reflection)
    print("✓ Reflection saved")
    
    reflections = store.get_recent_reflections(limit=5)
    print(f"✓ Retrieved {len(reflections)} reflection(s)")
    
    # Test 3: Save and retrieve strategies
    print("\n[Test 3] Testing strategy storage...")
    test_strategy = {
        "name": "enhanced_explanation_v1",
        "description": "增强版讲解策略",
        "version": 1,
        "status": "active"
    }
    
    store.save_strategy(test_strategy)
    print("✓ Strategy saved")
    
    strategies = store.get_active_strategies()
    print(f"✓ Retrieved {len(strategies)} active strategy/strategies")
    
    # Test 4: Save and retrieve experiments
    print("\n[Test 4] Testing experiment storage...")
    test_experiment = {
        "name": "ab_test_clarity_improvement",
        "description": "清晰度改进 A/B 测试",
        "control_group": "standard_prompt",
        "experimental_group": "enhanced_prompt",
        "status": "running"
    }
    
    store.save_experiment(test_experiment)
    print("✓ Experiment saved")
    
    running = store.get_running_experiments()
    print(f"✓ Retrieved {len(running)} running experiment(s)")
    
    # Update experiment status
    if running:
        exp_id = running[0]["id"]
        store.update_experiment_status(
            exp_id, 
            "completed",
            results={"improvement": "15%"}
        )
        print(f"✓ Updated experiment {exp_id} status to completed")
    
    # Test 5: Save and retrieve metrics
    print("\n[Test 5] Testing metrics storage...")
    test_metrics = {
        "quality_score": 0.78,
        "student_satisfaction": 0.82,
        "knowledge_mastery": 0.75,
    }
    
    store.save_metrics(test_metrics)
    print("✓ Metrics saved")
    
    summary = store.get_metrics_summary(days=7)
    print(f"✓ Metrics summary: {summary}")
    
    # Test 6: Get evolution stats
    print("\n[Test 6] Getting evolution statistics...")
    stats = store.get_evolution_stats()
    print(f"✓ Evolution stats:")
    for key, value in stats.items():
        print(f"  - {key}: {value}")
    
    # Test 7: Test SelfReflectionEngine
    print("\n[Test 7] Testing SelfReflectionEngine...")
    from mathclaw.evolution.self_reflection import SelfReflectionEngine
    
    engine = SelfReflectionEngine(workspace)
    print("✓ SelfReflectionEngine initialized")
    
    # Get reflection summary
    summary = engine.get_reflection_summary(days=7)
    print(f"✓ Reflection summary generated:")
    print(f"  - Total reflections: {summary['total_reflections']}")
    print(f"  - Top improvement areas: {len(summary.get('top_improvement_areas', []))}")
    print(f"  - Recent hypotheses: {len(summary.get('recent_hypotheses', []))}")
    
    # Test 8: Test metrics classes
    print("\n[Test 8] Testing metrics dataclasses...")
    from mathclaw.evolution.metrics import SessionQualityMetrics, EvolutionMetrics
    
    quality = SessionQualityMetrics(
        session_id="test_002",
        completeness_score=0.8,
        accuracy_score=0.9,
        clarity_score=0.7,
        engagement_score=0.85,
    )
    
    overall = quality.calculate_overall_score()
    print(f"✓ Session quality calculated: {overall:.2f}")
    
    evolution = EvolutionMetrics(
        control_group_score=0.70,
        experimental_group_score=0.82,
        sample_size_control=15,
        sample_size_experimental=15,
    )
    
    evolution.calculate_improvement()
    print(f"✓ Evolution improvement: {evolution.improvement_percentage:.1f}%")
    print(f"✓ Is significant: {evolution.is_significant}")
    
    print("\n" + "=" * 60)
    print("All tests passed! ✓")
    print("=" * 60)
    
    return True


if __name__ == "__main__":
    try:
        asyncio.run(test_hermes_system())
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
