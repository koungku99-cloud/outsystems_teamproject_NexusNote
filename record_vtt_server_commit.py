# import os
# import shutil
# import torch
# import whisperx
# from fastapi import FastAPI, File, Form, HTTPException, UploadFile
# from fastapi.responses import JSONResponse
# from whisperx.diarize import DiarizationPipeline

# app = FastAPI(title="STT Diarization Service for ODC")

# # 허깅페이스 토큰 기본값 설정 (필요시 수정 또는 ODC 요청 시 파라미터로 전달)


# def process_audio_file(audio_path: str, hf_token: str, model_name: str = "base"):
#   device = "cuda" if torch.cuda.is_available() else "cpu"
#   batch_size = 16

#   print(f"1. WhisperX 모델({model_name}) 로드 중... (장치: {device})")
# #   model = whisperx.load_model(model_name, device, compute_type="int8")
# GPU를 사용할 때는 compute_type을 "float16" 또는 "int8"로 설정 가능합니다.
#   print(f"2. 오디오 분석 및 STT 변환 중: {audio_path}")
#   audio = whisperx.load_audio(audio_path)
#   result = model.transcribe(audio, batch_size=batch_size)

#   print("3. 타임스탬프 정밀 조정(Align) 중...")
#   model_a, metadata = whisperx.load_align_model(
#       language_code=result["language"], device=device
#   )
#   result = whisperx.align(
#       result["segments"],
#       model_a,
#       metadata,
#       audio,
#       device,
#       return_char_alignments=False,
#   )

#   print("4. 화자 분리(Speaker Diarization) 실행 중...")
#   diarize_model = DiarizationPipeline(token=hf_token, device=device)
#   diarize_segments = diarize_model(audio)

#   print("5. 텍스트와 화자 정보 매칭 중...")
#   result = whisperx.assign_word_speakers(diarize_segments, result)

#   return result["segments"]


# def generate_vtt_and_txt(segments):
#   vtt_lines = ["WEBVTT\n"]
#   txt_lines = []

#   for i, seg in enumerate(segments, start=1):
#     speaker = seg.get("speaker", "UNKNOWN")
#     start_time = format_timestamp(seg["start"])
#     end_time = format_timestamp(seg["end"])
#     text = seg["text"].strip()

#     vtt_lines.append(f"\n{i}\n{start_time} --> {end_time}\n[{speaker}] {text}\n")
#     txt_lines.append(f"[{speaker}] {text}")

#   vtt_content = "".join(vtt_lines)
#   txt_content = "\n".join(txt_lines)

#   return vtt_content, txt_content


# def format_timestamp(seconds):
#   hours = int(seconds // 3600)
#   minutes = int((seconds % 3600) // 60)
#   secs = int(seconds % 60)
#   milliseconds = int((seconds % 1) * 1000)
#   return f"{hours:02d}:{minutes:02d}:{secs:02d}.{milliseconds:03d}"


# @app.post("/RecordVTT")
# async def record_vtt(
#     file: UploadFile = File(...), hf_token: str | None = Form(None)
# ):
#   token = hf_token if hf_token else HF_TOKEN

#   temp_dir = "./temp_uploads"
#   os.makedirs(temp_dir, exist_ok=True)
#   file_path = os.path.join(temp_dir, file.filename)

#   try:
#     # ODC에서 전송된 오디오 파일 임시 저장
#     with open(file_path, "wb") as buffer:
#       shutil.copyfileobj(file.file, buffer)

#     print(f"오디오 파일 수신 완료: {file_path}")

#     # STT + 화자 분리 파이프라인 구동
#     segments = process_audio_file(file_path, token, model_name="base")

#     # VTT 및 텍스트 데이터 생성
#     vtt_str, txt_str = generate_vtt_and_txt(segments)

#     # (선택) 로컬에 결과 파일 백업 저장
#     base_name = os.path.splitext(file.filename)[0]
#     with open(
#         os.path.join(temp_dir, f"{base_name}.vtt"), "w", encoding="utf-8"
#     ) as f:
#       f.write(vtt_str)
#     with open(
#         os.path.join(temp_dir, f"{base_name}.txt"), "w", encoding="utf-8"
#     ) as f:
#       f.write(txt_str)

#     # ODC로 전달할 JSON 응답 구성
#     return JSONResponse(
#         content={
#             "status": "success",
#             "filename": file.filename,
#             "vtt_content": vtt_str,
#             "txt_content": txt_str,
#             "segments_count": len(segments),
#         }
#     )

