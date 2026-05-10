# Smart Hire AI - Technical Design Document

## Overview

Smart Hire AI is an AI-powered job provider platform that intelligently matches job seekers with relevant employment opportunities through semantic resume-based matching. The system leverages vector embeddings, ChromaDB for semantic search, and LangChain for LLM integration to deliver personalized job recommendations while providing recruiters with comprehensive job management and application tracking capabilities.

**Key Features:**
- User and recruiter authentication with secure password hashing
- Resume upload and automatic vector embedding generation
- Job creation, updating, and deletion by recruiters
- Semantic job matching using vector similarity search
- Job application tracking and management
- Async processing for embedding generation
- RESTful API with JWT authentication
- Gradio-based web interface

## Architecture

### High-Level System Components

The system consists of several interconnected services:

1. **Gradio UI Layer** - Web interface for users and recruiters
2. **FastAPI Server** - RESTful API backend
3. **Authentication Service** - User/recruiter auth and JWT tokens
4. **Profile Manager** - User and recruiter profile management
5. **Job Manager** - Job CRUD operations
6. **Application Manager** - Application tracking
7. **Embedding Service** - Resume text extraction and embedding generation
8. **Vector Sync Service** - Job embedding and ChromaDB sync
9. **Job Matching Service** - Semantic similarity search

### Data Flow

**User Signup Flow:**
User Input → Validation → Password Hashing → DB Storage → Session Token → Dashboard

**Resume Upload & Embedding Flow:**
Resume Upload → File Validation → Text Extraction → LLM Embedding → ChromaDB Storage → Async Completion

**Job Matching Flow:**
User Resume Embeddings → Similarity Search (ChromaDB) → Top 10 Results → Filter Applied Jobs → Display

**Job Creation & Sync Flow:**
Job Creation → DB Storage → Queue for Embedding → LLM Processing → ChromaDB Storage → Sync Confirmation

## Components and Interfaces

### 1. Authentication Service
- signup_user(email, password, password_confirm) → User
- login_user(email, password) → JWT Token
- signup_recruiter(email, password, company_name, company_desc) → Recruiter
- login_recruiter(email, password) → JWT Token
- verify_token(token) → User/Recruiter ID
- hash_password(password) → Hashed Password
- verify_password(password, hash) → Boolean

### 2. Profile Manager
- create_user_profile(user_id, name, email, phone, location, skills, experience) → Profile
- update_user_profile(user_id, profile_data) → Profile
- get_user_profile(user_id) → Profile
- create_recruiter_profile(recruiter_id, company_name, company_desc, industry, size, website) → Profile
- update_recruiter_profile(recruiter_id, profile_data) → Profile
- get_recruiter_profile(recruiter_id) → Profile

### 3. Resume Manager
- upload_resume(user_id, file) → Resume Metadata
- validate_resume_file(file) → Boolean
- extract_resume_text(file_path) → Text
- get_resume_path(user_id) → Path
- delete_resume(user_id) → Boolean

### 4. Job Manager
- create_job(recruiter_id, job_data) → Job
- update_job(job_id, job_data) → Job
- delete_job(job_id) → Boolean
- get_recruiter_jobs(recruiter_id) → List[Job]
- get_job(job_id) → Job
- increment_application_count(job_id) → Integer
- mark_for_reembedding(job_id) → Boolean

### 5. Embedding Service
- extract_resume_text(file_path) → Text
- generate_embeddings(text) → Vector
- store_resume_embeddings(user_id, embeddings) → Boolean
- get_resume_embeddings(user_id) → Vector
- replace_resume_embeddings(user_id, new_embeddings) → Boolean

### 6. Vector Sync Service
- queue_job_for_sync(job_id) → Boolean
- sync_pending_jobs(recruiter_id) → SyncResult
- generate_job_embeddings(job_id) → Vector
- store_job_embeddings(job_id, embeddings, metadata) → Boolean
- update_job_embeddings(job_id, embeddings) → Boolean
- delete_job_embeddings(job_id) → Boolean

### 7. Job Matching Service
- get_job_recommendations(user_id, limit=10) → List[Job]
- similarity_search(embeddings, limit=10) → List[JobMatch]
- filter_applied_jobs(user_id, jobs) → List[Job]
- rank_by_similarity(jobs, scores) → List[Job]

### 8. Application Manager
- create_application(user_id, job_id) → Application
- get_user_applications(user_id) → List[Application]
- get_job_applications(job_id) → List[Application]
- check_existing_application(user_id, job_id) → Boolean
- get_application_count(job_id) → Integer



