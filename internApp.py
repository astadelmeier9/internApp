import streamlit as st
import pandas as pd
from datetime import datetime
import json
import plotly.graph_objects as go
import plotly.express as px

# Page configuration
st.set_page_config(
    page_title="Internship Tracker",
    page_icon="💼",
    layout="wide"
)

# Initialize session state for data persistence
if 'applications' not in st.session_state:
    st.session_state.applications = []

# Helper functions
def add_application(company, role, status, date_applied, networking_notes, interview_stage, async_test):
    application = {
        'id': len(st.session_state.applications),
        'company': company,
        'role': role,
        'status': status,
        'date_applied': date_applied.strftime('%Y-%m-%d'),
        'networking_notes': networking_notes,
        'interview_stage': interview_stage,
        'async_test': async_test,
        'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M')
    }
    st.session_state.applications.append(application)

def update_application(app_id, company, role, status, date_applied, networking_notes, interview_stage, async_test):
    for app in st.session_state.applications:
        if app['id'] == app_id:
            app['company'] = company
            app['role'] = role
            app['status'] = status
            app['date_applied'] = date_applied.strftime('%Y-%m-%d')
            app['networking_notes'] = networking_notes
            app['interview_stage'] = interview_stage
            app['async_test'] = async_test
            app['last_updated'] = datetime.now().strftime('%Y-%m-%d %H:%M')
            break

def delete_application(app_id):
    st.session_state.applications = [app for app in st.session_state.applications if app['id'] != app_id]

def export_data():
    return json.dumps(st.session_state.applications, indent=2)

def import_data(json_string):
    try:
        st.session_state.applications = json.loads(json_string)
        return True
    except:
        return False

def calculate_stats():
    """Calculate various statistics from applications"""
    total = len(st.session_state.applications)
    if total == 0:
        return None
    
    offers = len([app for app in st.session_state.applications if app['status'] == 'Offer'])
    rejections = len([app for app in st.session_state.applications if app['status'] == 'Rejected'])
    active = len([app for app in st.session_state.applications 
                  if app['status'] not in ['Rejected', 'Withdrawn', 'Offer']])
    withdrawn = len([app for app in st.session_state.applications if app['status'] == 'Withdrawn'])
    
    # Interview counts
    interviews = len([app for app in st.session_state.applications 
                     if app['interview_stage'] not in ['Not Started', 'Completed']])
    
    # Async tests
    async_pending = len([app for app in st.session_state.applications 
                        if app['async_test'] in ['Pending', 'In Progress']])
    async_completed = len([app for app in st.session_state.applications 
                          if app['async_test'] in ['Submitted', 'Completed']])
    
    # Networking
    with_networking = len([app for app in st.session_state.applications 
                          if app['networking_notes'].strip()])
    
    # Acceptance rate (offers / (offers + rejections))
    concluded = offers + rejections
    acceptance_rate = (offers / concluded * 100) if concluded > 0 else 0
    
    # Interview conversion rate (interviews / total)
    interview_rate = (interviews / total * 100) if total > 0 else 0
    
    return {
        'total': total,
        'offers': offers,
        'rejections': rejections,
        'active': active,
        'withdrawn': withdrawn,
        'interviews': interviews,
        'async_pending': async_pending,
        'async_completed': async_completed,
        'with_networking': with_networking,
        'acceptance_rate': acceptance_rate,
        'interview_rate': interview_rate,
        'concluded': concluded
    }

# Title and description
st.title("💼 Internship Application Tracker")
st.markdown("Track your internship applications, networking efforts, and interview progress all in one place!")

