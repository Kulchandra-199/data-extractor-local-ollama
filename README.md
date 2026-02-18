# ATS Knowledge Graph with Graph RAG

This project implements a knowledge graph for an Applicant Tracking System (ATS) using Neo4j and provides Graph RAG (Retrieval-Augmented Generation) capabilities for querying the data.

## Features

- **Knowledge Graph**: Neo4j-based graph database storing ATS entities and relationships
- **Graph RAG**: AI-powered querying using OpenAI embeddings and graph traversal
- **REST API**: FastAPI endpoints for data management and chat functionality
- **Dummy Data**: Sample data for users, companies, jobs, and candidates

## Architecture

The knowledge graph includes the following entities:
- **Users**: HR professionals, recruiters, hiring managers
- **Companies**: Organizations posting job openings
- **Jobs**: Job postings with requirements and descriptions
- **Candidates**: Job applicants with skills and experience
- **Skills**: Technical and soft skills
- **Applications**: Job applications and their status

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Set up Neo4j database (local or cloud)

3. Create `.env` file with your configuration:
   ```
   NEO4J_URI=bolt://localhost:7687
   NEO4J_USER=neo4j
   NEO4J_PASSWORD=your_password
   OPENAI_API_KEY=your_openai_key
   ```

4. Run the application:
   ```bash
   python main.py
   ```

## API Endpoints

- `POST /init-db`: Initialize database with dummy data
- `POST /chat`: Chat with the knowledge graph using natural language
- `GET /graph`: Get graph visualization data
- `GET /stats`: Get database statistics

## Usage

1. Initialize the database with dummy data
2. Use the chat endpoint to ask questions about:
   - Job candidates and their skills
   - Company hiring patterns
   - Job requirements and matches
   - Application status and pipeline

## Example Queries

- "Find candidates with Python and React skills"
- "What companies are hiring for data scientists?"
- "Show me the application pipeline for senior developers"
- "Which candidates match the requirements for the frontend role?"
