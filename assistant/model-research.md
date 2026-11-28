# Local model research

The first candidates are Qwen3 0.6B and 1.7B. Qwen's model cards describe agent and tool-calling use. The 0.6B profile is the low-memory candidate; the 1.7B profile is a quality comparison for systems with more RAM. Both need real latency, quality, and tool-call measurements on old Intel and AMD hardware before either is called supported.

llama.cpp is the first runtime candidate because it runs quantized GGUF models on CPU and exposes an OpenAI-compatible local server with function calling. The server must bind only to 127.0.0.1. The model can suggest a tool call, but Elysium's typed tool gate decides whether it is valid and the OS approval layer controls every system change.

The model download location, license review for the exact quantized artifact, checksum, and CPU feature requirements remain to be selected. Elysium should not silently download or run an unverified model file.

Sources:

- Qwen3 0.6B model card: https://huggingface.co/Qwen/Qwen3-0.6B
- Qwen3 1.7B model card: https://huggingface.co/Qwen/Qwen3-1.7B
- llama.cpp server documentation: https://github.com/ggml-org/llama.cpp/tree/master/tools/server
- llama.cpp function-calling guide: https://github.com/ggml-org/llama.cpp/blob/master/docs/function-calling.md
