from fastapi import APIRouter, UploadFile, File, Form
import os
import tempfile
import google.generativeai as genai
import time
from dotenv import load_dotenv

# 1. Mở két sắt lấy chìa khóa ngay khi file này khởi động
load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

router = APIRouter()
MAX_FILE_SIZE = 5 * 1024 * 1024 # Giới hạn 5MB

@router.post("/nhan-dien-giong-noi/")
async def xu_ly_nhan_dien(
    file_ghi_am: UploadFile = File(None), 
    doan_text: str = Form(None)
):
    # Kiểm tra đầu vào
    if not file_ghi_am and not doan_text:
        return {"loi": "Bạn phải nộp file ghi âm hoặc gõ chữ!"}

    # Kịch bản cho AI
    # Kịch bản thông minh: So sánh giọng nói và câu gốc
    cau_lenh = """
    Bạn là một chuyên gia luyện thi nói tiếng Anh. 
    Người dùng sẽ gửi một file ghi âm. Họ có thể cung cấp kèm 'Câu gốc' mà họ định nói.
    Nhiệm vụ của bạn:
    1. Nếu có câu gốc, hãy đối chiếu sát sao file ghi âm với câu gốc đó.
    2. Viết lại chính xác những gì bạn nghe được từ file âm thanh (để họ thấy họ phát âm ra thành chữ gì).
    3. Chỉ ra lỗi sai (nuốt âm, sai trọng âm, ngữ điệu) so với câu gốc.
    4. Hướng dẫn cách sửa lỗi chi tiết bằng tiếng Việt.
    Trình bày ngắn gọn, súc tích, không dùng quá nhiều khoảng xuống dòng.
    """
    hanh_trang = [cau_lenh]
    
    if doan_text:
        hanh_trang.append(f"Học viên ghi chú thêm: {doan_text}")

    ket_qua_ai = ""

    # NẾU CÓ GỬI FILE GHI ÂM
   
    if file_ghi_am:
        noi_dung_file = await file_ghi_am.read()
        if len(noi_dung_file) > MAX_FILE_SIZE:
            return {"loi": "File quá 5MB. Vui lòng thu âm ngắn hơn!"}
        
        # ==========================================
        # CÁCH FIX: Lưu vào thư mục tàng hình của hệ điều hành
        # ==========================================
        # Tạo một file tạm ẩn, Live Server sẽ không bao giờ thấy được
        with tempfile.NamedTemporaryFile(delete=False, suffix=".webm") as file_tam:
            file_tam.write(noi_dung_file) 
            ten_file_goc = file_tam.name # Lấy đường dẫn tuyệt đối tàng hình đó
            
        try:
            # 1. Tải file lên Google
            file_tai_len = genai.upload_file(ten_file_goc)
            
            # 2. PHÒNG CHỜ: Đợi Google "tiêu hóa" xong file âm thanh
            while file_tai_len.state.name == 'PROCESSING':
                time.sleep(1) # Nghỉ ngơi 1 giây
                # Hỏi lại Google xem file đã xong chưa
                file_tai_len = genai.upload_file(ten_file_goc, mime_type="audio/webm")
                
            # 3. Nếu file bị lỗi không thể đọc được
            if file_tai_len.state.name == 'FAILED':
                raise Exception("Google không thể đọc được định dạng âm thanh này.")

            # 4. Khi file đã ACTIVE, chính thức gọi AI vào làm việc
            model = genai.GenerativeModel("gemini-2.5-flash") 
            hanh_trang.append(file_tai_len)
            
            response = await model.generate_content_async(hanh_trang)
            ket_qua_ai = response.text
            
            # 5. Xong việc thì xóa file trên Google
            file_tai_len.delete()
            
        
            
        except Exception as e:
            ket_qua_ai = f"Hệ thống AI đang gặp sự cố: {str(e)}"
            
        finally:
            # Vẫn dọn dẹp file tàng hình sau khi xong việc
            if os.path.exists(ten_file_goc):
                os.remove(ten_file_goc)

    # NẾU CHỈ GÕ CHỮ (KHÔNG CÓ FILE)
    else:
        try:
            # Thay đổi ở cả 2 chỗ trong file nhé:
            model = genai.GenerativeModel("gemini-2.5-flash")
            response =await model.generate_content_async(hanh_trang)
            ket_qua_ai = response.text
        except Exception as e:
            ket_qua_ai = f"Hệ thống AI đang gặp sự cố: {str(e)}"

    # Trả kết quả cuối cùng
    return {
        "trang_thai": "Thành công!",
        "nhan_xet_cua_ai": ket_qua_ai
    }
    
    
# ==========================================
# API CÔNG CỤ: KIỂM TRA CÁC MODEL AI ĐANG CÓ SẴN
# ==========================================
@router.get("/kiem-tra-model/")
def kiem_tra_model_kha_dung():
    danh_sach_model = []
    
    # Chạy vòng lặp đi hỏi Google xem có những model nào
    for m in genai.list_models():
        # Chỉ lấy những model có khả năng tạo ra nội dung (generateContent)
        if 'generateContent' in m.supported_generation_methods:
            danh_sach_model.append(m.name)
            
    return {
        "tong_so_model": len(danh_sach_model),
        "danh_sach_chi_tiet": danh_sach_model
    }