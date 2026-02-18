#!/bin/bash

echo "🚀 Starting ATS Knowledge Graph System..."

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8+ first."
    exit 1
fi

# Check if Neo4j is running (basic check)
echo "🔍 Checking Neo4j connection..."
if ! nc -z localhost 7687 2>/dev/null; then
    echo "⚠️  Warning: Neo4j doesn't seem to be running on localhost:7687"
    echo "   Make sure Neo4j is started and accessible"
    echo "   You can start Neo4j with: neo4j start"
fi

# Install dependencies if requirements.txt exists
if [ -f "requirements.txt" ]; then
    echo "📦 Installing Python dependencies..."
    pip3 install -r requirements.txt
fi

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "📝 Creating .env file..."
    cat > .env << EOF
# Neo4j Local Configuration
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=your_password_here

# OpenAI Configuration (add your key later)
OPENAI_API_KEY=your_openai_api_key_here

# Application Configuration
APP_HOST=0.0.0.0
APP_PORT=8000
EOF
    echo "✅ Created .env file. Please update it with your Neo4j password and OpenAI API key."
fi

# Start the application
echo "🌟 Starting FastAPI server..."
echo "   API will be available at: http://localhost:8000"
echo "   Web UI will be available at: http://localhost:8000/static/index.html"
echo "   API documentation at: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

python3 main.py
