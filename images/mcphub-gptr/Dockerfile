# syntax=docker/dockerfile:1.25
ARG MCPHUB_IMAGE=samanhappy/mcphub:1.0.37@sha256:f3ee4b211e288ce74a32e79a898009cc2054392fa2a00aeb9adf26c99d81765e
ARG GCLOUD_IMAGE=gcr.io/google.com/cloudsdktool/google-cloud-cli:582.0.0-slim@sha256:14026c08cf391812086012d6c5f14078221ce1b46be0df419f7f31ec9f69c712
ARG GO_IMAGE=golang:1.26.7-bookworm@sha256:e8c859f5632dcfde7b32d2012b4351728f6437930887c2f6a91ea242459e5514

FROM ${GCLOUD_IMAGE} AS gcloud
FROM ${GO_IMAGE} AS operations-mcp-builder

ARG GRAFANA_MCP_REVISION=619e9c3caa773eab94bdd7eaa1d58929ef2e14b7
ARG KUBERNETES_MCP_REVISION=dfbb2d27a4573003848e15381c162c25ad95f7ed
ARG GITHUB_MCP_REVISION=febc3293a4feb70e62399f39a26b082f78b9b176

# Build the upstream operations servers from reviewed exact revisions. Some
# are signed releases; others remain intentionally pinned to reviewed commits
# for tool-surface compatibility. Static binaries keep the final MCPHub image
# small and allow the same Dockerfile to produce amd64 and arm64 images without
# downloading architecture-specific release assets at build time.
RUN git clone --filter=blob:none https://github.com/grafana/mcp-grafana.git /src/mcp-grafana \
    && git -C /src/mcp-grafana checkout --detach "${GRAFANA_MCP_REVISION}" \
    && test "$(git -C /src/mcp-grafana rev-parse HEAD)" = "${GRAFANA_MCP_REVISION}" \
    && git clone --filter=blob:none https://github.com/containers/kubernetes-mcp-server.git /src/kubernetes-mcp-server \
    && git -C /src/kubernetes-mcp-server checkout --detach "${KUBERNETES_MCP_REVISION}" \
    && test "$(git -C /src/kubernetes-mcp-server rev-parse HEAD)" = "${KUBERNETES_MCP_REVISION}" \
    && git clone --filter=blob:none https://github.com/github/github-mcp-server.git /src/github-mcp-server \
    && git -C /src/github-mcp-server checkout --detach "${GITHUB_MCP_REVISION}" \
    && test "$(git -C /src/github-mcp-server rev-parse HEAD)" = "${GITHUB_MCP_REVISION}" \
    && mkdir -p /out \
    && cd /src/mcp-grafana \
    && CGO_ENABLED=0 go build -trimpath -ldflags='-s -w' -o /out/mcp-grafana ./cmd/mcp-grafana \
    && cd /src/kubernetes-mcp-server \
    && CGO_ENABLED=0 go build -trimpath -ldflags='-s -w' -o /out/kubernetes-mcp-server ./cmd/kubernetes-mcp-server \
    && cd /src/github-mcp-server \
    && CGO_ENABLED=0 go build -trimpath -ldflags='-s -w' -o /out/github-mcp-server ./cmd/github-mcp-server

FROM ${MCPHUB_IMAGE}

