Getting Started on a linux machine:

1. Install Docker, if it's not already installed
2. Test if you can run docker as a non-root user:
   ```sh
   docker ps
   ```
   If you get an error, then add your user to the `docker group:
   ```sh
   sudo groupadd docker
   sudo usermod -aG docker $USER
   newgrp docker
   ```
3. Allow your Docker container to access your X11 display server (necessary for GUI applications).
    Open a terminal and run:
    ```sh
    xhost +local:docker
    ```
    You can add this to your `~/.bashrc` so you don't have to run it each time:
    ```sh
    echo 'xhost +local:docker' >> ~/.bashrc
    ```
4. Add execute permission to scripts files:
    `chmod +x ./src/scripts/*.sh`
5. Then, simply run: 
    ```sh
    docker compose exec app bash
    ```