# Direct deployment with GitHub Actions and Docker

This guide explains how we went from running the calculator manually to
deploying it automatically after a merge. Use the
[working workflow](.github/workflows/python-app.yml) as a template for your
own repository.

```text
Pull request to main -> lint and tests on a GitHub-hosted runner
Push to main         -> lint and tests -> deploy on the Linux server
                                          build -> swap -> health check
```

## 1. Prepare the server

- Use an approved Linux host with Docker running and `curl` installed. You
  need permission to manage the server and add runners to the GitHub repo.
- Allow outbound HTTPS to GitHub and access to the image and package sources
  the Docker build uses. GitHub doesn't need inbound SSH access to the server.
- Choose the host address and port that clients should use. This project
  publishes host port `5051` to container port `5000`. The app has no login
  and serves plain HTTP, so restrict access to the intended network.

Use a private repository and a trusted, preferably dedicated deployment host.
A runner executes workflow code on that host, and access to a standard system
Docker daemon is effectively root access. A non-root runner account alone
doesn't remove that risk. Keep PR jobs on GitHub-hosted runners, restrict who
can change workflows, and protect `main` where your GitHub plan supports it.

## 2. Build and run the app manually first

The [Dockerfile](Dockerfile) installs the app and its dependencies and starts
Waitress on port `5000` as a non-root user. On a fresh host with port `5051`
available, run these commands from the repository root:

```bash
docker build -t learning-calculator:manual .
docker run -d --name learning-calculator --restart unless-stopped \
  -p 127.0.0.1:5051:5000 learning-calculator:manual
curl --fail --show-error http://127.0.0.1:5051/
```

This example binds to loopback for a local smoke test. For an approved network
deployment, use the chosen host interface instead. Don't start a second
container with the same name if the app is already running. Once the manual
setup works, the pipeline will use the same container name so it can replace it.

## 3. Register the self-hosted runner

1. On GitHub, go to **Settings > Actions > Runners > New self-hosted runner**.
   The [GitHub setup guide with screenshots](https://docs.github.com/en/actions/how-tos/manage-runners/self-hosted-runners/add-runners#adding-a-self-hosted-runner-to-a-repository)
   shows where to find these controls.
2. Choose **Linux** and the server's architecture. `uname -m` reports
   `x86_64` for **x64** and `aarch64` for **ARM64**. This project's workflow
   targets x64.
3. On the server, under the intended non-root runner account, run GitHub's
   generated download, checksum verification, extraction and `./config.sh`
   commands. Name the runner `learning-deploy`, add the custom label `deploy`,
   and accept the default work directory.
4. Run `./run.sh` and confirm the runner appears **Idle** in GitHub. Stop the
   foreground process with `Ctrl+C`. On a systemd host, have the server admin
   [install and start it as a service](https://docs.github.com/en/actions/how-tos/manage-runners/self-hosted-runners/configure-the-application)
   so it stays online after logout or reboot. Check for **Idle** again and
   confirm the service account can run `docker info`.

**Credentials:** The `./config.sh` command includes a short-lived
registration token that expires after one hour. Use it on the server only;
don't paste it into chat, screenshots, or source control. This setup doesn't
require adding an SSH key or repository secret: the runner connects out to
GitHub, and the Docker image stays on the server.

## 4. Add the workflow

Copy [the workflow](.github/workflows/python-app.yml) to the same path in your
repository. Adjust the Python setup, dependency installation and test command
for your app. For a different host or app, also adjust the runner labels,
container and image names, Docker port mapping and health-check URL together.
Use your own host address, not the address from this project's workflow.

| Setting | What it does |
| --- | --- |
| `pull_request` and `push` targeting `main` | Runs lint and tests on PRs and on the resulting `main` commit. |
| `build` on `ubuntu-latest` | Runs flake8 and pytest on a GitHub-hosted machine. |
| `deploy` with `needs: build` | Deploys only after CI passes. Its `if` condition allows pushes to `main`, including PR merges and direct pushes, but not PR runs. |
| `runs-on: [self-hosted, Linux, X64, deploy]` | Sends deployment to a matching runner on the server. |
| Deployment concurrency group | Prevents two deployments from replacing the same container at the same time. |

We removed an earlier package-release job because deployment builds directly
from the checked-out commit. It doesn't consume a Python package artifact or
push an image to a registry.

## 5. Understand what the runner does

1. Checks out the commit that triggered the workflow and builds
   `learning-calculator:<commit SHA>` while the existing app is still serving.
   A build failure leaves the running container untouched.
2. Renames the old container to `learning-calculator-rollback` and stops it.
   The backup is a stopped container, not a second instance on port `5050`.
3. Starts the new container on the same host port, `5051`, and retries an HTTP
   request to the app to check that it responds.
4. On success, keeps the new container and removes the stopped backup. If
   startup or the HTTP check fails, it removes the failed replacement and
   restarts the previous container if there was one. The job reports failure
   even when rollback succeeds.

There is a brief interruption during the swap. This is not zero-downtime
deployment, and the HTTP check only verifies that the page responds.

## 6. Verify the first deployment

1. Open a PR with a small visible change. Confirm **build** passes and
   **Deploy calculator** doesn't run on the PR.
2. Merge it. Under **Actions > Python application**, open the run for the
   `main` commit and confirm **build** and **Deploy calculator** both succeed.
3. On the deployment host, compare the running image tag with that run's
   commit SHA:

   ```bash
   docker inspect --format '{{.Config.Image}}' learning-calculator
   ```

4. Open the configured app URL and confirm the visible change. If a tab was
   already open, reload it or open a fresh tab.

If deployment stays queued, check that the runner is online and its labels
match. If it fails, open the **Deploy calculator** job log. A leftover
`learning-calculator-rollback` container blocks the next deployment; inspect
both containers before removing anything so you don't lose the last working
version.
