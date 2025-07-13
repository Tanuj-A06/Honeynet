#Cowrie is Python-based
FROM python:3.9-slim-buster

# LABEL maintainer="Your Name <your.email@example.com>"
LABEL description="Docker image for SSH/Telnet in the Honeypot."

# To avoid prompts non-interractive mode is enabled.
ENV DEBIAN_FRONTEND=noninteractive

# Install necessary system dependencies for Cowrie including build-essentials, git, libssl-dev, libffi-dev, etc.
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    git \
    supervisor \
    build-essential \
    libssl-dev \
    libffi-dev \
    python3-dev \
    python3-pip \
    virtualenv \
    openssh-server \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Create a dedicated user for Cowrie
RUN useradd -m cowrie

# Set up Cowrie's directory
WORKDIR /home/cowrie/cowrie

# Clone Cowrie from its official repo
RUN git clone https://github.com/cowrie/cowrie.git .

# Create and activate a virtual env
RUN virtualenv --python=python3 env
RUN . env/bin/activate

# Install Python dependencies for Cowrie
RUN pip install --no-cache-dir -r requirements.txt

# Configure Cowrie (copy default config, or a custom one if available)
# If you have a custom cowrie.cfg, place it in the same directory as the Dockerfile
# and uncomment the COPY line. Otherwise, Cowrie uses its default.
COPY ./cowrie.cfg etc/cowrie.cfg
# If no custom config, you might just copy the example:
# RUN cp etc/cowrie.cfg.dist etc/cowrie.cfg

# Modify permissions for Cowrie to run
RUN chown -R cowrie:cowrie /home/cowrie/cowrie

# Expose internal ports for SSH and Telnet(2222 and 2223), mapping host ports done in .yml file.
EXPOSE 2222
EXPOSE 2223

# Switch to the cowrie user
USER cowrie

# Command to run Cowrie (using twistd)
CMD ["/home/cowrie/cowrie/bin/cowrie", "start"]

# Alternative: using supervisor if you have multiple processes or need more control
# ENTRYPOINT ["/usr/bin/supervisord", "-c", "/etc/supervisor/conf.d/cowrie.conf"]