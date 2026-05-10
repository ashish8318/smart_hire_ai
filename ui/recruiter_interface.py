"""
Recruiter Interface for Smart Hire AI - Recruiter Portal

Provides a Gradio interface for recruiters to:
- Sign up and login
- Create and manage company profiles
- Post and manage job listings
- View applications
- Sync jobs to vector database
"""

import gradio as gr
import requests
import json
from typing import Optional

API_BASE_URL = "http://localhost:8000"

# Session state storage
class SessionState:
    def __init__(self):
        self.token: Optional[str] = None
        self.recruiter_id: Optional[int] = None
        self.recruiter_email: Optional[str] = None
    
    def is_authenticated(self) -> bool:
        return self.token is not None
    
    def clear(self):
        self.token = None
        self.recruiter_id = None
        self.recruiter_email = None

session = SessionState()


def signup_recruiter(email: str, password: str, password_confirm: str, company_name: str, company_desc: str) -> str:
    """Sign up a new recruiter account."""
    if not email or not password or not password_confirm or not company_name:
        return "✗ Please fill in all required fields"
    
    if password != password_confirm:
        return "✗ Passwords do not match"
    
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/auth/recruiter/signup",
            json={
                "email": email,
                "password": password,
                "password_confirm": password_confirm,
                "company_name": company_name,
                "company_description": company_desc
            },
            timeout=10
        )
        
        if response.status_code == 201:
            data = response.json()
            session.token = data.get('token')
            session.recruiter_id = data.get('user_id')
            session.recruiter_email = data.get('email')
            return f"✓ Signup successful! Welcome {company_name}\n\nYou are now logged in."
        else:
            try:
                error = response.json()
                detail = error.get('detail', 'Unknown error')
            except:
                detail = response.text
            return f"✗ Signup failed: {detail}"
    except requests.exceptions.Timeout:
        return "✗ Request timeout. Is the API server running?"
    except requests.exceptions.ConnectionError:
        return "✗ Cannot connect to API server. Make sure it's running on http://localhost:8000"
    except Exception as e:
        return f"✗ Error: {str(e)}"


def login_recruiter(email: str, password: str) -> str:
    """Login recruiter account."""
    if not email or not password:
        return "✗ Please fill in all fields"
    
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/auth/recruiter/login",
            json={"email": email, "password": password},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            session.token = data.get('token')
            session.recruiter_id = data.get('user_id')
            session.recruiter_email = data.get('email')
            return f"✓ Login successful! Welcome back"
        elif response.status_code == 401:
            return f"✗ Login failed: Invalid email or password"
        else:
            try:
                error = response.json()
                detail = error.get('detail', 'Unknown error')
            except:
                detail = response.text
            return f"✗ Login failed: {detail}"
    except requests.exceptions.Timeout:
        return "✗ Request timeout. Is the API server running?"
    except requests.exceptions.ConnectionError:
        return "✗ Cannot connect to API server. Make sure it's running on http://localhost:8000"
    except Exception as e:
        return f"✗ Error: {str(e)}"


def create_job(title: str, description: str, skills: str, experience: str, salary: str, location: str, job_type: str) -> str:
    """Create a new job posting."""
    if not session.is_authenticated():
        return "✗ Please login first"
    
    if not title or not description or not location:
        return "✗ Please fill in at least Title, Description, and Location"
    
    try:
        headers = {"Authorization": f"Bearer {session.token}"}
        response = requests.post(
            f"{API_BASE_URL}/api/recruiter/jobs",
            json={
                "title": title,
                "description": description,
                "required_skills": skills,
                "experience_level": experience,
                "salary_range": salary,
                "location": location,
                "job_type": job_type
            },
            headers=headers,
            timeout=10
        )
        
        if response.status_code == 201:
            data = response.json()
            return f"✓ Job posted successfully! Job ID: {data.get('id')}"
        else:
            try:
                error = response.json()
                detail = error.get('detail', 'Unknown error')
            except:
                detail = response.text
            return f"✗ Failed: {detail}"
    except requests.exceptions.Timeout:
        return "✗ Request timeout"
    except requests.exceptions.ConnectionError:
        return "✗ Cannot connect to API server"
    except Exception as e:
        return f"✗ Error: {str(e)}"


