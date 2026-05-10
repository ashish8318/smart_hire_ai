"""
User Interface for Smart Hire AI - User Portal

Provides a Gradio interface for job seekers to:
- Sign up and login
- Create and manage profiles
- Upload resumes
- View job recommendations
- Apply for jobs
- Track applications
"""

import gradio as gr
import requests
import json
from typing import Optional, Tuple

API_BASE_URL = "http://localhost:8000"

# Session state storage
class SessionState:
    def __init__(self):
        self.token: Optional[str] = None
        self.user_id: Optional[int] = None
        self.user_email: Optional[str] = None
    
    def is_authenticated(self) -> bool:
        return self.token is not None
    
    def clear(self):
        self.token = None
        self.user_id = None
        self.user_email = None

session = SessionState()


def signup_user(email: str, password: str, password_confirm: str) -> str:
    """Sign up a new user account."""
    if not email or not password or not password_confirm:
        return "✗ Please fill in all fields"
    
    if password != password_confirm:
        return "✗ Passwords do not match"
    
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/auth/user/signup",
            json={
                "email": email,
                "password": password,
                "password_confirm": password_confirm
            },
            timeout=10
        )
        
        if response.status_code == 201:
            data = response.json()
            session.token = data.get('token')
            session.user_id = data.get('user_id')
            session.user_email = data.get('email')
            return f"✓ Signup successful! Welcome {email}\n\nYou are now logged in."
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


def login_user(email: str, password: str) -> str:
    """Login user account."""
    if not email or not password:
        return "✗ Please fill in all fields"
    
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/auth/user/login",
            json={"email": email, "password": password},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            session.token = data.get('token')
            session.user_id = data.get('user_id')
            session.user_email = data.get('email')
            return f"✓ Login successful! Welcome back {email}"
        elif response.status_code == 401:
            return "✗ Login failed: Invalid email or password"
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


def create_profile(name: str, phone: str, location: str, skills: str, experience: str) -> str:
    """Create user profile."""
    if not session.is_authenticated():
        return "✗ Please login first"
    
    if not name or not location:
        return "✗ Please fill in at least Name and Location"
    
    try:
        headers = {"Authorization": f"Bearer {session.token}"}
        response = requests.post(
            f"{API_BASE_URL}/api/user/profile",
            json={
                "name": name,
                "phone": phone,
                "location": location,
                "skills": skills,
                "experience_summary": experience
            },
            headers=headers,
            timeout=10
        )
        
        if response.status_code == 201:
            return f"✓ Profile created successfully!"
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