ARG MCPHUB_VERSION
ARG GPTR_MCP_REVISION=63884773685b1f12c7f0d9e283b3d71a5b9b5fda
# renovate: datasource=pypi packageName=gpt-researcher versioning=pep440
ARG GPT_RESEARCHER_VERSION=0.16.0
# renovate: datasource=pypi packageName=fastmcp versioning=pep440
ARG FASTMCP_VERSION=3.4.7
# renovate: datasource=npm packageName=@modelcontextprotocol/server-filesystem versioning=semver
ARG FILESYSTEM_MCP_VERSION=2026.7.10
# renovate: datasource=npm packageName=@eargollo/vikunja-mcp versioning=semver
ARG VIKUNJA_MCP_VERSION=1.2.4
# renovate: datasource=npm packageName=@klodr/gmail-mcp versioning=semver
ARG GMAIL_MCP_VERSION=1.3.3
# renovate: datasource=npm packageName=@cocal/google-calendar-mcp versioning=semver
ARG GOOGLE_CALENDAR_MCP_VERSION=2.6.2
# renovate: datasource=npm packageName=@google-cloud/gcloud-mcp versioning=semver
ARG GCLOUD_MCP_VERSION=0.5.3
# renovate: datasource=pypi packageName=pypdf versioning=pep440
ARG PYPDF_VERSION=6.16.2
ARG JELLYSEERR_MCP_REVISION=a8dde54d6f9e4139b2b630f099320046ba17f242
# renovate: datasource=pypi packageName=httpx versioning=pep440
ARG JELLYSEERR_MCP_HTTPX_VERSION=0.28.1
# renovate: datasource=pypi packageName=python-dotenv versioning=pep440
ARG JELLYSEERR_MCP_DOTENV_VERSION=1.2.3
# renovate: datasource=pypi packageName=rich versioning=pep440
ARG JELLYSEERR_MCP_RICH_VERSION=14.3.4
# renovate: datasource=pypi packageName=mcp versioning=pep440
ARG JELLYSEERR_MCP_SDK_VERSION=1.29.1
# renovate: datasource=npm packageName=mcp-arr-server versioning=semver
ARG MCP_ARR_VERSION=1.7.3
# renovate: datasource=npm packageName=navidrome-mcp versioning=semver
ARG NAVIDROME_MCP_VERSION=2.3.0
# renovate: datasource=pypi packageName=audiobookshelf-mcp versioning=pep440
ARG AUDIOBOOKSHELF_MCP_VERSION=1.0.1
# renovate: datasource=pypi packageName=agent-utilities versioning=pep440
ARG AUDIOBOOKSHELF_MCP_AGENT_UTILITIES_VERSION=1.0.2
# renovate: datasource=pypi packageName=python-dotenv versioning=pep440
ARG AUDIOBOOKSHELF_MCP_DOTENV_VERSION=1.2.3
ARG ACTUAL_MCP_REVISION=9c64ad232448b47146a2e35f7ffaa6eefeb816bb
# renovate: datasource=npm packageName=@actual-app/api versioning=semver
ARG ACTUAL_API_VERSION=26.12.0
# renovate: datasource=npm packageName=hono versioning=semver
ARG ACTUAL_MCP_HONO_VERSION=4.13.23
# renovate: datasource=npm packageName=@hono/node-server versioning=semver
ARG ACTUAL_MCP_HONO_NODE_SERVER_VERSION=2.1.11
# renovate: datasource=npm packageName=fast-uri versioning=semver
ARG ACTUAL_MCP_FAST_URI_VERSION=4.2.3
# renovate: datasource=npm packageName=ip-address versioning=semver
ARG ACTUAL_MCP_IP_ADDRESS_VERSION=10.7.5
# renovate: datasource=npm packageName=body-parser versioning=semver
ARG ACTUAL_MCP_BODY_PARSER_VERSION=2.4.0
# renovate: datasource=npm packageName=zod versioning=semver
ARG ACTUAL_MCP_ZOD_VERSION=4.6.7
# renovate: datasource=npm packageName=qs versioning=semver
ARG ACTUAL_MCP_QS_VERSION=6.16.1
# renovate: datasource=npm packageName=brace-expansion versioning=semver
ARG ACTUAL_MCP_BRACE_EXPANSION_VERSION=2.1.2
# renovate: datasource=npm packageName=ua-parser-js versioning=semver
ARG ACTUAL_MCP_UA_PARSER_VERSION=2.0.10
# renovate: datasource=npm packageName=adm-zip versioning=semver
ARG ACTUAL_MCP_ADM_ZIP_VERSION=0.6.0
# renovate: datasource=npm packageName=better-sqlite3 versioning=semver
ARG ACTUAL_MCP_BETTER_SQLITE_VERSION=12.11.1
# Audit-gate pins: @modelcontextprotocol/sdk 1.27.1 and the express-borne
# proxy-addr 2.0.7 are hit by GHSA-6qxp-vccf-f47h (published 2026-10-06)
# and GHSA-jqcg-44mw-7w3h (published 2026-10-05), which fail this image's
# `npm audit --audit-level=low` gate. Upstream actual-mcp still pins the
# vulnerable SDK, so override here; the build compiles and unit-tests
# actual-mcp against the bumped SDK before the audit runs.
#
# Second round, 2026-10-27: the gate went red again after 16 days without a
# build (last green 2026-10-11), because new advisories landed against the
# versions pinned above. Bumped to close them:
#   hono 4.13.7 -> 4.13.14          (serveStatic double-decodes the path,
#                                    bypassing middleware on static routes)
#   @hono/node-server 2.1.4 -> 2.1.5
#   fast-uri 4.2.1 -> 4.2.3         (URI scheme spoofing via percent-encoding;
#                                    improper path equivalence)
#   ip-address 10.7.3 -> 10.7.5     (Address6 zone identifier quadratic blowup)
#   body-parser 2.3.0 -> 2.4.0      (DoS via trailing bytes after a compressed
#                                    body)
#   zod 4.4.3 -> 4.6.7              (memory exhaustion validating oversized
#                                    constrained collections) -- upstream pins
#                                    the vulnerable range, so this one is a
#                                    direct dependency override, not `overrides`.
# Verified locally against actual-mcp @9c64ad23 with the same override set:
# `npm audit --omit=dev --audit-level=low` -> found 0 vulnerabilities,
# tsc build clean, 165/165 unit tests passing.
# renovate: datasource=npm packageName=@modelcontextprotocol/sdk versioning=semver
ARG ACTUAL_MCP_SDK_VERSION=1.32.1
# renovate: datasource=npm packageName=proxy-addr versioning=semver
ARG ACTUAL_MCP_PROXY_ADDR_VERSION=2.0.8
# renovate: datasource=npm packageName=cross-spawn versioning=semver
ARG ACTUAL_MCP_CROSS_SPAWN_VERSION=7.1.2

