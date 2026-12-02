FROM jenkins/jenkins:lts-jdk17
USER root
RUN apt-get update && apt-get install -y --no-install-recommends \
      git curl ca-certificates gnupg python3 python3-venv python3-pip \
    && rm -rf /var/lib/apt/lists/*

# Node.js 22 (necesario para instalar Bob Shell con npm)
RUN curl -fsSL https://deb.nodesource.com/setup_22.x | bash - \
    && apt-get install -y --no-install-recommends nodejs \
    && rm -rf /var/lib/apt/lists/*

# Instalar Bob Shell (por defecto: npm install -g @ibm/bob; configurable via build arg)
ARG BOB_INSTALL_CMD="npm install -g @ibm/bob"
RUN sh -c "$BOB_INSTALL_CMD"

# Permite a git leer /repo (montado desde el host, con otro dueño)
RUN git config --system --add safe.directory '*'

USER jenkins
COPY plugins.txt /usr/share/jenkins/ref/plugins.txt
RUN jenkins-plugin-cli --plugin-file /usr/share/jenkins/ref/plugins.txt