# Sidebar for adding new applications
with st.sidebar:
    st.header("➕ Add New Application")
    
    with st.form("add_application_form"):
        company = st.text_input("Company Name *", placeholder="e.g., Google")
        role = st.text_input("Role/Position *", placeholder="e.g., Software Engineering Intern")
        status = st.selectbox(
            "Application Status *",
            ["Applied", "Under Review", "Phone Screen", "Technical Interview", 
             "Final Round", "Offer", "Rejected", "Withdrawn"]
        )
        date_applied = st.date_input("Date Applied", value=datetime.now())
        
        st.markdown("---")
        networking_notes = st.text_area(
            "Networking Efforts",
            placeholder="e.g., Connected with John Doe on LinkedIn, Coffee chat with recruiter..."
        )
        
        interview_stage = st.selectbox(
            "Interview Stage",
            ["Not Started", "Recruiter Screen", "Technical Phone Screen", 
             "Onsite/Virtual Onsite", "Final Round", "Completed"]
        )
        
        async_test = st.selectbox(
            "Async Assessment Status",
            ["Not Required", "Pending", "In Progress", "Submitted", "Completed"]
        )
        
        submit_button = st.form_submit_button("Add Application", use_container_width=True)
        
        if submit_button:
            if company and role:
                add_application(company, role, status, date_applied, networking_notes, 
                              interview_stage, async_test)
                st.success(f"✅ Added {role} at {company}!")
                st.rerun()
            else:
                st.error("Please fill in Company and Role fields!")

# Main content area
tab1, tab2, tab3, tab4, tab5 = st.tabs(["📊 Dashboard", "📈 Analytics", "📝 All Applications", "✏️ Edit/Delete", "💾 Import/Export"])

with tab1:
    if st.session_state.applications:
        stats = calculate_stats()
        
        # Top metrics row
        col1, col2, col3, col4, col5 = st.columns(5)
        
        col1.metric("Total Applications", stats['total'])
        col2.metric("Active", stats['active'], help="Applications still in progress")
        col3.metric("Offers 🎉", stats['offers'])
        col4.metric("Rejections", stats['rejections'])
        col5.metric("Withdrawn", stats['withdrawn'])
        
        st.markdown("---")
        
        # Second metrics row
        col1, col2, col3, col4 = st.columns(4)
        
        col1.metric("Acceptance Rate", f"{stats['acceptance_rate']:.1f}%", 
                   help="Offers / (Offers + Rejections)")
        col2.metric("In Interview", stats['interviews'], 
                   help="Applications currently in interview stages")
        col3.metric("With Networking", stats['with_networking'],
                   help="Applications with networking notes")
        col4.metric("Async Tests Pending", stats['async_pending'])
        
        st.markdown("---")
        
        # Visual charts
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Application Status Distribution")
            status_counts = {}
            for app in st.session_state.applications:
                status = app['status']
                status_counts[status] = status_counts.get(status, 0) + 1
            
            # Create pie chart
            fig = go.Figure(data=[go.Pie(
                labels=list(status_counts.keys()),
                values=list(status_counts.values()),
                hole=.3,
                marker_colors=px.colors.qualitative.Set3
            )])
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("Interview Progress")
            interview_counts = {}
            for app in st.session_state.applications:
                stage = app['interview_stage']
                interview_counts[stage] = interview_counts.get(stage, 0) + 1
            
            # Create bar chart
            fig = go.Figure(data=[go.Bar(
                x=list(interview_counts.keys()),
                y=list(interview_counts.values()),
                marker_color='lightblue'
            )])
            fig.update_layout(
                height=400,
                xaxis_title="Interview Stage",
                yaxis_title="Count",
                showlegend=False
            )
            st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        
        # Recent applications
        st.subheader("Recent Applications")
        recent_apps = sorted(st.session_state.applications, 
                           key=lambda x: x['date_applied'], reverse=True)[:5]
        
        for app in recent_apps:
            with st.expander(f"🏢 {app['company']} - {app['role']}"):
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"**Status:** {app['status']}")
                    st.write(f"**Applied:** {app['date_applied']}")
                    st.write(f"**Interview Stage:** {app['interview_stage']}")
                with col2:
                    st.write(f"**Async Test:** {app['async_test']}")
                    if app['networking_notes']:
                        st.write(f"**Networking:** {app['networking_notes'][:100]}...")
    else:
        st.info("👋 No applications yet! Add your first application using the sidebar.")

