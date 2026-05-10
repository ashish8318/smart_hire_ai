# Implementation Plan: Smart Hire AI - AI-Powered Job Provider Platform

## Overview

This implementation plan breaks down the Smart Hire AI feature into discrete, actionable coding tasks. The tasks are organized by component and follow a logical dependency order to ensure incremental progress and early validation. Each task builds on previous steps, with property-based tests validating correctness properties defined in the design document.

## Tasks

### Phase 1: Project Setup & Infrastructure

- [x] 1. Set up project structure and environment
  - Create project directory structure following the design layout
  - Initialize Git repository and create .gitignore
  - Create virtual environment using `uv venv`
  - Create requirements.txt with all dependencies (FastAPI, SQLAlchemy, Pydantic, etc.)
  - _Requirements: Design Environment Setup section_

- [x] 2. Configure environment variables and settings
  - Create .env file with database, LLM, ChromaDB, and API configuration
  - Create config.py module for loading and validating environment variables
  - Set up logging configuration with appropriate log levels
  - _Requirements: Design Environment Setup section_

- [x] 3. Set up PostgreSQL database connection
  - Create database.py module with SQLAlchemy engine and session factory
  - Implement connection pooling configuration
  - Create database initialization function
  - Test database connection with a simple query
  - _Requirements: Design Database Schema section_

- [x] 4. Initialize ChromaDB connection
  - Create ChromaDB client connection in embeddings module
  - Create collections for resume_embeddings and job_embeddings
  - Test ChromaDB connectivity
  - _Requirements: Design Vector Database Integration section_

- [x] 5. Set up Ollama LLM integration
  - Create LangChain OllamaEmbeddings client
  - Create LangChain Ollama LLM client
  - Test LLM connectivity and embedding generation
  - _Requirements: Design LLM Integration & Prompting section_

### Phase 2: Database Models & Schema

- [x] 6. Create SQLAlchemy models for core entities
  - Create User model with email, password_hash, created_at fields
  - Create Recruiter model with email, password_hash, created_at fields
  - Create UserProfile model with name, email, phone, location, skills, experience_summary
  - Create RecruiterProfile model with company_name, company_description, industry, company_size, website
  - Add timestamps (created_at, updated_at) to all models
  - _Requirements: Design Data Models section, Requirements 1, 3, 5, 7_

- [x] 7. Create SQLAlchemy models for jobs and applications
  - Create Job model with title, description, required_skills, experience_level, salary_range, location, job_type, application_count, marked_for_reembedding
  - Create Application model with user_id, job_id, created_at
  - Create ResumeMetadata model with user_id, file_path, file_name, file_size, uploaded_at, embedding_status
  - Add appropriate foreign keys and relationships
  - _Requirements: Design Data Models section, Requirements 8, 16, 18_

- [x] 8. Create database indexes for performance
  - Create index on users(email)
  - Create index on recruiters(email)
  - Create index on jobs(recruiter_id)
  - Create index on applications(user_id)
  - Create index on applications(job_id)
  - Create index on resume_metadata(user_id)
  - _Requirements: Design Database Schema section_

- [x] 9. Create Pydantic schemas for request/response validation
  - Create UserSignup, UserLogin schemas
  - Create RecruiterSignup, RecruiterLogin schemas
  - Create UserProfile, RecruiterProfile schemas
  - Create Job, JobCreate, JobUpdate schemas
  - Create Application, ApplicationResponse schemas
  - Create error response schemas
  - _Requirements: Design Data Models section_

- [x] 10. Initialize database with schema
  - Create database initialization script using SQLAlchemy metadata.create_all()
  - Create migration setup (optional: use Alembic for future migrations)
  - Test schema creation
  - _Requirements: Design Database Schema section_

### Phase 3: Authentication & Security

- [x] 11. Implement password hashing and verification
  - Create utility functions for bcrypt password hashing with salt factor 12
  - Create password verification function
  - Create password validation function (minimum 8 characters)
  - _Requirements: 1.6, 3.5, 29.1_

- [x] 12. Implement JWT token generation and validation
  - Create JWT token generation function with user_id, user_type, exp, iat claims
  - Create JWT token verification function
  - Set token expiration to 24 hours
  - Create token refresh logic
  - _Requirements: 2.5, 4.4, Design Authentication Strategy section_

