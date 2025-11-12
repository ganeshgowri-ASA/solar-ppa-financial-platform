"""Main FastAPI application."""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional

from backend.config.settings import get_settings
from backend.config.database import get_db, init_db
from backend.models import Project, ProjectStatus, ProjectType
from backend.api import schemas
from backend.services.site_survey_service import SiteSurveyService
from backend.services.shadow_service import ShadowAnalysisService
from backend.services.weather_service import WeatherService
from backend.services.risk_service import RiskAssessmentService
from backend.services.solar_analysis_service import SolarAnalysisService
from backend.services.financial_service import FinancialModelingService
from backend.services.report_service import ReportGenerationService
from backend.services.ai_service import AIOrchestrationService

settings = get_settings()

# Initialize FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Professional-grade web application for solar PV project development"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
site_survey_service = SiteSurveyService()
shadow_service = ShadowAnalysisService()
weather_service = WeatherService()
risk_service = RiskAssessmentService()
solar_service = SolarAnalysisService()
financial_service = FinancialModelingService()
report_service = ReportGenerationService()
ai_service = AIOrchestrationService()


@app.on_event("startup")
async def startup_event():
    """Initialize database on startup."""
    init_db()


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


# ==================== Project Endpoints ====================

@app.post("/api/projects/", response_model=schemas.ProjectResponse)
async def create_project(
    project: schemas.ProjectCreate,
    db: Session = Depends(get_db)
):
    """Create a new project."""
    db_project = Project(**project.dict())
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project


@app.get("/api/projects/", response_model=List[schemas.ProjectResponse])
async def list_projects(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """List all projects."""
    projects = db.query(Project).filter(Project.is_active == True).offset(skip).limit(limit).all()
    return projects


@app.get("/api/projects/{project_id}", response_model=schemas.ProjectResponse)
async def get_project(
    project_id: int,
    db: Session = Depends(get_db)
):
    """Get project by ID."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


@app.put("/api/projects/{project_id}", response_model=schemas.ProjectResponse)
async def update_project(
    project_id: int,
    project_update: schemas.ProjectUpdate,
    db: Session = Depends(get_db)
):
    """Update project."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    for key, value in project_update.dict(exclude_unset=True).items():
        setattr(project, key, value)

    db.commit()
    db.refresh(project)
    return project


# ==================== Site Survey Endpoints ====================

@app.post("/api/projects/{project_id}/site-survey")
async def create_site_survey(
    project_id: int,
    survey_data: schemas.SiteSurveyCreate,
    db: Session = Depends(get_db)
):
    """Create site survey for project."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    site_survey = site_survey_service.create_site_survey(
        project=project,
        survey_data=survey_data.dict()
    )

    db.add(site_survey)
    db.commit()
    db.refresh(site_survey)

    return site_survey


# ==================== Shadow Analysis Endpoints ====================

@app.post("/api/projects/{project_id}/shadow-analysis")
async def perform_shadow_analysis(
    project_id: int,
    analysis_params: schemas.ShadowAnalysisCreate,
    db: Session = Depends(get_db)
):
    """Perform shadow analysis for project."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    shadow_analysis = shadow_service.perform_shadow_analysis(
        project=project,
        analysis_params=analysis_params.dict()
    )

    db.add(shadow_analysis)
    db.commit()
    db.refresh(shadow_analysis)

    return shadow_analysis


# ==================== Weather Data Endpoints ====================

@app.post("/api/projects/{project_id}/weather-data")
async def fetch_weather_data(
    project_id: int,
    data_source: str = "openweathermap",
    db: Session = Depends(get_db)
):
    """Fetch weather data for project."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    weather_data = weather_service.fetch_weather_data(
        project=project,
        data_source=data_source
    )

    db.add(weather_data)
    db.commit()
    db.refresh(weather_data)

    return weather_data


# ==================== Risk Assessment Endpoints ====================

@app.post("/api/projects/{project_id}/risk-assessment")
async def perform_risk_assessment(
    project_id: int,
    assessment_data: schemas.RiskAssessmentCreate,
    db: Session = Depends(get_db)
):
    """Perform risk assessment for project."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    risk_assessment = risk_service.perform_risk_assessment(
        project=project,
        assessment_data=assessment_data.dict()
    )

    db.add(risk_assessment)
    db.commit()
    db.refresh(risk_assessment)

    return risk_assessment


