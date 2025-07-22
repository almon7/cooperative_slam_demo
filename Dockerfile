FROM ros:humble-ros-base

# Install dependencies
RUN apt-get update && apt-get install -y \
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
WORKDIR /workspace

# Copy requirements and install dependencies
COPY --chown=usergroup:user ./requirements.txt requirements.txt

# Copy source files
COPY --chown=usergroup:user src/ /src


# Build the workspace
RUN /bin/bash -c "source /opt/ros/humble/setup.bash && \
    colcon build --packages-select robot_exploration"

# Source the workspace
RUN echo "source /opt/ros/humble/setup.bash" >> ~/.bashrc
RUN echo "source /workspace/install/setup.bash" >> ~/.bashrc

ENTRYPOINT ["bash", "./src/scripts/entrypoint.sh"]