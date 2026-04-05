import streamlit as st
import tempfile
import os
from datetime import datetime
from extractor import extract_resume
from database import init_db, save_resume, get_all_resumes, get_resume_by_id

# Initialize database
init_db()

# Page config
st.set_page_config(
    page_title="Resume Skills Extractor",
    page_icon="📄",
    layout="wide"
)

# Custom CSS for styling
st.markdown("""
    <style>
        .stApp {
            max-width: 1400px;
            margin: 0 auto;
        }
        .skill-pill {
            display: inline-block;
            padding: 4px 12px;
            margin: 4px;
            border-radius: 16px;
            font-size: 14px;
            font-weight: 500;
        }
        /* Category colors: tool=blue, method=purple, soft skill=green, domain knowledge=orange */
        .skill-tool { background-color: #e3f2fd; color: #1565c0; }
        .skill-method { background-color: #f3e5f5; color: #7b1fa2; }
        .skill-soft { background-color: #e8f5e9; color: #2e7d32; }
        .skill-domain { background-color: #fff3e0; color: #e65100; }
        .skill-default { background-color: #eceff1; color: #37474f; }
    </style>
""", unsafe_allow_html=True)

st.title("📄 Resume Skills Extractor")

# File uploader section
uploaded_file = st.file_uploader("Upload a PDF resume", type=['pdf'])

# Initialize session state for tracking processed files
if 'processed_files' not in st.session_state:
    st.session_state.processed_files = set()

if uploaded_file is not None:
    # Check if this file has already been processed
    file_key = f"{uploaded_file.name}_{uploaded_file.size}"
    
    if file_key not in st.session_state.processed_files:
        # Save uploaded file to temp path
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
            tmp_file.write(uploaded_file.read())
            tmp_path = tmp_file.name
        
        try:
            with st.spinner("Extracting resume data..."):
                # Extract data using extractor.py
                extracted_data = extract_resume(tmp_path)
                
                # Save to database
                resume_id = save_resume(extracted_data, uploaded_file.name)
                
                # Mark file as processed
                st.session_state.processed_files.add(file_key)
                
                # Clean up temp file
                os.unlink(tmp_path)
            
            # Show success message
            st.success("Resume extracted successfully!")
            
            # Rerun to display the new resume
            st.rerun()
            
        except Exception as e:
            # Clean up temp file on error
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
            # Mark as processed even on error to prevent retry loop
            st.session_state.processed_files.add(file_key)
            st.error(f"Error extracting resume: {str(e)}")

st.markdown("---")

# Main content area with two columns
col_left, col_right = st.columns([3, 1])

