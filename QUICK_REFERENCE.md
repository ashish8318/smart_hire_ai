# Quick Reference Card

## Start Application

```bash
python start.py
```

## Access Points

| Service | URL | Purpose |
|---------|-----|---------|
| User Portal | http://localhost:7860 | Job seekers |
| Recruiter Portal | http://localhost:7861 | Recruiters |
| API Docs | http://localhost:8000/docs | API testing |
| API Health | http://localhost:8000/health | Health check |

## Manual Start (If Needed)

```bash
# Terminal 1
python main.py

# Terminal 2
python -m gradio ui/user_interface.py::create_ui --server-name 0.0.0.0 --server-port 7860

# Terminal 3
python -m gradio ui/recruiter_interface.py::create_ui --server-name 0.0.0.0 --server-port 7861
```

## User Portal Workflow

1. **Sign Up** → Enter email, password, confirm password
2. **Create Profile** → Add name, location, skills, experience
3. **Upload Resume** → Upload PDF or DOCX file
4. **Get Recommendations** → View AI-matched jobs
5. **Apply for Jobs** → Submit applications
6. **Track Applications** → View application history

## Recruiter Portal Workflow

1. **Sign Up** → Enter email, password, company name, description
2. **Post Jobs** → Create job listings with details
3. **View Jobs** → See all posted jobs and application counts
4. **View Applications** → Check applicants for each job
5. **Sync Vector DB** → Sync jobs for AI matching

## Common Commands

```bash
# Check if API is running
curl http://localhost:8000/health

# Check if Ollama is running
curl http://localhost:11434/api/tags

# Check if ChromaDB is running
curl http://localhost:8001/api/v1/heartbeat

# Test database connection
python -c "from app.database import test_db_connection; import asyncio; asyncio.run(test_db_connection())"

# Run tests
pytest tests/

# View logs
tail -f app.log
```

## Environment Setup

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your settings
```

## Required Services

| Service | Port | Status Check |
|---------|------|--------------|
| PostgreSQL | 5432 | `psql smart_hire_ai -c "SELECT 1"` |
| Ollama | 11434 | `curl http://localhost:11434/api/tags` |
| ChromaDB | 8001 | `curl http://localhost:8001/api/v1/heartbeat` |
| FastAPI | 8000 | `curl http://localhost:8000/health` |

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Cannot connect to API | Run `python main.py` |
| Cannot connect to database | Start PostgreSQL, check DATABASE_URL |
| Cannot connect to Ollama | Run `ollama serve` |
| Cannot connect to ChromaDB | Run `chroma run --host localhost --port 8001` |
| UI not loading | Wait 5-10 seconds, refresh browser |
| Request timeout | Check API server performance |
| Email already exists | Use different email or delete user |

## Documentation Files

| File | Purpose |
|------|---------|
| README.md | Complete setup and usage guide |
| TROUBLESHOOTING.md | Common issues and solutions |
| CLEANUP_SUMMARY.md | Detailed cleanup report |
| CLEANUP_COMPLETE.md | Cleanup completion summary |
| .env.example | Environment configuration template |

## API Endpoints (Quick Reference)

### Authentication
- `POST /api/auth/user/signup` - User signup
- `POST /api/auth/user/login` - User login
- `POST /api/auth/recruiter/signup` - Recruiter signup
- `POST /api/auth/recruiter/login` - Recruiter login

### Profiles
- `POST /api/user/profile` - Create user profile
- `GET /api/user/profile` - Get user profile
- `POST /api/recruiter/profile` - Create recruiter profile
- `GET /api/recruiter/profile` - Get recruiter profile

### Jobs
- `POST /api/recruiter/jobs` - Create job
- `GET /api/recruiter/jobs` - List recruiter's jobs
- `GET /api/jobs/{job_id}` - Get job details
- `PUT /api/recruiter/jobs/{job_id}` - Update job
- `DELETE /api/recruiter/jobs/{job_id}` - Delete job

### Matching
- `GET /api/user/jobs/recommendations` - Get recommendations
- `POST /api/recruiter/sync-vector-db` - Sync jobs

### Applications
- `POST /api/user/applications` - Apply for job
- `GET /api/user/applications` - Get user's applications
- `GET /api/recruiter/jobs/{job_id}/applications` - Get job applications

## Key Features

✓ User authentication with JWT
✓ Resume upload and text extraction
✓ AI-powered job matching with embeddings
✓ Job posting and management
✓ Application tracking
✓ Vector database integration
✓ Comprehensive error handling
✓ Logging and monitoring

## Performance Tips

- First embedding takes longer (cached after)
- Limit job recommendations to 10-50 for best performance
- Monitor memory usage with Task Manager or top
- Restart services if memory usage is high
- Check database indexes are created

## File Structure

```
smart_hire_ai/
├── app/                    # Application code
│   ├── auth/              # Authentication
│   ├── profiles/          # User/recruiter profiles
│   ├── jobs/              # Job management
│   ├── resumes/           # Resume handling
│   ├── applications/      # Application management
│   ├── embeddings/        # Vector embeddings
│   ├── matching/          # Job matching
│   ├── cache/             # Caching
│   ├── middleware/        # Error handling
│   └── utils/             # Utilities
├── ui/                     # Gradio interfaces
│   ├── user_interface.py
│   └── recruiter_interface.py
├── tests/                  # Test suite
├── main.py                # FastAPI app
├── start.py               # Startup script
├── requirements.txt       # Dependencies
└── README.md             # Documentation
```

## Getting Help

1. Check **TROUBLESHOOTING.md** for common issues
2. Review **README.md** for setup instructions
3. Check API docs at http://localhost:8000/docs
4. View logs in terminal output
5. Check .env configuration

---

**Last Updated**: May 10, 2026
**Status**: ✅ Ready to Use
