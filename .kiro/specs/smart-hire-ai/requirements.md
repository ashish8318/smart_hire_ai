# Smart Hire AI - Requirements Document

## Introduction

Smart Hire AI is an AI-powered job provider platform that connects job seekers with relevant employment opportunities through intelligent resume-based matching. The system leverages vector embeddings and semantic search to provide personalized job recommendations, while offering recruiters a comprehensive dashboard for job management and application tracking. The platform is built with FastAPI, PostgreSQL, ChromaDB, and LangChain to deliver a scalable, intelligent hiring experience.

## Glossary

- **User**: A job seeker who creates a profile, uploads a resume, and searches for jobs
- **Recruiter**: An employer representative who creates job postings and manages applications
- **Resume**: A document containing a user's professional background, skills, and experience
- **Vector Embedding**: A numerical representation of text (resume or job description) in a high-dimensional space for semantic similarity comparison
- **Job Matching**: The process of finding relevant jobs for a user based on resume embeddings and job vector representations
- **Application**: A user's submission of interest in a specific job posting
- **Vector Database**: ChromaDB instance storing embeddings for jobs and resumes for fast similarity search
- **LLM**: Large Language Model (llama3.2:1b) used for generating embeddings and processing text
- **Sync**: The process of converting job details to vector embeddings and storing them in the vector database
- **Job Recommendation**: A list of jobs returned to a user based on their resume embeddings and similarity search

## Requirements

### Requirement 1: User Authentication and Sign-Up

**User Story:** As a job seeker, I want to create an account with email and password, so that I can access the platform and manage my profile.

#### Acceptance Criteria

1. WHEN a user navigates to the sign-up page, THE Authentication_System SHALL display a form requesting email, password, and password confirmation
2. WHEN a user submits valid credentials (email not previously registered, password meets security requirements), THE Authentication_System SHALL create a new user account and redirect to the user dashboard
3. WHEN a user submits an email that is already registered, THE Authentication_System SHALL display an error message indicating the email is already in use
4. WHEN a user submits a password with fewer than 8 characters, THE Authentication_System SHALL display an error message indicating password requirements
5. WHEN a user submits an invalid email format, THE Authentication_System SHALL display an error message indicating invalid email format
6. WHEN a user successfully creates an account, THE Authentication_System SHALL store the user credentials securely in PostgreSQL with hashed passwords

### Requirement 2: User Login

**User Story:** As a job seeker, I want to log in with my email and password, so that I can access my profile and job recommendations.

#### Acceptance Criteria

1. WHEN a user navigates to the login page, THE Authentication_System SHALL display a form requesting email and password
2. WHEN a user submits valid credentials matching a registered account, THE Authentication_System SHALL authenticate the user and redirect to the user dashboard
3. WHEN a user submits invalid credentials, THE Authentication_System SHALL display an error message and remain on the login page
4. WHEN a user successfully logs in, THE Authentication_System SHALL load previously saved job recommendations and display them on the dashboard
5. WHEN a user logs in, THE Session_Manager SHALL create a session token valid for the user's current session

### Requirement 3: Recruiter Authentication and Sign-Up

**User Story:** As a recruiter, I want to create an account with company details, so that I can post jobs and manage applications.

#### Acceptance Criteria

1. WHEN a recruiter navigates to the recruiter sign-up page, THE Authentication_System SHALL display a form requesting email, password, company name, and company description
2. WHEN a recruiter submits valid credentials and company information, THE Authentication_System SHALL create a new recruiter account and redirect to the recruiter dashboard
3. WHEN a recruiter submits an email that is already registered, THE Authentication_System SHALL display an error message indicating the email is already in use
4. WHEN a recruiter submits a password with fewer than 8 characters, THE Authentication_System SHALL display an error message indicating password requirements
5. WHEN a recruiter successfully creates an account, THE Authentication_System SHALL store recruiter credentials and company information securely in PostgreSQL

### Requirement 4: Recruiter Login

