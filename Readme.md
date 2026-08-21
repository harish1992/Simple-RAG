# [WIP]simpleRAG

This repository contains simple RAG assistant which can fetch confluence pages, use it as context and answer without hallucination.

# Development Setup for simpleRAG
Welcome to the development setup guide for the simpleRAG module. Before you begin writing code or making modifications to the module, it is essential to set up your development environment correctly. This guide will walk you through the steps to install necessary tools and configure your environment.

# Prerequisites
Ensure you have python3, pyenv, pip3 installed on your system.

# How to run
Step 1: Clone the project

```
git clone https://projecttools.nordicsemi.no/bitbucket/scm/~haku/simplerag.git
```
Step 2: Install all the requirements

```
cd SimpleRAG && pip3 install -r requirements.txt
```

Step 3: Create .env file in simpleRAG folder with following details

```
CONFLUENCE_URL=<confluence url>
USER_NAME=<your user name>
API_TOKEN=<Confluence API token>
TITLE=<PAGE title>
SPACE=<YOUR CONFLUENCE SPACE>
```

Step 4: Install ollama
```
curl -fsSL https://ollama.com/install.sh | sh
ollama pull llama3.2:3b
```

Step 5: run the read_conf.py

```
python3 read_conf.py
```
Note: langchain provides plugin to directly parse the confluence pages in form of Confluenceloader
