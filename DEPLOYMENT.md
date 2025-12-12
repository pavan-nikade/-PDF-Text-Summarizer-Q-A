# PDF Summarizer & Q&A Generator - Deployment Guide

## Deployment Options

This guide covers different deployment options for the PDF Summarizer application.

### 1. Local Development

**Simple Setup:**
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Install dependencies
pip install -r requirements.txt

# Run application
streamlit run app.py
```

**With Setup Script:**
```bash
python setup.py  # Verifies and installs everything
streamlit run app.py
```

---

### 2. Docker Deployment

**Build and Run:**
```bash
# Build image
docker build -t pdf-summarizer .

# Run container
docker run -p 8501:8501 pdf-summarizer
```

**Using Docker Compose:**
```bash
# Start services
docker-compose up -d

# Stop services
docker-compose down

# View logs
docker-compose logs -f pdf-summarizer
```

**With GPU Support:**
```bash
# In docker-compose.yml, uncomment GPU section
# Then run:
docker-compose up -d --gpus all
```

---

### 3. Streamlit Cloud Deployment

**Prerequisites:**
- GitHub account
- Streamlit account

**Steps:**

1. **Push to GitHub:**
```bash
git init
git add .
git commit -m "Initial commit"
git push origin main
```

2. **Deploy on Streamlit Cloud:**
   - Visit https://share.streamlit.io
   - Click "New app"
   - Connect your GitHub repository
   - Select branch: `main`
   - Set main file path: `app.py`
   - Click Deploy

3. **Configure Secrets (if needed):**
   - Go to app settings
   - Add environment variables in `.streamlit/secrets.toml`

---

### 4. Hugging Face Spaces

**Setup:**
1. Create Hugging Face account
2. Create new Space
3. Choose Streamlit as template
4. Upload files from your repository

**Deploy:**
```bash
git clone https://huggingface.co/spaces/your-username/pdf-summarizer
cd pdf-summarizer
# Copy files
git push
```

---

### 5. AWS Deployment (EC2)

**Launch EC2 Instance:**
```bash
# Connect to instance
ssh -i your-key.pem ec2-user@your-instance.amazonaws.com

# Install dependencies
sudo yum update -y
sudo yum install python3 python3-pip git -y

# Clone repository
git clone your-repo-url
cd pdf-summarizer

# Install app dependencies
pip install -r requirements.txt

# Run app with nohup (background)
nohup streamlit run app.py --server.port 80 &
```

**Or use Docker:**
```bash
sudo yum install docker -y
sudo service docker start
docker build -t pdf-summarizer .
docker run -p 80:8501 pdf-summarizer
```

---

### 6. Google Cloud Run

**Deployment:**
```bash
# Create project
gcloud config set project PROJECT_ID

# Build and deploy
gcloud run deploy pdf-summarizer \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

**Dockerfile requirements:**
- Dockerfile included ✓
- Must listen on port defined by PORT env variable
- Can be modified to use PORT env:

```dockerfile
ENV PORT=8501
CMD exec streamlit run app.py --server.port=$PORT --server.address=0.0.0.0
```

---

### 7. DigitalOcean App Platform

**Configuration File (app.yaml):**
```yaml
name: pdf-summarizer
services:
- name: app
  github:
    branch: main
    repo: your-username/pdf-summarizer
  build_command: pip install -r requirements.txt
  run_command: streamlit run app.py
  http_port: 8501
  envs:
  - key: STREAMLIT_SERVER_HEADLESS
    value: "true"
  - key: STREAMLIT_SERVER_ADDRESS
    value: "0.0.0.0"
```

---

## Environment Variables

**Optional environment variables:**

```bash
# Model selection
SUMMARIZATION_MODEL=facebook/bart-large-cnn
QA_MODEL=deepset/roberta-base-squad2

# Performance
MAX_FILE_SIZE_MB=10
CHUNK_SIZE=512

# Streamlit
STREAMLIT_SERVER_HEADLESS=true
STREAMLIT_SERVER_PORT=8501
STREAMLIT_SERVER_ADDRESS=0.0.0.0
```

---

## Performance Optimization

### For Production:

1. **Use smaller models for speed:**
   ```python
   # In config.py
   DEFAULT_SUMMARY_MODEL = 't5-small'  # Faster than BART
   DEFAULT_QA_MODEL = 'distilbert-base-cased-distilled-squad'
   ```

2. **Enable caching:**
   ```python
   ENABLE_CACHING = True
   ```

3. **Use GPU if available:**
   - Models automatically detect GPU
   - Docker: `docker run --gpus all`
   - Cloud: Select GPU instance types

4. **Set appropriate timeouts:**
   ```python
   SUMMARIZATION_TIMEOUT = 60
   QA_TIMEOUT = 30
   ```

---

## Monitoring & Logging

### Docker Logs:
```bash
docker logs pdf-summarizer
docker logs -f pdf-summarizer  # Follow logs
```

### Streamlit Logs:
```bash
# Application logs go to stderr
# Configure in app.py for additional logging
```

### Cloud Monitoring:
- Streamlit Cloud: Built-in monitoring
- AWS CloudWatch: Set up logging
- Google Cloud: Cloud Logging
- DigitalOcean: Logs tab in control panel

---

## Security Considerations

### File Upload:
- ✓ Max file size enforced (10MB)
- ✓ File type validation
- ✓ No external file storage

### Data Privacy:
- ✓ All processing local (no cloud APIs)
- ✓ No data collection
- ✓ Session data in memory only

### Recommendations:
- Use HTTPS in production
- Implement authentication if needed
- Monitor resource usage
- Regular updates of dependencies
- Use secrets management for configs

---

## Cost Estimation

| Platform | Free Tier | Estimated Cost |
|----------|-----------|-----------------|
| Streamlit Cloud | Yes | Free (with limits) |
| Hugging Face Spaces | Yes | Free (with limits) |
| AWS EC2 | Yes | $0-30/month |
| Google Cloud Run | Yes | $0-20/month |
| DigitalOcean | No | $5-12/month |
| Heroku | No | $7-50/month |

---

## Troubleshooting

### Port Already in Use:
```bash
streamlit run app.py --server.port 8502
```

### Memory Issues:
```bash
# Use smaller models
# Increase container memory in docker-compose.yml
```

### GPU Not Detected:
```bash
# Verify CUDA installation
nvidia-smi

# Use CPU instead (slower but works)
# Remove GPU settings from docker-compose
```

### Models Not Downloading:
```bash
# Manually download before running
python -c "from transformers import AutoModel; AutoModel.from_pretrained('facebook/bart-large-cnn')"
```

---

## Backup & Restore

### Backup Configuration:
```bash
# Backup settings
cp config.py config.py.backup
cp requirements.txt requirements.txt.backup
```

### Restore:
```bash
# Restore from backup
cp config.py.backup config.py
```

---

## Support & Resources

- **Documentation**: See README.md
- **Issues**: GitHub Issues
- **Streamlit Docs**: https://docs.streamlit.io/
- **Docker Docs**: https://docs.docker.com/
- **HuggingFace**: https://huggingface.co/docs/

---

## Version Management

### Release Checklist:
- [ ] Update version in app.py and README.md
- [ ] Update requirements.txt
- [ ] Test locally
- [ ] Create git tag
- [ ] Push to repository
- [ ] Deploy to production

---

For additional help, check the README.md file or open an issue on GitHub.
