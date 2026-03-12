# SEO Content Generator - Streamlit UI

A user-friendly web interface for the SEO Content Generation Service.

## Features

- **Generate Content**: Easy form to create SEO-optimized articles
- **Real-time Status**: Live updates on content generation progress
- **Job History**: View all previous content generation jobs
- **Service Stats**: Monitor service health and performance
- **Content Preview**: View and download generated articles

## Quick Start

### 1. Start the SEO Content Service
```bash
cd project-template
docker-compose up ai-platform-seo-content
```

### 2. Install Streamlit Dependencies
```bash
cd streamlit-ui
pip install -r requirements.txt
```

### 3. Run the UI
```bash
streamlit run app.py
```

### 4. Open in Browser
The UI will open automatically at: http://localhost:8501

## Usage

### Generate New Content
1. Go to "Generate Content" page
2. Enter your topic (e.g., "best productivity tools for remote teams")
3. Set target word count (500-5000 words)
4. Click "Generate Content"
5. Watch real-time progress and get results

### View Job History
- See all previous content generation jobs
- Filter by status and view details
- Access full generated content

### Monitor Service
- Check service health and statistics
- View success rates and performance metrics
- See popular topics and trends

## Screenshots

The UI provides:
- Clean, intuitive interface
- Real-time progress tracking
- Quality metrics display
- Content preview and download
- Job management dashboard

## Requirements

- Python 3.8+
- Streamlit 1.28+
- SEO Content Service running on localhost:8113

## Troubleshooting

**Service Not Running Error:**
- Make sure the SEO Content Service is running: `docker-compose up ai-platform-seo-content`
- Check that port 8113 is accessible

**Connection Issues:**
- Verify the service is healthy at: http://localhost:8113/health
- Check Docker containers are running: `docker ps`