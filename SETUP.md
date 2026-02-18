# ATS Knowledge Graph Setup Guide

This guide will help you set up and run the ATS Knowledge Graph system with Neo4j and Graph RAG capabilities.

## Prerequisites

1. **Python 3.8+** - Install from [python.org](https://python.org)
2. **Neo4j Database** - Install and run locally
3. **OpenAI API Key** (optional for enhanced chat functionality)

## Step 1: Install Neo4j

### Option A: Neo4j Desktop (Recommended for beginners)
1. Download from [neo4j.com/download](https://neo4j.com/download)
2. Install and create a new project
3. Create a new database with:
   - Name: `ats-graph`
   - Password: `your_password_here` (remember this!)
   - Version: Neo4j 5.x

### Option B: Neo4j Community Edition
```bash
# On macOS with Homebrew
brew install neo4j

# Start Neo4j
neo4j start

# Set password (first time only)
cypher-shell -u neo4j -p neo4j
# In the shell, run: ALTER CURRENT USER SET PASSWORD FROM 'neo4j' TO 'your_password_here'
```

### Option C: Docker
```bash
docker run \
    --name neo4j-ats \
    -p 7474:7474 -p 7687:7687 \
    -e NEO4J_AUTH=neo4j/your_password_here \
    -e NEO4J_PLUGINS='["apoc"]' \
    neo4j:5.15.0
```

## Step 2: Configure Environment

1. **Copy the environment template:**
   ```bash
   cp .env.example .env
   ```

2. **Edit `.env` file:**
   ```bash
   # Neo4j Configuration
   NEO4J_URI=bolt://localhost:7687
   NEO4J_USER=neo4j
   NEO4J_PASSWORD=your_actual_password_here
   
   # OpenAI Configuration (optional)
   OPENAI_API_KEY=your_openai_api_key_here
   
   # Application Configuration
   APP_HOST=0.0.0.0
   APP_PORT=8000
   ```

## Step 3: Install Dependencies

```bash
# Install Python dependencies
pip install -r requirements.txt

# Or if you prefer pip3
pip3 install -r requirements.txt
```

## Step 4: Start the System

### Quick Start (Recommended)
```bash
# Make the startup script executable
chmod +x start.sh

# Run the startup script
./start.sh
```

### Manual Start
```bash
# Start the FastAPI server
python main.py
# or
python3 main.py
```

## Step 5: Access the System

Once running, you can access:

- **Web UI**: http://localhost:8000/static/index.html
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health
- **API Root**: http://localhost:8000/

## Step 6: Initialize the Database

1. **Using the Web UI:**
   - Open http://localhost:8000/static/index.html
   - Click "Initialize Database with Dummy Data"

2. **Using the API:**
   ```bash
   curl -X POST http://localhost:8000/init-db
   ```

3. **Using the test script:**
   ```bash
   python test_system.py
   ```

## Step 7: Test the System

### Test Chat Functionality
Try these example queries in the web UI:

- "Find candidates with Python skills"
- "What jobs are available at TechCorp?"
- "Show me senior developers"
- "What companies are hiring?"

### Test API Endpoints
```bash
# Get database stats
curl http://localhost:8000/stats

# Search candidates
curl "http://localhost:8000/candidates/search?skills=Python,React"

# Get company jobs
curl http://localhost:8000/jobs/comp_001
```

## Troubleshooting

### Common Issues

1. **Neo4j Connection Failed**
   - Ensure Neo4j is running: `neo4j status`
   - Check password in `.env` file
   - Verify Neo4j is listening on port 7687

2. **Port Already in Use**
   - Change port in `.env` file
   - Kill existing process: `lsof -ti:8000 | xargs kill -9`

3. **Python Dependencies Issues**
   - Use virtual environment: `python -m venv venv && source venv/bin/activate`
   - Upgrade pip: `pip install --upgrade pip`

4. **OpenAI API Errors**
   - Check API key in `.env` file
   - Verify API key is valid and has credits
   - System works without OpenAI (fallback responses)

### Debug Mode

Enable debug logging by modifying `main.py`:
```python
logging.basicConfig(level=logging.DEBUG)
```

### Check Logs

The application logs to console. Look for:
- Connection status
- Database operations
- API requests
- Error messages

## System Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Web UI        │    │   FastAPI       │    │   Neo4j         │
│   (HTML/JS)     │◄──►│   Server        │◄──►│   Database      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                              │
                              ▼
                       ┌─────────────────┐
                       │   Graph RAG     │
                       │   Service       │
                       └─────────────────┘
```

## Data Model

The system creates a knowledge graph with:

- **Users**: HR professionals, recruiters, hiring managers
- **Companies**: Organizations posting job openings  
- **Jobs**: Job postings with requirements
- **Candidates**: Job applicants with skills
- **Skills**: Technical and soft skills
- **Applications**: Job applications and status

## Next Steps

1. **Add Real Data**: Replace dummy data with actual ATS data
2. **Enhance Queries**: Add more complex graph traversal queries
3. **Improve AI**: Fine-tune OpenAI prompts for better responses
4. **Add Authentication**: Implement user authentication and authorization
5. **Scale**: Consider Neo4j clustering for production use

## Support

If you encounter issues:

1. Check the logs for error messages
2. Verify Neo4j connection and credentials
3. Ensure all dependencies are installed
4. Check the API documentation at `/docs`

## License

This project is open source. Feel free to modify and extend for your needs.
