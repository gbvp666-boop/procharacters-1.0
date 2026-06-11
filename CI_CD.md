# CI/CD Pipeline Documentation

## Overview

This project uses GitHub Actions for automated testing, linting, security scanning, and deployment. The pipeline ensures code quality, catches bugs early, and automates deployments to staging and production environments.

## Workflow Files

### 1. CI/CD Pipeline (`ci-cd.yml`)

**Triggers:** Every push to `main` or `dev` branches, and all pull requests

**Jobs:**

#### Lint & Format
- **Black**: Ensures consistent code formatting
- **isort**: Validates import ordering
- **Flake8**: Checks for syntax errors and style violations

#### Security Scan
- **Bandit**: Identifies security vulnerabilities in Python code
- **Safety**: Checks for known vulnerabilities in dependencies

#### Test Suite
- Runs tests on Python 3.9, 3.11, and 3.12
- Generates code coverage reports
- Uploads coverage to Codecov

#### Type Check
- **mypy**: Validates type annotations

#### Build Docker Image
- Only runs on successful tests
- Builds and pushes Docker image to GitHub Container Registry
- Tags with branch name and git SHA

#### Deploy to Staging
- Triggered on push to `dev` branch
- Deploys Docker image to staging environment
- Sends Slack notification

#### Deploy to Production
- Triggered on push to `main` branch (requires environment approval)
- Deploys Docker image to production
- Sends Slack notification

### 2. Code Quality (`quality.yml`)

**Triggers:** Push to `main` or `dev`, pull requests

**Jobs:**

- **Coverage Report**: Generates detailed coverage reports and comments on PRs
- **Dependencies**: Audits Python dependencies for vulnerabilities
- **Docs**: Ensures documentation can be built successfully

### 3. Release (`release.yml`)

**Triggers:** When a git tag is pushed (e.g., `v1.0.0`)

**Jobs:**

- Creates GitHub release with release notes
- Uploads artifacts (requirements.txt, README, etc.)
- Notifies team via Slack

## Setup Instructions

### 1. Enable GitHub Actions

1. Go to your repository settings
2. Navigate to **Actions** → **General**
3. Ensure "Actions permissions" is set to allow workflows

### 2. Configure Secrets

Add these secrets to your GitHub repository:

#### For Docker Registry
```
GITHUB_TOKEN: (automatically provided)
```

#### For Deployments (optional)
```
STAGING_DEPLOY_KEY: SSH private key for staging server
STAGING_DEPLOY_HOST: Staging server hostname
STAGING_DEPLOY_USER: SSH user for staging

PROD_DEPLOY_KEY: SSH private key for production
PROD_DEPLOY_HOST: Production server hostname
PROD_DEPLOY_USER: SSH user for production
```

#### For Notifications (optional)
```
SLACK_WEBHOOK: Webhook URL for Slack notifications
```

### 3. Update Deployment Scripts

Edit deployment scripts for your infrastructure:

- `scripts/deploy-staging.sh`
- `scripts/deploy-prod.sh`

Example with Heroku:
```bash
#!/bin/bash
heroku deploy --app=procharacters-staging --branch=dev
```

### 4. Set Up Branch Protection Rules

To enforce CI/CD checks:

1. Go to **Settings** → **Branches**
2. Add rule for `main` branch
3. Require status checks to pass:
   - Lint & Format
   - Test Suite
   - Security Scan
   - Type Check

## Local Development Setup

### 1. Install Pre-commit Hooks

```bash
# Install pre-commit framework
pip install pre-commit

# Install the hooks
pre-commit install

# (Optional) Run manually
pre-commit run --all-files
```

Pre-commit hooks automatically:
- Format code with Black
- Sort imports with isort
- Check with Flake8
- Run tests with pytest
- Check for security issues

### 2. Run Tests Locally

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=services --cov=api --cov=core --cov-report=html

# Run specific test
pytest tests/test_api.py::test_chat_json -v

# Run tests matching pattern
pytest tests/ -k "chat" -v
```

### 3. Check Code Quality

```bash
# Format code
black .

# Sort imports
isort .