- [x] 13. Create authentication service
  - Implement signup_user(email, password, password_confirm) function
  - Implement login_user(email, password) function
  - Implement signup_recruiter(email, password, company_name, company_desc) function
  - Implement login_recruiter(email, password) function
  - Add email validation and duplicate email checking
  - _Requirements: 1, 2, 3, 4_

- [x] 14. Create authentication middleware and decorators
  - Create middleware to verify JWT tokens on protected endpoints
  - Create dependency injection for current_user and current_recruiter
  - Create role-based access control decorators
  - _Requirements: 20, 21, 22, 23, 24, 25, 26_

- [ ]* 14.1 Write property tests for authentication
  - **Property 1: Valid Account Creation** - Test that valid credentials create accounts and enable login
  - **Property 2: Duplicate Email Prevention** - Test that duplicate emails are rejected
  - **Property 3: Password Validation** - Test that short passwords are rejected
  - **Property 4: Email Format Validation** - Test that invalid emails are rejected
  - **Property 5: Password Hashing** - Test that passwords are hashed and verifiable
  - **Property 6: Login Authentication** - Test that correct credentials succeed
  - **Property 7: Invalid Login Rejection** - Test that incorrect credentials fail
  - **Property 8: Session Token Generation** - Test that tokens contain correct claims
  - _Requirements: 1, 2, 3, 4, 29_

### Phase 4: User Profile Management

- [x] 15. Create user profile endpoints
  - Implement POST /api/user/profile for profile creation
  - Implement GET /api/user/profile for profile retrieval
  - Implement PUT /api/user/profile for profile updates
  - Add authentication middleware to all endpoints
  - _Requirements: 5, 21_

- [x] 16. Create recruiter profile endpoints
  - Implement POST /api/recruiter/profile for profile creation
  - Implement GET /api/recruiter/profile for profile retrieval
  - Implement PUT /api/recruiter/profile for profile updates
  - Add authentication middleware to all endpoints
  - _Requirements: 7, 21_

- [x] 17. Implement profile validation and persistence
  - Create profile service with create_user_profile, update_user_profile, get_user_profile functions
  - Create profile service with create_recruiter_profile, update_recruiter_profile, get_recruiter_profile functions
  - Add field validation for all profile fields
  - _Requirements: 5, 7_

- [ ]* 17.1 Write property tests for profile management
  - **Property 9: Profile Creation and Retrieval** - Test that profiles are created and retrieved unchanged
  - **Property 10: Profile Update Persistence** - Test that profile updates persist correctly
  - _Requirements: 5, 7_

### Phase 5: Resume Management

- [x] 18. Create resume upload endpoint
  - Implement POST /api/user/resume/upload endpoint
  - Add file validation (format: PDF, DOCX; size: max 10MB)
  - Store file in /resume/{user_id}/ directory with unique naming
  - Create ResumeMetadata record in database
  - _Requirements: 6, 22_

- [x] 19. Implement resume text extraction
  - Create text extraction function for PDF files using PyPDF2
  - Create text extraction function for DOCX files using python-docx
  - Handle extraction errors gracefully
  - Store extracted text in resume_text.txt
  - _Requirements: 6, 12_

- [x] 20. Create resume metadata tracking
  - Implement get_resume_path(user_id) function
  - Implement delete_resume(user_id) function
  - Track resume upload status and embedding status
  - _Requirements: 6, 12_

- [ ]* 20.1 Write property tests for resume management
  - **Property 11: Resume File Storage** - Test that valid files are stored with unique identifiers
  - **Property 12: Resume File Size Validation** - Test that oversized files are rejected
  - **Property 13: Resume Format Validation** - Test that unsupported formats are rejected
  - **Property 14: Resume Replacement** - Test that new resumes replace old ones
  - **Property 21: Resume Text Extraction** - Test that text is extracted from valid files
  - _Requirements: 6, 12_

### Phase 6: Job Management

- [x] 21. Create job creation endpoint
  - Implement POST /api/recruiter/jobs endpoint
  - Accept job_title, job_description, required_skills, experience_level, salary_range, location, job_type
  - Validate all required fields
  - Assign unique job ID and creation timestamp
  - Initialize application_counter to 0
  - Mark job for embedding sync
  - _Requirements: 8, 23_

