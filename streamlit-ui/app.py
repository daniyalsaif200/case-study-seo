import streamlit as st
import requests
import json
import time
from datetime import datetime
import pandas as pd

API_BASE_URL = "http://localhost:8113"

st.set_page_config(page_title="SEO Content Generator", page_icon="📝", layout="wide")


def check_service_health():
    """Check if the SEO content service is running"""
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=5)
        return response.status_code == 200
    except:
        return False


def create_content_job(topic, word_count, language):
    """Create a new content generation job"""
    try:
        response = requests.post(
            f"{API_BASE_URL}/content/generate",
            json={
                "topic": topic,
                "target_word_count": word_count,
                "language": language,
            },
            timeout=30,
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Error creating job: {str(e)}")
        return None


def get_job_status(job_id):
    """Get job status and results"""
    try:
        response = requests.get(f"{API_BASE_URL}/content/jobs/{job_id}")
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Error getting job status: {str(e)}")
        return None


def get_job_analytics(job_id):
    """Get job analytics"""
    try:
        response = requests.get(f"{API_BASE_URL}/content/jobs/{job_id}/analytics")
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return None


def get_service_stats():
    """Get service statistics"""
    try:
        response = requests.get(f"{API_BASE_URL}/content/stats")
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return None


def list_jobs():
    """List all jobs"""
    try:
        response = requests.get(f"{API_BASE_URL}/content/jobs?page_size=50")
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return None


# Main UI
st.title("🚀 SEO Content Generator")
st.markdown(
    "Generate high-quality, SEO-optimized articles with AI-powered competitive analysis"
)

# Check service health
if not check_service_health():
    st.error("⚠️ SEO Content Service is not running!")
    st.markdown("""
    **To start the service:**
    ```bash
    cd project-template
    docker-compose up ai-platform-seo-content
    ```
    """)
    st.stop()

st.success("✅ SEO Content Service is running!")

# Sidebar for navigation
st.sidebar.title("Navigation")
page = st.sidebar.selectbox(
    "Choose a page", ["Generate Content", "Job History", "Service Stats"]
)

if page == "Generate Content":
    st.header("📝 Generate New Content")

    # Input form
    with st.form("content_form"):
        col1, col2 = st.columns(2)

        with col1:
            topic = st.text_input(
                "Topic/Keyword",
                placeholder="e.g., best productivity tools for remote teams",
                help="Enter the main topic or keyword for your article",
            )

        with col2:
            word_count = st.number_input(
                "Target Word Count",
                min_value=500,
                max_value=5000,
                value=1500,
                step=100,
                help="Desired length of the article",
            )

        language = st.selectbox("Language", ["en", "es", "fr", "de"], index=0)

        submitted = st.form_submit_button("🚀 Generate Content", type="primary")

    if submitted and topic:
        with st.spinner("Creating content generation job..."):
            job = create_content_job(topic, word_count, language)

        if job:
            st.success(f"✅ Job created with ID: {job['id']}")
            st.session_state.current_job_id = job["id"]

            # Auto-refresh job status
            status_placeholder = st.empty()
            progress_bar = st.progress(0)

            max_wait_time = 300  # 5 minutes
            check_interval = 3  # 3 seconds
            elapsed_time = 0

            while elapsed_time < max_wait_time:
                job_status = get_job_status(job["id"])

                if job_status:
                    status = job_status.get("status", "unknown")

                    with status_placeholder.container():
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric("Status", status.title())
                        with col2:
                            st.metric("Job ID", job["id"])
                        with col3:
                            st.metric("Elapsed Time", f"{elapsed_time}s")

                    if status == "completed":
                        st.success("🎉 Content generation completed!")
                        progress_bar.progress(100)

                        # Display results
                        st.header("📊 Generated Content")

                        # Basic info
                        col1, col2 = st.columns(2)
                        with col1:
                            st.subheader("Title")
                            st.write(job_status.get("title", "N/A"))

                        with col2:
                            st.subheader("Meta Description")
                            st.write(job_status.get("meta_description", "N/A"))

                        # Quality metrics
                        if job_status.get("quality_metrics"):
                            metrics = job_status["quality_metrics"]
                            st.subheader("📈 Quality Metrics")

                            col1, col2, col3, col4 = st.columns(4)
                            with col1:
                                st.metric(
                                    "Quality Score",
                                    f"{metrics.get('quality_score', 0)}/100",
                                )
                            with col2:
                                st.metric(
                                    "SEO Score", f"{metrics.get('seo_score', 0)}/100"
                                )
                            with col3:
                                st.metric(
                                    "Readability",
                                    f"{metrics.get('readability_score', 0)}/100",
                                )
                            with col4:
                                st.metric("Word Count", metrics.get("word_count", 0))

                        # Content
                        if job_status.get("content"):
                            st.subheader("📄 Generated Article")
                            st.markdown(job_status["content"])

                            # Download button
                            st.download_button(
                                label="📥 Download Article",
                                data=job_status["content"],
                                file_name=f"article_{job['id']}.md",
                                mime="text/markdown",
                            )

                        # Linking suggestions
                        col1, col2 = st.columns(2)

                        with col1:
                            if job_status.get("internal_links"):
                                st.subheader("🔗 Internal Link Suggestions")
                                for link in job_status["internal_links"]:
                                    st.write(
                                        f"• **{link.get('anchor_text', 'N/A')}** → {link.get('target_page', 'N/A')}"
                                    )

                        with col2:
                            if job_status.get("external_links"):
                                st.subheader("🌐 External Link Suggestions")
                                for link in job_status["external_links"]:
                                    st.write(
                                        f"• **{link.get('anchor_text', 'N/A')}** → {link.get('domain', 'N/A')}"
                                    )

                        break

                    elif status == "failed":
                        st.error(
                            f"❌ Job failed: {job_status.get('error_message', 'Unknown error')}"
                        )
                        progress_bar.progress(0)
                        break

                    elif status == "running":
                        progress = min(50 + (elapsed_time / max_wait_time) * 50, 90)
                        progress_bar.progress(int(progress))

                    else:  # pending
                        progress = min((elapsed_time / max_wait_time) * 30, 30)
                        progress_bar.progress(int(progress))

                time.sleep(check_interval)
                elapsed_time += check_interval

            if elapsed_time >= max_wait_time:
                st.warning(
                    "⏰ Job is taking longer than expected. Check the Job History page for updates."
                )

elif page == "Job History":
    st.header("📋 Job History")

    # Get jobs list
    jobs_data = list_jobs()

    if jobs_data and jobs_data.get("jobs"):
        jobs = jobs_data["jobs"]

        # Create DataFrame for display
        job_list = []
        for job in jobs:
            job_list.append(
                {
                    "ID": job["id"],
                    "Topic": job["topic"][:50] + "..."
                    if len(job["topic"]) > 50
                    else job["topic"],
                    "Status": job["status"].title(),
                    "Word Count": job["target_word_count"],
                    "Created": job.get("created_at", "N/A")[:19]
                    if job.get("created_at")
                    else "N/A",
                    "Quality Score": f"{job.get('quality_metrics', {}).get('quality_score', 'N/A')}/100"
                    if job.get("quality_metrics")
                    else "N/A",
                }
            )

        df = pd.DataFrame(job_list)
        st.dataframe(df, use_container_width=True)

        # Job details
        st.subheader("Job Details")
        selected_job_id = st.selectbox(
            "Select a job to view details", [job["id"] for job in jobs]
        )

        if selected_job_id:
            job_details = get_job_status(selected_job_id)

            if job_details:
                col1, col2 = st.columns(2)

                with col1:
                    st.write("**Topic:**", job_details["topic"])
                    st.write("**Status:**", job_details["status"].title())
                    st.write("**Language:**", job_details["language"])

                with col2:
                    st.write("**Target Words:**", job_details["target_word_count"])
                    st.write("**Created:**", job_details.get("created_at", "N/A")[:19])
                    if job_details.get("completed_at"):
                        st.write("**Completed:**", job_details["completed_at"][:19])

                if job_details["status"] == "completed" and job_details.get("content"):
                    if st.button("📄 View Full Content"):
                        st.markdown("### Generated Content")
                        st.markdown(job_details["content"])
    else:
        st.info("No jobs found. Generate some content first!")

elif page == "Service Stats":
    st.header("📊 Service Statistics")

    stats = get_service_stats()

    if stats:
        # Overview metrics
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Total Jobs", stats.get("total_jobs", 0))
        with col2:
            st.metric("Success Rate", f"{stats.get('success_rate', 0):.1f}%")
        with col3:
            st.metric(
                "Avg Quality Score", f"{stats.get('average_quality_score', 0):.1f}"
            )
        with col4:
            health_color = "🟢" if stats.get("service_health") == "healthy" else "🟡"
            st.metric(
                "Service Health",
                f"{health_color} {stats.get('service_health', 'unknown').title()}",
            )

        # Job status breakdown
        st.subheader("Job Status Breakdown")
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Completed", stats.get("completed_jobs", 0), delta=None)
        with col2:
            st.metric("Failed", stats.get("failed_jobs", 0), delta=None)
        with col3:
            st.metric("Running", stats.get("running_jobs", 0), delta=None)
        with col4:
            st.metric("Pending", stats.get("pending_jobs", 0), delta=None)

        # Popular topics
        if stats.get("popular_topics"):
            st.subheader("Popular Topics")
            topics_df = pd.DataFrame(
                stats["popular_topics"], columns=["Topic", "Count"]
            )
            st.bar_chart(topics_df.set_index("Topic"))

    else:
        st.error("Unable to fetch service statistics")

# Footer
st.markdown("---")
st.markdown("**SEO Content Generator** - Powered by AI and competitive analysis")
