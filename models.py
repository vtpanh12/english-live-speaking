from sqlalchemy import Column, Integer, String
from database import Base

class LichSuChatDB(Base):
    __tablename__ ="lich_su_chat"
    id = Column(Integer, primary_key=True, index= True)
    ten_nguoi_dung = Column(String, index=True)
    cau_sai = Column(String)
    cau_da_sua = Column(String)