**User Story:** As a recruiter, I want to log in with my email and password, so that I can access my job management dashboard.

#### Acceptance Criteria

1. WHEN a recruiter navigates to the recruiter login page, THE Authentication_System SHALL display a form requesting email and password
2. WHEN a recruiter submits valid credentials matching a registered recruiter account, THE Authentication_System SHALL authenticate the recruiter and redirect to the recruiter dashboard
3. WHEN a recruiter submits invalid credentials, THE Authentication_System SHALL display an error message and remain on the login page
4. WHEN a recruiter successfully logs in, THE Session_Manager SHALL create a session token valid for the recruiter's current session

### Requirement 5: User Profile Management

**User Story:** As a job seeker, I want to create and update my profile with personal information and skills, so that recruiters can understand my background.

#### Acceptance Criteria

1. WHEN a user accesses the profile page, THE Profile_Manager SHALL display a form with fields for name, email, phone, location, skills, and experience summary
2. WHEN a user submits profile information, THE Profile_Manager SHALL validate all required fields are populated and save the profile to PostgreSQL
3. WHEN a user updates their profile, THE Profile_Manager SHALL update the existing profile record in PostgreSQL
4. WHEN a user views their profile, THE Profile_Manager SHALL display all previously saved profile information
5. WHEN a user updates their profile information, THE Profile_Manager SHALL mark the profile as modified for potential re-matching

### Requirement 6: Resume Upload and Storage

**User Story:** As a job seeker, I want to upload my resume as a PDF or document file, so that it can be used for job matching.

#### Acceptance Criteria

1. WHEN a user accesses the resume upload section, THE Resume_Manager SHALL display a file upload interface accepting PDF and DOCX formats
2. WHEN a user uploads a valid resume file, THE Resume_Manager SHALL store the file in the /resume directory with a unique identifier linked to the user
3. WHEN a user uploads a file larger than 10MB, THE Resume_Manager SHALL display an error message indicating file size limit
4. WHEN a user uploads a file in an unsupported format, THE Resume_Manager SHALL display an error message indicating supported formats
5. WHEN a user uploads a new resume, THE Resume_Manager SHALL replace the previous resume and trigger re-embedding of the new resume
6. WHEN a user uploads a resume, THE Embedding_Service SHALL asynchronously convert the resume content to vector embeddings and store in ChromaDB

### Requirement 7: Recruiter Profile Management

**User Story:** As a recruiter, I want to manage my company profile with details and branding, so that job postings reflect my company information.

#### Acceptance Criteria

1. WHEN a recruiter accesses the profile page, THE Profile_Manager SHALL display a form with fields for company name, company description, industry, company size, and website
2. WHEN a recruiter submits profile information, THE Profile_Manager SHALL validate all required fields are populated and save the profile to PostgreSQL
3. WHEN a recruiter updates their profile, THE Profile_Manager SHALL update the existing profile record in PostgreSQL
4. WHEN a recruiter views their profile, THE Profile_Manager SHALL display all previously saved company information

### Requirement 8: Job Creation by Recruiter

**User Story:** As a recruiter, I want to create new job postings with detailed information, so that job seekers can find relevant opportunities.

#### Acceptance Criteria

1. WHEN a recruiter accesses the job creation form, THE Job_Manager SHALL display a form with fields for job title, job description, required skills, experience level, salary range, location, and job type
2. WHEN a recruiter submits a complete job posting, THE Job_Manager SHALL validate all required fields are populated and save the job to PostgreSQL
3. WHEN a recruiter creates a job, THE Job_Manager SHALL assign a unique job ID and record the creation timestamp
4. WHEN a recruiter creates a job, THE Job_Manager SHALL initialize an application counter set to zero
5. WHEN a recruiter successfully creates a job, THE Job_Manager SHALL display a confirmation message and redirect to the job management dashboard

### Requirement 9: Job Update by Recruiter

**User Story:** As a recruiter, I want to update existing job postings with new information, so that job details remain current and accurate.

#### Acceptance Criteria

