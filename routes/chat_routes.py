from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database import SessionLocal
import models

router = APIRouter()
class LichSuChat(BaseModel):
    ten_nguoi_dung: str
    cau_sai: str
    cau_da_sua: str
    
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        
@router.post("/luu-lich-su-chat/")
async def luu_chat(lich_su: LichSuChat, db: Session = Depends(get_db)):
    thung_hang_moi = models.LichSuChatBD(
        ten_nguoi_dung = lich_su.ten_nguoi_dung,
        cau_sai = lich_su.cau_sai,
        cau_da_sua = lich_su.cau_da_sua
    )
    
    db.add(thung_hang_moi)
    db.commit()
    db.refresh(thung_hang_moi)
    return {
        "trang_thai": "Đã lưu vĩnh viễn vào Database!",
        "id_ban_ghi": thung_hang_moi.id, # Lấy ID vừa được SQLite tự động sinh ra
        "chi_tiet": f"Lịch sử của {thung_hang_moi.ten_nguoi_dung} đã được ghi nhận."
    }
# API LẤY TOÀN BỘ DANH SÁCH LỊCH SỬ CHAT
@router.get("/danh-sach-lich-su/")
async def lay_danh_sach(db: Session = Depends(get_db)):
    # Lệnh query.all() sẽ chạy vào kho, gom toàn bộ các thùng hàng (bản ghi) mang ra ngoài
    danh_sach = db.query(models.LichSuChatDB).all()
    
    return {
        "tong_so_luong": len(danh_sach),
        "du_lieu": danh_sach
    }


# API LẤY TOÀN BỘ DANH SÁCH LỊCH SỬ CHAT
@router.get("/danh-sach-lich-su/")
async def lay_danh_sach(db: Session = Depends(get_db)):
    
    # 1. Lấy các "thùng hàng sắt" từ kho ra
    danh_sach_tu_db = db.query(models.LichSuChatDB).all()
    
    # 2. Tạo một danh sách trống để chứa các "tờ giấy"
    danh_sach_json = []
    
    # 3. Vòng lặp: Mở từng thùng hàng, chép thông tin ra giấy
    for ban_ghi in danh_sach_tu_db:
        danh_sach_json.append({
            "id": ban_ghi.id,
            "ten_nguoi_dung": ban_ghi.ten_nguoi_dung,
            "cau_sai": ban_ghi.cau_sai,
            "cau_da_sua": ban_ghi.cau_da_sua
        })
    
    # 4. Gửi các "tờ giấy" (đã tương thích 100% với JSON) về cho trình duyệt
    return {
        "thong_bao": "Lấy dữ liệu thành công!",
        "tong_so_luong": len(danh_sach_json),
        "du_lieu": danh_sach_json
    }