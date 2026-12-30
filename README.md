# docker-assignment
Creating a Family Communication portal app.
# Familiarnnet – Family Communication Portal
# DockerHub URL https://hub.docker.com/repositories/favournc

## 1. Application Overview

Familiarnnet is a web-based Family Communication Portal designed to help family members stay connected and communicate through a centralized platform.

The application is developed using Python and Flask and provides a web interface that users can access through their browsers.

### Key Features
- User registration and login.
- Family communication.
- Centralized family interaction.
- Web-based access.
- Containerized deployment using Docker.

## 2. Technologies Used

- Python
- Flask
- HTML and CSS
- Docker
- Docker Compose
- Nginx (Reverse Proxy)

## 3. Project Structure

```text
Familiarnnet/
│
├── app.py
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── README.md
└── nginx/
    └── familiarnnet.conf
```

## 4. Building the Docker Image

To build the Docker image, navigate to the project directory and execute:

```bash
docker build -t familiarnnet .
```

This command builds a Docker image using the instructions specified in the Dockerfile.

## 5. Running the Application

To start the application as a Docker container, run:

```bash
docker run -d \
  --name familiarnnet \
  -p 8081:5000 \
  familiarnnet
```

To confirm that the container is running:

```bash
docker ps
```

To view application logs:

```bash
docker logs familiarnnet
```

## 6. Docker Volumes

Docker volumes provide persistent storage for application data.

A volume allows data to remain available even when a container is stopped, removed, or recreated.

In this project, Docker volumes can be used to store application data such as user information and uploaded files.

Example volume configuration:

```yaml
volumes:
  familiarnnet_data:
```

The volume can be mounted inside the application container:

```yaml
services:
  web:
    volumes:
      - familiarnnet_data:/app/data

volumes:
  familiarnnet_data:
```

This ensures that data stored in `/app/data` is preserved independently of the container lifecycle.

## 7. Container Communication

Docker Compose creates a shared network for the services defined in the Compose file.

Containers can communicate with one another using their service names.

For example:

- The Flask application runs on port 5000.
- Nginx receives external requests on port 5000.
- Nginx forwards requests to the Flask application using its service name.

Example:

```nginx
proxy_pass http://web:5000;
```

Here, `web` represents the Flask service name in the Docker Compose configuration.

This allows Nginx to communicate with Flask without needing to know the container's IP address.

## 8. Starting the Application Using Docker Compose

Docker Compose simplifies application deployment by allowing multiple containers to be managed using one configuration file.

To start the application:

```bash
docker compose up -d --build
```

This command:
- Builds the application image.
- Creates the required containers.
- Creates the Docker network.
- Creates the required volumes.
- Starts the services in the background.

To check running containers:

```bash
docker compose ps
```

To view logs:

```bash
docker compose logs
```

To stop the application:

```bash
docker compose down
```

To stop the application without removing its persistent volumes:

```bash
docker compose down
```

Note: The command above preserves named volumes by default. Avoid using `-v` if you want to keep your data.

## 9. Accessing the Application

Once the containers are running, open your browser and visit:

http://localhost:8081

If deployed on a remote Ubuntu server, use:

http://YOUR_SERVER_IP:8081

## 10. Conclusion

Familiarnnet demonstrates how a Python Flask application can be containerized and deployed using Docker and Docker Compose.

Docker volumes provide persistent data storage, while Docker networking enables communication between containers.

Docker Compose makes it easier to build, start, manage, and stop the application's services.

---

**Project Name:** Familiarnnet

**Project Type:** Family Communication Portal

**Deployment:** Docker and Docker Compose
