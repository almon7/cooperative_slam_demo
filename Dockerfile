FROM osrf/ros:foxy-desktop
RUN apt-get update && apt-get install -y \
    mesa-utils \
    libgl1-mesa-glx \
    && rm -rf /var/lib/apt/lists/*

RUN echo "source /opt/ros/foxy/setup.bash" >> ~/.bashrc