#   except Exception as e:
#     print(f"처리 중 에러 발생: {str(e)}")
#     raise HTTPException(status_code=500, detail=str(e))


# if __name__ == "__main__":
#   import uvicorn
#   # 로컬 테스트용 서버 실행 (포트 8000)
#   uvicorn.run(app, host="0.0.0.0", port=8000)


# import os
# import shutil
# import base64
# import torch
# import whisperx
# from fastapi import FastAPI, HTTPException, Request
# from fastapi.responses import JSONResponse
# from fastapi.exceptions import RequestValidationError
# from whisperx.diarize import DiarizationPipeline
# import json
# from fastapi import Response

# app = FastAPI(title="STT Diarization Service for ODC")

# # 422 에러 발생 시 상세 원인을 콘솔에 출력하는 예외 핸들러
# @app.exception_handler(RequestValidationError)
# async def validation_exception_handler(request: Request, exc: RequestValidationError):
#     print("\n[422 에러 발생! 상세 원인 분석]")
#     for error in exc.errors():
#         print(f" - 위치(Loc): {error.get('loc')}")
#         print(f" - 메시지(Msg): {error.get('msg')}")
#         print(f" - 타입(Type): {error.get('type')}")
    
#     try:
#         body_bytes = await request.body()
#         print(f" - 수신된 바디 크기: {len(body_bytes)} bytes")
#     except Exception as e:
#         print(f" - 바디 읽기 실패: {e}")
        
#     return JSONResponse(
#         status_code=422,
#         content={"detail": exc.errors()},
#     )

# # 허깅페이스 토큰 기본값 설정
# HF_TOKEN = os.environ.get("HF_TOKEN", "")

# def process_audio_file(audio_path: str, hf_token: str, model_name: str = "base"):
#     device = "cuda" if torch.cuda.is_available() else "cpu"
#     batch_size = 16

#     print(f"1. WhisperX 모델({model_name}) 로드 중... (장치: {device})")
#     # model = whisperx.load_model(model_name, device, compute_type="int8")
#     model = whisperx.load_model(model_name, device, compute_type="float16" if device == "cuda" else "int8")
#     print(f"2. 오디오 분석 및 STT 변환 중: {audio_path}")
#     audio = whisperx.load_audio(audio_path)
#     result = model.transcribe(audio, batch_size=batch_size)

#     # print("3. 타임스탬프 정밀 조정(Align) 중...")
#     # model_a, metadata = whisperx.load_align_model(
#     #     language_code=result["language"], device=device
#     # )
#     # result = whisperx.align(
#     #     result["segments"],
#     #     model_a,
#     #     metadata,
#     #     audio,
#     #     device,
#     #     return_char_alignments=False,
#     # )

#     # print("4. 화자 분리(Speaker Diarization) 실행 중...")
#     # diarize_model = DiarizationPipeline(token=hf_token, device=device)
#     # diarize_segments = diarize_model(audio)

#     # print("5. 텍스트와 화자 정보 매칭 중...")
#     # result = whisperx.assign_word_speakers(diarize_segments, result)

#     # return result["segments"]

#     txt_str = result
#     segments = txt_str["segments"]
#     txt_lines = [seg["text"].strip() for seg in segments]
#     txt_str = "\n".join(txt_lines)

#     response_data = {
#     "status": "success",
#     "vtt_content": "todo vtt contend",
#     "txt_content":  txt_str,
#     "segments_count": segments  # 0 대신 실제 텍스트 줄 수 입력
#     }
#     return Response(
#             content=json.dumps(response_data, ensure_ascii=False),
#             status_code=200,
#             media_type="application/json"
#         )

# def generate_vtt_and_txt(segments):
#     vtt_lines = ["WEBVTT\n"]
#     txt_lines = []

#     for i, seg in enumerate(segments, start=1):
#         speaker = seg.get("speaker", "UNKNOWN")
#         start_time = format_timestamp(seg["start"])
#         end_time = format_timestamp(seg["end"])
#         text = seg["text"].strip()

#         vtt_lines.append(f"\n{i}\n{start_time} --> {end_time}\n[{speaker}] {text}\n")
#         txt_lines.append(f"[{speaker}] {text}")

#     return "".join(vtt_lines), "\n".join(txt_lines)

# def format_timestamp(seconds):
#     hours = int(seconds // 3600)
#     minutes = int((seconds % 3600) // 60)
#     secs = int(seconds % 60)
#     milliseconds = int((seconds % 1) * 1000)
#     return f"{hours:02d}:{minutes:02d}:{secs:02d}.{milliseconds:03d}"