LABEL org.opencontainers.image.title="MCPHub with reviewed MCP packages" \
      org.opencontainers.image.description="MCPHub plus pinned personal-assistant, podcast, media, home, and read-only operations MCP packages" \
      org.opencontainers.image.source="https://github.com/rezanmz/home-server" \
      org.opencontainers.image.licenses="Apache-2.0 AND MIT AND AGPL-3.0" \
      org.opencontainers.image.version="${MCPHUB_VERSION}-assistant-suite-15" \
      org.opencontainers.image.revision="${GPTR_MCP_REVISION}"

USER 0:0

COPY --from=gcloud /usr/lib/google-cloud-sdk /opt/google-cloud-sdk
COPY vision-guard/gcloud /opt/vision-guard/bin/gcloud
COPY vision-guard/test_vision_guard.py /opt/vision-guard/bin/test_vision_guard.py
COPY vision-guard/start-gcloud-mcp /usr/local/bin/start-gcloud-mcp
COPY vision-guard/gcloud-mcp-allowlist.json /opt/vision-guard/gcloud-mcp-allowlist.json
COPY jellyseerr-mcp /usr/local/bin/jellyseerr-mcp
COPY actual-mcp-reconciliation.patch /tmp/actual-mcp-reconciliation.patch
COPY gptr-mcp-async-research.patch /tmp/gptr-mcp-async-research.patch
COPY home-server-sse-keepalive.js /app/dist/middlewares/home-server-sse-keepalive.js
COPY sse-keepalive.test.mjs /app/dist/middlewares/sse-keepalive.test.mjs
COPY --from=operations-mcp-builder /out/mcp-grafana /usr/local/bin/mcp-grafana
COPY --from=operations-mcp-builder /out/kubernetes-mcp-server /usr/local/bin/kubernetes-mcp-server
COPY --from=operations-mcp-builder /out/github-mcp-server /usr/local/bin/github-mcp-server

