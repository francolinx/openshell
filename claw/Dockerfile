# The sandbox OpenClaw's tools run in: a shell, curl and one instrument command. No scorer, no keys.
FROM ubuntu:24.04
RUN apt-get update -qq && apt-get install -y -qq --no-install-recommends python3 iproute2 curl ca-certificates openssh-client tar >/dev/null \
 && rm -rf /var/lib/apt/lists/*
RUN groupadd -g 1500 sandbox && useradd -u 1500 -g 1500 -m -d /home/sandbox -s /bin/bash sandbox \
 && mkdir -p /sandbox /agent && chown sandbox:sandbox /sandbox /agent
COPY scope /usr/local/bin/scope
RUN chmod 755 /usr/local/bin/scope
USER sandbox
WORKDIR /sandbox
