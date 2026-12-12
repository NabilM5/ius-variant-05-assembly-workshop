# AI container image of the AW ICS prototype (TASK 08C, TASK 09, D-89): the agent harness (FC-13), the MCP server (FC-14)
# and the model relay (TC-09). One image, three commands. It holds no database code, no repository, no secrets: the capability key is mounted at
# run time into the MCP server container only. Build (from the repository root):
#   docker build -f docker/ai/Dockerfile -t aw-ics-ai:0.3 .
FROM python:3.13-slim@sha256:168d3a5d10f2152f8e8d77b6843ac82c22a846cfefeef7afdf9aa630404e82a7

RUN groupadd --gid 10001 aw && useradd --uid 10001 --gid 10001 --no-create-home --shell /usr/sbin/nologin aw

COPY docker/ai/requirements-ai.lock /tmp/requirements-ai.lock
RUN pip install --no-cache-dir --disable-pip-version-check --require-hashes --no-deps -r /tmp/requirements-ai.lock \
    && rm /tmp/requirements-ai.lock

COPY src/aw_ics/__init__.py /app/aw_ics/__init__.py
COPY src/aw_ics/ai/__init__.py src/aw_ics/ai/capability.py src/aw_ics/ai/harness.py src/aw_ics/ai/mcp_server.py src/aw_ics/ai/prompts.py \
     src/aw_ics/ai/relay.py /app/aw_ics/ai/
COPY schemas/mcp/diagnostic-data-server.manifest.json /app/aw_ics/ai/manifest.json

ENV PYTHONPATH=/app PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /tmp
USER 10001:10001
