"""
Database operations and ORM models for the Solar PPA Financial Platform.

This module provides database connectivity and ORM models using SQLAlchemy,
supporting both SQLite (development) and PostgreSQL (production).
"""

from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from loguru import logger
from sqlalchemy import (
    Boolean,
    Column,
    create_engine,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, Session, sessionmaker

from core.constants import DatabaseTables, FilePaths
from core.utils import ensure_directory

# Base class for ORM models
Base = declarative_base()


# ORM Models
class Site(Base):
    """ORM model for site information."""

    __tablename__ = DatabaseTables.SITES

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    address = Column(Text, nullable=True)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    area_sqm = Column(Float, nullable=False)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    metadata_ = Column("metadata", JSON, nullable=True)

    # Relationships
    boundaries = relationship(
        "Boundary", back_populates="site", cascade="all, delete-orphan"
    )
    sectors = relationship(
        "Sector", back_populates="site", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Site(id={self.id}, name='{self.name}', area={self.area_sqm:.2f} m²)>"

    def to_dict(self) -> Dict[str, Any]:
        """Convert site to dictionary representation."""
        return {
            "id": self.id,
            "name": self.name,
            "address": self.address,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "area_sqm": self.area_sqm,
            "description": self.description,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "metadata": self.metadata_,
        }


class Boundary(Base):
    """ORM model for site boundaries."""

    __tablename__ = DatabaseTables.BOUNDARIES

    id = Column(Integer, primary_key=True, autoincrement=True)
    site_id = Column(Integer, ForeignKey(f"{DatabaseTables.SITES}.id"), nullable=False)
    boundary_type = Column(
        String(50), nullable=False, default="main"
    )  # main, setback, sector
    geometry = Column(JSON, nullable=False)  # GeoJSON geometry
    area_sqm = Column(Float, nullable=True)
    perimeter_m = Column(Float, nullable=True)
    is_valid = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    site = relationship("Site", back_populates="boundaries")

    def __repr__(self) -> str:
        return (
            f"<Boundary(id={self.id}, site_id={self.site_id}, "
            f"type='{self.boundary_type}')>"
        )

    def to_dict(self) -> Dict[str, Any]:
        """Convert boundary to dictionary representation."""
        return {
            "id": self.id,
            "site_id": self.site_id,
            "boundary_type": self.boundary_type,
            "geometry": self.geometry,
            "area_sqm": self.area_sqm,
            "perimeter_m": self.perimeter_m,
            "is_valid": self.is_valid,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Sector(Base):
    """ORM model for site sectors (multi-zone splitting)."""

    __tablename__ = DatabaseTables.SECTORS

    id = Column(Integer, primary_key=True, autoincrement=True)
    site_id = Column(Integer, ForeignKey(f"{DatabaseTables.SITES}.id"), nullable=False)
    name = Column(String(255), nullable=False)
    geometry = Column(JSON, nullable=False)  # GeoJSON geometry
    area_sqm = Column(Float, nullable=False)
    sector_index = Column(Integer, nullable=False)
    metadata_ = Column("metadata", JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    site = relationship("Site", back_populates="sectors")

    def __repr__(self) -> str:
        return (
            f"<Sector(id={self.id}, site_id={self.site_id}, "
            f"name='{self.name}', area={self.area_sqm:.2f} m²)>"
        )

    def to_dict(self) -> Dict[str, Any]:
        """Convert sector to dictionary representation."""
        return {
            "id": self.id,
            "site_id": self.site_id,
            "name": self.name,
            "geometry": self.geometry,
            "area_sqm": self.area_sqm,
            "sector_index": self.sector_index,
            "metadata": self.metadata_,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Database:
    """Database manager for handling connections and operations."""

    def __init__(self, database_url: Optional[str] = None, echo: bool = False):
        """
        Initialize database connection.

        Args:
            database_url: Database connection URL (None for default SQLite)
            echo: Whether to echo SQL statements
        """
        if database_url is None:
            # Default to SQLite
            data_dir = ensure_directory(FilePaths.DATA_DIR)
            db_path = data_dir / "solar_ppa.db"
            database_url = f"sqlite:///{db_path}"

        logger.info(f"Initializing database: {database_url}")
        
        self.engine = create_engine(database_url, echo=echo)
        self.SessionLocal = sessionmaker(
            autocommit=False, autoflush=False, bind=self.engine
        )

        # Create tables if they don't exist
        Base.metadata.create_all(bind=self.engine)
        logger.info("Database tables created/verified")

    def get_session(self) -> Session:
        """
        Get a new database session.

        Returns:
            SQLAlchemy session
        """
        return self.SessionLocal()

    def create_site(
        self,
        name: str,
        latitude: float,
        longitude: float,
        area_sqm: float,
        address: Optional[str] = None,
        description: Optional[str] = None,
        metadata: Optional[Dict] = None,
    ) -> Site:
        """
        Create a new site record.

        Args:
            name: Site name
            latitude: Site latitude
            longitude: Site longitude
            area_sqm: Site area in square meters
            address: Site address
            description: Site description
            metadata: Additional metadata

        Returns:
            Created Site object
        """
        session = self.get_session()
        try:
            site = Site(
                name=name,
                latitude=latitude,
                longitude=longitude,
                area_sqm=area_sqm,
                address=address,
                description=description,
                metadata_=metadata,
            )
            session.add(site)
            session.commit()
            session.refresh(site)
            logger.info(f"Created site: {site.name} (ID: {site.id})")
            return site
        except Exception as e:
            session.rollback()
            logger.error(f"Error creating site: {e}")
            raise
        finally:
            session.close()

    def get_site(self, site_id: int) -> Optional[Site]:
        """
        Retrieve a site by ID.

        Args:
            site_id: Site ID

        Returns:
            Site object or None if not found
        """
        session = self.get_session()
        try:
            site = session.query(Site).filter(Site.id == site_id).first()
            return site
        finally:
            session.close()

    def get_all_sites(self) -> List[Site]:
        """
        Retrieve all sites.

        Returns:
            List of Site objects
        """
        session = self.get_session()
        try:
            sites = session.query(Site).order_by(Site.created_at.desc()).all()
            return sites
        finally:
            session.close()

    def update_site(self, site_id: int, **kwargs) -> Optional[Site]:
        """
        Update a site record.

        Args:
            site_id: Site ID
            **kwargs: Fields to update

        Returns:
            Updated Site object or None if not found
        """
        session = self.get_session()
        try:
            site = session.query(Site).filter(Site.id == site_id).first()
            if not site:
                return None

            for key, value in kwargs.items():
                if hasattr(site, key):
                    setattr(site, key, value)

            site.updated_at = datetime.utcnow()
            session.commit()
            session.refresh(site)
            logger.info(f"Updated site: {site.name} (ID: {site.id})")
            return site
        except Exception as e:
            session.rollback()
            logger.error(f"Error updating site: {e}")
            raise
        finally:
            session.close()

    def delete_site(self, site_id: int) -> bool:
        """
        Delete a site record.

        Args:
            site_id: Site ID

        Returns:
            True if deleted, False if not found
        """
        session = self.get_session()
        try:
            site = session.query(Site).filter(Site.id == site_id).first()
            if not site:
                return False

            session.delete(site)
            session.commit()
            logger.info(f"Deleted site ID: {site_id}")
            return True
        except Exception as e:
            session.rollback()
            logger.error(f"Error deleting site: {e}")
            raise
        finally:
            session.close()

    def create_boundary(
        self,
        site_id: int,
        geometry: Dict,
        boundary_type: str = "main",
        area_sqm: Optional[float] = None,
        perimeter_m: Optional[float] = None,
    ) -> Boundary:
        """
        Create a boundary record.

        Args:
            site_id: Site ID
            geometry: GeoJSON geometry
            boundary_type: Type of boundary (main, setback, sector)
            area_sqm: Boundary area
            perimeter_m: Boundary perimeter

        Returns:
            Created Boundary object
        """
        session = self.get_session()
        try:
            boundary = Boundary(
                site_id=site_id,
                geometry=geometry,
                boundary_type=boundary_type,
                area_sqm=area_sqm,
                perimeter_m=perimeter_m,
            )
            session.add(boundary)
            session.commit()
            session.refresh(boundary)
            logger.info(f"Created boundary for site ID: {site_id}")
            return boundary
        except Exception as e:
            session.rollback()
            logger.error(f"Error creating boundary: {e}")
            raise
        finally:
            session.close()

    def get_site_boundaries(
        self, site_id: int, boundary_type: Optional[str] = None
    ) -> List[Boundary]:
        """
        Get boundaries for a site.

        Args:
            site_id: Site ID
            boundary_type: Filter by boundary type

        Returns:
            List of Boundary objects
        """
        session = self.get_session()
        try:
            query = session.query(Boundary).filter(Boundary.site_id == site_id)
            if boundary_type:
                query = query.filter(Boundary.boundary_type == boundary_type)
            return query.all()
        finally:
            session.close()

    def create_sector(
        self,
        site_id: int,
        name: str,
        geometry: Dict,
        area_sqm: float,
        sector_index: int,
        metadata: Optional[Dict] = None,
    ) -> Sector:
        """
        Create a sector record.

        Args:
            site_id: Site ID
            name: Sector name
            geometry: GeoJSON geometry
            area_sqm: Sector area
            sector_index: Sector index
            metadata: Additional metadata

        Returns:
            Created Sector object
        """
        session = self.get_session()
        try:
            sector = Sector(
                site_id=site_id,
                name=name,
                geometry=geometry,
                area_sqm=area_sqm,
                sector_index=sector_index,
                metadata_=metadata,
            )
            session.add(sector)
            session.commit()
            session.refresh(sector)
            logger.info(f"Created sector '{name}' for site ID: {site_id}")
            return sector
        except Exception as e:
            session.rollback()
            logger.error(f"Error creating sector: {e}")
            raise
        finally:
            session.close()

    def get_site_sectors(self, site_id: int) -> List[Sector]:
        """
        Get sectors for a site.

        Args:
            site_id: Site ID

        Returns:
            List of Sector objects
        """
        session = self.get_session()
        try:
            return (
                session.query(Sector)
                .filter(Sector.site_id == site_id)
                .order_by(Sector.sector_index)
                .all()
            )
        finally:
            session.close()


# Global database instance
_db_instance: Optional[Database] = None


def get_database(database_url: Optional[str] = None, echo: bool = False) -> Database:
    """
    Get or create global database instance.

    Args:
        database_url: Database connection URL
        echo: Whether to echo SQL statements

    Returns:
        Database instance
    """
    global _db_instance
    if _db_instance is None:
        _db_instance = Database(database_url, echo)
    return _db_instance