1. WHEN a recruiter accesses the job edit form, THE Job_Manager SHALL display the current job details pre-populated in the form
2. WHEN a recruiter modifies job information and submits, THE Job_Manager SHALL validate all required fields are populated and update the job in PostgreSQL
3. WHEN a recruiter updates a job, THE Job_Manager SHALL record the update timestamp
4. WHEN a recruiter updates a job description or skills, THE Job_Manager SHALL mark the job for re-embedding in the vector database
5. WHEN a recruiter successfully updates a job, THE Job_Manager SHALL display a confirmation message

### Requirement 10: Job Deletion by Recruiter

**User Story:** As a recruiter, I want to delete job postings that are no longer active, so that the platform only shows current opportunities.

#### Acceptance Criteria

1. WHEN a recruiter accesses the job management dashboard, THE Job_Manager SHALL display a delete button for each job
2. WHEN a recruiter clicks the delete button, THE Job_Manager SHALL display a confirmation dialog
3. WHEN a recruiter confirms deletion, THE Job_Manager SHALL remove the job from PostgreSQL and ChromaDB
4. WHEN a recruiter deletes a job, THE Job_Manager SHALL also remove all associated applications from PostgreSQL
5. WHEN a recruiter successfully deletes a job, THE Job_Manager SHALL display a confirmation message and refresh the job list

### Requirement 11: Recruiter Job Management Dashboard

**User Story:** As a recruiter, I want to view all my job postings in a dashboard, so that I can manage and track them efficiently.

#### Acceptance Criteria

1. WHEN a recruiter logs in, THE Dashboard SHALL display a list of all jobs created by the recruiter
2. WHEN the recruiter dashboard loads, THE Dashboard SHALL display job title, creation date, application count, and action buttons (edit, delete, view applications) for each job
3. WHEN a recruiter views the dashboard, THE Dashboard SHALL sort jobs by creation date in descending order by default
4. WHEN a recruiter clicks on a job, THE Dashboard SHALL display detailed job information and application statistics
5. WHEN a recruiter's job list is empty, THE Dashboard SHALL display a message prompting the recruiter to create their first job

### Requirement 12: Resume to Vector Embedding Conversion

**User Story:** As a job seeker, I want my resume to be converted to vector embeddings, so that it can be matched against job postings.

#### Acceptance Criteria

1. WHEN a user uploads a resume, THE Embedding_Service SHALL extract text content from the resume file
2. WHEN resume text is extracted, THE Embedding_Service SHALL use LangChain with llama3.2:1b model to generate vector embeddings
3. WHEN embeddings are generated, THE Embedding_Service SHALL store the resume embeddings in ChromaDB with the user ID as metadata
4. WHEN a user uploads a new resume, THE Embedding_Service SHALL replace the previous embeddings with new ones
5. WHEN embedding generation fails, THE Embedding_Service SHALL log the error and display a user-friendly error message

### Requirement 13: Job Vector Embedding and Sync

**User Story:** As a recruiter, I want to sync job details to the vector database, so that jobs can be matched with user resumes.

#### Acceptance Criteria

1. WHEN a recruiter creates or updates a job, THE Vector_Sync_Service SHALL automatically queue the job for embedding conversion
2. WHEN a recruiter clicks the "Sync to Vector DB" button, THE Vector_Sync_Service SHALL convert all pending jobs to vector embeddings using LangChain with llama3.2:1b model
3. WHEN job embeddings are generated, THE Vector_Sync_Service SHALL store the job embeddings in ChromaDB with the job ID and recruiter ID as metadata
4. WHEN a recruiter updates a job, THE Vector_Sync_Service SHALL update the corresponding embeddings in ChromaDB
5. WHEN a recruiter deletes a job, THE Vector_Sync_Service SHALL remove the corresponding embeddings from ChromaDB
6. WHEN sync completes, THE Vector_Sync_Service SHALL display a confirmation message with the number of jobs synced

### Requirement 14: Resume-Based Job Matching

