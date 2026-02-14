# Use a clean Python 3.12 image
FROM python:3.12-slim

# Install uv inside the container
COPY --from=astral-sh/setup-uv:latest /uv /uvx /bin/

# Set the working directory
WORKDIR /app

# Copy dependency files
COPY pyproject.toml uv.lock ./

# Install dependencies (this creates a clean, fresh .venv inside Docker)
RUN uv sync --frozen --no-install-project

# Copy the rest of your code
COPY . .

# Final sync
RUN uv sync --frozen

# Command to run the monitor script
CMD ["uv", "run", "python", "src/monitor.py"]