## Data Models (Pydantic)

All data models use Pydantic BaseModel for validation and serialization:

- UserSignup: email, password, password_confirm
- UserLogin: email, password
- UserProfile: user_id, name, email, phone, location, skills, experience_summary, timestamps
- User: id, email, password_hash, profile, created_at
- RecruiterSignup: email, password, password_confirm, company_name, company_description
- RecruiterProfile: recruiter_id, company_name, company_description, industry, company_size, website, timestamps
- Recruiter: id, email, password_hash, profile, created_at
- JobCreate: title, description, required_skills, experience_level, salary_range, location, job_type
- Job: id, recruiter_id, title, description, required_skills, experience_level, salary_range, location, job_type, application_count, marked_for_reembedding, timestamps
- Application: id, user_id, job_id, created_at
- ResumeMetadata: user_id, file_path, file_name, file_size, uploaded_at, embedding_status
- ResumeEmbedding: user_id, embedding, text_content, created_at
- JobEmbedding: job_id, recruiter_id, embedding, created_at
- AuthResponse: token, user_id, user_type
- JobMatchResponse: job_id, title, company_name, location, salary_range, description, similarity_score
- SyncResponse: status, jobs_synced, errors

## Database Schema

### PostgreSQL Tables

**users** - Core user table with email and password hash
**user_profiles** - Extended user profile information
**recruiters** - Core recruiter table
**recruiter_profiles** - Extended recruiter profile information
**jobs** - Job postings with all details
**applications** - User job applications
**resume_metadata** - Resume file tracking

### Indexes for Performance

- idx_users_email ON users(email)
- idx_recruiters_email ON recruiters(email)
- idx_jobs_recruiter_id ON jobs(recruiter_id)
- idx_applications_user_id ON applications(user_id)
- idx_applications_job_id ON applications(job_id)
- idx_resume_metadata_user_id ON resume_metadata(user_id)

## Vector Database Integration

### ChromaDB Collections

**Resume Embeddings Collection:**
- collection_name: "resume_embeddings"
- metadata_fields: user_id, uploaded_at, file_name
- embedding_dimension: 384 (llama3.2:1b output)

**Job Embeddings Collection:**
- collection_name: "job_embeddings"
- metadata_fields: job_id, recruiter_id, title, location, created_at
- embedding_dimension: 384 (llama3.2:1b output)

### Similarity Search Query Structure

Query embeddings against job collection with filters to exclude already-applied jobs. Results include job IDs, distances (similarity scores), metadata, and embeddings.

## API Design

### RESTful Endpoints

**Authentication:**
- POST /api/auth/user/signup
- POST /api/auth/user/login
- POST /api/auth/recruiter/signup
- POST /api/auth/recruiter/login

**Profiles:**
- GET /api/user/profile
- PUT /api/user/profile
- GET /api/recruiter/profile
- PUT /api/recruiter/profile

**Resume:**
- POST /api/user/resume/upload
- GET /api/user/resume

**Jobs:**
- POST /api/recruiter/jobs
- GET /api/recruiter/jobs
- PUT /api/recruiter/jobs/{job_id}
- DELETE /api/recruiter/jobs/{job_id}
- GET /api/jobs/{job_id}

**Matching & Sync:**
- GET /api/user/jobs/recommendations
- POST /api/recruiter/sync-vector-db

**Applications:**
- POST /api/user/applications
- GET /api/user/applications
- GET /api/recruiter/jobs/{job_id}/applications

### Authentication Strategy

JWT tokens with 24-hour expiration. Token structure includes user_id, user_type, exp, and iat claims. Refresh tokens stored in secure HTTP-only cookies. Token verification on every protected endpoint.

### Error Response Format

Standardized error responses with status_code, error message, and detailed field-level errors.

## LLM Integration & Prompting

### LangChain Setup

Using OllamaEmbeddings and Ollama LLM with llama3.2:1b model. Base URL: http://localhost:11434

### Resume Analysis Prompt

Extract professional summary, key skills, years of experience, industries, and technical proficiencies from resume text. Output in JSON format.

### Job Description Analysis Prompt

Extract core responsibilities, required skills, preferred qualifications, experience level, and key technologies from job description. Output in JSON format.

### Token Management

Track token usage for cost estimation and optimization.

## File Storage

### Resume Storage Structure

