FROM python:3.13-slim
WORKDIR /desk
COPY --from=ghcr.io/astral-sh/uv:0.10.12 /uv /bin/uv
COPY pyproject.toml uv.lock .python-version ./
RUN uv sync --locked --no-dev
COPY app.py model.py desk.html ./
COPY data/ ./data/
USER 10001:10001
ENV DESK_HOST=0.0.0.0
EXPOSE 8765
CMD ["/desk/.venv/bin/python", "-B", "app.py"]
