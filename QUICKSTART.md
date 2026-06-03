# QUICKSTART.md

## ⚡ Get Started in 5 Minutes

### Prerequisites
- ✅ Docker & Docker Compose installed
- ✅ Anthropic API Key ([get one free](https://console.anthropic.com))

### Step 1: Clone and Setup
```bash
# Navigate to the project directory
cd dockerforge

# Copy environment template
cp .env.example .env

# Edit .env with your API key
# On Linux/macOS: nano .env
# On Windows: notepad .env
# Add your ANTHROPIC_API_KEY=sk-ant-xxxxx
```

### Step 2: Start the Application
```bash
# Build and run all services
docker-compose up --build

# Wait for both services to be healthy (should see green checkmarks)
```

### Step 3: Open the Web Interface
- **Frontend**: [http://localhost:3000](http://localhost:3000)
- **API Docs**: [http://localhost:8000/docs](http://localhost:8000/docs)

### Step 4: Generate Your First Dockerfile

1. Go to http://localhost:3000
2. Enter a GitHub repo URL (e.g., `https://github.com/pallets/flask`)
3. Click "Generate Dockerfile"
4. Watch as DockerForge:
   - 🔍 Analyzes the repository
   - 🤖 Uses Claude AI to generate the Dockerfile
   - 🏗️ Builds the Docker image
   - ✅ Verifies the container works
5. Download or copy the generated Dockerfile

## 📝 Example Repositories to Try

### Easy (Simple Single-File Projects)
- `https://github.com/flask-restx/flask-restx` - Flask API
- `https://github.com/psf/requests` - Python HTTP library
- `https://github.com/twbs/bootstrap` - Frontend project

### Medium (Standard Web Applications)
- `https://github.com/pallets/flask` - Python web framework
- `https://github.com/expressjs/express` - Node.js framework
- `https://github.com/django/django` - Python web framework

### Hard (Complex Projects)
- `https://github.com/torvalds/linux` - Large C project
- `https://github.com/kubernetes/kubernetes` - Go project
- `https://github.com/php/php-src` - Large PHP project

## 🛑 Stopping the Application
```bash
# Stop all services
docker-compose down

# Or to remove volumes too
docker-compose down -v
```

## 🐛 Troubleshooting

### "Cannot connect to Docker daemon"
```bash
# Check if Docker is running
docker ps

# On Linux, you might need to add your user to docker group
sudo usermod -aG docker $USER
```

### "API key not recognized"
- Verify the .env file exists in the root directory
- Check that ANTHROPIC_API_KEY is set correctly (starts with `sk-ant-`)
- Restart docker-compose after updating .env

### "Build failed: Permission denied"
```bash
# On Linux/macOS, fix socket permissions
sudo chmod 666 /var/run/docker.sock
```

### Slow Response Times
- First request takes longer due to AI processing (15-30s is normal)
- Claude API calls typically add 2-5 seconds
- Docker builds vary based on repository size

## ✨ What Happens Under the Hood

```
You Input GitHub URL
         ↓
   [Docker Network]
         ↓
   Repository Analysis ← Detects: Language, Framework, Dependencies
         ↓
   Claude AI Generation ← Generates optimized Dockerfile
         ↓
   Docker Build ← Compiles container from Dockerfile
         ↓
   Build Failed? → Claude Analyzes Error → Retry (max 3x)
         ↓
   Container Verification ← Tests if it runs correctly
         ↓
   Display Results ← Download/Copy Dockerfile
```

## 🎯 Pro Tips

1. **For Private Repos**: Not currently supported, but you can manually clone and use the API
2. **For Monorepos**: Run separately for each service you want to containerize
3. **For Large Repos**: Use `--depth 1` cloning option (already configured)
4. **API Rate Limits**: Add exponential backoff for production use

## 📖 Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Check [CONTRIBUTING.md](CONTRIBUTING.md) to contribute
- Review [docker-compose.yml](docker-compose.yml) for advanced configuration

---

**Questions?** Open an issue on GitHub!
**Found a bug?** Submit a PR with the fix!

Happy Dockerfile generating! 🚀

