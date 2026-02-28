import streamlit as st
import pandas as pd
import numpy as np
import ast

# Load the dataset
@st.cache_data
def load_data():
    df = pd.read_csv('dataset.csv')
    # Convert string representation of skill levels to dictionary
    df['Skill Levels'] = df['Skill Levels'].apply(ast.literal_eval)
    return df

df = load_data()

# Define interest-skill mapping (should ideally be loaded from a separate config or generated dynamically)
# For now, using a simplified version based on the dataset generation script
interest_skill_map = {
    "Technology": ["Programming", "Data Analysis", "Cybersecurity", "Cloud Computing", "AI/ML", "Hardware Troubleshooting"],
    "Healthcare": ["Patient Care", "Medical Diagnosis", "Surgery Assistance", "Pharmacology", "Nursing", "Medical Research"],
    "Business": ["Marketing", "Sales", "Financial Planning", "Management", "Business Strategy", "Accounting"],
    "Creative": ["Graphic Design", "Content Writing", "Video Editing", "Photography", "UI/UX Design", "Animation"],
    "Agriculture": ["Crop Management", "Soil Science", "Irrigation Techniques", "Pest Control", "Farm Machinery", "Agri-Business"],
    "Public Service": ["Administration", "Policy Making", "Public Relations", "Law Enforcement", "Social Welfare", "Governance"],
    "Education": ["Teaching", "Curriculum Design", "Educational Psychology", "Student Counseling", "E-learning Tools", "Academic Research"],
    "Legal": ["Legal Research", "Litigation", "Corporate Law", "Contract Drafting", "Mediation", "Intellectual Property"],
    "Defense": ["Physical Fitness", "Strategic Planning", "Weapon Handling", "Navigation", "Leadership", "Crisis Management"],
    "Food": ["Culinary Arts", "Food Safety", "Nutrition", "Baking", "Restaurant Management", "Food Processing"]
}

# Streamlit UI
st.set_page_config(layout="wide")
st.title("Career Recommender System for India")
st.write("Find the most suitable career paths based on your stream, interests, and skills.")

# User Input
st.sidebar.header("Your Profile")

selected_stream = st.sidebar.selectbox(
    "Select your academic stream:",
    ["Any Stream"] + list(df['Stream Eligibility'].unique())
)

selected_interest = st.sidebar.selectbox(
    "Select your primary interest domain:",
    ["Select an Interest"] + list(interest_skill_map.keys())
)

user_skills = {}
if selected_interest != "Select an Interest":
    st.sidebar.subheader(f"Rate your skills for {selected_interest} (1-5):")
    for skill in interest_skill_map[selected_interest]:
        user_skills[skill] = st.sidebar.slider(f"Skill: {skill}", 1, 5, 3)

# Recommendation Logic
if st.sidebar.button("Get Recommendations"):
    if selected_interest == "Select an Interest":
        st.warning("Please select an interest domain to get recommendations.")
    else:
        st.subheader("Top Career Recommendations")

        # Filter by Stream
        filtered_careers = df[df['Stream Eligibility'].apply(lambda x: selected_stream == "Any Stream" or selected_stream in x)]

        # Filter by Interest Domain
        filtered_careers = filtered_careers[filtered_careers['Interest Domain Mapping'] == selected_interest]

        if filtered_careers.empty:
            st.info("No careers found matching your selected stream and interest. Try adjusting your selections.")
        else:
            recommendations = []
            for index, career in filtered_careers.iterrows():
                career_skills_dict = career['Skill Levels']
                
                # Calculate compatibility and skill gap
                compatibility_score = 0
                total_possible_score = 0
                skill_gap_details = {}

                for skill, required_level in career_skills_dict.items():
                    if skill in user_skills:
                        user_level = user_skills[skill]
                        compatibility_score += (user_level / required_level) * 100 # Simple compatibility
                        skill_gap_details[skill] = {"user": user_level, "required": required_level, "gap": required_level - user_level}
                        total_possible_score += 100 # Each skill contributes 100% if matched perfectly
                    else:
                        # If user didn't rate a required skill, assume 0 for compatibility and full gap
                        skill_gap_details[skill] = {"user": 0, "required": required_level, "gap": required_level}

                matching_percentage = (compatibility_score / total_possible_score) if total_possible_score > 0 else 0
                career_readiness_score = matching_percentage # Can be further refined with weighted averages

                recommendations.append({
                    "Career Name": career['Career Name'],
                    "Matching Percentage": matching_percentage,
                    "Career Readiness Score": career_readiness_score,
                    "Required Skills": career['Required Skills'],
                    "Skill Gap Analysis": skill_gap_details,
                    "Career Growth Scope": career['Career Growth Outlook'],
                    "Education Pathway": career['Education Pathway'],
                    "Average Salary Range in India": career['Average Salary Range in India'],
                    "Work Type": career['Work Type'],
                    "Location Availability": career['Location Availability']
                })
            
            # Sort by Matching Percentage and Career Readiness Score
            recommendations_df = pd.DataFrame(recommendations)
            recommendations_df = recommendations_df.sort_values(by=['Matching Percentage', 'Career Readiness Score'], ascending=[False, False])
            
            # Display top 5-10 recommendations
            top_n = min(10, len(recommendations_df))
            for i, rec in recommendations_df.head(top_n).iterrows():
                st.markdown(f"### {rec['Career Name']}")
                st.progress(rec['Matching Percentage'] / 100, text=f"Matching: {rec['Matching Percentage']:.2f}%")
                st.write(f"**Career Growth Scope:** {rec['Career Growth Scope']}")
                st.write(f"**Education Pathway:** {rec['Education Pathway']}")
                st.write(f"**Average Salary Range:** {rec['Average Salary Range in India']}")
                st.write(f"**Work Type:** {rec['Work Type']}")
                st.write(f"**Location Availability:** {rec['Location Availability']}")
                
                st.write("**Required Skills:**")
                required_skills_list = rec['Required Skills'].split(', ')
                for skill in required_skills_list:
                    if skill in rec['Skill Gap Analysis']:
                        gap_info = rec['Skill Gap Analysis'][skill]
                        st.write(f"- {skill}: User Level: {gap_info['user']}, Required Level: {gap_info['required']}, Gap: {gap_info['gap']}")
                    else:
                        st.write(f"- {skill}: (User did not rate this skill)")
                st.markdown("---)
