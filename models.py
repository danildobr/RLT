import json
import os
from sqlalchemy.orm import relationship
from datetime import datetime 
from sqlalchemy import (BigInteger, Boolean, DateTime, Text, create_engine, exists,
                        Column, Integer, String, ForeignKey, LargeBinary)
from sqlalchemy.orm import declarative_base, relationship, sessionmaker
from dotenv import load_dotenv
load_dotenv()

user = os.getenv("POSTGRES_USER")
password = os.getenv("POSTGRES_PASSWORD")
host = os.getenv("POSTGRES_HOST", "localhost")
port = os.getenv("POSTGRES_PORT", "5432")
db = os.getenv("POSTGRES_DB")

DATABASE_URL = f"postgresql://{user}:{password}@{host}:{port}/{db}"
engine = create_engine(DATABASE_URL)
Session = sessionmaker(bind=engine)

Base = declarative_base()

class Videos(Base):
    '''Итоговая статистика по ролику '''
    __tablename__ = 'videos'
    
    id = Column(String, primary_key=True)
    creator_id = Column(String, nullable=False)
    video_created_at  = Column(DateTime, nullable=False)
    views_count = Column(Integer, nullable=False, default=0)
    likes_count = Column(Integer, nullable=False, default=0)
    comments_count = Column(Integer, nullable=False, default=0)
    reports_count = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    snapshots = relationship("VideoSnapshots", back_populates="video")

class Video_snapshots (Base):
    '''Почасовые замеры по ролику'''
    __tablename__ = 'Video_snapshots'
    
    id = Column(String, primary_key=True)
    
    video_id = Column(String, ForeignKey('videos.id'), nullable=False)  
    views_count = Column(Integer, nullable=False, default=0)
    likes_count = Column(Integer, nullable=False, default=0)
    comments_count = Column(Integer, nullable=False, default=0)
    reports_count = Column(Integer, nullable=False, default=0)
    delta_views_count = Column(Integer, nullable=False, default=0)
    delta_likes_count = Column(Integer, nullable=False, default=0)
    delta_comments_count = Column(Integer, nullable=False, default=0)
    delta_reports_count = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime, nullable=False)  
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    video = relationship("Videos", back_populates="snapshots")
