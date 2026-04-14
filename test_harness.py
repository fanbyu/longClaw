"""
Test script for HARNESS adaptive system
测试 HARNESS 自适应系统
"""

import asyncio
from pathlib import Path


async def test_harness_system():
    """测试 HARNESS 系统的核心功能"""
    
    print("=" * 60)
    print("HARNESS Adaptive System - Test Suite")
    print("=" * 60)
    
    workspace = Path("./workspace")
    workspace.mkdir(exist_ok=True)
    
    # Test 1: Initialize AdaptiveController
    print("\n[Test 1] Initializing AdaptiveController...")
    from mathclaw.evolution.harness.adaptive_controller import AdaptiveController
    
    controller = AdaptiveController(workspace)
    print("✓ AdaptiveController initialized successfully")
    
    # Test 2: Test confusion detection
    print("\n[Test 2] Testing confusion signal detection...")
    test_messages = [
        {"role": "user", "content": "我不懂这个概念"},
        {"role": "assistant", "content": "让我解释一下..."},
        {"role": "user", "content": "能再详细说明吗？"},
    ]
    
    confusion_detected = controller._detect_confusion_signals(test_messages)
    print(f"✓ Confusion detection result: {confusion_detected}")
    
    # Test 3: Test quality assessment
    print("\n[Test 3] Testing quality assessment...")
    quality_metrics = await controller._assess_current_quality(test_messages)
    print(f"✓ Quality metrics: {quality_metrics}")
    
    # Test 4: Test adjustment triggering
    print("\n[Test 4] Testing adjustment triggering...")
    adjustment = await controller._trigger_immediate_adjustment(
        "test_session_001",
        "student_confused",
        quality_metrics
    )
    print(f"✓ Adjustment triggered: {adjustment['strategy_name']}")
    print(f"  Actions: {adjustment['actions']}")
    
    # Test 5: Record and retrieve adjustments
    print("\n[Test 5] Testing adjustment recording...")
    controller._record_adjustment("test_session_001", adjustment)
    adjustments = controller.get_session_adjustments("test_session_001")
    print(f"✓ Recorded {len(adjustments)} adjustment(s)")
    
    # Test 6: Get adjustment statistics
    print("\n[Test 6] Getting adjustment statistics...")
    stats = controller.get_adjustment_statistics()
    print(f"✓ Statistics:")
    for key, value in stats.items():
        print(f"  - {key}: {value}")
    
    # Test 7: Initialize MultiGranularityAnalyzer
    print("\n[Test 7] Initializing MultiGranularityAnalyzer...")
    from mathclaw.evolution.harness.multi_granularity import MultiGranularityAnalyzer
    
    analyzer = MultiGranularityAnalyzer(workspace)
    print("✓ MultiGranularityAnalyzer initialized successfully")
    
    # Test 8: Test message-level analysis
    print("\n[Test 8] Testing message-level analysis...")
    test_message = {
        "role": "assistant",
        "content": "首先，我们来看步骤1：确定定义域。例如，对于函数 f(x) = 1/x，分母不能为零。"
    }
    
    msg_analysis = await analyzer.analyze_message_level(test_message)
    print(f"✓ Message analysis completed:")
    print(f"  - Overall quality: {msg_analysis['overall_quality']:.2f}")
    print(f"  - Issues: {msg_analysis['issues']}")
    
    # Test 9: Test topic-level analysis
    print("\n[Test 9] Testing topic-level analysis...")
    topic_analysis = await analyzer.analyze_topic_level("二次函数", days=30)
    print(f"✓ Topic analysis completed:")
    print(f"  - Status: {topic_analysis.get('status', 'N/A')}")
    if topic_analysis.get('total_sessions'):
        print(f"  - Total sessions: {topic_analysis['total_sessions']}")
        print(f"  - Average quality: {topic_analysis['average_quality']}")
        print(f"  - Trend: {topic_analysis['trend']}")
    
    # Test 10: Test long-term analysis
    print("\n[Test 10] Testing long-term analysis...")
    long_term_analysis = await analyzer.analyze_long_term_level("default", days=90)
    print(f"✓ Long-term analysis completed:")
    print(f"  - Status: {long_term_analysis.get('status', 'N/A')}")
    if long_term_analysis.get('total_sessions_analyzed'):
        print(f"  - Sessions analyzed: {long_term_analysis['total_sessions_analyzed']}")
        print(f"  - Average quality: {long_term_analysis['average_quality']}")
        print(f"  - Learning style: {long_term_analysis.get('learning_style', 'N/A')}")
    
    # Test 11: Comprehensive analysis
    print("\n[Test 11] Testing comprehensive analysis...")
    comprehensive = await analyzer.comprehensive_analysis(
        session_id="test_session_001",
        topic="二次函数",
        student_id="default"
    )
    print(f"✓ Comprehensive analysis completed:")
    print(f"  - Analyses performed: {list(comprehensive['analyses'].keys())}")
    print(f"  - Recommendations: {len(comprehensive.get('recommendations', []))}")
    for rec in comprehensive.get('recommendations', [])[:3]:
        print(f"    • {rec}")
    
    print("\n" + "=" * 60)
    print("All tests passed! ✓")
    print("=" * 60)
    
    return True


if __name__ == "__main__":
    try:
        asyncio.run(test_harness_system())
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