with tab2:
    st.header("📈 Advanced Analytics")
    
    if st.session_state.applications:
        stats = calculate_stats()
        
        # Key Performance Indicators
        st.subheader("Key Performance Indicators")
        
        col1, col2, col3 = st.columns(3)
        
        # Acceptance Rate Gauge
        with col1:
            fig = go.Figure(go.Indicator(
                mode="gauge+number+delta",
                value=stats['acceptance_rate'],
                domain={'x': [0, 1], 'y': [0, 1]},
                title={'text': "Acceptance Rate"},
                delta={'reference': 10, 'suffix': '%'},
                gauge={
                    'axis': {'range': [None, 100]},
                    'bar': {'color': "darkgreen"},
                    'steps': [
                        {'range': [0, 25], 'color': "lightgray"},
                        {'range': [25, 50], 'color': "gray"},
                        {'range': [50, 100], 'color': "lightgreen"}
                    ],
                    'threshold': {
                        'line': {'color': "red", 'width': 4},
                        'thickness': 0.75,
                        'value': 90
                    }
                }
            ))
            fig.update_layout(height=300)
            st.plotly_chart(fig, use_container_width=True)
            st.caption(f"Based on {stats['concluded']} concluded applications")
        
        # Interview Rate Gauge
        with col2:
            fig = go.Figure(go.Indicator(
                mode="gauge+number",
                value=stats['interview_rate'],
                domain={'x': [0, 1], 'y': [0, 1]},
                title={'text': "Interview Rate"},
                gauge={
                    'axis': {'range': [None, 100]},
                    'bar': {'color': "darkblue"},
                    'steps': [
                        {'range': [0, 20], 'color': "lightgray"},
                        {'range': [20, 50], 'color': "gray"},
                        {'range': [50, 100], 'color': "lightblue"}
                    ]
                }
            ))
            fig.update_layout(height=300)
            st.plotly_chart(fig, use_container_width=True)
            st.caption(f"{stats['interviews']} out of {stats['total']} applications")
        
        # Networking Impact
        with col3:
            networking_pct = (stats['with_networking'] / stats['total'] * 100) if stats['total'] > 0 else 0
            fig = go.Figure(go.Indicator(
                mode="gauge+number",
                value=networking_pct,
                domain={'x': [0, 1], 'y': [0, 1]},
                title={'text': "Networking Coverage"},
                gauge={
                    'axis': {'range': [None, 100]},
                    'bar': {'color': "darkorange"},
                    'steps': [
                        {'range': [0, 30], 'color': "lightgray"},
                        {'range': [30, 70], 'color': "gray"},
                        {'range': [70, 100], 'color': "lightyellow"}
                    ]
                }
            ))
            fig.update_layout(height=300)
            st.plotly_chart(fig, use_container_width=True)
            st.caption(f"{stats['with_networking']} applications with networking notes")
        
        st.markdown("---")
        
        # Timeline Analysis
        st.subheader("Application Timeline")
        
        # Convert to DataFrame for timeline
        df = pd.DataFrame(st.session_state.applications)
        df['date_applied'] = pd.to_datetime(df['date_applied'])
        df_sorted = df.sort_values('date_applied')
        
        # Count applications over time
        timeline_df = df_sorted.groupby('date_applied').size().reset_index(name='count')
        timeline_df['cumulative'] = timeline_df['count'].cumsum()
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=timeline_df['date_applied'],
            y=timeline_df['cumulative'],
            mode='lines+markers',
            name='Cumulative Applications',
            line=dict(color='royalblue', width=3),
            fill='tozeroy'
        ))
        
        fig.update_layout(
            title="Cumulative Applications Over Time",
            xaxis_title="Date",
            yaxis_title="Total Applications",
            height=400,
            hovermode='x unified'
        )
        st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        
        # Company Analysis
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Async Test Status")
            async_counts = {}
            for app in st.session_state.applications:
                async_status = app['async_test']
                async_counts[async_status] = async_counts.get(async_status, 0) + 1
            
            fig = go.Figure(data=[go.Bar(
                x=list(async_counts.keys()),
                y=list(async_counts.values()),
                marker_color='lightcoral',
                text=list(async_counts.values()),
                textposition='auto',
            )])
            fig.update_layout(
                height=350,
                xaxis_title="Status",
                yaxis_title="Count",
                showlegend=False
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("Success Funnel")
            
            funnel_data = {
                'Stage': ['Applied', 'Interviews', 'Offers'],
                'Count': [
                    stats['total'],
                    stats['interviews'],
                    stats['offers']
                ]
            }
            
            fig = go.Figure(go.Funnel(
                y=funnel_data['Stage'],
                x=funnel_data['Count'],
                textinfo="value+percent initial",
                marker={"color": ["lightblue", "lightgreen", "gold"]}
            ))
            fig.update_layout(height=350)
            st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        
        # Detailed Breakdown Table
        st.subheader("Detailed Statistics")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("**Application Status**")
            status_breakdown = df['status'].value_counts().reset_index()
            status_breakdown.columns = ['Status', 'Count']
            st.dataframe(status_breakdown, hide_index=True, use_container_width=True)
        
        with col2:
            st.markdown("**Interview Stages**")
            interview_breakdown = df['interview_stage'].value_counts().reset_index()
            interview_breakdown.columns = ['Stage', 'Count']
            st.dataframe(interview_breakdown, hide_index=True, use_container_width=True)
        
        with col3:
            st.markdown("**Top Companies**")
            company_breakdown = df['company'].value_counts().head(10).reset_index()
            company_breakdown.columns = ['Company', 'Applications']
            st.dataframe(company_breakdown, hide_index=True, use_container_width=True)
        
    else:
        st.info("📊 Add some applications to see analytics!")

with tab3:
    if st.session_state.applications:
        st.subheader(f"All Applications ({len(st.session_state.applications)})")
        
        # Filter options
        col1, col2, col3 = st.columns(3)
        
        with col1:
            status_filter = st.multiselect(
                "Filter by Status",
                ["Applied", "Under Review", "Phone Screen", "Technical Interview", 
                 "Final Round", "Offer", "Rejected", "Withdrawn"],
                default=[]
            )
        
        with col2:
            interview_filter = st.multiselect(
                "Filter by Interview Stage",
                ["Not Started", "Recruiter Screen", "Technical Phone Screen", 
                 "Onsite/Virtual Onsite", "Final Round", "Completed"],
                default=[]
            )
        
        with col3:
            async_filter = st.multiselect(
                "Filter by Async Test",
                ["Not Required", "Pending", "In Progress", "Submitted", "Completed"],
                default=[]
            )
        
        # Apply filters
        filtered_apps = st.session_state.applications
        if status_filter:
            filtered_apps = [app for app in filtered_apps if app['status'] in status_filter]
        if interview_filter:
            filtered_apps = [app for app in filtered_apps if app['interview_stage'] in interview_filter]
        if async_filter:
            filtered_apps = [app for app in filtered_apps if app['async_test'] in async_filter]
        
        # Display applications
        if filtered_apps:
            for app in sorted(filtered_apps, key=lambda x: x['date_applied'], reverse=True):
                with st.expander(f"🏢 {app['company']} - {app['role']} | Status: {app['status']}"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.write(f"**Company:** {app['company']}")
                        st.write(f"**Role:** {app['role']}")
                        st.write(f"**Status:** {app['status']}")
                        st.write(f"**Date Applied:** {app['date_applied']}")
                    
                    with col2:
                        st.write(f"**Interview Stage:** {app['interview_stage']}")
                        st.write(f"**Async Test Status:** {app['async_test']}")
                        st.write(f"**Last Updated:** {app['last_updated']}")
                    
                    if app['networking_notes']:
                        st.markdown("**Networking Notes:**")
                        st.write(app['networking_notes'])
        else:
            st.info("No applications match your filters.")
    else:
        st.info("No applications to display. Add one using the sidebar!")

with tab4:
    if st.session_state.applications:
        st.subheader("Edit or Delete Applications")
        
        # Select application to edit
        app_options = {f"{app['company']} - {app['role']}": app['id'] 
                      for app in st.session_state.applications}
        
        selected_app_name = st.selectbox("Select Application", list(app_options.keys()))
        selected_app_id = app_options[selected_app_name]
        
        # Find the selected application
        selected_app = next(app for app in st.session_state.applications 
                          if app['id'] == selected_app_id)
        
        with st.form("edit_application_form"):
            st.markdown("### Edit Application Details")
            
            company = st.text_input("Company Name", value=selected_app['company'])
            role = st.text_input("Role/Position", value=selected_app['role'])
            status = st.selectbox(
                "Application Status",
                ["Applied", "Under Review", "Phone Screen", "Technical Interview", 
                 "Final Round", "Offer", "Rejected", "Withdrawn"],
                index=["Applied", "Under Review", "Phone Screen", "Technical Interview", 
                       "Final Round", "Offer", "Rejected", "Withdrawn"].index(selected_app['status'])
            )
            date_applied = st.date_input(
                "Date Applied",
                value=datetime.strptime(selected_app['date_applied'], '%Y-%m-%d')
            )
            
            networking_notes = st.text_area(
                "Networking Efforts",
                value=selected_app['networking_notes']
            )
            
            interview_stage = st.selectbox(
                "Interview Stage",
                ["Not Started", "Recruiter Screen", "Technical Phone Screen", 
                 "Onsite/Virtual Onsite", "Final Round", "Completed"],
                index=["Not Started", "Recruiter Screen", "Technical Phone Screen", 
                       "Onsite/Virtual Onsite", "Final Round", "Completed"].index(selected_app['interview_stage'])
            )
            
            async_test = st.selectbox(
                "Async Assessment Status",
                ["Not Required", "Pending", "In Progress", "Submitted", "Completed"],
                index=["Not Required", "Pending", "In Progress", "Submitted", "Completed"].index(selected_app['async_test'])
            )
            
            col1, col2 = st.columns(2)
            with col1:
                update_button = st.form_submit_button("Update Application", use_container_width=True)
            with col2:
                delete_button = st.form_submit_button("Delete Application", use_container_width=True, type="secondary")
            
            if update_button:
                update_application(selected_app_id, company, role, status, date_applied,
                                 networking_notes, interview_stage, async_test)
                st.success("✅ Application updated successfully!")
                st.rerun()
            
            if delete_button:
                delete_application(selected_app_id)
                st.success("🗑️ Application deleted successfully!")
                st.rerun()
    else:
        st.info("No applications to edit or delete.")

with tab5:
    st.subheader("Import/Export Data")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 📤 Export Data")
        st.write("Download your application data as JSON")
        
        if st.session_state.applications:
            json_data = export_data()
            st.download_button(
                label="Download JSON",
                data=json_data,
                file_name=f"internship_tracker_{datetime.now().strftime('%Y%m%d')}.json",
                mime="application/json",
                use_container_width=True
            )
        else:
            st.info("No data to export yet.")
    
    with col2:
        st.markdown("### 📥 Import Data")
        st.write("Upload a previously exported JSON file")
        
        uploaded_file = st.file_uploader("Choose a JSON file", type=['json'])
        
        if uploaded_file is not None:
            json_string = uploaded_file.read().decode('utf-8')
            if st.button("Import Data", use_container_width=True):
                if import_data(json_string):
                    st.success("✅ Data imported successfully!")
                    st.rerun()
                else:
                    st.error("❌ Failed to import data. Please check the file format.")

# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: gray;'>
    💼 Internship Application Tracker | Built with Streamlit | Good luck with your applications! 🚀
    </div>
    """,
    unsafe_allow_html=True
)