# @app.post("/RecordVTT")
# async def record_vtt(request: Request):
#     print("\n" + "="*50)
#     print("[ODC JSON 데이터 수신 및 STT/화자분리 시작]")
    
#     try:
#         # JSON 바디를 직접 파싱하여 키 대소문자 문제 원천 차단
#         body_json = await request.json()
#         print(" - 수신된 JSON Keys:", list(body_json.keys()))
        
#         # 'File' 혹은 'file' 등 어떤 대소문자로 들어와도 안전하게 추출
#         file_data = body_json.get("File") or body_json.get("file")
#         hf_token = body_json.get("Hf_token") or body_json.get("hf_token") or HF_TOKEN
        
#         if not file_data:
#             print(" - [에러] 파일 데이터(File/file)가 누락되었습니다.")
#             raise HTTPException(status_code=400, detail="File data is missing in JSON payload.")
        
#         temp_dir = "./temp_uploads"
#         os.makedirs(temp_dir, exist_ok=True)
#         file_path = os.path.join(temp_dir, "received_audio.m4a")
        
#         # Base64 디코딩 시도 (만약 일반 문자열/바이트 형태라면 예외처리로 백업)
#         try:
#             file_bytes = base64.b64decode(file_data)
#         except Exception:
#             file_bytes = file_data.encode('utf-8')

#         with open(file_path, "wb") as buffer:
#             buffer.write(file_bytes)
        
#         print(f" - 임시 파일 저장 완료 ({len(file_bytes)} bytes)")
        
#         # WhisperX 화자 분리 및 STT 수행
#         segments = process_audio_file(file_path, hf_token, model_name="base")
#         vtt_str, txt_str = generate_vtt_and_txt(segments)
        
#         # 임시 파일 정리
#         if os.path.exists(file_path):
#             os.remove(file_path)
        
#         print("[처리 완료] VTT 및 텍스트 생성 성공")
#         print("="*50 + "\n")

#         return JSONResponse(content={
#             "status": "success",
#             "vtt_content": vtt_str,
#             "txt_content": txt_str,
#             "segments_count": len(segments)
#         })

#     except HTTPException as he:
#         raise he
#     except Exception as e:
#         print(f"[에러 발생] {str(e)}")
#         if 'file_path' in locals() and os.path.exists(file_path):
#             os.remove(file_path)
#         raise HTTPException(status_code=500, detail=str(e))

# if __name__ == "__main__":
#     import uvicorn
#     uvicorn.run(app, host="0.0.0.0", port=8000, timeout_keep_alive=600)

import os
import shutil
import base64
import json
import torch
import whisperx
from fastapi import FastAPI, HTTPException, Request, Response, Form, File, UploadFile
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from whisperx.diarize import DiarizationPipeline
import uuid  # 파일명 충돌 방지를 위해 uuid 임포트 필요
from typing import Dict, List, Optional
from collections import defaultdict
app = FastAPI(title="STT Diarization Service for ODC")

def merge_and_restore_audio(file_id, chunks_data, output_dir="./complete"):
    # 1. 디렉토리가 없으면 생성
    os.makedirs(output_dir, exist_ok=True)
    
    # 2. chunk_index 순서대로 정렬 (네트워크 전송 중 순서가 섞일 경우 대비)
    sorted_chunks = sorted(chunks_data, key=lambda x: x["chunk_index"])
    
    # 3. 바이트 데이터를 담을 바이트array 초기화
    complete_binary_data = bytearray()
    
    # 4. 각 청크의 Base64 문자열을 디코딩하여 하나로 이어붙이기
    for chunk in sorted_chunks:
        base64_str = chunk["file"]
        # Base64 디코딩 수행 -> 바이너리 바이트(bytes)로 변환됨
        binary_chunk = base64.b64decode(base64_str)
        complete_binary_data.extend(binary_chunk)
        
    # 5. 확장자를 .bin이 아닌 원래 포맷인 .m4a로 지정하여 저장
    output_file_path = os.path.join(output_dir, f"{file_id}.m4a")
    
    with open(output_file_path, "wb") as f:
        f.write(complete_binary_data)
        
    print(f"[{file_id}] 오디오 파일 복원 완료: {output_file_path}")
    return output_file_path