# ==================== Solar Analysis Endpoints ====================

@app.post("/api/projects/{project_id}/solar-analysis")
async def calculate_solar_potential(
    project_id: int,
    db: Session = Depends(get_db)
):
    """Calculate solar potential for project."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # Get weather data
    weather_data = db.query(WeatherData).filter(
        WeatherData.project_id == project_id
    ).first()

    if not weather_data:
        # Fetch weather data first
        weather_data = weather_service.fetch_weather_data(project)
        db.add(weather_data)
        db.commit()

    # Get shadow analysis if available
    shadow_analysis = db.query(ShadowAnalysis).filter(
        ShadowAnalysis.project_id == project_id
    ).first()

    solar_analysis = solar_service.calculate_solar_potential(
        project=project,
        weather_data=weather_data,
        shadow_analysis=shadow_analysis
    )

    return solar_analysis


# ==================== Financial Modeling Endpoints ====================

@app.post("/api/projects/{project_id}/financial-model")
async def create_financial_model(
    project_id: int,
    financial_params: schemas.FinancialModelCreate,
    db: Session = Depends(get_db)
):
    """Create financial model for project."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # Get solar analysis for energy production
    solar_analysis = solar_service.calculate_solar_potential(
        project=project,
        weather_data=weather_service.fetch_weather_data(project)
    )

    financial_model = financial_service.create_financial_model(
        project=project,
        energy_production=solar_analysis,
        financial_params=financial_params.dict()
    )

    db.add(financial_model)
    db.commit()
    db.refresh(financial_model)

    return financial_model


# ==================== Report Generation Endpoints ====================

@app.post("/api/projects/{project_id}/reports")
async def generate_report(
    project_id: int,
    report_params: schemas.ReportCreate,
    db: Session = Depends(get_db)
):
    """Generate report for project."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    report = report_service.generate_report(
        project=project,
        report_type=report_params.report_type,
        report_format=report_params.report_format
    )

    db.add(report)
    db.commit()
    db.refresh(report)

    return report


# ==================== AI Analysis Endpoints ====================

@app.post("/api/projects/{project_id}/ai-analysis")
async def ai_analyze_project(
    project_id: int,
    db: Session = Depends(get_db)
):
    """Perform AI-powered analysis of project."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    analysis = ai_service.analyze_project(
        project=project,
        analysis_context={}
    )

    return analysis


# ==================== Comprehensive Analysis Endpoint ====================

@app.post("/api/projects/{project_id}/complete-analysis")
async def perform_complete_analysis(
    project_id: int,
    db: Session = Depends(get_db)
):
    """Perform complete project analysis (all modules)."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    results = {}

    try:
        # Weather data
        weather_data = weather_service.fetch_weather_data(project)
        db.add(weather_data)
        results["weather"] = "completed"

        # Risk assessment
        risk_assessment = risk_service.perform_risk_assessment(project, {})
        db.add(risk_assessment)
        results["risk_assessment"] = "completed"

        # Solar analysis
        solar_analysis = solar_service.calculate_solar_potential(
            project, weather_data
        )
        results["solar_analysis"] = solar_analysis

        # Financial model
        financial_model = financial_service.create_financial_model(
            project, solar_analysis, {}
        )
        db.add(financial_model)
        results["financial_model"] = "completed"

        db.commit()

        return {
            "status": "success",
            "project_id": project_id,
            "analysis_results": results
        }

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


def start_server():
    """Start the API server."""
    import uvicorn
    uvicorn.run(
        "backend.api.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.debug
    )


if __name__ == "__main__":
    start_server()
