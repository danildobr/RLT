from sqlalchemy.orm import relationship, sessionmaker
from datetime import datetime 
from sqlalchemy import (DateTime,
                        Column, Integer, String, ForeignKey)
from sqlalchemy.orm import declarative_base, relationship
from config import engine

Base = declarative_base()

# Создаем фабрику сессий
Session = sessionmaker(bind=engine)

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
    
    snapshots = relationship("Video_snapshots", back_populates="video")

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
