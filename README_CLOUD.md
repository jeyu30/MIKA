# MIKA public cloud web app

This adds a browser-based chat interface without replacing the Windows desktop app.

## Deploy on Hugging Face Spaces

1. Sign in at https://huggingface.co/.
2. Create a new Space. Choose **Gradio** SDK and **Public** visibility.
3. Copy `cloud_app.py` and `requirements.txt` from this GitHub repository into the Space repository.
4. Open Space **Settings → Variables and secrets** and add a secret named `HF_TOKEN`. Use a Hugging Face access token permitted to call Inference Providers.
5. Optionally add a variable `MIKA_MODEL` set to a model supported by your account's Inference Providers. Default: `Qwen/Qwen2.5-7B-Instruct`.
6. Wait for the build, then open the public Space URL.

Never commit `HF_TOKEN` to GitHub or expose it in browser code. Public visitors can use the Space, so monitor provider usage and quotas. Public Space source code is visible.

## Boundaries

- This is a public chat demo, not the Windows desktop agent.
- It cannot access a visitor's computer, local files, screen, mouse, keyboard, or installed apps.
- No desktop automation tools are exposed.
- Chat context is limited to the current browser session; there is no account-based persistent history.
- Public access is subject to hosting and inference-provider quotas.

## Local smoke test

```bash
python -m pip install -r requirements.txt
python cloud_app.py
```
Set `HF_TOKEN` in the environment before starting the app.
