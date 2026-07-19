FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Default command runs the terminal tool
# Override this in your hosting platform to run 'python bot.py' if using as a bot
CMD ["python", "session_tool.py"]