def get_jobs() -> str:
    """Get all jobs posted by recruiter."""
    if not session.is_authenticated():
        return "✗ Please login first"
    
    try:
        headers = {"Authorization": f"Bearer {session.token}"}
        response = requests.get(
            f"{API_BASE_URL}/api/recruiter/jobs",
            headers=headers,
            timeout=10
        )
        
        if response.status_code == 200:
            jobs = response.json()
            if not jobs:
                return "No jobs posted yet."
            
            result = "**Your Job Postings:**\n\n"
            for i, job in enumerate(jobs, 1):
                result += f"""
**{i}. {job.get('title', 'N/A')}** (ID: {job.get('id', 'N/A')})
- Location: {job.get('location', 'N/A')}
- Type: {job.get('job_type', 'N/A')}
- Applications: {job.get('application_count', 0)}
- Posted: {job.get('created_at', 'N/A')}

"""
            return result
        else:
            try:
                error = response.json()
                detail = error.get('detail', 'Unknown error')
            except:
                detail = response.text
            return f"✗ Failed to get jobs: {detail}"
    except requests.exceptions.Timeout:
        return "✗ Request timeout"
    except requests.exceptions.ConnectionError:
        return "✗ Cannot connect to API server"
    except Exception as e:
        return f"✗ Error: {str(e)}"


def get_applications(job_id: int) -> str:
    """Get applications for a specific job."""
    if not session.is_authenticated():
        return "✗ Please login first"
    
    if not job_id or job_id <= 0:
        return "✗ Please enter a valid job ID"
    
    try:
        headers = {"Authorization": f"Bearer {session.token}"}
        response = requests.get(
            f"{API_BASE_URL}/api/recruiter/jobs/{int(job_id)}/applications",
            headers=headers,
            timeout=10
        )
        
        if response.status_code == 200:
            apps = response.json()
            if not apps:
                return f"No applications for job {job_id} yet."
            
            result = f"**Applications for Job {job_id}:**\n\n"
            for i, app in enumerate(apps, 1):
                result += f"""
**{i}. Application ID: {app.get('id', 'N/A')}**
- User ID: {app.get('user_id', 'N/A')}
- Applied: {app.get('created_at', 'N/A')}

"""
            return result
        elif response.status_code == 404:
            return f"✗ Job {job_id} not found"
        else:
            try:
                error = response.json()
                detail = error.get('detail', 'Unknown error')
            except:
                detail = response.text
            return f"✗ Failed to get applications: {detail}"
    except requests.exceptions.Timeout:
        return "✗ Request timeout"
    except requests.exceptions.ConnectionError:
        return "✗ Cannot connect to API server"
    except Exception as e:
        return f"✗ Error: {str(e)}"


