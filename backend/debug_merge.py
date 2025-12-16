import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from managers.config_manager import ConfigManager
from managers.file_manager import FileManager
from managers.merge_manager import MergeManager
from managers.state_manager import StateManager

def debug_check():
    config = ConfigManager("config/default_config.yaml")
    file_mgr = FileManager(config)
    state = StateManager(file_mgr.get_state_file_path(), file_mgr.get_progress_file_path())
    merger = MergeManager(config, file_mgr, state)

    print("--- Checking Stage 4 Files ---")
    for i in range(1, 4):
        path = file_mgr.get_stage_video_path(4, i)
        exists = os.path.exists(path)
        print(f"Stage 4 Video {i}: {path} -> {exists}")

    print("\n--- Checking Stage 5 Files ---")
    for i in range(1, 4):
        path = file_mgr.get_stage_video_path(5, i)
        exists = os.path.exists(path)
        print(f"Stage 5 Video {i}: {path} -> {exists}")

    print("\n--- Attempting Final Merge ---")
    srt_path = os.path.join(config.get_path("final"), "subtitles.srt")
    if not os.path.exists(srt_path):
        print("SRT file missing, creating dummy")
        with open(srt_path, "w", encoding="utf-8") as f: f.write("")
        
    merger.process_final(srt_path)

if __name__ == "__main__":
    debug_check()
