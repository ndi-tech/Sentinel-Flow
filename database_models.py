#!/usr/bin/env python3
"""
SentinelFlow Database Models - PostgreSQL Schema
"""

from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, JSON, Text, Index
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import json

# Import database config
try:
    from db_config import DATABASE_URL
    print("✅ Database configuration loaded")
except:
    DATABASE_URL = "postgresql://postgres:sentinel123@localhost:5432/sentinelflow"
    print("⚠️ Using default database config")

# Create engine and base
engine = create_engine(DATABASE_URL, echo=False)
Base = declarative_base()

class ScanResult(Base):
    """Store scan results"""
    __tablename__ = 'scan_results'
    
    id = Column(Integer, primary_key=True)
    scan_id = Column(String(50), unique=True, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    security_score = Column(Integer)
    risk_level = Column(String(20))
    critical_count = Column(Integer)
    high_count = Column(Integer)
    medium_count = Column(Integer)
    low_count = Column(Integer)
    total_vulnerabilities = Column(Integer)
    estimated_fix_hours = Column(Integer)
    
    # Store full vulnerability details as JSON
    vulnerabilities_json = Column(Text)
    
    # Indexes for faster queries
    __table_args__ = (
        Index('idx_timestamp', 'timestamp'),
        Index('idx_security_score', 'security_score'),
    )
    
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
    """Track vulnerability trends over time"""
    __tablename__ = 'vulnerability_trends'
    
    id = Column(Integer, primary_key=True)
    date = Column(DateTime, default=datetime.utcnow)
    vulnerability_type = Column(String(100))
    severity = Column(String(20))
    count = Column(Integer)
    scan_id = Column(String(50))

class SecurityMetric(Base):
    """Store security metrics for dashboard"""
    __tablename__ = 'security_metrics'
    
    id = Column(Integer, primary_key=True)
    metric_name = Column(String(100))
    metric_value = Column(Float)
    timestamp = Column(DateTime, default=datetime.utcnow)
    tags = Column(JSON)

# Create all tables
def init_database():
    """Initialize database tables"""
    try:
        Base.metadata.create_all(engine)
        print("✅ Database tables created successfully")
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
    print("SentinelFlow Database Setup")
    print("="*60)
    
    if init_database():
        print("\n📊 Database ready for use!")
        print("   Tables created: scan_results, vulnerability_trends, security_metrics")
    else:
        print("\n⚠️ Please ensure PostgreSQL is running:")
        print("   docker run --name sentinelflow-postgres -e POSTGRES_PASSWORD=sentinel123 -e POSTGRES_DB=sentinelflow -p 5432:5432 -d postgres:15")
    
    print("="*60)