# Lint code
flake8 . --max-line-length=127

# Type checking
mypy . --ignore-missing-imports

# Security scanning
bandit -r .
```

## Workflow Triggers

### Branch Workflows

| Branch | Trigger | Actions |
|--------|---------|---------|
| `dev` | Push | Lint → Test → Build Docker → Deploy to Staging |
| `main` | Push | Lint → Test → Build Docker → Deploy to Production |
| PR | Any | Lint → Test → Security → Type Check → Coverage Report |

### Release Workflow

| Trigger | Action |
|---------|--------|
| Tag `v*` | Create release → Upload artifacts → Notify Slack |

## Monitoring and Debugging

### View Workflow Runs

1. Go to **Actions** tab in your repository
2. Click on a workflow to see detailed logs
3. Click on a job to see step-by-step output

### Common Issues

**Issue**: Tests fail locally but pass in CI
- Solution: Ensure you're using the same Python version (3.11)
- Check environment variables

**Issue**: Docker build fails
- Solution: Check that `requirements.txt` is up to date
- Verify Dockerfile is in repository root

**Issue**: Deployment fails
- Solution: Check SSH credentials
- Verify deployment target is reachable
- Check deployment logs in GitHub Actions

### Re-run Failed Jobs

1. Click on the failed workflow run
2. Click "Re-run jobs" button
3. Select which jobs to re-run

## Best Practices

1. **Write tests first**: All new code should have tests
2. **Keep commits small**: Easier to review and troubleshoot
3. **Use descriptive branch names**: e.g., `feature/chat-improvements`, `fix/memory-leak`
4. **Keep commits clean**: Use meaningful commit messages
5. **Review PRs carefully**: Use CI/CD results to guide reviews
6. **Monitor deployments**: Check logs after deployment

## Environment Variables

### Development
```env
DEBUG=true
LOG_LEVEL=DEBUG
API_KEY_SECRET=dev-api-key
```

### Staging
```env
DEBUG=false
LOG_LEVEL=INFO
API_KEY_SECRET=<strong-random-value>
OPENAI_API_KEY=<your-key>
USE_REDIS=true
```

### Production
```env
DEBUG=false
LOG_LEVEL=WARNING
API_KEY_SECRET=<very-strong-random-value>
OPENAI_API_KEY=<your-key>
ELEVENLABS_API_KEY=<your-key>
USE_REDIS=true
REDIS_URL=redis://redis-cluster:6379
```

## Performance Tips

1. **Cache dependencies**: Workflows cache pip dependencies
2. **Parallelize tests**: Tests run on multiple Python versions simultaneously
3. **Skip unnecessary jobs**: Use `if:` conditions to skip jobs when not needed
4. **Use artifacts wisely**: Store only necessary artifacts

## Security Considerations

1. **Use environment secrets**: Never commit API keys or credentials
2. **Limit deployment access**: Use GitHub Environments with approval
3. **Review code carefully**: All code goes through peer review
4. **Audit dependencies**: Weekly dependency audits via Safety
5. **Rotate secrets regularly**: Rotate deployment credentials periodically

## Troubleshooting Guide

### Debug Output

To see more details during workflow runs:

1. Enable debug logging by setting a secret: `ACTIONS_STEP_DEBUG=true`
2. Re-run the workflow
3. Check "Run actions/checkout@v4" step for detailed output

### Common Fixes

| Problem | Solution |
|---------|----------|
| Tests timeout | Increase timeout or optimize test code |
| Docker build slow | Use multi-stage builds or cache layers |
| Coverage drops | Add tests for new code |
| Type errors | Add type hints or adjust mypy config |
| Import errors | Check `requirements.txt` is complete |

## Additional Resources

- [GitHub Actions Documentation](https://docs.github.com/en/actions)
- [Pre-commit Framework](https://pre-commit.com/)
- [pytest Documentation](https://docs.pytest.org/)
- [Black Formatter](https://github.com/psf/black)

## Support

For issues with CI/CD pipeline:
1. Check workflow logs in GitHub Actions
2. Review this documentation
3. Check error messages for specific solutions
4. Create an issue with logs attached
