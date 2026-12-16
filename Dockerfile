FROM python:3.12-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app
COPY pyproject.toml README.md ./
COPY src/ src/
RUN pip install --no-cache-dir . "waitress>=3.0.2,<4"

USER 10001:10001
EXPOSE 5000

CMD ["waitress-serve", "--listen=0.0.0.0:5000", "calculator_ui:app"]
