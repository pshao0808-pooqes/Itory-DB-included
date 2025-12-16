import os
import sys
import shutil

# 프로젝트 루트 경로 추가
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from orchestrator import Orchestrator

def test_persistence():
    print("🚀 Testing State Persistence...")
    
    # Clean up previous state
    if os.path.exists("output/state.json"):
        os.remove("output/state.json")
    
    # 1. Initialize Orchestrator and add data
    print("\n1️⃣ Initializing Orchestrator (Run 1)...")
    orch1 = Orchestrator()
    orch1.stage_stories = ["Story for Stage 1", "Story for Stage 2"]
    orch1._save_progress()
    print(f"   Saved stories: {orch1.stage_stories}")
    print(f"   State file path: {orch1.state.state_file}")

    if os.path.exists(orch1.state.state_file):
        print(f"   ✅ State file exists: {orch1.state.state_file}")
        with open(orch1.state.state_file, 'r') as f:
            print(f"   📄 Content: {f.read()[:100]}...")
    else:
        print(f"   ❌ State file does NOT exist: {orch1.state.state_file}")
    
    # 2. Re-initialize Orchestrator
    print("\n2️⃣ Re-initializing Orchestrator (Run 2)...")
    orch2 = Orchestrator()
    print(f"   State file path 2: {orch2.state.state_file}")
    print(f"   Loaded stories: {orch2.stage_stories}")
    
    # 3. Verify
    if orch2.stage_stories == ["Story for Stage 1", "Story for Stage 2"]:
        print("\n✅ SUCCESS! State persisted correctly.")
    else:
        print(f"\n❌ FAILURE! Expected ['Story for Stage 1', 'Story for Stage 2'], got {orch2.stage_stories}")

if __name__ == "__main__":
    test_persistence()
