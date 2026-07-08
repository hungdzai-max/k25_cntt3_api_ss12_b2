from fastapi import FastAPI, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker, Session

# 1. Cấu hình Database
DATABASE_URL = "mysql+pymysql://root:password@localhost:3306/shop_db"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# 2. Định nghĩa Model Database
class CustomerModel(Base):
    __tablename__ = "customers"
    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(255), nullable=False)
    phone = Column(String(20), nullable=False)
    address = Column(String(255), nullable=False)

# 3. Định nghĩa Pydantic Schema cho Request Body
class CustomerUpdate(BaseModel):
    full_name: str
    phone: str
    address: str

# 4. Khởi tạo FastAPI
app = FastAPI()

# 5. Hàm Dependency để quản lý Session an toàn 
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()  # Giải phóng kết nối, tránh bẫy treo database

# 6. API Cập nhật thông tin khách hàng
@app.put("/customers/{customer_id}")
def update_customer(
    customer_id: int, 
    customer_update: CustomerUpdate, 
    db: Session = Depends(get_db)  
):
    # Tìm khách hàng theo customer_id
    customer = db.query(CustomerModel).filter(CustomerModel.id == customer_id).first()
    
    # Nếu không tìm thấy khách hàng, trả về lỗi 404 Not Found
    if customer is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Customer not found"
        )
    
    # Cập nhật thông tin mới vào bản ghi cũ
    customer.full_name = customer_update.full_name
    customer.phone = customer_update.phone
    customer.address = customer_update.address
    
    # Lưu thay đổi và đồng bộ lại dữ liệu
    db.commit()           
    db.refresh(customer)  
    
    return {
        "message": "Customer updated successfully",
        "data": {
            "id": customer.id,
            "full_name": customer.full_name,
            "phone": customer.phone,
            "address": customer.address
        }
    }
