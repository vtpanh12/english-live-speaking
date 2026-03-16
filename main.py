from fastapi import FastAPI
# Import cái file bạn vừa viết ở trong thư mục routes ra
from routes import chat_routes 

import models
from database import engine
models.Base.metadata.create_all(bind=engine)

app = FastAPI()

# Gắn (Include) cái router đó vào app chính
app.include_router(
    chat_routes.router, 
    prefix="/api/chat",  # Thêm tiền tố cho ngầu và chuẩn API
    tags=["Quản lý Lịch sử Chat"] # Gom nhóm lại cho đẹp trên Swagger UI
)

@app.get("/")
async def trang_chu():
    return {"thong_bao": "Hệ thống đã được module hóa thành công!"}