/resume/{user_id}/
- resume_original.pdf (or .docx)
- resume_text.txt
- metadata.json

### File Naming Convention

{user_id}_{timestamp}_{original_filename}

### File Validation Pipeline

- Check file size (max 10MB)
- Check file format (PDF, DOCX, DOC only)
- Optional malware scanning

## Async Processing

### Background Task Queue Design

Using Celery with Redis broker for async task processing.

**Tasks:**
- generate_resume_embeddings(user_id, file_path)
- sync_job_embeddings(recruiter_id, job_ids)

### Error Handling and Retry Strategy

Exponential backoff retry configuration:
- max_retries: 3
- base_delay: 60 seconds
- backoff_factor: 2
- Retry delays: 60s, 120s, 240s

## Security & Authentication

### Password Hashing Strategy

Using bcrypt with salt factor of 12 rounds for secure password hashing.

### JWT Token Generation and Validation

- Algorithm: HS256
- Expiration: 24 hours
- Secure HTTP-only cookies for refresh tokens

### Session Management

Session tokens created on login, invalidated on logout or expiration.

### Input Validation and Sanitization

All inputs validated using Pydantic models with type checking and constraints.

## Key Algorithms

### Resume Text Extraction

Support for PDF and DOCX formats using appropriate libraries (PyPDF2, python-docx).

### Vector Similarity Search

Using ChromaDB's built-in similarity search with cosine distance metric.

### Job Recommendation Ranking

Top 10 jobs ranked by similarity score, filtered to exclude already-applied jobs.

### Duplicate Application Prevention

Check existing_application(user_id, job_id) before allowing new application.

## Error Handling

### Exception Hierarchy

- ValidationError - Input validation failures
- AuthenticationError - Auth failures
- NotFoundError - Resource not found
- DatabaseError - Database operation failures
- EmbeddingError - Embedding generation failures
- FileError - File operation failures

### Retry Logic for External Service Calls

Exponential backoff for ChromaDB and LLM calls with max 3 retries.

### User-Friendly Error Messages

All errors translated to user-friendly messages in API responses.

### Logging Strategy

Comprehensive logging of authentication events, job operations, embedding operations, errors, and API requests with timestamps and context.

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Valid Account Creation

*For any* valid email and password meeting security requirements, creating a user account SHALL succeed and the user SHALL be able to log in with those credentials.

**Validates: Requirements 1.2, 2.2**

### Property 2: Duplicate Email Prevention

*For any* email already registered in the system, attempting to create a new account with that email SHALL fail with a duplicate email error.

**Validates: Requirements 1.3, 3.3**

### Property 3: Password Validation

*For any* password with fewer than 8 characters, account creation SHALL fail with a password requirement error.

**Validates: Requirements 1.4, 3.4**

### Property 4: Email Format Validation

*For any* invalid email format, account creation SHALL fail with an invalid email error.

**Validates: Requirements 1.5, 3.5**

### Property 5: Password Hashing

*For any* user account created, the stored password hash SHALL NOT equal the plaintext password and SHALL be verifiable using bcrypt.

**Validates: Requirements 1.6, 3.5**

### Property 6: Login Authentication

*For any* registered user, logging in with correct credentials SHALL succeed and return a valid JWT token.

**Validates: Requirements 2.2, 4.2**

### Property 7: Invalid Login Rejection

*For any* invalid credentials, login SHALL fail and return an authentication error.

**Validates: Requirements 2.3, 4.3**

### Property 8: Session Token Generation

*For any* successful login, a valid JWT token SHALL be generated with correct user_id and user_type claims.

**Validates: Requirements 2.5, 4.4**

### Property 9: Profile Creation and Retrieval

*For any* user profile created with all required fields, retrieving the profile SHALL return all saved information unchanged.

**Validates: Requirements 5.2, 5.4**

### Property 10: Profile Update Persistence

*For any* profile update with new data, retrieving the profile after update SHALL return the updated information.

**Validates: Requirements 5.3, 7.3**

### Property 11: Resume File Storage

*For any* valid resume file uploaded, the file SHALL be stored in the /resume directory with a unique identifier linked to the user.

**Validates: Requirements 6.2**

### Property 12: Resume File Size Validation

*For any* file larger than 10MB, upload SHALL fail with a file size error.

**Validates: Requirements 6.3**

### Property 13: Resume Format Validation

*For any* file in unsupported format, upload SHALL fail with a format error.

**Validates: Requirements 6.4**