**User Story:** As a job seeker, I want to find jobs that match my resume, so that I can discover relevant opportunities.

#### Acceptance Criteria

1. WHEN a user clicks the "Get Latest Jobs" button, THE Job_Matching_Service SHALL retrieve the user's resume embeddings from ChromaDB
2. WHEN resume embeddings are retrieved, THE Job_Matching_Service SHALL perform a similarity search against all job embeddings in ChromaDB
3. WHEN similarity search completes, THE Job_Matching_Service SHALL return the top 10 most relevant jobs ranked by similarity score
4. WHEN jobs are returned, THE Job_Matching_Service SHALL filter out jobs the user has already applied to
5. WHEN no resume embeddings exist for the user, THE Job_Matching_Service SHALL display a message prompting the user to upload a resume
6. WHEN the similarity search returns no results, THE Job_Matching_Service SHALL display a message indicating no matching jobs found

### Requirement 15: Job Recommendations Display

**User Story:** As a job seeker, I want to see recommended jobs on my dashboard, so that I can quickly review opportunities.

#### Acceptance Criteria

1. WHEN a user logs in, THE Dashboard SHALL display a list of recommended jobs based on their resume embeddings
2. WHEN the dashboard loads, THE Dashboard SHALL display job title, company name, location, salary range, and a brief description for each job
3. WHEN a user views the dashboard, THE Dashboard SHALL display a "View Details" button for each job
4. WHEN a user clicks "View Details", THE Dashboard SHALL display the full job description and application button
5. WHEN a user has no recommended jobs, THE Dashboard SHALL display a message prompting the user to upload a resume or click "Get Latest Jobs"

### Requirement 16: Job Application Submission

**User Story:** As a job seeker, I want to apply for jobs, so that I can express interest to recruiters.

#### Acceptance Criteria

1. WHEN a user views a job detail page, THE Application_Manager SHALL display an "Apply" button
2. WHEN a user clicks the "Apply" button, THE Application_Manager SHALL create an application record in PostgreSQL linking the user to the job
3. WHEN an application is created, THE Application_Manager SHALL record the application timestamp
4. WHEN a user has already applied for a job, THE Application_Manager SHALL display an "Already Applied" message instead of the Apply button
5. WHEN an application is successfully submitted, THE Application_Manager SHALL display a confirmation message
6. WHEN an application is submitted, THE Job_Manager SHALL increment the application counter for the job

### Requirement 17: Application Tracking for Recruiters

**User Story:** As a recruiter, I want to see how many users have applied for each job, so that I can track interest and manage applications.

#### Acceptance Criteria

1. WHEN a recruiter views the job management dashboard, THE Dashboard SHALL display the application count for each job
2. WHEN a recruiter clicks on a job, THE Dashboard SHALL display a detailed view showing all applications for that job
3. WHEN viewing applications, THE Dashboard SHALL display applicant name, email, application date, and a link to view the applicant's resume
4. WHEN a recruiter clicks to view an applicant's resume, THE Resume_Viewer SHALL display the resume content
5. WHEN a recruiter views the applications list, THE Dashboard SHALL sort applications by application date in descending order by default

### Requirement 18: Job Persistence and Caching

**User Story:** As a job seeker, I want previously fetched jobs to be saved, so that I can quickly access them on subsequent logins.

#### Acceptance Criteria

1. WHEN a user fetches job recommendations, THE Cache_Manager SHALL store the job list in PostgreSQL with a timestamp
2. WHEN a user logs in, THE Cache_Manager SHALL retrieve the previously cached job recommendations
3. WHEN cached jobs are retrieved, THE Dashboard SHALL display them immediately while optionally fetching fresh recommendations in the background
4. WHEN a user clicks "Get Latest Jobs", THE Cache_Manager SHALL update the cached job list with new recommendations
5. WHEN cached jobs are older than 7 days, THE Cache_Manager SHALL mark them as stale and prompt the user to refresh

### Requirement 19: User Application History

