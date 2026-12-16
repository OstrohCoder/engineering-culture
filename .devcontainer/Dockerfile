FROM mcr.microsoft.com/devcontainers/python:1-3.12-bookworm

# Репозиторій Yarn у базовому образі має застарілий ключ і ламає apt-get update
# під час встановлення features. Yarn цьому проєкту не потрібен.
RUN rm -f /etc/apt/sources.list.d/yarn.list
