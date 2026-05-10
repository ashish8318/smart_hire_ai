# Smart Hire AI - AI-Powered Job Provider Platform

An intelligent job matching platform that uses AI embeddings to connect job seekers with relevant opportunities.

## Features

- **User Portal**: Job seekers can create profiles, upload resumes, and get AI-powered job recommendations
- **Recruiter Portal**: Recruiters can post jobs, manage applications, and sync jobs to the vector database
- **AI Matching**: Uses embeddings and ChromaDB for intelligent resume-to-job matching
- **Authentication**: Secure JWT-based authentication for both users and recruiters
- **Resume Processing**: Automatic text extraction from PDF and DOCX files
- **Vector Database**: ChromaDB integration for semantic search and matching

## Quick Start

### Prerequisites

- Python 3.9+
- PostgreSQL database
- Ollama (for embeddings)
- ChromaDB

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd smart_hire_ai
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Initialize database**
   ```bash
   python -c "from app.database import init_db; import asyncio; asyncio.run(init_db())"
   ```

### Running the Application

**Option 1: Start all services at once**
```bash
python start.py
```

**Option 2: Start services individually**

Terminal 1 - Start FastAPI backend:
```bash
python main.py
```

Terminal 2 - Start User Portal:
```bash
python -m gradio ui/user_interface.py::create_ui --server-name 0.0.0.0 --server-port 7860
```

Terminal 3 - Start Recruiter Portal:
```bash
python -m gradio ui/recruiter_interface.py::create_ui --server-name 0.0.0.0 --server-port 7861
```

### Access the Application

- **User Portal**: http://localhost:7860
- **Recruiter Portal**: http://localhost:7861
- **API Documentation**: http://localhost:8000/docs

## Project Structure

```
smart_hire_ai/
├── app/
│   ├── auth/              # Authentication routes and services
│   ├── profiles/          # User and recruiter profile management
│   ├── jobs/              # Job posting and management
│   ├── resumes/           # Resume upload and processing
│   ├── applications/      # Job application management
│   ├── embeddings/        # Vector embeddings and ChromaDB
│   ├── matching/          # Job matching service
│   ├── cache/             # Caching layer
│   ├── middleware/        # Error handling and logging
│   ├── utils/             # Utilities (JWT, security, validators)
│   ├── models.py          # SQLAlchemy models
│   ├── schemas.py         # Pydantic schemas
│   ├── database.py        # Database configuration
│   └── config.py          # Application configuration
├── ui/
│   ├── user_interface.py      # User portal UI
│   └── recruiter_interface.py # Recruiter portal UI
├── tests/                 # Test suite
├── main.py               # FastAPI application entry point
├── start.py              # Application startup script
├── requirements.txt      # Python dependencies
└── README.md            # This file
```

## API Endpoints

### Authentication
- `POST /api/auth/user/signup` - User signup
- `POST /api/auth/user/login` - User login
- `POST /api/auth/recruiter/signup` - Recruiter signup
- `POST /api/auth/recruiter/login` - Recruiter login

### User Profiles
- `POST /api/user/profile` - Create user profile
- `GET /api/user/profile` - Get user profile
- `PUT /api/user/profile` - Update user profile

### Recruiter Profiles
- `POST /api/recruiter/profile` - Create recruiter profile
- `GET /api/recruiter/profile` - Get recruiter profile
- `PUT /api/recruiter/profile` - Update recruiter profile

### Resumes
- `POST /api/user/resume/upload` - Upload resume
- `GET /api/user/resume/metadata` - Get resume metadata

### Jobs
- `POST /api/recruiter/jobs` - Create job posting
- `GET /api/recruiter/jobs` - List recruiter's jobs
- `GET /api/jobs/{job_id}` - Get job details
- `PUT /api/recruiter/jobs/{job_id}` - Update job
- `DELETE /api/recruiter/jobs/{job_id}` - Delete job

### Job Matching
- `GET /api/user/jobs/recommendations` - Get job recommendations
- `POST /api/recruiter/sync-vector-db` - Sync jobs to vector database

### Applications
- `POST /api/user/applications` - Submit job application
- `GET /api/user/applications` - Get user's applications
- `GET /api/recruiter/jobs/{job_id}/applications` - Get job applications

## Configuration

Edit `.env` file to configure:

```env
# Database
DATABASE_URL=postgresql://user:password@localhost/smart_hire_ai

# API
API_HOST=0.0.0.0
API_PORT=8000

# JWT
JWT_SECRET_KEY=your-secret-key-here
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=24

# Ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=mistral

# ChromaDB
CHROMADB_HOST=localhost
CHROMADB_PORT=8001

# Logging
LOG_LEVEL=INFO
```

## Testing

Run the test suite:
```bash
pytest tests/
```

Run specific test file:
```bash
pytest tests/test_auth.py -v
```

## Troubleshooting

### "Cannot connect to API server"
- Make sure FastAPI is running: `python main.py`
- Check that port 8000 is not in use

### "Cannot connect to database"
- Verify PostgreSQL is running
- Check DATABASE_URL in .env
- Run: `python -c "from app.database import test_db_connection; import asyncio; asyncio.run(test_db_connection())"`

### "Cannot connect to Ollama"
- Make sure Ollama is running
- Check OLLAMA_BASE_URL in .env
- Verify the model is available: `ollama list`

### "Cannot connect to ChromaDB"
- Make sure ChromaDB is running
- Check CHROMADB_HOST and CHROMADB_PORT in .env

## Development

### Code Style
- Follow PEP 8
- Use type hints
- Write docstrings for all functions

### Adding New Features
1. Create feature branch: `git checkout -b feature/your-feature`
2. Implement feature with tests
3. Run tests: `pytest`
4. Submit pull request

## License

MIT License - see LICENSE file for details

## Support

For issues and questions:
1. Check the API documentation at http://localhost:8000/docs
2. Review the test files for usage examples
3. Check application logs for error details

## Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Submit a pull request

---

**Last Updated**: May 2026
