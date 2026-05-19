from sqlalchemy import Column,String,Integer,Text,DateTime
from datetime import datetime
from app.db.database import Base

class Job(Base):
    __tablename__="jobs"

    id=Column(Integer,primary_key=True,index=True)
    user_id=Column(Integer,nullable=True)

    type=Column(String,nullable=False)
    status=Column(String,default="PENDING")

    input_data=Column(Text,nullable=False)
    result=Column(Text,nullable=True)
    retry_count = Column(Integer, default=0)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)

