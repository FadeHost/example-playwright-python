# Playwright (Python) on FadeHost

[![Deploy to FadeHost](https://fadehost.com/deploy-button.svg)](https://laplace.fadehost.com/register?intent=app&repo=https://github.com/FadeHost/example-playwright-python)

Headless Chromium with Playwright for Python, packaged to run on FadeHost app
hosting. It opens a page every few minutes and prints its title and the size of
a screenshot. Use it as the base for a scraper, a bot command that takes
screenshots, or anything else that needs a real browser.

Chromium needs system libraries that the shared app runtime does not include,
so this app is built from its own `Dockerfile`. Dockerfile builds are part of
the paid app plans.

```
Dockerfile         Python, Playwright, Chromium and its system libraries
main.py            the app: start the browser once, check a page on a schedule
requirements.txt   Python packages (Playwright is pinned here)
```

## Deploy it

1. Fork this repository, or press the button above to use it as it is.
2. Create an app from the repository on a paid plan (Starter's 1 GB of RAM is plenty).
3. On the app's **Settings** tab, under **Builds**, choose **Dockerfile in the repository**, then press **Build now**.
4. When the build is done, press **Redeploy** if the app is not running yet. The console prints `Chromium ... started` and then one line per check.

Turn on **Auto-deploy on push** for the app and every push builds a new image.
The app keeps running the previous image until a build succeeds.

## Settings

| Variable | Default | What it does |
| --- | --- | --- |
| `TARGET_URL` | `https://example.com` | The page to open |
| `INTERVAL_SECONDS` | `300` | Seconds between checks |

## Using it in your own bot

- Add your own packages to `requirements.txt` (discord.py, python-telegram-bot and so on) and replace `check()` in `main.py`, or copy the `Dockerfile` into your project and change the last line to start your bot.
- Launch Chromium with `--no-sandbox` and `--disable-dev-shm-usage`, as `main.py` does. The app container is sandboxed already, and its `/dev/shm` is small.
- Start the browser once and open a new context for each job. Starting Chromium for every command is slower and uses more memory.
- If your bot opens addresses that its users send, check them first: allow only `http` and `https`, and refuse addresses that point at private or local networks.
- The app runs as an unprivileged user with a read only root filesystem. Keep files you need under `/data`, and temporary files under `/tmp`.

## Running it locally

    docker build -t example-playwright-python .
    docker run --rm -e INTERVAL_SECONDS=30 example-playwright-python

## License

MIT
