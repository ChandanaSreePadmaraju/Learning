# Learning

Arithmetic utilities used to learn CI/CD with GitHub Actions.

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

Hosting deployment will be added after a platform and runnable application are
chosen. Its job must depend on the successful CI and release checks.