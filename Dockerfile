FROM ros:humble-ros-base

# Install dependencies
RUN apt-get update && apt-get install -y \
    python3-venv \
    python3-pip \
    python3-colcon-common-extensions \
    ros-humble-rviz2 \
    ros-humble-tf2-ros \
    ros-humble-tf2-geometry-msgs \
    python3-numpy \
    python3-matplotlib \
    && rm -rf /var/lib/apt/lists/*

ARG UID=1001
ARG GID=1002
RUN groupadd -g ${GID} usergroup && \
    useradd -m -u ${UID} --gid ${GID} user
USER user

# Create workspace
WORKDIR /src

ENV VENV_PATH=/home/user/venv
RUN python3 -m venv $VENV_PATH
ENV PATH="$VENV_PATH/bin:$PATH"

# Upgrade pip in the virtual environment
RUN pip install --upgrade pip

# Copy requirements and install dependencies
COPY --chown=usergroup:user ./requirements.txt requirements.txt
RUN pip3 install -r requirements.txt

# Copy source files
COPY --chown=usergroup:user src/ /src

ENV PATH="/home/user/.local/bin:${PATH}"
ENV PYTHONPATH="${PYTHONPATH}:/src"

# Build the workspace
RUN /bin/bash -c "source /opt/ros/humble/setup.bash && \
    colcon build --packages-select robot_exploration"

# Source the workspace
RUN echo "source /opt/ros/humble/setup.bash" >> ~/.bashrc
RUN echo "source /workspace/install/setup.bash" >> ~/.bashrc

# Add aliases for formatting and code checks:
RUN echo "alias format='/src/scripts/format.sh'" >> ~/.bashrc
RUN echo "alias check='/src/scripts/code-checks.sh'" >> ~/.bashrc

ENTRYPOINT ["bash", "./src/scripts/entrypoint.sh"]