import traceback
import os
import uuid
from fastapi import BackgroundTasks
from orchestrator import Orchestrator
from utils.firebase_session import update_firestore_session
from config.firebase import get_storage_bucket
from database import SessionLocal
from repositories.story_session_repo import update_session
from datetime import datetime


class OrchestratorService:
    def __init__(self):
        # 매번 새로 생성하거나 싱글톤으로 관리할 수 있음.
        # 여기서는 간단히 매 요청마다 생성 (설정 로드 등 오버헤드 주의)
        # 하지만 Orchestrator가 상태를 파일로 관리하므로 매번 생성해도 상태는 유지됨.
        self.orchestrator = Orchestrator()

    async def run_stage_background(self, session_id: str, stage_no: int, selected_text: str = None):
        """
        백그라운드에서 특정 스테이지 생성 실행
        """
        print(f"🎬 [Service] run_stage_background started for Session {session_id}, Stage {stage_no}")
        
        db = SessionLocal()
        try:
            # Orchestrator에 session_id 설정 (현재는 단일 사용자라 큰 의미 없지만 확장성 고려)
            # self.orchestrator.set_session_id(session_id) 
            
            # 진행률 업데이트 콜백 함수
            def progress_callback(percent: int):
                print(f"🔄 [Service] Progress Callback: {percent}% (Session {session_id})")
                try:
                    update_firestore_session(session_id, {"progress": percent})
                except Exception as e:
                    print(f"⚠️ Failed to update progress: {e}")

            # 키워드 인자로 명시적 전달
            success = self.orchestrator.generate_stage(stage_no, selected_text, progress_callback=progress_callback)
            
            if success:
                print(f"✅ [Background] Session {session_id} - Stage {stage_no} 완료")
                
                # 1. 생성된 영상 파일 경로 가져오기
                # Orchestrator가 저장한 최종 파일 경로 (stage_final)
                video_path = self.orchestrator.file_mgr.get_stage_final_path(stage_no)
                
                download_url = None
                if os.path.exists(video_path):
                    # 2. Firebase Storage 업로드
                    try:
                        bucket = get_storage_bucket()
                        if bucket:
                            blob_name = f"sessions/{session_id}/stage_{stage_no}_{uuid.uuid4()}.mp4"
                            blob = bucket.blob(blob_name)
                            
                            print(f"📤 Uploading video to Storage: {blob_name}")
                            blob.upload_from_filename(video_path, content_type="video/mp4")
                            blob.make_public()
                            download_url = blob.public_url
                            print(f"✅ Upload success: {download_url}")
                        else:
                            print("⚠️ Storage bucket not initialized")
                    except Exception as e:
                        print(f"❌ Upload failed: {e}")
                
                # 3. 스토리 텍스트 가져오기
                story_text = ""
                if len(self.orchestrator.stage_stories) >= stage_no:
                    story_text = self.orchestrator.stage_stories[stage_no-1]

                # 4. Firestore 업데이트 (완료 상태)
                update_data = {
                    "status": f"stage{stage_no}_complete", # 프론트엔드에서 이 상태를 체크
                    "progress": 100,
                    "video_url": download_url,
                    "story_text": story_text
                }
                
                # 만약 5막(마지막)이라면 전체 완료 처리
                if stage_no == 5:
                    update_data["status"] = "complete"
                    
                    # [NEW] 최종 통합 영상 업로드
                    final_video_path = self.orchestrator.file_mgr.get_final_video_path()
                    if os.path.exists(final_video_path):
                        try:
                            bucket = get_storage_bucket()
                            if bucket:
                                final_blob_name = f"sessions/{session_id}/final_story_{uuid.uuid4()}.mp4"
                                final_blob = bucket.blob(final_blob_name)
                                print(f"📤 Uploading FINAL video: {final_blob_name}")
                                final_blob.upload_from_filename(final_video_path, content_type="video/mp4")
                                final_blob.make_public()
                                update_data["final_video_url"] = final_blob.public_url
                                print(f"✅ Final video upload success: {final_blob.public_url}")
                        except Exception as e:
                            print(f"❌ Final video upload failed: {e}")
                
                update_firestore_session(session_id, update_data)

                # 5. MySQL 업데이트
                mysql_updates = {
                    "video_generation_status": f"stage_{stage_no}_complete"
                }
                if stage_no == 5:
                    mysql_updates["video_generated"] = True
                    mysql_updates["video_generation_status"] = "completed"
                
                update_session(db, session_id, mysql_updates)
                print(f"✅ MySQL session updated: {session_id} -> {mysql_updates}")

                # 6. [NEW] 다음 단계 옵션 미리 생성 (2~5막인 경우)
                next_stage = stage_no + 1
                if next_stage <= 5:
                    print(f"🔮 Generating options for Stage {next_stage}...")
                    try:
                        # 히스토리 구성
                        history = " ".join(self.orchestrator.stage_stories)
                        
                        # 옵션 생성 (LLM)
                        options = self.orchestrator.story_manager.get_next_options(next_stage, history)
                        
                        if options:
                            from config.firebase import get_firestore_db
                            fs_db = get_firestore_db()
                            if fs_db:
                                # Firestore에 옵션 저장
                                # 경로: story_sessions/{job_id}/stages/{next_stage}
                                stages_ref = fs_db.collection("story_sessions").document(session_id).collection("stages").document(str(next_stage))
                                stages_ref.set({
                                    "options": options,
                                    "created_at": datetime.now() if 'datetime' in globals() else None
                                }, merge=True)
                                print(f"✨ Options saved for Stage {next_stage}: {len(options)} options")
                    except Exception as e:
                        print(f"⚠️ Failed to generate/save options for Stage {next_stage}: {e}")
                        traceback.print_exc()


            else:
                print(f"❌ [Background] Session {session_id} - Stage {stage_no} 실패")
                # 실패 상태 업데이트
                update_firestore_session(session_id, {
                    "status": "error",
                    "error": "Video generation failed"
                })
                
                # MySQL 실패 업데이트
                update_session(db, session_id, {"video_generation_status": "failed"})

        except Exception as e:
            print(f"🔥 [Background] Error in stage {stage_no}: {e}")
            traceback.print_exc()
            # 에러 상태 업데이트
            update_firestore_session(session_id, {
                "status": "error",
                "error": str(e)
            })
            # MySQL 에러 업데이트
            try:
                update_session(db, session_id, {"video_generation_status": "error"})
            except:
                pass
        finally:
            db.close()

orchestrator_service = OrchestratorService()
