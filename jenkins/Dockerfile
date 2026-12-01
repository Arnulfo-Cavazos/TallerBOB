FROM jenkins/jenkins:lts-jdk17
USER root
RUN apt-get update && apt-get install -y --no-install-recommends \
      git curl ca-certificates python3 python3-venv python3-pip \
    && rm -rf /var/lib/apt/lists/*

# Instalar Bob Shell (comando oficial via build arg)
ARG BOB_INSTALL_CMD
RUN sh -c "$BOB_INSTALL_CMD"

# Permite a git leer /repo (montado desde el host, con otro dueño)
RUN git config --system --add safe.directory '*'

USER jenkins
COPY plugins.txt /usr/share/jenkins/ref/plugins.txt
RUN jenkins-plugin-cli --plugin-file /usr/share/jenkins/ref/plugins.txt
