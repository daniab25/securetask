FROM python:3.14-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY app.py init_db.py ./
COPY templates ./templates
COPY static ./static
RUN python init_db.py
RUN useradd appuser && chown -R appuser /app
USER appuser
EXPOSE 5000
CMD ["python", "app.py"]