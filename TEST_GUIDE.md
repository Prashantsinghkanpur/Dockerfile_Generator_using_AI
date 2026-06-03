# Test Examples

This file contains example API requests and test cases for DockerForge.

## 🧪 Testing the Backend API

### 1. Health Check
```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "service": "DockerForge",
  "docker_available": true
}
```

### 2. Generate Dockerfile - Simple Python Project
```bash
curl -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{
    "repo_url": "https://github.com/pallets/flask",
    "branch": "main"
  }'
```

Expected: Docker image built and verified successfully

### 3. Generate Dockerfile - JavaScript Project
```bash
curl -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{
    "repo_url": "https://github.com/expressjs/express",
    "branch": "master"
  }'
```

### 4. Generate Dockerfile - Node.js + React
```bash
curl -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{
    "repo_url": "https://github.com/facebook/react",
    "branch": "main"
  }'
```

### 5. Batch Testing Multiple Repos
```bash
# Test script to try multiple repositories
for repo in \
  "https://github.com/pallets/flask" \
  "https://github.com/expressjs/express" \
  "https://github.com/golang/go"
do
  echo "Testing: $repo"
  curl -X POST http://localhost:8000/generate \
    -H "Content-Type: application/json" \
    -d "{\"repo_url\": \"$repo\", \"branch\": \"main\"}" \
    -w "\nStatus: %{http_code}\n\n"
  
  # Wait between requests to avoid rate limiting
  sleep 5
done
```

## 📊 Test Results Example

### Success Case
Repository: `https://github.com/pallets/flask`
```json
{
  "status": "success",
  "dockerfile_content": "FROM python:3.11-slim\n\nWORKDIR /app\n\nRUN apt-get update...",
  "error_message": null,
  "retry_count": 0,
  "build_output": "Successfully built 2a4f5b8c9e1d\nSuccessfully tagged dockerforge:test",
  "container_verified": true,
  "generation_time": 18.5
}
```

### Retry Case
Repository: `https://github.com/django/django`
```json
{
  "status": "success",
  "dockerfile_content": "FROM python:3.11-slim\n\nWORKDIR /app\n\nRUN apt-get update && apt-get install -y postgresql-client...",
  "error_message": null,
  "retry_count": 1,
  "build_output": "...",
  "container_verified": true,
  "generation_time": 24.3
}
```

## 🌐 Testing via Web UI

### Recommended Test Repositories (Easy to Medium)

1. **Flask** (Python Web Framework)
   - URL: `https://github.com/pallets/flask`
   - Expected time: 15-20 seconds
   - Difficulty: Easy

2. **Express** (Node.js Web Framework)
   - URL: `https://github.com/expressjs/express`
   - Expected time: 20-25 seconds
   - Difficulty: Easy

3. **FastAPI** (Python Async Framework)
   - URL: `https://github.com/tiangolo/fastapi`
   - Expected time: 18-22 seconds
   - Difficulty: Medium

4. **Django** (Python Web Framework)
   - URL: `https://github.com/django/django`
   - Expected time: 25-30 seconds
   - Difficulty: Medium

5. **React** (JavaScript UI Library)
   - URL: `https://github.com/facebook/react`
   - Expected time: 20-25 seconds
   - Difficulty: Medium

### Expected Behavior

✅ **Repository Analysis**: 2-5 seconds
✅ **Dockerfile Generation**: 2-5 seconds
✅ **Docker Build**: 10-20 seconds (first time)
✅ **Container Verification**: 5-10 seconds
✅ **Total**: 15-30 seconds

## 🔍 Debugging Tips

### View Backend Logs
```bash
docker-compose logs backend -f
```

### View Frontend Logs
```bash
docker-compose logs frontend -f
```

### View Both
```bash
docker-compose logs -f
```

### Check Running Containers
```bash
docker ps
```

### Verify API is Accessible
```bash
curl -v http://localhost:8000/health
```

### Check Docker Build Status
```bash
# List Docker images
docker images | grep dockerforge

# List Docker containers
docker ps -a | grep dockerforge
```

## ❌ Troubleshooting Failed Tests

### Issue: "Cannot connect to Docker daemon"
- Check if Docker is running
- Check socket permissions: `ls -la /var/run/docker.sock`

### Issue: "API key not valid"
- Verify .env file has correct key format (starts with `sk-ant-`)
- Check that .env is in the root directory
- Restart containers after .env changes

### Issue: "Git clone failed"
- Check internet connection
- Verify repo URL is correct and public
- Try a different repository

### Issue: "Build failed"
- Check backend logs: `docker-compose logs backend`
- Try a simpler project first (Flask is easiest)
- Check Docker daemon has enough resources

## 📈 Performance Testing

### Measure Build Times
```bash
# Simple timing
time curl -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{"repo_url": "https://github.com/pallets/flask"}'
```

### Load Testing
```bash
# Install Apache Bench if not available
# apt-get install apache2-utils

# Single request concurrency test
ab -n 1 -c 1 -p data.json -T application/json http://localhost:8000/generate
```

## ✅ Verification Checklist

- [ ] Backend API starts without errors
- [ ] Frontend loads at http://localhost:3000
- [ ] Health check returns successful response
- [ ] Can generate Dockerfile from at least one test repo
- [ ] Generated Dockerfile is valid syntax
- [ ] Docker build completes successfully
- [ ] Container starts and verifies
- [ ] Results display correctly in UI
- [ ] Can download/copy generated Dockerfile

---

See [README.md](README.md) for more information.