- [x] 22. Create job retrieval and listing endpoints
  - Implement GET /api/recruiter/jobs endpoint (list recruiter's jobs)
  - Implement GET /api/jobs/{job_id} endpoint (get single job)
  - Add sorting by creation date (descending)
  - _Requirements: 11, 23_

- [x] 23. Create job update endpoint
  - Implement PUT /api/recruiter/jobs/{job_id} endpoint
  - Update job fields and record update timestamp
  - Mark job for re-embedding if description or skills changed
  - _Requirements: 9, 23_

- [x] 24. Create job deletion endpoint
  - Implement DELETE /api/recruiter/jobs/{job_id} endpoint
  - Delete job from PostgreSQL
  - Delete associated applications
  - Queue job for deletion from ChromaDB
  - _Requirements: 10, 23_

- [x] 25. Implement job application counter management
  - Create increment_application_count(job_id) function
  - Create get_application_count(job_id) function
  - Ensure counter updates are atomic
  - _Requirements: 8, 16_

- [ ]* 25.1 Write property tests for job management
  - **Property 15: Job Creation with Unique ID** - Test that jobs have unique IDs and timestamps
  - **Property 16: Job Application Counter Initialization** - Test that counter starts at zero
  - **Property 17: Job Update Persistence** - Test that job updates persist
  - **Property 18: Job Update Timestamp** - Test that update timestamps are recorded
  - **Property 19: Job Deletion** - Test that deleted jobs are not retrievable
  - **Property 20: Cascading Application Deletion** - Test that job deletion removes applications
  - _Requirements: 8, 9, 10_

### Phase 7: Embedding & Vector Integration

- [x] 26. Create resume embedding generation service
  - Implement generate_embeddings(text) function using LangChain OllamaEmbeddings
  - Create store_resume_embeddings(user_id, embeddings) function
  - Create get_resume_embeddings(user_id) function
  - Create replace_resume_embeddings(user_id, new_embeddings) function
  - Handle embedding generation errors with logging
  - _Requirements: 12, 27_

- [x] 27. Create job embedding generation service
  - Implement generate_job_embeddings(job_id) function
  - Create store_job_embeddings(job_id, embeddings, metadata) function
  - Create update_job_embeddings(job_id, embeddings) function
  - Create delete_job_embeddings(job_id) function
  - _Requirements: 13, 27_

- [x] 28. Create vector sync service
  - Implement queue_job_for_sync(job_id) function
  - Implement sync_pending_jobs(recruiter_id) function
  - Create POST /api/recruiter/sync-vector-db endpoint
  - Return sync status with number of jobs synced
  - _Requirements: 13, 24_

- [x] 29. Implement async embedding processing
  - Create background task queue for embedding generation
  - Implement async task for generate_resume_embeddings(user_id, file_path)
  - Implement async task for sync_job_embeddings(recruiter_id, job_ids)
  - Add error handling and retry logic with exponential backoff
  - _Requirements: 27_

- [ ]* 29.1 Write property tests for embeddings
  - **Property 22: Resume Embedding Replacement** - Test that new embeddings replace old ones
  - **Property 23: Embedding Error Handling** - Test that errors are logged and reported
  - _Requirements: 12, 13_

### Phase 8: Job Matching & Recommendations

- [x] 30. Create job matching service
  - Implement get_job_recommendations(user_id, limit=10) function
  - Implement similarity_search(embeddings, limit=10) function using ChromaDB
  - Implement filter_applied_jobs(user_id, jobs) function
  - Implement rank_by_similarity(jobs, scores) function
  - _Requirements: 14, 25_

- [x] 31. Create job recommendations endpoint
  - Implement GET /api/user/jobs/recommendations endpoint
  - Return top 10 jobs with job_id, title, company, location, salary_range, description, similarity_score
  - Filter out already-applied jobs
  - Handle case when no resume embeddings exist
  - _Requirements: 14, 15, 25_

- [x] 32. Implement job caching for persistence
  - Create cache_manager service for storing job recommendations
  - Implement store_cached_jobs(user_id, jobs, timestamp) function
  - Implement get_cached_jobs(user_id) function
  - Implement mark_cache_stale(user_id) function for jobs older than 7 days
  - _Requirements: 18_

### Phase 9: Application Management

- [x] 33. Create application submission endpoint
  - Implement POST /api/user/applications endpoint
  - Accept user_id and job_id
  - Check for duplicate applications
  - Create application record with timestamp
  - Increment job application counter
  - _Requirements: 16, 26_

- [x] 34. Create application retrieval endpoints
  - Implement GET /api/user/applications endpoint (user's applications)
  - Implement GET /api/recruiter/jobs/{job_id}/applications endpoint (job's applications)
  - Sort applications by date (descending)
  - Include applicant name, email, application date
  - _Requirements: 17, 19, 26_

- [x] 35. Implement duplicate application prevention
  - Create check_existing_application(user_id, job_id) function
  - Return error if application already exists
  - _Requirements: 16_

- [ ]* 35.1 Write property tests for applications
  - **Property 24: Job Application Creation** - Test that applications are created correctly
  - **Property 25: Application Timestamp Recording** - Test that timestamps are recorded
  - **Property 26: Duplicate Application Prevention** - Test that duplicates are rejected
  - **Property 27: Application Counter Increment** - Test that counter increments on application
  - _Requirements: 16, 17_

### Phase 10: API Error Handling & Validation

- [x] 36. Create error handling middleware
  - Create custom exception classes (ValidationError, AuthenticationError, NotFoundError, DatabaseError, EmbeddingError, FileError)
  - Create global exception handler middleware
  - Implement standardized error response format with status_code, message, and field-level errors
  - _Requirements: 28_

- [x] 37. Implement input validation
  - Create validators for email format
  - Create validators for password strength
  - Create validators for file formats and sizes
  - Create validators for job fields
  - Use Pydantic models for automatic validation
  - _Requirements: 28_

- [x] 38. Implement retry logic for external services
  - Create retry decorator with exponential backoff (max 3 retries, base delay 60s, backoff factor 2)
  - Apply retry logic to ChromaDB calls
  - Apply retry logic to LLM calls
  - Log retry attempts
  - _Requirements: 28_

- [x] 39. Create comprehensive logging system
  - Set up logging configuration with appropriate log levels
  - Log authentication events (logins, signups, failures)
  - Log job operations (creation, updates, deletions)
  - Log embedding operations (generation, storage, retrieval)
  - Log errors with full context
  - Log API requests with method, endpoint, status code, response time
  - _Requirements: 30_

### Phase 11: Gradio UI Development

- [x] 40. Create user authentication interface
  - Create Gradio interface for user signup with email, password, password_confirm fields
  - Create Gradio interface for user login with email, password fields
  - Add form validation and error display
  - Redirect to user dashboard on successful login
  - _Requirements: 1, 2, 15_

- [x] 41. Create user profile management interface
  - Create Gradio interface for profile creation/editing
  - Display fields for name, email, phone, location, skills, experience_summary
  - Add form validation
  - Show success/error messages
  - _Requirements: 5, 15_

- [x] 42. Create resume upload interface
  - Create Gradio interface for resume file upload
  - Display file validation messages (format, size)
  - Show upload progress and completion status
  - Display resume metadata (filename, upload date)
  - _Requirements: 6, 15_

- [x] 43. Create user job recommendations dashboard
  - Create Gradio interface displaying recommended jobs
  - Show job title, company name, location, salary range, brief description
  - Add "View Details" button for each job
  - Add "Get Latest Jobs" button to refresh recommendations
  - Show message if no resume uploaded
  - _Requirements: 14, 15_

- [x] 44. Create job details and application interface
  - Create Gradio interface for viewing full job details
  - Display "Apply" button or "Already Applied" message
  - Show application confirmation
  - _Requirements: 15, 16_

- [x] 45. Create user application history interface
  - Create Gradio interface for viewing user's applications
  - Display job title, company name, application date, job status
  - Show message if no applications
  - _Requirements: 19_

- [x] 46. Create recruiter authentication interface
  - Create Gradio interface for recruiter signup with email, password, company_name, company_description
  - Create Gradio interface for recruiter login with email, password
  - Add form validation and error display
  - Redirect to recruiter dashboard on successful login
  - _Requirements: 3, 4, 15_

- [x] 47. Create recruiter profile management interface
  - Create Gradio interface for recruiter profile creation/editing
  - Display fields for company_name, company_description, industry, company_size, website
  - Add form validation
  - Show success/error messages
  - _Requirements: 7, 15_

- [x] 48. Create recruiter job management dashboard
  - Create Gradio interface displaying all recruiter's jobs
  - Show job title, creation date, application count for each job
  - Add "Edit", "Delete", "View Applications" buttons
  - Show message if no jobs created
  - _Requirements: 11, 15_

- [x] 49. Create job creation/editing interface
  - Create Gradio interface for job creation with all required fields
  - Create Gradio interface for job editing with pre-populated fields
  - Add form validation
  - Show success/error messages
  - _Requirements: 8, 9, 15_

- [x] 50. Create job deletion confirmation interface
  - Create Gradio confirmation dialog for job deletion
  - Show confirmation message
  - Delete job and refresh dashboard on confirmation
  - _Requirements: 10, 15_

- [x] 51. Create vector sync interface
  - Create Gradio interface for "Sync to Vector DB" button
  - Show sync progress and status
  - Display number of jobs synced
  - Show any errors encountered
  - _Requirements: 13, 15_

- [x] 52. Create application tracking interface
  - Create Gradio interface for viewing applications for a specific job
  - Display applicant name, email, application date
  - Add link to view applicant's resume
  - Sort by application date (descending)
  - _Requirements: 17, 15_

- [x] 53. Create resume viewer interface
  - Create Gradio interface for viewing applicant resumes
  - Display resume content
  - Add download option
  - _Requirements: 17, 15_

### Phase 12: Integration & Testing

- [x] 54. Create main FastAPI application
  - Create main.py with FastAPI app initialization
  - Register all route modules (auth, profiles, jobs, resumes, applications, matching)
  - Add CORS middleware configuration
  - Add error handling middleware
  - Add logging middleware
  - _Requirements: 20, 21, 22, 23, 24, 25, 26_

- [x] 55. Create Gradio UI integration
  - Create ui/user_interface.py with user Gradio interface
  - Create ui/recruiter_interface.py with recruiter Gradio interface
  - Integrate Gradio with FastAPI backend
  - Test UI-to-API communication
  - _Requirements: 1-19_

- [x] 56. Checkpoint - Ensure all core functionality works
  - Run all unit tests
  - Run all property-based tests
  - Verify all API endpoints respond correctly
  - Verify Gradio UI loads and communicates with API
  - Ask the user if questions arise.

- [x] 57. Create integration tests for end-to-end workflows
  - Test complete user signup and login flow
  - Test resume upload and embedding generation
  - Test job creation and vector sync
  - Test job recommendation retrieval
  - Test application submission and tracking
  - _Requirements: All_

- [x] 58. Create unit tests for all services
  - Test authentication service functions
  - Test profile management service functions
  - Test job management service functions
  - Test resume management service functions
  - Test embedding service functions
  - Test application management service functions
  - _Requirements: All_

- [x] 59. Create API documentation
  - Generate OpenAPI/Swagger documentation
  - Document all endpoints with request/response examples
  - Document error responses
  - Document authentication requirements
  - _Requirements: 20-26_

- [x] 60. Final checkpoint - Ensure all tests pass
  - Run complete test suite
  - Verify all property-based tests pass
  - Verify all integration tests pass
  - Verify all unit tests pass
  - Ask the user if questions arise.

## Implementation Notes

### Task Dependencies

- Phase 1 (Setup) must complete before all other phases
- Phase 2 (Database) must complete before Phase 3 (Authentication)
- Phase 3 (Authentication) must complete before Phase 4-9 (Feature implementations)
- Phase 7 (Embeddings) must complete before Phase 8 (Matching)
- Phase 11 (UI) can proceed in parallel with Phase 10 (Error Handling)
- Phase 12 (Integration) must complete after all other phases

### Testing Strategy

**Property-Based Tests:** Each property test validates a universal correctness property across randomized inputs. Tests are marked with `*` and are optional but recommended for comprehensive validation.

**Unit Tests:** Verify specific examples, edge cases, and error conditions for individual components.

**Integration Tests:** Verify end-to-end workflows including database, ChromaDB, and LLM interactions.

### Code Quality Standards

- All code must follow PEP 8 style guidelines
- All functions must have docstrings
- All API endpoints must have type hints
- All database operations must use SQLAlchemy ORM
- All external service calls must have retry logic
- All errors must be logged with context

### Performance Considerations

- Database queries should use indexes for filtering
- ChromaDB similarity search should be optimized with appropriate batch sizes
- Resume text extraction should be async to avoid blocking
- Job embedding generation should be queued and processed asynchronously
- API responses should be cached where appropriate

### Security Considerations

- All passwords must be hashed with bcrypt (salt factor 12)
- All API endpoints must validate JWT tokens
- All file uploads must be validated for format and size
- All user inputs must be sanitized
- All database queries must use parameterized statements
- All sensitive data must be logged securely (no passwords or tokens)

