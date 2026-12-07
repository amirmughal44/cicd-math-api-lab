# Math API CI/CD pipeline

```mermaid
flowchart TD
  PR[Feature branch and pull request] --> TEST[Lint, tests and coverage matrix]
  TEST --> IMG[Docker build and health check]
  IMG --> LOAD[k6 latency and error gates]
  LOAD --> MERGE[Review and merge to main]
  MERGE --> CI[CI on main]
  CI --> GHCR[Publish SHA and latest tags]
  GHCR --> STAGE[Staging simulation and smoke test]
  STAGE --> APPROVAL{Production approval}
  APPROVAL -- Approved --> PROD[Production simulation and smoke test]
  APPROVAL -- Pending or rejected --> HOLD[Production job held]
  ROLLBACK[Manual rollback with a published SHA] --> APPROVAL
```

## Pull requests and CI

Main requires a pull request and a passing `Tests` check. The matrix runs the unit tests under Python 3.12 and 3.13. Both jobs run Ruff, check the 80% line coverage floor and upload their coverage reports. The stable `Tests` job depends on the matrix. The container job builds the application as a non-root image and checks its HTTP health response. `Performance gate` runs k6 against loopback with a p95 limit of 500 ms and an error rate under 1%. The combined `Merge gate` runs after the required jobs succeed.

## Release, configuration and approval

`Publish image` checks the upstream result, originating repository, `main` branch and push event. It checks out the precise upstream SHA and publishes both immutable-by-convention SHA tags and a moving `latest` tag. The job uses GitHub's short-lived `GITHUB_TOKEN` for GHCR. `Deploy image` pulls the specific published SHA, then starts and smoke-tests a container in each environment. The production environment requires a reviewer. In this lab, the environments are simulated by temporary GitHub-hosted runner containers.

| Scope | Name | Usage |
| --- | --- | --- |
| Repository secret | `LAB_MESSAGE` | Confirm repository secret availability without printing it. |
| Repository variable | `LAB_LABEL` | Non-sensitive label printed by the CI configuration check. |
| Environment secret | `LAB_MESSAGE` | Separate staging and production values, passed through to the container. |

## Rollback and experiments

Open **Deploy image** in Actions and select **Run workflow** on `main`. Enter the full previous published SHA. The production job waits for the same environment approval, pulls that exact tag, then checks the status, environment and release value. The SHA identifies the released source version and the registry tag resolves to the built image for that version.

**Performance lab experiments** is a manual workflow. Pass the earlier image's SHA to compare it with the current Docker build. Separate jobs collect stress, spike and soak measurements in their own loopback-only runner environments.