# 422 에러 발생 시 상세 원인을 콘솔에 출력하는 예외 핸들러
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    print("\n[422 에러 발생! 상세 원인 분석]")
    for error in exc.errors():
        print(f" - 위치(Loc): {error.get('loc')}")
        print(f" - 메시지(Msg): {error.get('msg')}")
        print(f" - 타입(Type): {error.get('type')}")
    
    try:
        body_bytes = await request.body()
        print(f" - 수신된 바디 크기: {len(body_bytes)} bytes")
    except Exception as e:
        print(f" - 바디 읽기 실패: {e}")
        
    return JSONResponse(
        status_code=422,
        content={"detail": exc.errors()},
    )

# 허깅페이스 토큰 기본값 설정
HF_TOKEN = os.environ.get("HF_TOKEN", "")

def process_audio_file(audio_path: str, hf_token: str, model_name: str = "base"):
    # RTX 3060 GPU 사용 설정
    device = "cuda" if torch.cuda.is_available() else "cpu"
    batch_size = 16

    print(f"1. WhisperX 모델({model_name}) 로드 중... (장치: {device})")
    model = whisperx.load_model(model_name, device, compute_type="float16" if device == "cuda" else "int8")
    
    print(f"2. 오디오 분석 및 STT 변환 중: {audio_path}")
    audio = whisperx.load_audio(audio_path)
    result = model.transcribe(audio, batch_size=batch_size)

    # 3번 정밀 조정(Align) 및 화자 분리(Diarization)를 제외하고 세그먼트만 추출
    segments = result["segments"]
    return segments

def generate_vtt_and_txt(segments):
    vtt_lines = ["WEBVTT\n"]
    txt_lines = []

    for i, seg in enumerate(segments, start=1):
        # 화자 정보가 없으므로 [UNKNOWN] 처리 또는 텍스트만 추출
        speaker = seg.get("speaker", "UNKNOWN")
        start_time = format_timestamp(seg["start"])
        end_time = format_timestamp(seg["end"])
        text = seg["text"].strip()

        vtt_lines.append(f"\n{i}\n{start_time} --> {end_time}\n[{speaker}] {text}\n")
        txt_lines.append(text)

    return "".join(vtt_lines), "\n".join(txt_lines)

def format_timestamp(seconds):
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    milliseconds = int((seconds % 1) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}.{milliseconds:03d}"

CHUNK_DIR = "./temp_chunks"
FINAL_DIR = "./complate"
os.makedirs(CHUNK_DIR, exist_ok=True)
os.makedirs("./temp_uploads", exist_ok=True)

# @app.post("/UploadChunk")
# async def upload_chunk(request: Request):
#     try:
#         body = await request.json()
        
#         # [디버깅] ODC에서 실제로 날려준 모든 원본 키와 값을 콘솔에 출력
#         print(f"[ODC 원본 수신 데이터 키들]: {list(body.keys())}")
#         print(f"[ODC 원본 수신 데이터 전체]: {body}")
        
#         # 키 이름의 대소문자 및 특수문자(_ 등) 차이를 완전히 무시하고 매칭하는 함수
#         def find_value(data_dict, target_keys):
#             normalized_dict = {k.lower().replace("_", ""): v for k, v in data_dict.items()}
#             for tk in target_keys:
#                 clean_tk = tk.lower().replace("_", "")
#                 if clean_tk in normalized_dict:
#                     return normalized_dict[clean_tk]
#             return None

#         file_id = find_value(body, ["file_id", "fileid", "filename"])
#         chunk_index = find_value(body, ["chunk_index", "chunkindex", "index"])
#         total_chunks = find_value(body, ["total_chunks", "totalchunks", "total"])
#         file_data = find_value(body, ["file", "data", "binary"])
        
#         # 필수 값 누락 체크 (디버깅 정보 포함)
#         if not file_id or chunk_index is None or total_chunks is None or not file_data:
#             raise HTTPException(
#                 status_code=422, 
#                 detail=f"Missing fields. Received normalized keys: {list(body.keys())}"
#             )
            
#         chunk_idx = int(chunk_index)
#         total_cnt = int(total_chunks)
        
#         # 이후 바이너리 처리 및 저장 로직 동일...
#         if isinstance(file_data, str):
#             try:
#                 content = base64.b64decode(file_data)
#             except Exception:
#                 content = file_data.encode('utf-8')
#         else:
#             content = bytes(file_data)

#         chunk_filename = f"{file_id}_chunk_{chunk_idx}"
#         chunk_path = os.path.join(CHUNK_DIR, chunk_filename)
        