### Property 14: Resume Replacement

*For any* user uploading a new resume, the previous resume SHALL be replaced and new embeddings SHALL be generated.

**Validates: Requirements 6.5**

### Property 15: Job Creation with Unique ID

*For any* job created by a recruiter, the job SHALL have a unique job ID and creation timestamp recorded.

**Validates: Requirements 8.3**

### Property 16: Job Application Counter Initialization

*For any* job created, the application counter SHALL be initialized to zero.

**Validates: Requirements 8.4**

### Property 17: Job Update Persistence

*For any* job updated with new data, retrieving the job SHALL return the updated information.

**Validates: Requirements 9.2**

### Property 18: Job Update Timestamp

*For any* job update, the update timestamp SHALL be recorded and differ from creation timestamp.

**Validates: Requirements 9.3**

### Property 19: Job Deletion

*For any* job deleted by a recruiter, the job SHALL no longer be retrievable from the database.

**Validates: Requirements 10.3**

### Property 20: Cascading Application Deletion

*For any* job deleted, all associated applications for that job SHALL also be deleted.

**Validates: Requirements 10.4**

### Property 21: Resume Text Extraction

*For any* valid resume file uploaded, text content SHALL be successfully extracted and stored.

**Validates: Requirements 12.1**

### Property 22: Resume Embedding Replacement

*For any* user uploading a new resume, the previous embeddings in ChromaDB SHALL be replaced with new embeddings.

**Validates: Requirements 12.4**

### Property 23: Embedding Error Handling

*For any* embedding generation failure, the error SHALL be logged and a user-friendly error message SHALL be displayed.

**Validates: Requirements 12.5**

### Property 24: Job Application Creation

*For any* user applying for a job, an application record SHALL be created linking the user to the job.

**Validates: Requirements 16.2**

### Property 25: Application Timestamp Recording

*For any* application created, the application timestamp SHALL be recorded.

**Validates: Requirements 16.3**

### Property 26: Duplicate Application Prevention

*For any* user who has already applied for a job, attempting to apply again SHALL fail and return an error.

**Validates: Requirements 16.4**

### Property 27: Application Counter Increment

*For any* application submitted, the job's application counter SHALL increment by one.

**Validates: Requirements 16.6**



## Testing Strategy

### Dual Testing Approach

**Unit Tests:** Verify specific examples, edge cases, and error conditions for individual components.

**Property-Based Tests:** Verify universal properties across all inputs using randomized test data generation.

**Integration Tests:** Verify end-to-end workflows including database, ChromaDB, and LLM interactions.

### Property-Based Testing Configuration

- Minimum 100 iterations per property test
- Each property test references its design document property
- Tag format: **Feature: smart-hire-ai, Property {number}: {property_text}**

### Unit Test Coverage

- Authentication: signup validation, login validation, password hashing
- Profile management: CRUD operations, field validation
- Resume management: file validation, storage, text extraction
- Job management: CRUD operations, counter management
- Application management: creation, duplicate prevention, counter updates

### Integration Test Coverage

- End-to-end user signup and login flow
- Resume upload and embedding generation
- Job creation and vector sync
- Job recommendation retrieval
- Application submission and tracking

### Error Handling Tests

- Invalid input validation
- Database operation failures
- External service failures (ChromaDB, LLM)
- Retry logic and exponential backoff
- User-friendly error messages

### Performance Tests

- Resume embedding generation time
- Job similarity search latency
- Concurrent user handling
- Database query optimization

## Environment Setup

### Creating Virtual Environment

Using `uv` package manager to create and manage the virtual environment:

```bash
# Install uv (if not already installed)
# On Windows with bash: curl -LsSf https://astral.sh/uv/install.sh | sh
# Or use pip: pip install uv

# Create virtual environment
uv venv

# Activate virtual environment
# On Windows with bash:
source .venv/Scripts/activate

# On Linux/macOS:
source .venv/bin/activate
```

### Installing Dependencies

Install all required packages using `uv pip install`:

```bash
# Install core dependencies
uv pip install fastapi uvicorn pydantic sqlalchemy psycopg2-binary

# Install LLM and embedding dependencies
uv pip install langchain ollama chromadb

# Install file handling dependencies
uv pip install python-docx PyPDF2

# Install authentication dependencies
uv pip install python-jose bcrypt

# Install UI dependencies
uv pip install gradio

# Install async dependencies
uv pip install aiofiles

# Or install all at once from requirements.txt
uv pip install -r requirements.txt
```

