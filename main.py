from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import logging
from typing import Dict, Any
import os

from models import ChatRequest, ChatResponse, GraphData, DatabaseStats
from database import Neo4jDatabase
from true_graph_rag import TrueGraphRAG

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global variables for database and RAG service
db: Neo4jDatabase = None
rag_service: TrueGraphRAG = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifespan"""
    global db, rag_service
    
    # Startup
    logger.info("Starting True Graph RAG ATS application...")
    
    # Initialize database connection
    db = Neo4jDatabase()
    if not db.connect():
        logger.error("Failed to connect to Neo4j database")
        raise RuntimeError("Database connection failed")
    
    # Create constraints and initialize
    db.create_constraints()
    
    # Initialize True Graph RAG service
    rag_service = TrueGraphRAG(db)
    
    # Create embeddings only if they don't exist
    logger.info("Checking if embeddings exist...")
    if not rag_service.embeddings_exist():
        logger.info("Creating embeddings for graph nodes...")
        rag_service.create_embeddings()
    else:
        logger.info("Embeddings already exist, skipping creation")
    
    logger.info("Application started successfully with True Graph RAG")
    
    yield
    
    # Shutdown
    logger.info("Shutting down application...")
    if db:
        db.close()
    logger.info("Application shutdown complete")

# Create FastAPI app
app = FastAPI(
    title="True Graph RAG ATS API",
    description="True Graph RAG implementation for Applicant Tracking System",
    version="2.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

def get_db() -> Neo4jDatabase:
    """Dependency to get database instance"""
    if not db:
        raise HTTPException(status_code=500, detail="Database not initialized")
    return db

def get_rag_service() -> TrueGraphRAG:
    """Dependency to get RAG service instance"""
    if not rag_service:
        raise HTTPException(status_code=500, detail="RAG service not initialized")
    return rag_service

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "True Graph RAG ATS API",
        "version": "2.0.0",
        "status": "running",
        "docs": "/docs",
        "ui": "/static/index.html",
        "features": [
            "Vector embeddings for semantic search",
            "Intelligent graph traversal",
            "True RAG pipeline",
            "Cosine similarity matching"
        ]
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    if db and db.driver:
        try:
            with db.driver.session() as session:
                session.run("RETURN 1")
            return {"status": "healthy", "database": "connected", "rag": "initialized"}
        except Exception as e:
            return {"status": "unhealthy", "database": "disconnected", "error": str(e)}
    return {"status": "unhealthy", "database": "not_initialized"}

@app.post("/init-db", response_model=Dict[str, str])
async def initialize_database(db_instance: Neo4jDatabase = Depends(get_db)):
    """Initialize database with dummy data"""
    try:
        # Clear existing data
        db_instance.clear_database()
        
        # Clear existing embeddings since database was cleared
        rag = get_rag_service()
        rag.clear_embeddings()
        
        # Create dummy data
        db_instance.create_dummy_data()
        
        # Create new embeddings
        rag.create_embeddings()
        
        return {"message": "Database initialized successfully with dummy data and embeddings"}
    except Exception as e:
        logger.error(f"Error initializing database: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to initialize database: {str(e)}")

@app.post("/chat", response_model=ChatResponse)
async def chat_with_graph(
    request: ChatRequest,
    rag: TrueGraphRAG = Depends(get_rag_service)
):
    """Chat with the knowledge graph using True Graph RAG"""
    try:
        if not request.message.strip():
            raise HTTPException(status_code=400, detail="Message cannot be empty")
        
        # Process the query using True Graph RAG
        result = rag.query(request.message)
        
        return ChatResponse(
            answer=result["answer"],
            sources=result["sources"],
            confidence=result["confidence"]
        )
        
    except Exception as e:
        logger.error(f"Error processing chat request: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to process chat request: {str(e)}")

@app.post("/recreate-embeddings")
async def recreate_embeddings(rag: TrueGraphRAG = Depends(get_rag_service)):
    """Recreate embeddings for all nodes"""
    try:
        rag.create_embeddings(force_recreate=True)
        return {"message": "Embeddings recreated successfully"}
    except Exception as e:
        logger.error(f"Error recreating embeddings: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to recreate embeddings: {str(e)}")

@app.post("/save-embeddings")
async def save_embeddings(rag: TrueGraphRAG = Depends(get_rag_service)):
    """Manually save current embeddings to disk"""
    try:
        rag.save_embeddings()
        return {"message": "Embeddings saved successfully"}
    except Exception as e:
        logger.error(f"Error saving embeddings: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to save embeddings: {str(e)}")

@app.get("/embeddings/validate")
async def validate_embeddings(rag: TrueGraphRAG = Depends(get_rag_service)):
    """Validate if stored embeddings match current database"""
    try:
        is_valid = rag._validate_embeddings()
        return {
            "valid": is_valid,
            "message": "Embeddings are valid" if is_valid else "Embeddings are outdated"
        }
    except Exception as e:
        logger.error(f"Error validating embeddings: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to validate embeddings: {str(e)}")

@app.get("/embeddings/status")
async def get_embeddings_status(rag: TrueGraphRAG = Depends(get_rag_service)):
    """Get status of embeddings"""
    try:
        stats = rag.get_embeddings_stats()
        return {
            "embeddings_created": stats["total_embeddings"],
            "status": "ready" if stats["total_embeddings"] > 0 else "not_ready",
            "storage_file": stats["storage_file"],
            "file_exists": stats["file_exists"],
            "last_updated": stats["last_updated"]
        }
    except Exception as e:
        logger.error(f"Error getting embeddings status: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get embeddings status: {str(e)}")

@app.get("/graph", response_model=GraphData)
async def get_graph_data(db_instance: Neo4jDatabase = Depends(get_db)):
    """Get graph data for visualization"""
    try:
        graph_data = db_instance.get_graph_data()
        return GraphData(**graph_data)
    except Exception as e:
        logger.error(f"Error getting graph data: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get graph data: {str(e)}")

@app.get("/stats", response_model=DatabaseStats)
async def get_database_stats(db_instance: Neo4jDatabase = Depends(get_db)):
    """Get database statistics"""
    try:
        stats = db_instance.get_stats()
        return DatabaseStats(**stats)
    except Exception as e:
        logger.error(f"Error getting database stats: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get database stats: {str(e)}")

@app.get("/examples")
async def get_example_queries():
    """Get example queries for the True Graph RAG endpoint"""
    return {
        "examples": [
            "Find candidates with Python and React skills",
            "What companies are hiring for data scientists?",
            "Show me the application pipeline for senior developers",
            "Which candidates match the requirements for the frontend role?",
            "What jobs are available at TechCorp?",
            "Find senior Python developers with leadership skills",
            "Show me all open positions in San Francisco",
            "What's the status of applications for the Data Scientist role?"
        ],
        "features": [
            "Semantic similarity search using embeddings",
            "Intelligent graph traversal",
            "Context-aware responses",
            "Confidence scoring based on similarity"
        ]
    }

if __name__ == "__main__":
    import uvicorn
    
    # Get configuration from environment
    host = os.getenv("APP_HOST", "0.0.0.0")
    port = int(os.getenv("APP_PORT", 8000))
    
    logger.info(f"Starting True Graph RAG server on {host}:{port}")
    uvicorn.run(app, host=host, port=port)