def sync_vector_db() -> str:
    """Sync jobs to vector database."""
    if not session.is_authenticated():
        return "✗ Please login first"
    
    try:
        headers = {"Authorization": f"Bearer {session.token}"}
        response = requests.post(
            f"{API_BASE_URL}/api/recruiter/sync-vector-db",
            headers=headers,
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            errors = data.get('errors', [])
            error_msg = f"\n- Errors: {len(errors)}" if errors else ""
            return f"""✓ Sync completed!
- Status: {data.get('status', 'unknown')}
- Jobs synced: {data.get('jobs_synced', 0)}{error_msg}"""
        else:
            try:
                error = response.json()
                detail = error.get('detail', 'Unknown error')
            except:
                detail = response.text
            return f"✗ Sync failed: {detail}"
    except requests.exceptions.Timeout:
        return "✗ Sync timeout - operation may still be in progress"
    except requests.exceptions.ConnectionError:
        return "✗ Cannot connect to API server"
    except Exception as e:
        return f"✗ Error: {str(e)}"


def create_ui():
    """Create the Gradio UI."""
    with gr.Blocks(title="Smart Hire AI - Recruiter Portal") as interface:
        gr.Markdown("# 💼 Smart Hire AI - Recruiter Portal")
        gr.Markdown("Post jobs and find the best candidates with AI-powered matching")
        
        with gr.Tabs():
            # Authentication Tab
            with gr.Tab("Authentication"):
                gr.Markdown("## Sign Up or Login")
                
                with gr.Row():
                    with gr.Column():
                        gr.Markdown("### Sign Up")
                        signup_email = gr.Textbox(label="Email", type="email")
                        signup_password = gr.Textbox(label="Password", type="password")
                        signup_confirm = gr.Textbox(label="Confirm Password", type="password")
                        signup_company = gr.Textbox(label="Company Name")
                        signup_desc = gr.Textbox(label="Company Description", lines=3)
                        signup_btn = gr.Button("Sign Up", variant="primary")
                        signup_output = gr.Textbox(label="Result", interactive=False)
                        
                        signup_btn.click(
                            signup_recruiter,
                            inputs=[signup_email, signup_password, signup_confirm, signup_company, signup_desc],
                            outputs=signup_output
                        )
                    
                    with gr.Column():
                        gr.Markdown("### Login")
                        login_email = gr.Textbox(label="Email", type="email")
                        login_password = gr.Textbox(label="Password", type="password")
                        login_btn = gr.Button("Login", variant="primary")
                        login_output = gr.Textbox(label="Result", interactive=False)
                        
                        login_btn.click(
                            login_recruiter,
                            inputs=[login_email, login_password],
                            outputs=login_output
                        )
            
            # Post Job Tab
            with gr.Tab("Post Job"):
                gr.Markdown("## Create a New Job Posting")
                
                job_title = gr.Textbox(label="Job Title")
                job_description = gr.Textbox(label="Job Description", lines=4)
                job_skills = gr.Textbox(label="Required Skills (comma-separated)")
                job_experience = gr.Textbox(label="Experience Level")
                job_salary = gr.Textbox(label="Salary Range")
                job_location = gr.Textbox(label="Location")
                job_type = gr.Textbox(label="Job Type (Full-time, Part-time, etc.)")
                
                post_btn = gr.Button("Post Job", variant="primary")
                post_output = gr.Textbox(label="Result", interactive=False)
                
                post_btn.click(
                    create_job,
                    inputs=[job_title, job_description, job_skills, job_experience, job_salary, job_location, job_type],
                    outputs=post_output
                )
            
            # Jobs Tab
            with gr.Tab("My Jobs"):
                gr.Markdown("## Your Job Postings")
                
                view_jobs_btn = gr.Button("View My Jobs", variant="primary")
                jobs_output = gr.Markdown()
                
                view_jobs_btn.click(
                    get_jobs,
                    outputs=jobs_output
                )
            
            # Applications Tab
            with gr.Tab("Applications"):
                gr.Markdown("## View Applications")
                
                job_id_input = gr.Number(label="Job ID", precision=0)
                view_apps_btn = gr.Button("View Applications", variant="primary")
                apps_output = gr.Markdown()
                
                view_apps_btn.click(
                    get_applications,
                    inputs=[job_id_input],
                    outputs=apps_output
                )
            
            # Vector Sync Tab
            with gr.Tab("Vector Sync"):
                gr.Markdown("## Sync Jobs to Vector Database")
                gr.Markdown("Sync your job postings to the vector database for AI-powered matching")
                
                sync_btn = gr.Button("Sync Now", variant="primary", size="lg")
                sync_output = gr.Textbox(label="Result", interactive=False)
                
                sync_btn.click(
                    sync_vector_db,
                    outputs=sync_output
                )
            
            # Help Tab
            with gr.Tab("Help"):
                gr.Markdown("""
## How to Use Smart Hire AI Recruiter Portal

### 1. **Authentication**
- Sign up with your company information
- Or login if you already have an account

### 2. **Post Jobs**
- Click "Post Job" tab
- Fill in job details
- Click "Post Job" to publish

### 3. **Manage Jobs**
- View all your job postings
- See application count for each job
- Edit or delete jobs as needed

### 4. **View Applications**
- Go to "Applications" tab
- Enter job ID
- View all applications for that job

### 5. **Vector Sync**
- Click "Vector Sync" tab
- Click "Sync Now" to sync jobs to vector database
- This enables AI-powered candidate matching

### Tips
- Keep job descriptions detailed for better matches
- Sync regularly to update candidate recommendations
- Review applications promptly

### Support
- For issues, check the API documentation at http://localhost:8000/docs
- Contact support if you need help
""")
    
    return interface


if __name__ == "__main__":
    interface = create_ui()
    interface.launch(server_name="0.0.0.0", server_port=7861, share=False)