def get_profile() -> str:
    """Get user profile."""
    if not session.is_authenticated():
        return "✗ Please login first"
    
    try:
        headers = {"Authorization": f"Bearer {session.token}"}
        response = requests.get(
            f"{API_BASE_URL}/api/user/profile",
            headers=headers,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            return f"""
**Profile Information:**
- Name: {data.get('name', 'N/A')}
- Phone: {data.get('phone', 'N/A')}
- Location: {data.get('location', 'N/A')}
- Skills: {data.get('skills', 'N/A')}
- Experience: {data.get('experience_summary', 'N/A')}
"""
        elif response.status_code == 404:
            return "✗ Profile not found. Please create one first."
        else:
            try:
                error = response.json()
                detail = error.get('detail', 'Unknown error')
            except:
                detail = response.text
            return f"✗ Error: {detail}"
    except requests.exceptions.Timeout:
        return "✗ Request timeout"
    except requests.exceptions.ConnectionError:
        return "✗ Cannot connect to API server"
    except Exception as e:
        return f"✗ Error: {str(e)}"


def get_job_recommendations(limit: int = 10) -> str:
    """Get job recommendations."""
    if not session.is_authenticated():
        return "✗ Please login first"
    
    try:
        headers = {"Authorization": f"Bearer {session.token}"}
        response = requests.get(
            f"{API_BASE_URL}/api/user/jobs/recommendations?limit={limit}",
            headers=headers,
            timeout=10
        )
        
        if response.status_code == 200:
            jobs = response.json()
            if not jobs:
                return "No job recommendations available. Please upload a resume first."
            
            result = "**Job Recommendations:**\n\n"
            for i, job in enumerate(jobs, 1):
                result += f"""
**{i}. {job.get('title', 'N/A')}**
- Company: {job.get('company_name', 'N/A')}
- Location: {job.get('location', 'N/A')}
- Salary: {job.get('salary_range', 'N/A')}
- Match Score: {job.get('similarity_score', 0):.1%}
- Description: {job.get('description', 'N/A')[:100]}...

"""
            return result
        else:
            try:
                error = response.json()
                detail = error.get('detail', 'Unknown error')
            except:
                detail = response.text
            return f"✗ Failed to get recommendations: {detail}"
    except requests.exceptions.Timeout:
        return "✗ Request timeout"
    except requests.exceptions.ConnectionError:
        return "✗ Cannot connect to API server"
    except Exception as e:
        return f"✗ Error: {str(e)}"


def get_applications() -> str:
    """Get user applications."""
    if not session.is_authenticated():
        return "✗ Please login first"
    
    try:
        headers = {"Authorization": f"Bearer {session.token}"}
        response = requests.get(
            f"{API_BASE_URL}/api/user/applications",
            headers=headers,
            timeout=10
        )
        
        if response.status_code == 200:
            apps = response.json()
            if not apps:
                return "No applications yet."
            
            result = "**Your Applications:**\n\n"
            for i, app in enumerate(apps, 1):
                job = app.get('job', {})
                result += f"""
**{i}. {job.get('title', 'N/A')}**
- Company: {job.get('company_name', 'N/A')}
- Location: {job.get('location', 'N/A')}
- Applied: {app.get('created_at', 'N/A')}

"""
            return result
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


def upload_resume(file) -> str:
    """Upload user resume."""
    if not session.is_authenticated():
        return "✗ Please login first"
    
    if file is None:
        return "✗ Please select a file to upload"
    
    try:
        headers = {"Authorization": f"Bearer {session.token}"}
        
        # Read file content
        with open(file.name, 'rb') as f:
            files = {'file': (file.name, f)}
            response = requests.post(
                f"{API_BASE_URL}/api/user/resume/upload",
                files=files,
                headers=headers,
                timeout=30
            )
        
        if response.status_code == 201:
            data = response.json()
            return f"""✓ Resume uploaded successfully!
- File: {data.get('file_name', 'N/A')}
- Size: {data.get('file_size', 'N/A')} bytes
- Status: {data.get('embedding_status', 'pending')}"""
        else:
            try:
                error = response.json()
                detail = error.get('detail', 'Unknown error')
            except:
                detail = response.text
            return f"✗ Upload failed: {detail}"
    except requests.exceptions.Timeout:
        return "✗ Upload timeout - file may be too large"
    except requests.exceptions.ConnectionError:
        return "✗ Cannot connect to API server"
    except Exception as e:
        return f"✗ Error: {str(e)}"


def apply_for_job(job_id: int) -> str:
    """Apply for a job."""
    if not session.is_authenticated():
        return "✗ Please login first"
    
    if not job_id or job_id <= 0:
        return "✗ Please enter a valid job ID"
    
    try:
        headers = {"Authorization": f"Bearer {session.token}"}
        response = requests.post(
            f"{API_BASE_URL}/api/user/applications",
            json={"job_id": int(job_id)},
            headers=headers,
            timeout=10
        )
        
        if response.status_code == 201:
            return "✓ Application submitted successfully!"
        elif response.status_code == 409:
            return "✗ You have already applied for this job"
        else:
            try:
                error = response.json()
                detail = error.get('detail', 'Unknown error')
            except:
                detail = response.text
            return f"✗ Application failed: {detail}"
    except requests.exceptions.Timeout:
        return "✗ Request timeout"
    except requests.exceptions.ConnectionError:
        return "✗ Cannot connect to API server"
    except Exception as e:
        return f"✗ Error: {str(e)}"


def create_ui():
    """Create the Gradio UI."""
    with gr.Blocks(title="Smart Hire AI - User Portal") as interface:
        gr.Markdown("# 🎯 Smart Hire AI - User Portal")
        gr.Markdown("Find your perfect job match with AI-powered recommendations")
        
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
                        signup_btn = gr.Button("Sign Up", variant="primary")
                        signup_output = gr.Textbox(label="Result", interactive=False)
                        
                        signup_btn.click(
                            signup_user,
                            inputs=[signup_email, signup_password, signup_confirm],
                            outputs=signup_output
                        )
                    
                    with gr.Column():
                        gr.Markdown("### Login")
                        login_email = gr.Textbox(label="Email", type="email")
                        login_password = gr.Textbox(label="Password", type="password")
                        login_btn = gr.Button("Login", variant="primary")
                        login_output = gr.Textbox(label="Result", interactive=False)
                        
                        login_btn.click(
                            login_user,
                            inputs=[login_email, login_password],
                            outputs=login_output
                        )
            
            # Profile Tab
            with gr.Tab("Profile"):
                gr.Markdown("## Manage Your Profile")
                
                with gr.Row():
                    with gr.Column():
                        gr.Markdown("### Create/Update Profile")
                        profile_name = gr.Textbox(label="Full Name")
                        profile_phone = gr.Textbox(label="Phone Number")
                        profile_location = gr.Textbox(label="Location")
                        profile_skills = gr.Textbox(label="Skills (comma-separated)")
                        profile_experience = gr.Textbox(label="Experience Summary", lines=3)
                        profile_btn = gr.Button("Save Profile", variant="primary")
                        profile_output = gr.Textbox(label="Result", interactive=False)
                        
                        profile_btn.click(
                            create_profile,
                            inputs=[profile_name, profile_phone, profile_location, profile_skills, profile_experience],
                            outputs=profile_output
                        )
                    
                    with gr.Column():
                        gr.Markdown("### View Profile")
                        view_btn = gr.Button("View My Profile", variant="secondary")
                        view_output = gr.Markdown()
                        
                        view_btn.click(
                            get_profile,
                            outputs=view_output
                        )
                
                gr.Markdown("---")
                gr.Markdown("### Resume Upload")
                gr.Markdown("Upload your resume (PDF or DOCX) for better job matching")
                
                with gr.Row():
                    resume_file = gr.File(label="Upload Resume", file_types=[".pdf", ".docx", ".doc"])
                    upload_resume_btn = gr.Button("Upload", variant="primary")
                
                resume_output = gr.Textbox(label="Upload Status", interactive=False)
                
                upload_resume_btn.click(
                    upload_resume,
                    inputs=[resume_file],
                    outputs=resume_output
                )
            
            # Jobs Tab
            with gr.Tab("Jobs"):
                gr.Markdown("## Find Jobs")
                
                with gr.Row():
                    limit = gr.Slider(label="Number of Recommendations", minimum=1, maximum=50, value=10, step=1)
                    recommend_btn = gr.Button("Get Recommendations", variant="primary")
                
                recommendations_output = gr.Markdown()
                
                recommend_btn.click(
                    get_job_recommendations,
                    inputs=[limit],
                    outputs=recommendations_output
                )
            
            # Applications Tab
            with gr.Tab("Applications"):
                gr.Markdown("## Your Applications")
                
                view_apps_btn = gr.Button("View My Applications", variant="primary")
                applications_output = gr.Markdown()
                
                view_apps_btn.click(
                    get_applications,
                    outputs=applications_output
                )
            
            # Help Tab
            with gr.Tab("Help"):
                gr.Markdown("""
## How to Use Smart Hire AI

### 1. **Authentication**
- Sign up with your email and password
- Or login if you already have an account

### 2. **Profile**
- Create your profile with your information
- Add your skills and experience
- This helps us match you with better jobs

### 3. **Jobs**
- Upload your resume (in the API)
- Get personalized job recommendations
- View jobs that match your profile

### 4. **Applications**
- Apply for jobs you're interested in
- Track all your applications
- See application status

### Tips
- Keep your profile updated
- Upload a detailed resume for better matches
- Check recommendations regularly for new opportunities

### Support
- For issues, check the API documentation at http://localhost:8000/docs
- Contact support if you need help
""")
    
    return interface


if __name__ == "__main__":
    interface = create_ui()
    interface.launch(server_name="0.0.0.0", server_port=7860, share=False)
