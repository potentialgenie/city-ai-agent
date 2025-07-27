# Use an official Python runtime as a parent image
FROM python:3.11-slim

# Set the working directory in the container
WORKDIR /app

# Set environment variables
ENV GOOGLE_API_KEY=AIzaSyBQur0O3A4wRzO-HRHT39tzbkV2z806eKw
ENV OPENWEATHER_API_KEY=1aee42d7f193069cb4262804bd520f69
ENV NEWS_API_KEY=eb64a7a1eded41da9e5630c8319497b0
ENV GOOGLE_MAPS_API_KEY=AIzaSyASfYo4zAERB6Fwsbdsb24pPtaHtNeOGwY

# Copy the requirements file into the container
COPY requirements.txt .

# Install any needed packages specified in requirements.txt
RUN pip install --no-cache-dir --upgrade pip setuptools wheel
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application's code into the container
COPY . .

# Make port 8080 available to the world outside this container
EXPOSE 8080

# Define environment variable
ENV PORT 8080
ENV PYTHONPATH /app

# Run the application (listening on 8080; to listen on both, you need to run two processes or use a proxy)
CMD ["gunicorn", "-w", "4", "-k", "uvicorn.workers.UvicornWorker", "-b", "0.0.0.0:8080", "api_server:app"]