# Learning

Arithmetic utilities used to learn CI/CD with GitHub Actions.

## Production

The live calculator is available at [http://130.141.175.242:5051/](http://130.141.175.242:5051/).
Merges to `main` are deployed automatically after CI passes.

## Calculator UI

From the repository root, create and activate a virtual environment (skip
creation if `.venv` already exists), install the project, and start the UI:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m flask --app calculator_ui run --port 5000
```

On a local machine, open http://127.0.0.1:5000. In VS Code Remote SSH, open
the **Ports** panel, forward port **5000**, then use the forwarded address to
open the page. Enter two numbers and click **Add**, **Subtract**, **Multiply**,
or **Divide**. Invalid input and division by zero display an error.

Stop the server with **Ctrl+C** in its terminal. This is a development server,
not a production deployment.

Run the arithmetic and UI tests with `python -m pytest tests/test_main.py`.

## Run with Docker

From the repository root, build the image and start the calculator:

```bash
docker build -t learning-calculator .
docker run -d --name learning-calculator --restart unless-stopped \
  -p "${BIND_IP:-127.0.0.1}:5051:5000" learning-calculator
```

By default, open [http://127.0.0.1:5051/](http://127.0.0.1:5051/) on the Docker
host. In VS Code Remote SSH, forward port **5051** to preview it locally.
For team access, set `BIND_IP` to the approved host interface address and use
port **5051** on that address. The container uses Waitress over plain HTTP with
no login. Restrict access to the intended network at the firewall; binding to
a host interface alone does not enforce VPN-only access.

Use `docker logs learning-calculator` to check logs and
`docker stop learning-calculator` to stop it. To start the existing container
again, run `docker start learning-calculator`. To deploy a rebuilt image, stop
and remove the old container, then rebuild and run it again:

```bash
docker stop learning-calculator
docker rm learning-calculator
docker build -t learning-calculator .
docker run -d --name learning-calculator --restart unless-stopped \
  -p "${BIND_IP:-127.0.0.1}:5051:5000" learning-calculator
```

## Pipeline

The [workflow](.github/workflows/python-app.yml) runs on pushes to `main` and
pull requests targeting `main`.

1. **CI (`build`):** install dependencies, lint with flake8, and run pytest.
   Lint errors and test failures fail the job.
2. **Deployment (`deploy`):** after `build` passes on a push to
   `main`, build the Docker image on the `learning-deploy` self-hosted runner,
   replace the running calculator container, and check its HTTP response.
   Pull requests only run CI and do not use the self-hosted runner.

## Deployment

For a step-by-step walkthrough you can adapt to another project, see the
[direct deployment guide](DEPLOYMENT.md).

Merging a pull request to `main` triggers deployment after CI succeeds. The
deploy job requires the repository's
`learning-deploy` self-hosted runner to be online and able to use Docker. It
binds the app to `130.141.175.242:5051`; if the new container fails its HTTP
check, the previous container is restored. Pull-request checks run on GitHub's
hosted runners and do not execute on the deployment server.

```text
GitHub (cloud)                          Your server (130.141.175.242)
──────────────                          ─────────────────────────────
push to main (usually a PR merge)
   │
   ├─ build job (GitHub machine)
   │    lint + tests
   │        │ pass
   ▼        ▼
deploy job queued  ◄──── checks for jobs ── runner service (learning-deploy)
                   ───── sends job ───────►   checkout → docker build →
                                               swap containers → health check
                                                       │
                                                       ▼
                                               live at :5051
```

### Deployment and rollback

The deploy job builds the new Docker image while the current container continues
serving traffic on port `5051`. It then renames and stops the current container
as `learning-calculator-rollback` and starts the new container on port `5051`.
The backup container is stopped.

- **Health check succeeds:** keep the new container and remove the stopped
  rollback container.
- **Starting the new container or its health check fails:** remove the failed
  container, rename the backup to `learning-calculator`, restart it on port
  `5051`, and fail the deployment job.

The Docker image is tagged with the deployed commit SHA. Removing the old
container does not remove its image.