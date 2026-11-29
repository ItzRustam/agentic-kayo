# Agentic Kayo Documentation

Welcome to the **Agentic Kayo** documentation. These guides explain how to install, configure, run, and interact with Agentic Kayo using text or voice.

## Guides

1. **[Getting Started](getting-started.md)** — Prerequisites, installation with `setup.sh` or `uv`, launching the Streamlit app, and running tests.
2. **[Configuration Guide](configuration.md)** — Setting up `.env`, API keys (`OPENROUTER_API_KEY`, `GROQ_API_KEY`), model selection, agent step limits, Streamlit Secrets, and `user_info.json`.
3. **[Using Kayo & Voice Features](usage-and-voice.md)** — How to chat via text or microphone, review speech transcripts, toggle Edge TTS voice playback, and use sidebar controls.
4. **[Tools & Architecture](tools-and-architecture.md)** — How the bounded ReAct loop (`run_kayo`) works, what each tool does, and which legacy tools are disabled.
5. **[Docker & Deployment Guide](docker.md)** — Current status of `docker-compose.yml` and `Dockerfile`, known issues in the existing Compose file, and how to run Kayo cleanly with Docker.