# The upstream GPT Researcher project publishes source and a Dockerfile, but no
# official OCI image. Install the official assafelovic/gptr-mcp source into a
# private virtual environment so MCPHub can launch it as a stdio child process.
# The Node packages are the reference MCP filesystem server and reviewed,
# published integrations for Vikunja, read-only Gmail, Google Calendar, the
# Arr suite, Navidrome, and Actual Budget. The released Audiobookshelf MCP
# package is installed into an isolated Python environment; MCPHub owns its
# service URL, credential, tool allow-list, and all other operational settings.
# The Jellyseerr server is installed
# from a reviewed upstream revision because it has no package release. Actual
# MCP is installed from a reviewed upstream revision and
# its lockfile because its official Actual API dependency includes a native
# SQLite module; building it here supplies the correct binary for each target
# platform. Exact dependency overrides align the API with the deployed Actual
# version and replace the runtime packages covered by current advisories.
# Runtime paths, OAuth material, permissions, models, retrievers, API keys, and
# research parameters are deliberately absent here; MCPHub owns those values
# in its backed-up application state. The small revision-locked Actual patch
# exposes account reconciliation timestamps through Actual's supported,
# read-only AQL API; it neither adds write access nor forks the maintained MCP
# server. GPT
# Researcher 0.16.0 imports three typing
# annotations after using them, so the released dependency receives a one-line
# import-order repair.
# The gptr-mcp async-research patch (gptr-mcp-async-research.patch) adds
# start_research + research_status: the research runs as a background task
# and progress is long-polled in bounded slices. A blocking deep_research
# commonly exceeds the 300-second silent-stream budget of downstream MCP
# clients (Open WebUI), which orphaned completed, paid-for results; MCPHub
# 1.0.37 registers no progress or logging pass-through for stdio children,
# so heartbeats inside a single call cannot work. The patch also steers
# callers away from blocking deep_research through its tool description.
# Stdio JSON-RPC hygiene: FastMCP 3.x binds the stdio writer directly to the
# process stdout buffer, and both gpt-researcher library code (curator.py
# dumps the full source blob with bare print() during every curated run) and
# gptr-mcp's own startup diagnostics write to that same stream. Interleaved
# non-protocol lines corrupt MCP response frames; MCPHub's SDK client drops
# unparseable lines silently, so long deep_research calls never returned.
# Two sed patches keep stdout protocol-only: the server entry redirects
# sys.stdout to stderr at import time, and the pinned mcp SDK's stdio_server
# binds its writer to fd 1 explicitly. Both are grep-verified fail-closed.
# HTTP SSE hygiene: stdio heartbeats cannot cross MCPHub into a child's
# single blocking call, but the downstream HTTP hop had no traffic at all
# during one. Open WebUI's MCP client reads the MCP SSE streams with a
# 300-second read timeout while a blocking gptr write_report takes about
# five minutes, so both streams went silent, the client dropped them, and
# the completed, paid-for report was orphaned while the chat hung on an
# empty message (docs/lessons-learned.md, 2026-10-06). The home-server
# keepalive middleware wraps MCPHub's Express response and writes SSE
# comment lines (": keepalive") on an idle text/event-stream response every
# 15 seconds. Comment lines are ignored by conforming SSE parsers but count
# as received bytes, so they reset every hop's read timeout. The two sed
# steps below install it at the front of initMiddlewares and are
# grep-verified fail-closed; node --check proves the patched module still
# parses, and the smoke test drives both the explicit-writeHead and
# implicit-header paths over a real socket before the test file is removed.
# Jellyseerr's upstream Rich console defaults to stdout. The small sed below
# preserves the upstream server while moving logs off the stdio JSON-RPC stream.
# The base image preinstalls the same MCP server packages globally at older
# transitive pins (hono, ip-address, fast-uri) that now carry high-severity
# advisories, and npm's post-install audit fails on them. Those globals are
# fully redundant: this RUN reinstalls the exact same set at our pinned
# versions below. Remove them first so npm's built-in audit covers only
# this repository's dependency tree.
RUN apt-get update \
    && apt-get install --yes --no-install-recommends ca-certificates libmagic1 \
    && rm -rf /var/lib/apt/lists/* \
    && rm -rf \
         /usr/lib/node_modules/@cocal \
         /usr/lib/node_modules/@eargollo \
         /usr/lib/node_modules/@google-cloud \
         /usr/lib/node_modules/@klodr \
         /usr/lib/node_modules/@modelcontextprotocol \
         /usr/lib/node_modules/mcp-arr-server \
         /usr/lib/node_modules/navidrome-mcp \
    && npm install --global --ignore-scripts \
         "@modelcontextprotocol/server-filesystem@${FILESYSTEM_MCP_VERSION}" \
         "@eargollo/vikunja-mcp@${VIKUNJA_MCP_VERSION}" \
         "@klodr/gmail-mcp@${GMAIL_MCP_VERSION}" \
         "@cocal/google-calendar-mcp@${GOOGLE_CALENDAR_MCP_VERSION}" \
         "@google-cloud/gcloud-mcp@${GCLOUD_MCP_VERSION}" \
         "mcp-arr-server@${MCP_ARR_VERSION}" \
         "navidrome-mcp@${NAVIDROME_MCP_VERSION}" \
    && git clone --filter=blob:none https://github.com/assafelovic/gptr-mcp.git /opt/gptr-mcp \
    && git -C /opt/gptr-mcp checkout --detach "${GPTR_MCP_REVISION}" \
    && test "$(git -C /opt/gptr-mcp rev-parse HEAD)" = "${GPTR_MCP_REVISION}" \
    && git -C /opt/gptr-mcp apply --check /tmp/gptr-mcp-async-research.patch \
    && git -C /opt/gptr-mcp apply /tmp/gptr-mcp-async-research.patch \
    && grep -Fq 'async def start_research' /opt/gptr-mcp/server.py \
    && grep -Fq 'async def research_status' /opt/gptr-mcp/server.py \
    && rm -rf /opt/gptr-mcp/.git \
    && git clone --filter=blob:none https://github.com/s-stefanov/actual-mcp.git /opt/actual-mcp \
    && git -C /opt/actual-mcp checkout --detach "${ACTUAL_MCP_REVISION}" \
    && test "$(git -C /opt/actual-mcp rev-parse HEAD)" = "${ACTUAL_MCP_REVISION}" \
    && git -C /opt/actual-mcp apply --check /tmp/actual-mcp-reconciliation.patch \
    && git -C /opt/actual-mcp apply /tmp/actual-mcp-reconciliation.patch \
    && git clone --filter=blob:none https://github.com/aserper/jellyseerr-mcp.git /opt/jellyseerr-mcp \
    && git -C /opt/jellyseerr-mcp checkout --detach "${JELLYSEERR_MCP_REVISION}" \
    && test "$(git -C /opt/jellyseerr-mcp rev-parse HEAD)" = "${JELLYSEERR_MCP_REVISION}" \
    && sed -i 's/console = Console()/console = Console(stderr=True)/' \
         /opt/jellyseerr-mcp/jellyseerr_mcp/logging_setup.py \
    && grep -Fq 'Console(stderr=True)' \
         /opt/jellyseerr-mcp/jellyseerr_mcp/logging_setup.py \
    && rm -rf /opt/jellyseerr-mcp/.git \
    && npm --prefix /opt/actual-mcp ci \
    && npm --prefix /opt/actual-mcp pkg set \
         "dependencies.@actual-app/api=${ACTUAL_API_VERSION}" \
         "dependencies.@actual-app/core=${ACTUAL_API_VERSION}" \
         "dependencies.@modelcontextprotocol/sdk=${ACTUAL_MCP_SDK_VERSION}" \
         "dependencies.zod=${ACTUAL_MCP_ZOD_VERSION}" \
         "overrides.hono=${ACTUAL_MCP_HONO_VERSION}" \
         "overrides.@hono/node-server=${ACTUAL_MCP_HONO_NODE_SERVER_VERSION}" \
         "overrides.fast-uri=${ACTUAL_MCP_FAST_URI_VERSION}" \
         "overrides.ip-address=${ACTUAL_MCP_IP_ADDRESS_VERSION}" \
         "overrides.body-parser=${ACTUAL_MCP_BODY_PARSER_VERSION}" \
         "overrides.qs=${ACTUAL_MCP_QS_VERSION}" \
         "overrides.brace-expansion=${ACTUAL_MCP_BRACE_EXPANSION_VERSION}" \
         "overrides.ua-parser-js=${ACTUAL_MCP_UA_PARSER_VERSION}" \
         "overrides.adm-zip=${ACTUAL_MCP_ADM_ZIP_VERSION}" \
         "overrides.better-sqlite3=${ACTUAL_MCP_BETTER_SQLITE_VERSION}" \
         "overrides.proxy-addr=${ACTUAL_MCP_PROXY_ADDR_VERSION}" \
         "overrides.cross-spawn=${ACTUAL_MCP_CROSS_SPAWN_VERSION}" \
    && npm --prefix /opt/actual-mcp install --no-fund \
    && npm --prefix /opt/actual-mcp run build \
    && npm --prefix /opt/actual-mcp run test:unit \
    && npm --prefix /opt/actual-mcp prune --omit=dev \
    && npm --prefix /opt/actual-mcp audit --omit=dev --audit-level=low \
    && rm -rf /opt/actual-mcp/.git \
    && uv venv --python /usr/local/bin/python3 /opt/gptr-mcp/.venv \
    && uv pip install \
         --python /opt/gptr-mcp/.venv/bin/python \
         --requirements /opt/gptr-mcp/requirements.txt \
         "gpt-researcher==${GPT_RESEARCHER_VERSION}" \
         "fastmcp==${FASTMCP_VERSION}" \
    # Patch: the source-curation skill hardcodes max_tokens=8000, which
    # truncates reasoning-model curation calls (finish_reason=length with
    # empty content). Route it through the configured SMART_TOKEN_LIMIT.
    && sed -i 's/max_tokens=8000,/max_tokens=self.researcher.cfg.smart_token_limit,/' \
         /opt/gptr-mcp/.venv/lib/python3.13/site-packages/gpt_researcher/skills/curator.py \
    && grep -Fq 'max_tokens=self.researcher.cfg.smart_token_limit,' \
         /opt/gptr-mcp/.venv/lib/python3.13/site-packages/gpt_researcher/skills/curator.py \
    # Patch: reserve stdout for MCP stdio JSON-RPC frames only. The gptr-mcp
    # entry redirects sys.stdout to stderr at import (covering gpt-researcher
    # library print() diagnostics such as the curator source dump), and the
    # pinned mcp SDK stdio_server binds its writer to fd 1 explicitly so the
    # JSON-RPC output is unaffected by that redirect.
    && sed -i 's/^import sys$/import sys\nsys.stdout = sys.stderr  # home-server: stdout reserved for MCP JSON-RPC/' \
         /opt/gptr-mcp/server.py \
    && grep -Fq 'sys.stdout = sys.stderr  # home-server: stdout reserved for MCP JSON-RPC' \
         /opt/gptr-mcp/server.py \
    && sed -i 's/stdout = anyio.wrap_file(TextIOWrapper(sys.stdout.buffer, encoding="utf-8"))/stdout = anyio.wrap_file(TextIOWrapper(open(1, mode="wb", closefd=False), encoding="utf-8"))/' \
         /opt/gptr-mcp/.venv/lib/python3.13/site-packages/mcp/server/stdio.py \
    && grep -Fq 'open(1, mode="wb", closefd=False)' \
         /opt/gptr-mcp/.venv/lib/python3.13/site-packages/mcp/server/stdio.py \
    && uv venv --python /usr/local/bin/python3 /opt/vision-guard/.venv \
    && uv pip install \
         --python /opt/vision-guard/.venv/bin/python \
         "pypdf==${PYPDF_VERSION}" \
    && uv venv --python /usr/local/bin/python3 /opt/jellyseerr-mcp/.venv \
    && uv pip install \
         --python /opt/jellyseerr-mcp/.venv/bin/python \
         "httpx==${JELLYSEERR_MCP_HTTPX_VERSION}" \
         "python-dotenv==${JELLYSEERR_MCP_DOTENV_VERSION}" \
         "rich==${JELLYSEERR_MCP_RICH_VERSION}" \
         "mcp==${JELLYSEERR_MCP_SDK_VERSION}" \
    && uv venv --python /usr/local/bin/python3 /opt/audiobookshelf-mcp/.venv \
    && uv pip install \
         --python /opt/audiobookshelf-mcp/.venv/bin/python \
         "audiobookshelf-mcp[mcp]==${AUDIOBOOKSHELF_MCP_VERSION}" \
         "agent-utilities[mcp]==${AUDIOBOOKSHELF_MCP_AGENT_UTILITIES_VERSION}" \
         "python-dotenv==${AUDIOBOOKSHELF_MCP_DOTENV_VERSION}" \
    && /opt/vision-guard/.venv/bin/python \
         /opt/vision-guard/bin/test_vision_guard.py \
    && rm /opt/vision-guard/bin/test_vision_guard.py \
    && site_packages="$(/opt/gptr-mcp/.venv/bin/python -c 'import sysconfig; print(sysconfig.get_paths()["purelib"])')" \
    && sed -i '1i from typing import Any, List, Dict' \
         "${site_packages}/gpt_researcher/actions/query_processing.py" \
    && cd /opt/gptr-mcp \
    && .venv/bin/python -c 'import asyncio; from server import mcp; names = {t.name for t in asyncio.run(mcp.list_tools())}; assert {"start_research", "research_status"} <= names, names' \
    && command -v mcp-server-filesystem \
    && command -v vikunja-mcp \
    && command -v gmail-mcp \
    && command -v google-calendar-mcp \
    && command -v gcloud-mcp \
    && command -v mcp-arr \
    && command -v navidrome-mcp \
    && command -v mcp-grafana \
    && command -v kubernetes-mcp-server \
    && command -v github-mcp-server \
    && /opt/jellyseerr-mcp/.venv/bin/python -c 'import sys; sys.path.insert(0, "/opt/jellyseerr-mcp"); from jellyseerr_mcp.server import mcp' \
    && /opt/audiobookshelf-mcp/.venv/bin/python -c 'from audiobookshelf_mcp.mcp_server import get_mcp_instance; server, _, _ = get_mcp_instance(); assert server is not None' \
    && test -x /opt/audiobookshelf-mcp/.venv/bin/audiobookshelf-mcp \
    && test -x /usr/bin/gcloud-mcp \
    && /opt/google-cloud-sdk/bin/gcloud --version \
    && chmod 0755 /opt/vision-guard/bin/gcloud /usr/local/bin/start-gcloud-mcp /usr/local/bin/jellyseerr-mcp \
    && test -x /opt/actual-mcp/build/index.js \
    && chown -R 1000:1000 /opt/gptr-mcp /opt/actual-mcp /opt/jellyseerr-mcp

# Patch: install home-server-sse-keepalive.js at the front of MCPHub's
# initMiddlewares so every text/event-stream response keeps ticking while a
# long tool call runs. Both sed substitutions are grep-verified fail-closed,
# node --check proves the patched module still parses, and the smoke test
# exercises the middleware over a real socket before the test file is removed.
RUN sed -i "s|import { i18nMiddleware } from './i18n.js';|import { i18nMiddleware } from './i18n.js';\nimport { sseKeepaliveMiddleware } from './home-server-sse-keepalive.js';|" \
        /app/dist/middlewares/index.js \
    && grep -Fq "import { sseKeepaliveMiddleware } from './home-server-sse-keepalive.js';" \
        /app/dist/middlewares/index.js \
    && sed -i "s|export const initMiddlewares = (app) => {|export const initMiddlewares = (app) => {\n    app.use(sseKeepaliveMiddleware);|" \
        /app/dist/middlewares/index.js \
    && grep -Fq "app.use(sseKeepaliveMiddleware);" /app/dist/middlewares/index.js \
    && node --check /app/dist/middlewares/index.js \
    && node /app/dist/middlewares/sse-keepalive.test.mjs \
    && rm /app/dist/middlewares/sse-keepalive.test.mjs

USER 1000:1000
