# Learning

Arithmetic utilities used to learn CI/CD with GitHub Actions.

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

## Pipeline

The [workflow](.github/workflows/python-app.yml) runs on pushes to `main`,
version tags matching `v*`, and pull requests targeting `main`.

1. **CI (`build`):** install dependencies, lint with flake8, and run pytest.
   Lint errors and test failures fail the job.
2. **Release preparation (`release`):** after CI passes, build a wheel and source
   distribution, validate their metadata with `twine check --strict`, install the
   wheel in a clean virtual environment, and smoke-test all four arithmetic
   functions plus division by zero.
3. **Artifact upload:** save both distributions as a GitHub Actions artifact
   named `python-package-<run number>-<run attempt>`. Missing files fail the step.

Tags such as `v0.2.0` set the package version to `0.2.0`; other runs use
`0.1.<run number>`. Every configured step must succeed. The release job also
runs on pull requests; no publishing credentials are needed.

To download a package, open **Actions > Python application > the successful
run > Artifacts**.

## Deployment status

This pipeline prepares a verified release artifact. It does **not** deploy a
running application or publish to PyPI. The previous PyPI publishing job failed
because PyPI had no matching Trusted Publisher, and package publishing was not
the intended deployment target.

The calculator now provides a runnable application. Hosting deployment will be
added after a platform is chosen. Its job must depend on the successful CI and
release checks.