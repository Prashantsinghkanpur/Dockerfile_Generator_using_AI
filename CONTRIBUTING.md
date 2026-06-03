# Contributing to DockerForge

Thank you for your interest in contributing! We welcome contributions from the community.

## Getting Started

1. Fork the repository
2. Clone your fork
3. Create a feature branch (`git checkout -b feature/AmazingFeature`)
4. Make your changes
5. Commit your changes (`git commit -m 'Add AmazingFeature'`)
6. Push to your branch (`git push origin feature/AmazingFeature`)
7. Open a Pull Request

## Development Setup

```bash
# Clone repository
git clone https://github.com/yourusername/dockerforge.git
cd dockerforge

# Set up environment
cp .env.example .env
# Edit .env with your API key

# Run with Docker Compose
docker-compose up --build
```

## Code Style

- **Python**: Follow PEP 8 using `black` and `flake8`
- **JavaScript**: Follow ESLint configuration
- **Commits**: Use clear, descriptive commit messages

## Testing

```bash
# Backend tests (when added)
cd backend
pytest

# Frontend tests (when added)
cd frontend
npm test
```

## Areas for Contribution

- **New Language Support**: Add detection and generation for more languages
- **Performance**: Optimize Docker build times
- **UI/UX**: Improve the web interface
- **Documentation**: Enhance README and examples
- **Error Handling**: Better error messages and recovery
- **Testing**: Add unit and integration tests

## Reporting Issues

Please use GitHub Issues with:
- Clear title and description
- Steps to reproduce
- Expected vs actual behavior
- System information (OS, Docker version, etc.)

## Questions?

Feel free to open a Discussion or reach out to the maintainers.

Happy contributing! 🚀
