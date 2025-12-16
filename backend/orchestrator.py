# ==================================================================================
# orchestrator.py - 새로운 5막 워크플로우 오케스트레이터 (art_style 파라미터 추가)
# ==================================================================================

import os
from typing import List, Optional
from dotenv import load_dotenv
from google import genai

try:
    from elevenlabs.client import ElevenLabs
    ELEVENLABS_AVAILABLE = True
except ImportError:
    ELEVENLABS_AVAILABLE = False

from managers.subtitle_manager import SubtitleManager
from managers import (
    ConfigManager,
    FileManager,
    StateManager,
    MediaGenerator,
    MergeManager,
    StoryHelper,
    StoryManager,
)
from utils.user_interaction import UserInteraction

from agents import (
    GuardianAgent,
    ScenarioAgent,
    ArtDirectorAgent,
    MotionDirectorAgent,
    EpilogueDirectorAgent,
)


class Orchestrator:
    """
    새로운 5막 워크플로우 오케스트레이터
    - 웹에서 선택한 art_style 동적 적용
    """
    
    def __init__(self, config_path: str = "config/default_config.yaml", art_style: str = "pixar"):
        load_dotenv()
        
        # 웹에서 선택한 스타일 저장
        self.art_style = art_style
        print(f"🎨 선택된 스타일: {art_style}")
        
        # 설정 및 매니저
        self.config = ConfigManager(config_path)
        self.file_mgr = FileManager(self.config)
        self.state = StateManager(
            state_file=self.file_mgr.get_state_file_path(),
            progress_file=self.file_mgr.get_progress_file_path()
        )
        self.state.load_progress()
        
        # AI 에이전트
        self.guardian = GuardianAgent(self.config)
        self.scenario_agent = ScenarioAgent(self.config)
        self.art_director = ArtDirectorAgent(self.config)
        self.motion_director = MotionDirectorAgent(self.config)
        self.epilogue_director = EpilogueDirectorAgent(self.config)
                
        # MediaGenerator에 art_style 전달
        self.media = MediaGenerator(
            self.config, self.file_mgr, self.state,
            art_style=self.art_style,  # 핵심: 웹에서 선택한 스타일 전달
            art_director=self.art_director,
            motion_director=self.motion_director
        )
        self.merger = MergeManager(self.config, self.file_mgr, self.state)
        self.story_helper = StoryHelper(self.config)
        self.story_manager = StoryManager(self.config, self.state)
        self.ui = UserInteraction(self.config)
        self.subtitle_mgr = SubtitleManager()
        
        print("✅ 5막 워크플로우 오케스트레이터 초기화 완료")
        
        self.stage_stories: List[str] = self.state.stage_stories
        self.stage_images: List[List[str]] = []
    
    def _init_api_clients(self) -> None:
        """API 클라이언트 초기화 (사용 안 함 - 각 매니저/에이전트가 내부적으로 처리하거나 ConfigManager 사용)"""
        pass
    
    def run(self) -> None:
        """전체 파이프라인 실행"""
        try:
            self.file_mgr.ensure_all_directories()
            
            print("\n" + "="*60)
            print("🎬 흥부와 놀부 - AI 동화 생성 시작")
            print(f"🎨 스타일: {self.art_style}")
            print("="*60)
            print("\n📋 워크플로우:")
            print("   - 5개 막 (발단 → 전개 → 위기 → 절정 → 결말)")
            print("   - 각 막: 23초 (8초 영상 x 3 + 페이드)")
            print("   - 총 길이: 약 115초 (2분)")
            print("="*60)
            
            # 5막 순차 실행
            for stage_no in range(1, 6):
                stage_info = self.config.get_stage_info(stage_no)
                
                print(f"\n{'='*60}")
                print(f"📖 {stage_no}막: {stage_info.get('name', '')} - {stage_info.get('description', '')}")
                print(f"{'='*60}")
                
                success = self._run_stage(stage_no)
                
                if not success:
                    print(f"\n❌ {stage_no}막 실패. 중단합니다.")
                    self._save_progress()
                    return
                
                print(f"\n✅ {stage_no}막 완료!")
                self._save_progress()
            
            # 최종 병합
            print("\n" + "="*60)
            print("🎬 최종 마무리")
            print("="*60)
            
            self._finalize()
            
            print("\n" + "="*60)
            print("🎉🎉🎉 전체 동화 생성 완료! 🎉🎉🎉")
            print("="*60)
            print(f"\n📁 최종 영상: {self.file_mgr.get_final_video_path()}")
            
        except KeyboardInterrupt:
            print("\n\n👋 사용자 요청으로 중단합니다.")
            self._save_progress()
        except Exception as e:
            print(f"\n\n❌ 오류 발생: {e}")
            import traceback
            traceback.print_exc()
            self._save_progress()

    def generate_stage(self, stage_no: int, selected_text: str = None, progress_callback=None) -> bool:
        """
        API 트리거용 단일 스테이지 생성
        :param progress_callback: 진행률(int)을 인자로 받는 콜백 함수
        """
        print(f"\n{'='*60}")
        print(f"🎬 API Trigger: Stage {stage_no} 생성 시작")
        print(f"{'='*60}")
        
        if progress_callback:
            progress_callback(5)

        try:
            self.file_mgr.ensure_all_directories()
            
            # 1. 스토리 결정
            story = ""
            history = " ".join(self.stage_stories) if self.stage_stories else ""
            
            if stage_no == 1:
                print("\n1️⃣ 1막 스토리 자동 생성 중...")
                # 1막은 자동 생성이지만, 만약 selected_text가 들어오면 그걸 쓴다 (유연성)
                if selected_text:
                    story = selected_text
                else:
                    story = self.story_helper.generate_stage_story(stage_no, history)
            
            elif stage_no == 5:
                print("\n1️⃣ 5막 결말 생성 중...")
                epilogue_data = self.epilogue_director.generate_ending(
                    all_stories=self.stage_stories,
                    user_choices=[] 
                )
                story = epilogue_data["ending_story"]
                print(f"   📖 교훈: {epilogue_data.get('moral_lesson', 'N/A')}")

            else:
                # 2~4막: 사용자 선택 텍스트 사용
                if not selected_text:
                    print("❌ 오류: 선택된 텍스트가 없습니다.")
                    return False
                
                print(f"\n1️⃣ 선택된 스토리 확장 중...\n   선택: {selected_text}")
                story = self.story_manager.expand_selected_to_story(selected_text, stage_no, history)

            if not story:
                print("❌ 스토리 생성 실패")
                return False

            print(f"   📝 확정 스토리 ({len(story)}자): {story[:80]}...")
            
            if progress_callback:
                progress_callback(20)
            
            # 스토리 저장 (메모리)
            if len(self.stage_stories) < stage_no:
                self.stage_stories.append(story)
            else:
                self.stage_stories[stage_no-1] = story

            # 2. 스토리 3분할
            print("\n2️⃣ 스토리를 3개 장면으로 분할 중...")
            scene_texts = self.story_helper.split_story_into_scenes(story)
            
            if len(scene_texts) != 3:
                print(f"   ⚠️ 장면 분할 개수 불일치 ({len(scene_texts)}개). 진행합니다.")
            
            if progress_callback:
                progress_callback(30)
            
            # 3. 이미지 생성
            print("\n3️⃣ 이미지 3개 생성 중...")
            prev_images = self._get_previous_stage_images(stage_no)
            images = self.media.generate_stage_images(
                stage_no=stage_no,
                scene_texts=scene_texts,
                prev_stage_images=prev_images
            )
            
            if progress_callback:
                progress_callback(50)
            
            # 이미지 저장 (메모리)
            if len(self.stage_images) < stage_no:
                self.stage_images.append(images)
            else:
                self.stage_images[stage_no-1] = images

            # 4. 영상 생성
            print("\n4️⃣ 영상 3개 생성 중...")
            videos = self.media.generate_stage_videos(
                stage_no=stage_no,
                scene_texts=scene_texts,
                stage_images=images
            )
            
            if progress_callback:
                progress_callback(75)
            
            # 5. 영상 병합
            print("\n5️⃣ 영상 병합 중...")
            merged_video = self.merger.video.merge_scenes_to_stage(stage_no, videos)
            
            if progress_callback:
                progress_callback(85)
            
            # 6. TTS 생성
            print("\n6️⃣ TTS 생성 중...")
            tts_path = self.media.generate_stage_tts(story, stage_no)
            
            if progress_callback:
                progress_callback(90)
            
            # 7. 최종 합성
            print("\n7️⃣ 영상+TTS 합성 중...")
            final_path = self.merger.muxer.mux_stage(stage_no)
            
            if progress_callback:
                progress_callback(99)
            
            # 진행 상황 저장
            self._save_progress()
            
            # 5막이면 최종 마무리
            if stage_no == 5:
                self._finalize()

            return True

        except Exception as e:
            print(f"❌ Stage {stage_no} 생성 중 오류: {e}")
            import traceback
            traceback.print_exc()
            return False

    def _run_stage(self, stage_no: int) -> bool:
        """
        단일 막 실행 (CLI 모드용)
        """
        # 1. 스토리 생성 (1막: 자동, 2~5막: 사용자 선택)
        print("\n1️⃣ 스토리 생성 중...")
        history = " ".join(self.stage_stories) if self.stage_stories else ""
        stage_info = self.config.get_stage_info(stage_no)
        
        story = ""
        # Resuming 기능: 이미 생성된 스토리가 있으면 사용
        if len(self.stage_stories) >= stage_no:
            story = self.stage_stories[stage_no-1]
            print(f"   ⭐ 이미 생성된 스토리 사용 ({len(story)}자)")
            print(f"   📝 스토리: {story[:80]}...")
        
        if not story:
            if stage_no == 1:
                # 1막: 자동 생성
                story = self.story_helper.generate_stage_story(stage_no, history)
            elif stage_no == 5:
                # 5막: 교훈적 결말 생성
                print(f"\n{'='*60}")
                print(f"📖 5막: 교훈적 결말 생성")
                print(f"{'='*60}")

                epilogue_data = self.epilogue_director.generate_ending(
                    all_stories=self.stage_stories,
                    user_choices=[] 
                    )
        
                story = epilogue_data["ending_story"]
                print(f"\n📖 교훈: {epilogue_data.get('moral_lesson', 'N/A')}")
            else:
                # 2~5막: 사용자 선택
                print(f"\n{'='*60}")
                print(f"📖 {stage_no}막 스토리 선택")
                print(f"{'='*60}")
                
                # LLM이 옵션 2개 생성
                all_options = self.story_manager.get_next_options(stage_no)
                options = all_options[:2]  # 처음 2개만 사용
                
                # 사용자에게 표시
                print(f"\n👇 다음 장면을 선택하세요:")
                print(f"   1. {options[0]}")
                print(f"   2. {options[1]}")
                print(f"   3. ✍️ 직접 입력")
                print(f"   4. 🛑 저장 후 종료")
                
                # 선택 받기
                choice = self.ui.get_choice(valid_options=["1", "2", "3", "4"])
                
                if choice == "4":  # 종료
                    print("\n💾 진행 상황을 저장하고 종료합니다...")
                    self._save_progress()
                    return False
                
                elif choice == "3":  # 사용자 직접 입력
                    custom_text = input("\n✍️ 원하는 전개를 입력하세요: ").strip()
                    if not custom_text:
                        story = self.story_helper.generate_stage_story(stage_no, history)
                    else:
                        # 🛡️ Guardian: 입력 검증
                        validated_text = self.guardian.validate_and_sanitize(
                            custom_text, stage_no, self.config.get_blocked_words()
                        )
                        # 📝 Scenario: 3컷 스토리 생성
                        story_data = self.scenario_agent.generate_3_scene_story(
                            validated_text, stage_no, history
                            )
                        story = story_data["full_script"]
                else:  # 1, 2
                    option_idx = int(choice) - 1
                    selected_text = options[option_idx]
                    print(f"\n📝 선택된 스토리: {selected_text}")
            
                    # 📝 Scenario: 선택된 옵션을 3컷 스토리로 확장
                    story_data = self.scenario_agent.generate_3_scene_story(
                    selected_text, stage_no, history
                    )
                    story = story_data["full_script"]
                    
            if not story:
                print("   ❌ 스토리 생성 실패")
                return False
        
            print(f"   📝 스토리 ({len(story)}자): {story[:80]}...")
            self.stage_stories.append(story)
        
        # 2. 스토리 3분할
        print("\n2️⃣ 스토리를 3개 장면으로 분할 중...")
        scene_texts = self.story_helper.split_story_into_scenes(story)
        
        if len(scene_texts) != 3:
            print(f"   ❌ 장면 분할 실패 (3개 필요, {len(scene_texts)}개 생성)")
            return False
        
        for i, scene in enumerate(scene_texts, 1):
            print(f"   🎬 장면 {i}: {scene[:50]}...")
        
        # 3. 이미지 3개 생성 (나노바나나)
        print("\n3️⃣ 이미지 3개 생성 중 (나노바나나)...")
        prev_images = self._get_previous_stage_images(stage_no)
        
        if prev_images:
            print(f"   📎 이전 막 이미지 {len(prev_images)}개 레퍼런스로 사용")
        
        images = self.media.generate_stage_images(
            stage_no=stage_no,
            scene_texts=scene_texts,
            prev_stage_images=prev_images
        )
        
        if not all(images):
            print("   ❌ 일부 이미지 생성 실패")
            # 실패한 이미지가 있어도 계속 진행 시도
        
        self.stage_images.append(images)
        
        # 4. 영상 3개 생성
        print("\n4️⃣ 영상 3개 생성 중...")
        videos = self.media.generate_stage_videos(
            stage_no=stage_no,
            scene_texts=scene_texts,
            stage_images=images
        )
        
        valid_videos = [v for v in videos if v and os.path.exists(v)]
        if len(valid_videos) < 3:
            print(f"   ❌ 영상 생성 실패 ({len(valid_videos)}/3)")
            return False
        
        # 5. 영상 병합 (23초)
        print("\n5️⃣ 영상 병합 중...")
        merged_video = self.merger.video.merge_scenes_to_stage(stage_no, videos)
        
        if not merged_video:
            print("   ❌ 영상 병합 실패")
            return False
        
        # 6. TTS 생성 (20초 + 3초 silence)
        print("\n6️⃣ TTS 생성 중...")
        tts_path = self.media.generate_stage_tts(story, stage_no)

        if not tts_path:
            print("   ⚠️ TTS 생성 실패 (영상만으로 계속)")
        
        # 7. 영상+TTS 합성
        print("\n7️⃣ 영상+TTS 합성 중...")
        final_path = self.merger.muxer.mux_stage(stage_no)
        
        if not final_path:
            print("   ⚠️ 합성 실패 (영상만 저장)")
            # 영상만이라도 저장
            import shutil
            final_path = self.file_mgr.get_stage_final_path(stage_no)
            if merged_video and os.path.exists(merged_video):
                shutil.copy(merged_video, final_path)

        return True
    
    def _get_previous_stage_images(self, stage_no: int) -> List[str]:
        """
        이전 막의 이미지 3개 반환 (나노바나나 레퍼런스용)
        1막은 빈 리스트 반환
        """
        if stage_no == 1:
            return []
        
        # 메모리에서 가져오기
        prev_idx = stage_no - 2  # 0-indexed
        if prev_idx >= 0 and prev_idx < len(self.stage_images):
            prev_images = self.stage_images[prev_idx]
            valid = [img for img in prev_images if img and os.path.exists(img)]
            if valid:
                return valid
        
        # 파일에서 가져오기 (폴백)
        return self.file_mgr.get_stage_images(stage_no - 1)
    
    def _save_progress(self) -> None:
        """진행 상황 저장"""
        self.state.history = " ".join(self.stage_stories)
        self.state.stage_stories = self.stage_stories
        self.state.save_progress()
    
    def _finalize(self) -> None:
        """최종 마무리"""
        # 전체 영상 병합
        self.merger.process_final(srt_path=None)
        # 전체 스토리 저장
        if self.stage_stories:
            full_story = "\n\n".join([
                f"[{i+1}막]\n{story}" 
                for i, story in enumerate(self.stage_stories)
            ])
            
            story_path = self.file_mgr.get_final_story_path()
            try:
                with open(story_path, "w", encoding="utf-8") as f:
                    f.write("=" * 60 + "\n")
                    f.write("흥부와 놀부 - AI 생성 동화\n")
                    f.write("=" * 60 + "\n\n")
                    f.write(full_story)
                    f.write("\n\n" + "=" * 60 + "\n")
                    f.write("끝\n")
                    f.write("=" * 60 + "\n")
                print(f"📖 스토리 저장: {story_path}")
            except Exception as e:
                print(f"⚠️ 스토리 저장 실패: {e}")