**User Story:** As a job seeker, I want to view my application history, so that I can track which jobs I've applied to.

#### Acceptance Criteria

1. WHEN a user accesses the "My Applications" page, THE Application_Manager SHALL display a list of all jobs the user has applied to
2. WHEN viewing applications, THE Application_Manager SHALL display job title, company name, application date, and job status
3. WHEN the application list is empty, THE Application_Manager SHALL display a message prompting the user to apply for jobs
4. WHEN a user clicks on an application, THE Application_Manager SHALL display the full job details

### Requirement 20: API Endpoint for User Authentication

**User Story:** As a system, I want to provide REST API endpoints for authentication, so that the UI can communicate with the backend.

#### Acceptance Criteria

1. THE API_Server SHALL provide a POST endpoint `/api/auth/user/signup` accepting email, password, and password confirmation
2. THE API_Server SHALL provide a POST endpoint `/api/auth/user/login` accepting email and password
3. THE API_Server SHALL provide a POST endpoint `/api/auth/recruiter/signup` accepting email, password, company name, and company description
4. THE API_Server SHALL provide a POST endpoint `/api/auth/recruiter/login` accepting email and password
5. WHEN authentication endpoints are called, THE API_Server SHALL return appropriate HTTP status codes (200 for success, 400 for validation errors, 401 for authentication failures)

### Requirement 21: API Endpoint for User Profile Management

**User Story:** As a system, I want to provide REST API endpoints for profile management, so that users can manage their information.

#### Acceptance Criteria

1. THE API_Server SHALL provide a GET endpoint `/api/user/profile` returning the authenticated user's profile
2. THE API_Server SHALL provide a PUT endpoint `/api/user/profile` accepting profile updates
3. THE API_Server SHALL provide a GET endpoint `/api/recruiter/profile` returning the authenticated recruiter's profile
4. THE API_Server SHALL provide a PUT endpoint `/api/recruiter/profile` accepting recruiter profile updates
5. WHEN profile endpoints are called without authentication, THE API_Server SHALL return a 401 Unauthorized response

### Requirement 22: API Endpoint for Resume Upload

**User Story:** As a system, I want to provide a REST API endpoint for resume upload, so that users can submit their resumes.

#### Acceptance Criteria

1. THE API_Server SHALL provide a POST endpoint `/api/user/resume/upload` accepting file uploads
2. WHEN a resume is uploaded, THE API_Server SHALL validate file format and size before processing
3. WHEN a resume is uploaded, THE API_Server SHALL return the resume storage path and trigger embedding generation
4. WHEN resume upload fails, THE API_Server SHALL return a 400 Bad Request with error details

### Requirement 23: API Endpoint for Job Management

**User Story:** As a system, I want to provide REST API endpoints for job CRUD operations, so that recruiters can manage jobs.

#### Acceptance Criteria

1. THE API_Server SHALL provide a POST endpoint `/api/recruiter/jobs` accepting job creation data
2. THE API_Server SHALL provide a GET endpoint `/api/recruiter/jobs` returning all jobs created by the authenticated recruiter
3. THE API_Server SHALL provide a PUT endpoint `/api/recruiter/jobs/{job_id}` accepting job update data
4. THE API_Server SHALL provide a DELETE endpoint `/api/recruiter/jobs/{job_id}` for job deletion
5. WHEN job endpoints are called without recruiter authentication, THE API_Server SHALL return a 401 Unauthorized response

### Requirement 24: API Endpoint for Vector Sync

**User Story:** As a system, I want to provide a REST API endpoint for vector database sync, so that recruiters can synchronize jobs.

#### Acceptance Criteria

1. THE API_Server SHALL provide a POST endpoint `/api/recruiter/sync-vector-db` triggering job embedding conversion
2. WHEN the sync endpoint is called, THE API_Server SHALL process all pending jobs and return sync status
3. WHEN sync completes, THE API_Server SHALL return the number of jobs synced and any errors encountered
4. WHEN the sync endpoint is called without recruiter authentication, THE API_Server SHALL return a 401 Unauthorized response

