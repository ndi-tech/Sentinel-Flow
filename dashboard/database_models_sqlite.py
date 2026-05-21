#!/usr/bin/env python3
"""
SentinelFlow Database Models - SQLite Version
No server setup required - uses local file
"""

from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, JSON, Text, Index
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import json
import os

# Use SQLite (file-based database, no server needed!)
DATABASE_PATH = "sentinelflow.db"
DATABASE_URL = f"sqlite:///{DATABASE_PATH}"

print(f"✅ Using SQLite database: {DATABASE_PATH}")

# Create engine and base
engine = create_engine(DATABASE_URL, echo=False)
Base = declarative_base()

class ScanResult(Base):
    """Store scan results"""
    __tablename__ = 'scan_results'
    
    id = Column(Integer, primary_key=True)
    scan_id = Column(String(50), unique=True, nullable=False)
    timestamp = Column(DateTime, default=datetime.now)
    security_score = Column(Integer)
    risk_level = Column(String(20))
    critical_count = Column(Integer)
    high_count = Column(Integer)
    medium_count = Column(Integer)
    low_count = Column(Integer)
    total_vulnerabilities = Column(Integer)
    estimated_fix_hours = Column(Integer)
    vulnerabilities_json = Column(Text)
    
    def to_dict(self):
        return {
            'id': self.id,
            'scan_id': self.scan_id,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'security_score': self.security_score,
            'risk_level': self.risk_level,
            'critical_count': self.critical_count,
            'high_count': self.high_count,
            'medium_count': self.medium_count,
            'low_count': self.low_count,
            'total_vulnerabilities': self.total_vulnerabilities,
            'estimated_fix_hours': self.estimated_fix_hours,
            'vulnerabilities': json.loads(self.vulnerabilities_json) if self.vulnerabilities_json else []
        }

class VulnerabilityTrend(Base):
    """Track vulnerability trends"""
    __tablename__ = 'vulnerability_trends'
    
    id = Column(Integer, primary_key=True)
    date = Column(DateTime, default=datetime.now)
    vulnerability_type = Column(String(100))
    severity = Column(String(20))
    count = Column(Integer)
    scan_id = Column(String(50))

class SecurityMetric(Base):
    """Store security metrics"""
    __tablename__ = 'security_metrics'
    
    id = Column(Integer, primary_key=True)
    metric_name = Column(String(100))
    metric_value = Column(Float)
    timestamp = Column(DateTime, default=datetime.now)
    tags = Column(JSON)

# Create all tables
def init_database():
    """Initialize database tables"""
    try:
        Base.metadata.create_all(engine)
        print("✅ SQLite database created successfully")
        print(f"   File: {os.path.abspath(DATABASE_PATH)}")
        return True
    except Exception as e:
        print(f"❌ Database initialization failed: {e}")
        return False

# Create session factory
Session = sessionmaker(bind=engine)

def get_session():
    """Get database session"""
    return Session()

if __name__ == "__main__":
    print("\n" + "="*60)
    print("SentinelFlow Database Setup (SQLite)")
    print("="*60)
    
    if init_database():
        print("\n✅ Database ready!")
        print("   No PostgreSQL needed - using local SQLite file")
    else:
        print("\n❌ Setup failed")
    
    print("="*60)
