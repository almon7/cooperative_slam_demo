# Collaborative robotic exploration

This is a fully dockerised collaborative robotic exploration app that implements good software engineering principles.

## Initial Setup
Getting Started on a linux machine:
1. Install Docker in your machine, if it's not already installed
2. Test if you can run docker as a non-root user:
   ```bash
   docker ps
   ```
   If you get an error, then add your user to the `docker group:
   ```bash
   sudo groupadd docker
   sudo usermod -aG docker $USER
   newgrp docker
   ```
3. Allow your Docker container to access your X11 display server (necessary for GUI applications).
    Open a terminal and run:
    ```bash
    xhost +local:docker
    ```
    You can add this to your `~/.bashrc` so you don't have to run it each time:
    ```bash
    echo 'xhost +local:docker' >> ~/.bashrc
    ```
4. Copy pre-commit hooks and add execute permission to scripts files:
    ```bash
    cp hooks/pre-commit .git/hooks/pre-commit
    chmod +x ./git/hooks/pre-commit
    ```
5. Copy `sample.env` as `.env` and populate the env variables

## Usage

#### Start the container
    ```bash
    docker compose up --build
    ```
#### Run the app
    ```bash
    make run
    ```
#### Aliases
    Some useful aliases are provided. To use them in a shell instance, run:
    ```bash
    source aliases
    ```
    You can also add these to your `~/.bashrc`
#### Pre-Commit checks
    You can skip these, use the `--no-verity` flag when committing.