### Requirement 25: API Endpoint for Job Recommendations

**User Story:** As a system, I want to provide a REST API endpoint for job recommendations, so that users can fetch matching jobs.

#### Acceptance Criteria

1. THE API_Server SHALL provide a GET endpoint `/api/user/jobs/recommendations` returning recommended jobs for the authenticated user
2. WHEN the recommendations endpoint is called, THE API_Server SHALL perform similarity search and return top 10 jobs
3. WHEN recommendations are returned, THE API_Server SHALL include job ID, title, company, location, salary range, and similarity score
4. WHEN the recommendations endpoint is called without user authentication, THE API_Server SHALL return a 401 Unauthorized response

### Requirement 26: API Endpoint for Job Applications

**User Story:** As a system, I want to provide REST API endpoints for job applications, so that users can apply and recruiters can track applications.

#### Acceptance Criteria

1. THE API_Server SHALL provide a POST endpoint `/api/user/applications` accepting job application data
2. THE API_Server SHALL provide a GET endpoint `/api/user/applications` returning all applications submitted by the authenticated user
3. THE API_Server SHALL provide a GET endpoint `/api/recruiter/jobs/{job_id}/applications` returning all applications for a specific job
4. WHEN application endpoints are called without authentication, THE API_Server SHALL return a 401 Unauthorized response

### Requirement 27: Async Processing for Embeddings

**User Story:** As a system, I want to process embeddings asynchronously, so that the API remains responsive during long-running operations.

#### Acceptance Criteria

1. WHEN a resume is uploaded, THE Embedding_Service SHALL queue the embedding task asynchronously
2. WHEN a job is created or updated, THE Vector_Sync_Service SHALL queue the embedding task asynchronously
3. WHEN embedding tasks are queued, THE API_Server SHALL return immediately with a processing status
4. WHEN embedding processing completes, THE Embedding_Service SHALL update the database with completion status
5. WHEN embedding processing fails, THE Embedding_Service SHALL log the error and mark the task as failed

### Requirement 28: Error Handling and Validation

**User Story:** As a system, I want to handle errors gracefully and validate all inputs, so that the application is robust and user-friendly.

#### Acceptance Criteria

1. WHEN invalid input is submitted, THE Validation_Service SHALL return descriptive error messages
2. WHEN database operations fail, THE Error_Handler SHALL log the error and return a user-friendly error message
3. WHEN external service calls fail (LLM, ChromaDB), THE Error_Handler SHALL implement retry logic with exponential backoff
4. WHEN a critical error occurs, THE Error_Handler SHALL log the error with full context for debugging
5. WHEN rate limits are exceeded, THE API_Server SHALL return a 429 Too Many Requests response

### Requirement 29: Data Security and Password Hashing

**User Story:** As a system, I want to secure user data and passwords, so that user information is protected.

#### Acceptance Criteria

1. WHEN a user creates an account, THE Authentication_System SHALL hash passwords using bcrypt with a salt factor of at least 10
2. WHEN a user logs in, THE Authentication_System SHALL compare the submitted password hash against the stored hash
3. WHEN user data is stored, THE Database SHALL encrypt sensitive information at rest
4. WHEN API requests are made, THE API_Server SHALL validate authentication tokens before processing
5. WHEN sessions expire, THE Session_Manager SHALL invalidate the session token

### Requirement 30: Logging and Monitoring

**User Story:** As a system, I want to log all significant operations, so that issues can be debugged and monitored.

#### Acceptance Criteria

1. WHEN authentication events occur, THE Logger SHALL record login attempts, sign-ups, and authentication failures
2. WHEN job operations occur, THE Logger SHALL record job creation, updates, and deletions
3. WHEN embedding operations occur, THE Logger SHALL record embedding generation, storage, and retrieval
4. WHEN errors occur, THE Logger SHALL record error details with timestamps and context
5. WHEN API requests are made, THE Logger SHALL record request method, endpoint, status code, and response time