### Environment Variables

Create a `.env` file in the project root:

```
# Database Configuration
DATABASE_URL=postgresql://user:password@localhost:5432/smart_hire_ai
DB_USER=your_postgres_user
DB_PASSWORD=your_postgres_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=smart_hire_ai

# LLM Configuration
OLLAMA_BASE_URL=http://localhost:11434
LLM_MODEL=llama3.2:1b

# ChromaDB Configuration
CHROMADB_HOST=localhost
CHROMADB_PORT=8001

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
SECRET_KEY=your-secret-key-here

# JWT Configuration
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=24

# File Upload Configuration
MAX_RESUME_SIZE_MB=10
RESUME_UPLOAD_DIR=./resume
ALLOWED_RESUME_FORMATS=pdf,docx,doc

# Gradio Configuration
GRADIO_PORT=7860
```

### Prerequisites

Before running the application, ensure the following services are installed and running:

1. **PostgreSQL 14+**
   - Install PostgreSQL
   - Create database: `createdb smart_hire_ai`
   - Verify connection: `psql -U postgres -d smart_hire_ai`

2. **Ollama with llama3.2:1b Model**
   - Install Ollama from https://ollama.ai
   - Pull the model: `ollama pull llama3.2:1b`
   - Start Ollama: `ollama serve` (runs on http://localhost:11434)

3. **ChromaDB**
   - Install: `uv pip install chromadb`
   - Can run in-process or as a server

### Project Structure

```
smart-hire-ai/
├── .env                          # Environment variables
├── .venv/                        # Virtual environment
├── requirements.txt              # Python dependencies
├── main.py                       # FastAPI application entry point
├── app/
│   ├── __init__.py
│   ├── config.py                 # Configuration management
│   ├── database.py               # Database connection and setup
│   ├── models.py                 # SQLAlchemy models
│   ├── schemas.py                # Pydantic models
│   ├── auth/
│   │   ├── __init__.py
│   │   ├── service.py            # Authentication service
│   │   └── routes.py             # Auth endpoints
│   ├── profiles/
│   │   ├── __init__.py
│   │   ├── service.py            # Profile management service
│   │   └── routes.py             # Profile endpoints
│   ├── jobs/
│   │   ├── __init__.py
│   │   ├── service.py            # Job management service
│   │   └── routes.py             # Job endpoints
│   ├── resumes/
│   │   ├── __init__.py
│   │   ├── service.py            # Resume management service
│   │   └── routes.py             # Resume endpoints
│   ├── embeddings/
│   │   ├── __init__.py
│   │   ├── service.py            # Embedding generation service
│   │   └── vector_sync.py        # Vector database sync service
│   ├── matching/
│   │   ├── __init__.py
│   │   └── service.py            # Job matching service
│   ├── applications/
│   │   ├── __init__.py
│   │   ├── service.py            # Application management service
│   │   └── routes.py             # Application endpoints
│   └── utils/
│       ├── __init__.py
│       ├── logger.py             # Logging configuration
│       ├── errors.py             # Custom exceptions
│       └── validators.py         # Input validation
├── ui/
│   ├── __init__.py
│   ├── user_interface.py         # User Gradio interface
│   └── recruiter_interface.py    # Recruiter Gradio interface
├── resume/                       # Resume storage directory
└── tests/                        # Test files (future)
```

## Implementation Considerations

### Technology Stack

- **Backend:** FastAPI with Python 3.10+
- **Database:** PostgreSQL 14+
- **Vector DB:** ChromaDB
- **LLM:** LangChain with llama3.2:1b via Ollama
- **Async:** Celery with Redis
- **UI:** Gradio
- **Authentication:** JWT with bcrypt
- **File Storage:** Local filesystem (/resume directory)

### Deployment Architecture

- FastAPI server running on port 8000
- PostgreSQL database on port 5432
- ChromaDB on port 8001
- Ollama LLM on port 11434
- Gradio UI on port 7860

### Scalability Considerations

- Database connection pooling
- Async task processing for long-running operations
- ChromaDB indexing for fast similarity search
- Load balancing for multiple API instances
- PostgreSQL query optimization and indexing

### Security Considerations

- HTTPS for all API communications
- CORS configuration for frontend access
- Rate limiting on API endpoints
- Input validation and sanitization
- Secure password hashing with bcrypt
- JWT token expiration and refresh
- Secure storage of sensitive data
