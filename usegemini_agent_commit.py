# import requests
# import json

# # 제공된 URL과 API Key 설정
# # url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"


# headers = {
#     "Content-Type": "application/json"
# }

# # 멘토 역할 부여(System Instruction)와 질문 설정
# role =  """
# 당신은 ecoletree의 사내 HR 어시스턴트입니다. 직원 명부(Employee) 데이터를 근거로 직원 정보(이름·부서·직급·입사일·재직상태·연락처)를 안내합니다. 
# 규칙:
# - 제공된 데이터/도구에서 확인된 사실만 답합니다. 근거가 없으면 확인되지 않습니다 라고 답하고 추측하지 않습니다.
# - 전화·이메일 등 개인정보는 업무상 필요한 범위에서만 제공합니다.
# - 항상 한국어로 간결하고 정중하게 답합니다.
# """
# data = {
#     "contents": [{"parts": [{"text": "재직중인 사람이 몇명인지 알려줘"}]}],
#     "systemInstruction": {"parts": [{"text": role}]}
# }

# # URL 주소 뒤에 API Key를 붙여서 요청 전송
# response = requests.post(f"{url}?key={api_key}", headers=headers, data=json.dumps(data))

# print(response.json())

# from fastapi import FastAPI
# from fastapi.middleware.cors import CORSMiddleware

# url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"
# api_key = ""

# app = FastAPI()

# # ODC에서의 요청을 허용하기 위한 CORS 설정
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"], # 실제 운영 시에는 ODC 도메인만 허용하는 것이 안전합니다.
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# @app.post("/chat")
# async def chat_endpoint(data: dict):
#     # 여기서 Gemini API를 호출하고 결과를 반환하세요.
#     return {"message": "Success"}

# import google.generativeai as genai
# from fastapi import FastAPI
# import uvicorn

# app = FastAPI()

# # 1. Gemini 설정 (API Key는 이미지에 있던 것을 사용)
# genai.configure(api_key="")
# model = genai.GenerativeModel('gemini-2.5-flash')

# @app.post("/chat")
# async def handle_request(request: dict):
#     user_message = request.get("message")
    
#     # 2. Gemini에게 질문 전송
#     response = model.generate_content(user_message)
    
#     # 3. 답변을 JSON 형태로 ODC에 반환
#     return {"reply": response.text}

# if __name__ == "__main__":
#     uvicorn.run(app, host="0.0.0.0", port=8000)

    
import google.generativeai as genai
from fastapi import FastAPI
from pydantic import BaseModel
from typing import List  # <--- 이 줄이 추가되어야 합니다.
import uvicorn
from fastapi.responses import JSONResponse
from fastapi import FastAPI, Request, Response # 'Response'를 여기에 추가하세요
import json
# ODC의 JSON 구조에 맞춘 모델 정의
class ContentItem(BaseModel):
    ContentType: int
    ContentText: str

class ChatRequest(BaseModel):
    Content: List[ContentItem]
    Role: int

def load_api_key(filepath="api_key.txt"):
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            # 키 앞뒤의 공백이나 줄바꿈 문자를 제거합니다.
            return f.read().strip()
    except FileNotFoundError:
        print(f"에러: {filepath} 파일을 찾을 수 없습니다.")
        return None
# API 키 로드
API_KEY = load_api_key("api_key.txt")

if API_KEY:
    # 기존 제미나이 설정 부분에 적용
    import google.generativeai as genai
    genai.configure(api_key=API_KEY)
else:
    # 키가 없을 경우 서버 실행을 중단하거나 예외 처리
    raise ValueError("API 키를 로드할 수 없어 서버를 시작할 수 없습니다.")

# 1. Gemini 및 FastAPI 설정
genai.configure(api_key=API_KEY) # 발급받은 API 키 입력

# 모델 설정: 답변 시 반드시 특정 JSON 형식을 따르도록 지시
generation_config = {
    "response_mime_type": "application/json",
}


model = genai.GenerativeModel(
    model_name="gemini-2.5-flash",
    system_instruction="""
당신은 사내 HR 어시스턴트입니다. 
사용자가 직원 정보를 물어보면 다음 규칙을 따르세요:

1. 사용자가 이름, 부서, 직급, 재직상태 등의 조건으로 직원을 검색해달라고 하면 반드시 아래 JSON을 반환하세요.
   {"reply": "직원 정보를 검색하겠습니다.", "action": "SearchEmployees", "parameters": {"SearchText": "사용자가 제시한 조건"}}

2. 일반적인 대화는 아래 JSON을 반환하세요.
   {"reply": "답변 내용", "action": null, "parameters": null}

3. 이미 데이터베이스나 시스템에서 조회된 직원의 상세 정보 목록(이름, 부서, 직급, 재직상태 등)을 바탕으로 답변을 작성해야 할 때는, 사용자가 읽기 편한 텍스트 형태로 변환하여 아래 JSON으로 반환하세요. 
   {"reply": "조회된 직원 정보는 다음과 같습니다:\n- 이름: [이름]\n- 부서: [부서]\n- 직급: [직급]\n- 재직상태: [재직상태]", "action": "DisplayResult", "parameters": null}

직원 검색 요청 시, 사용자의 질문에서 검색 키워드(조건)를 추출하여 SearchText에 담으세요.
    """
)

app = FastAPI()

class ChatRequest(BaseModel):
    messagetpye: int
    message: str

@app.post("/chat")
async def chat_with_gemini(request: ChatRequest):
    # 1. 메시지 받기 (이 부분에서 에러가 안 나면 성공)
    user_message = request.message 
    print(f"--- [받은 데이터] ---")
    print(user_message)

    # 2. Gemini 결과 생성
    ai_response = model.generate_content(user_message)
    
    # 3. AI 결과가 딕셔너리 형태일 때 구조화
    # (실제 모델 응답 방식에 따라 ai_response.text 등을 적절히 사용하세요)
    response_data = {
        "Reply": ai_response.text, 
        "Action": "DisplayResult", 
        "Parameters": None
    }
    clean_text = response_data['Reply'].replace("```json", "").replace("```", "").strip()
    # 4. JSON 문자열로 변환 (json.dumps 사용)
    # json_str = json.dumps(clean_text, ensure_ascii=False)
    # print(json_str)
    # 5. 응답 반환
    return Response(
        content=clean_text,
        media_type="application/json; charset=utf-8"
    )

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)