# Left column - Current resume display
with col_left:
    st.subheader("Current Resume")
    
    # Check if a specific resume is selected via query params
    if 'selected_resume_id' in st.query_params:
        resume_id = st.query_params['selected_resume_id']
        current_resume = get_resume_by_id(resume_id)
    else:
        # Get the most recent resume as default
        all_resumes = get_all_resumes()
        if all_resumes:
            current_resume = get_resume_by_id(all_resumes[0]['id'])
        else:
            current_resume = None
    
    if current_resume:
        # Name as large heading
        st.subheader(current_resume['name'])
        
        # Email and phone as muted text
        contact_info = []
        if current_resume.get('email'):
            contact_info.append(f"📧 {current_resume['email']}")
        if current_resume.get('phone'):
            contact_info.append(f"📱 {current_resume['phone']}")
        if contact_info:
            st.markdown(f'<p style="color: #666;">{" | ".join(contact_info)}</p>', unsafe_allow_html=True)
        
        st.markdown('<br>', unsafe_allow_html=True)
        
        # Skills grouped by category with 1:4 layout
        if current_resume.get('skills'):
            st.markdown("### Skills")
            
            # Group skills by category
            tools = []
            domain = []
            methods = []
            soft_skills = []
            other = []
            
            for skill in current_resume['skills']:
                # Handle backward compatibility
                if isinstance(skill, dict):
                    skill_name = skill.get('name', '')
                    category = skill.get('category', '').lower()
                else:
                    skill_name = skill
                    category = ''
                
                if category == 'tool':
                    tools.append(skill_name)
                elif category == 'domain knowledge':
                    domain.append(skill_name)
                elif category == 'method':
                    methods.append(skill_name)
                elif category == 'soft skill':
                    soft_skills.append(skill_name)
                else:
                    other.append(skill_name)
            
            # Define category sections in order: Tools, Domain, Methods, Soft Skills
            categories = [
                ('Tools', tools, 'skill-tool'),
                ('Domain', domain, 'skill-domain'),
                ('Methods', methods, 'skill-method'),
                ('Soft Skills', soft_skills, 'skill-soft')
            ]
            
            for cat_name, cat_skills, color_class in categories:
                if cat_skills:
                    cat_col1, cat_col2 = st.columns([1, 6])
                    with cat_col1:
                        st.markdown(f"**{cat_name}**")
                    with cat_col2:
                        skills_html = ""
                        for skill_name in cat_skills:
                            skills_html += f'<span class="skill-pill {color_class}">{skill_name}</span>'
                        st.markdown(skills_html, unsafe_allow_html=True)
            
            # Handle uncategorized skills (backward compatibility)
            if other:
                cat_col1, cat_col2 = st.columns([1, 6])
                with cat_col1:
                    st.markdown("**Other**")
                with cat_col2:
                    skills_html = ""
                    for skill_name in other:
                        skills_html += f'<span class="skill-pill skill-default">{skill_name}</span>'
                    st.markdown(skills_html, unsafe_allow_html=True)
            
            st.markdown("<br>", unsafe_allow_html=True)
        
        st.markdown('<br>', unsafe_allow_html=True)
        
        # Experience as clean list with description
        if current_resume.get('experience'):
            st.markdown("### Experience")
            for exp in current_resume['experience']:
                st.markdown(f"**{exp.get('title', 'N/A')}**")
                st.markdown(f"<span style='color: #666;'>{exp.get('company', 'N/A')} | {exp.get('duration', 'N/A')}</span>", unsafe_allow_html=True)
                # Display description if available
                if exp.get('description'):
                    st.markdown(f"<span style='color: #888; font-size: 14px;'>{exp.get('description')}</span>", unsafe_allow_html=True)
                st.markdown("")
        
        st.markdown('<br>', unsafe_allow_html=True)
        
        # Education as clean list
        if current_resume.get('education'):
            st.markdown("### Education")
            for edu in current_resume['education']:
                st.markdown(f"**{edu.get('degree', 'N/A')}**")
                st.markdown(f"<span style='color: #666;'>{edu.get('school', 'N/A')} | {edu.get('year', 'N/A')}</span>", unsafe_allow_html=True)
                st.markdown("")
    else:
        st.info("No resume uploaded yet. Upload a PDF to get started.")

# Right column - Previous resumes list
with col_right:
    st.subheader("Previous Resumes")
    
    # Search input for filtering by skill
    search_query = st.text_input("Search by skill", placeholder="Type a skill...")
    
    # Get all resumes
    all_resumes = get_all_resumes()
    
    # Filter by skill if search query is provided
    if search_query:
        filtered_resumes = []
        search_lower = search_query.lower()
        for resume in all_resumes:
            # Handle both old (string) and new (dict) skill formats in search
            skill_names = []
            for skill in resume['skills']:
                if isinstance(skill, dict):
                    skill_names.append(skill.get('name', '').lower())
                else:
                    skill_names.append(skill.lower())
            if any(search_lower in name for name in skill_names):
                filtered_resumes.append(resume)
        resumes_to_show = filtered_resumes
    else:
        resumes_to_show = all_resumes
    
    # Display resumes as clickable buttons
    for resume in resumes_to_show:
        # Format created_at timestamp
        try:
            created_dt = datetime.strptime(resume['created_at'], '%Y-%m-%d %H:%M:%S')
            formatted_date = created_dt.strftime('%Y-%m-%d %H:%M')
        except:
            formatted_date = resume['created_at']
        
        # Show top 3 skills as tags (handle both old and new formats)
        skill_tags = resume['skills'][:3]
        skill_names = []
        for skill in skill_tags:
            if isinstance(skill, dict):
                skill_names.append(skill.get('name', ''))
            else:
                skill_names.append(skill)
        skills_display = ", ".join(skill_names) if skill_names else "No skills"
        if len(resume['skills']) > 3:
            skills_display += f" +{len(resume['skills']) - 3}"
        
        # Create clickable button
        if st.button(
            f"**{resume['name']}**\n\n{skills_display}\n\n📅 {formatted_date}",
            key=f"resume_{resume['id']}",
            use_container_width=True
        ):
            st.query_params['selected_resume_id'] = resume['id']
            st.rerun()
