from fastapi import FastAPI
# Thêm dòng này để nhập công cụ CORS
from fastapi.middleware.cors import CORSMiddleware 
from routes import ai_routes

app = FastAPI(title="API Trợ Giảng Tiếng Anh AI")

# BẬT ĐÈN XANH CORS ĐỂ TRÌNH DUYỆT KHÔNG CHẶN
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Cho phép mọi trang web (Frontend) được gọi API này
    allow_credentials=True,
    allow_methods=["*"], # Cho phép mọi phương thức (GET, POST...)
    allow_headers=["*"],
)

app.include_router(ai_routes.router, prefix="/api/ai", tags=["Tương tác AI"])

@app.get("/")
def he_thong_hoat_dong():
    return {"thong_bao": "Máy chủ đã sẵn sàng hoạt động!"}