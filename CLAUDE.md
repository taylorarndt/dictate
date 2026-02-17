# Dictate - Project Guidelines

## Core Principles
- **Always local-first.** No cloud APIs, no paid dependencies. Users should never have to pay for anything.
- **Open source.** This project will be open source. Keep dependencies open and permissive.
- **Apple Silicon optimized.** Leverage MLX ecosystem for on-device ML inference.
- **No cloud LLM APIs** (OpenAI, Anthropic, etc.) - always prefer local models (MLX-LM, Ollama, etc.)
- **Lightweight by default.** Always consider users with lighter systems (8GB RAM or less). Default to the smallest model that gets the job done (e.g. 1.5B for the refiner). Larger models (3B, 7B) should be optional, never the default. Don't change what's working just to chase marginal quality gains at the cost of accessibility.
- **MIT licensed.** Will be published on GitHub as open source.