#         with open(chunk_path, "wb") as buffer:
#             buffer.write(content)
            
#         print(f"[청크 수신 성공] 파일 ID: {file_id} | 조각: {chunk_idx + 1}/{total_cnt}")

#         ########################################################################
#         #   추가
#         ########################################################################
#         received_chunks = 0
#         for i in range(total_cnt):
#             temp_chunk_path = os.path.join(CHUNK_DIR, f"{file_id}_chunk_{i}")
#             if os.path.exists(temp_chunk_path):
#                 received_chunks += 1
#                 print(received_chunks)

#         # 모든 조각이 모였다면 하나로 결합
#         if received_chunks == total_cnt:
#             print(f"[{file_id}] 모든 청크 {chunk_idx + 1} 수신 완료. 파일 합치기 시작...")
            
#             # 최종 결합될 파일 경로 (예: uploads/final_filename.bin)
#             os.makedirs(FINAL_DIR, exist_ok=True) # FINAL_DIR 경로 설정 필요
#             final_file_path = os.path.join(FINAL_DIR, f"{file_id}.bin")
            
#             with open(final_file_path, "wb") as final_file:
#                 for i in range(total_cnt):
#                     temp_chunk_path = os.path.join(CHUNK_DIR, f"{file_id}_chunk_{i}")
#                     with open(temp_chunk_path, "rb") as chunk_file:
#                         final_file.write(chunk_file.read())
            
#             print(f"[{file_id}] 파일 합치기 완료: {final_file_path}")

#             # (선택 사항) 합치기가 끝난 개별 임시 청크 파일들 삭제 정리
#             for i in range(total_cnt):
#                 temp_chunk_path = os.path.join(CHUNK_DIR, f"{file_id}_chunk_{i}")
#                 if os.path.exists(temp_chunk_path):
#                     os.remove(temp_chunk_path)
            
#             return {"status": "completed", "file_id": file_id, "message": "File successfully merged."}
#         return {"status": "chunk_received", "chunk_index": chunk_idx}

#     except Exception as e:
#         print(f"[에러 발생] {str(e)}")
#         raise HTTPException(status_code=500, detail=str(e))
    
