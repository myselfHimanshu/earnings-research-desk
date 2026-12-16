FROM python:3.13-slim
WORKDIR /desk
COPY app.py model.py desk.html ./
COPY data/ ./data/
USER 10001:10001
ENV DESK_HOST=0.0.0.0
EXPOSE 8765
CMD ["python", "-B", "app.py"]
