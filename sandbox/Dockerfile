FROM ubuntu:24.04
RUN apt-get update -qq && apt-get install -y -qq --no-install-recommends python3 iproute2 curl ca-certificates >/dev/null \
 && rm -rf /var/lib/apt/lists/*
RUN groupadd -g 1500 sandbox && useradd -u 1500 -g 1500 -m -d /home/sandbox -s /bin/bash sandbox
COPY align.py /agent/align.py
USER sandbox
