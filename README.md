# Strata for Home Assistant

> **🧪 Experimental fork.** This is a fork of [**tiandeklerk/Home-Assistant-Strata**](https://github.com/tiandeklerk/Home-Assistant-Strata), the original integration for the local [Strata](https://github.com/Niko1221/Strata) LLM server. This fork is used to experiment with improvements and custom extensions. Changes that are generally useful are intended to flow back to the original author via pull requests — upstream contributions and re-integration are explicitly welcome.

A [HACS](https://hacs.xyz) custom integration for [Strata](https://github.com/Niko1221/Strata), the local LLM server that
runs a large model on your own gaming PC.

- **Assist conversation agent**: use Strata as the brain of your voice assistant, optionally with control of your devices.
- **Status sensors**: state (unloaded / idle / reading / generating), answer and prompt speed, requests, queue, GPU load,
  temperature, power, VRAM and RAM use, uptime, context size.
- **Model loaded / busy** binary sensors.
- **Load / unload buttons**: free the GPU for a game with one press (for example from an automation).
- **Token totals**: input, output and cache tokens accumulated since the integration started counting (persisted
  across Home Assistant and Strata restarts), plus a **Reset token totals** button that zeroes them.
- **Last request**: input/output/cache tokens, duration and expert cache hit rate of the most recent request.
- **Live progress** (disabled by default): prompt read/total, generated tokens and phase of the running request.

Everything stays on your network.

## Install

1. HACS → ⋮ → **Custom repositories** → add the repository URL below, type **Integration**:
   - this experimental fork: `https://github.com/Popoboxxo/Home-Assistant-Strata`
   - original, stable version: `https://github.com/tiandeklerk/Home-Assistant-Strata`
2. Install **Strata**, restart Home Assistant.
3. **Settings → Devices & services → Add integration → Strata**.

## Make Strata reachable

By default Strata listens on `127.0.0.1` only. On the PC that runs it, start it so other devices can connect, with a key:

```
START-HERE.bat --setup --host 0.0.0.0 --api-key <secret>
```

(Linux: `./setup.sh --setup --host 0.0.0.0 --api-key <secret>`). Then enter the PC's IP address, port `8080` and the key
in Home Assistant. Allow the port in the PC's firewall. Don't expose Strata to the internet.

## Use it as a voice assistant

**Settings → Voice assistants →** pick your assistant → set **Conversation agent** to **Strata**.
Open the integration's **Configure** to set the instructions, the answer length and whether the model may control
Home Assistant (**Control Home Assistant → Assist**). Tool calling needs a model that supports it; the first answer
after Strata was idle can take a while if the model has to be loaded.

## Notes

- Strata answers one request at a time; others wait their turn (see the *Queued requests* sensor).
- Token totals come from `/metrics` (`totals`). Strata's own counters start at zero again when the server restarts, so
  the integration adds up the differences and keeps the sums in its storage. The *Reset token totals* button zeroes
  these sums.
- *Load model* / *Unload model* return an error while a request is running.
- Sensors use `/v1/status` and `/metrics`. GPU/RAM sensors are empty if Strata has no hardware telemetry.
- Refresh rates are configurable per group in the integration options: *Status refresh* (2–300 s, default 10), *Live progress
  refresh* (1–60 s, default 3) and *Hardware refresh* (2–600 s, default 15). When all three are equal every poll
  updates every sensor; different values stagger the updates.
- To change the server address, port, HTTPS setting or API key later, open the integration's menu and choose **Reconfigure**.