@app.post("/UploadChunk")
async def upload_chunk(request: Request):
    try:
        body = await request.json()
        
        # [디버깅] ODC에서 실제로 날려준 모든 원본 키와 값을 콘솔에 출력
        print(f"[ODC 원본 수신 데이터 키들]: {list(body.keys())}")
        print(f"[ODC 원본 수신 데이터 전체]: {body}")
        
        # 키 이름의 대소문자 및 특수문자(_ 등) 차이를 완전히 무시하고 매칭하는 함수
        def find_value(data_dict, target_keys):
            normalized_dict = {k.lower().replace("_", ""): v for k, v in data_dict.items()}
            for tk in target_keys:
                clean_tk = tk.lower().replace("_", "")
                if clean_tk in normalized_dict:
                    return normalized_dict[clean_tk]
            return None

        file_id = find_value(body, ["file_id", "fileid", "filename"])
        chunk_index = find_value(body, ["chunk_index", "chunkindex", "index"])
        total_chunks = find_value(body, ["total_chunks", "totalchunks", "total"])
        file_data = find_value(body, ["file", "data", "binary"])
        
        # 필수 값 누락 체크 (디버깅 정보 포함)
        if not file_id or chunk_index is None or total_chunks is None or not file_data:
            raise HTTPException(
                status_code=422, 
                detail=f"Missing fields. Received normalized keys: {list(body.keys())}"
            )
            
        chunk_idx = int(chunk_index)
        total_cnt = int(total_chunks)
        
        # 바이너리 처리
        if isinstance(file_data, str):
            try:
                content = base64.b64decode(file_data)
            except Exception:
                content = file_data.encode('utf-8')
        else:
            content = bytes(file_data)

        chunk_filename = f"{file_id}_chunk_{chunk_idx}"
        chunk_path = os.path.join(CHUNK_DIR, chunk_filename)
        
        with open(chunk_path, "wb") as buffer:
            buffer.write(content)
            
        print(f"[청크 수신 성공] 파일 ID: {file_id} | 조각: {chunk_idx + 1}/{total_cnt}")

        # 수신된 청크 개수 확인
        received_chunks = 0
        for i in range(total_cnt):
            temp_chunk_path = os.path.join(CHUNK_DIR, f"{file_id}_chunk_{i}")
            if os.path.exists(temp_chunk_path):
                received_chunks += 1

        # 모든 조각이 모였다면 하나로 결합
        if received_chunks == total_cnt:
            print(f"[{file_id}] 모든 청크 {total_cnt}개 수신 완료. .m4a 파일 합치기 시작...")
            
            os.makedirs(FINAL_DIR, exist_ok=True)
            
            # 🔥 핵심 변경: .bin 대신 원래 포맷인 .m4a로 최종 파일 경로 지정
            final_file_path = os.path.join(FINAL_DIR, f"{file_id}.m4a")
            
            with open(final_file_path, "wb") as final_file:
                for i in range(total_cnt):
                    temp_chunk_path = os.path.join(CHUNK_DIR, f"{file_id}_chunk_{i}")
                    with open(temp_chunk_path, "rb") as chunk_file:
                        final_file.write(chunk_file.read())
            
            print(f"[{file_id}] 오디오 파일 복원 완료: {final_file_path}")

            # 임시 청크 파일들 정리
            for i in range(total_cnt):
                temp_chunk_path = os.path.join(CHUNK_DIR, f"{file_id}_chunk_{i}")
                if os.path.exists(temp_chunk_path):
                    os.remove(temp_chunk_path)
            
            return {"status": "completed", "file_id": file_id, "file_path": final_file_path, "message": "File successfully restored to m4a and merged."}
            
        return {"status": "chunk_received", "chunk_index": chunk_idx}

    except Exception as e:
        print(f"[에러 발생] {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
    
@app.post("/RecordVTT")
async def record_vtt(request: Request):
    print("\n" + "="*50)
    print("[ODC JSON 데이터 수신 및 STT 시작]")
    
    try:
        body_json = await request.json()
        print(" - 수신된 JSON Keys:", list(body_json.keys()))
        
        file_data = body_json.get("File") or body_json.get("file")
        hf_token = body_json.get("Hf_token") or body_json.get("hf_token") or HF_TOKEN
        
        if not file_data:
            print(" - [에러] 파일 데이터(File/file)가 누락되었습니다.")
            raise HTTPException(status_code=400, detail="File data is missing in JSON payload.")
        
        temp_dir = "./temp_uploads"
        unique_filename = f"received_audio_{uuid.uuid4().hex}received_audio.m4a.m4a"
        os.makedirs(temp_dir, exist_ok=True)
        # file_path = os.path.join(temp_dir, "received_audio.m4a")
        file_path = os.path.join(temp_dir, unique_filename)
        
        try:
            file_bytes = base64.b64decode(file_data)
        except Exception:
            file_bytes = file_data.encode('utf-8')

        with open(file_path, "wb") as buffer:
            buffer.write(file_bytes)
        
        print(f" - 임시 파일 저장 완료 ({len(file_bytes)} bytes)")
        
        # WhisperX STT 수행
        segments = process_audio_file(file_path, hf_token, model_name="base")
        vtt_str, txt_str = generate_vtt_and_txt(segments)
        
        # 임시 파일 정리
        if os.path.exists(file_path):
            os.remove(file_path)
        
        print("[처리 완료] VTT 및 텍스트 생성 성공")
        print("="*50 + "\n")

        # 한글 깨짐 방지(ensure_ascii=False)를 적용한 JSON Response 반환
        response_data = {
            "status": "success",
            "vtt_content": vtt_str,
            "txt_content": txt_str,
            "segments_count": len(segments)
        }
        
        return Response(
            content=json.dumps(response_data, ensure_ascii=False),
            status_code=200,
            media_type="application/json; charset=utf-8"
        )

    except HTTPException as he:
        raise he
    except Exception as e:
        print(f"[에러 발생] {str(e)}")
        if 'file_path' in locals() and os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, timeout_keep_alive=600)


import time

# 🔍 ODC의 GET 요청을 받는 상태 확인 API
@app.get("/CheckStatus")
async def check_status(file_id: str):
    """
    ODC에서 GET 방식으로 file_id를 보내면 현재 상태를 확인해 줍니다.
    아직 분석 중이라면 5초 동안 대기(지연)했다가 응답을 줍니다.
    """
    with status_lock:
        status_info = task_status_db.get(file_id, {"status": "not_found"})
    
    # 만약 아직 처리 중(processing)이라면 강제로 5초간 딜레이를 줌 (ODC 루프 속도 조절용)
    if status_info.get("status") == "processing":
        print(f"[{file_id}] 아직 분석 중... ODC 대기를 위해 5초 지연 발생")
        time.sleep(5)
        
    return status_info