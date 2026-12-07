# CI/CD Lab

## GitHub Actions for the Math API

**Repository** [amirmughal44/cicd-math-api-lab](https://github.com/amirmughal44/cicd-math-api-lab)

The Math API is a small Python JSON service for practising CI/CD. It validates signed integer input and exposes health, addition, multiplication and subtraction routes. The final feature adds division with an HTTP 400 response for a zero divisor. This report records seven labs, including actual browser captures, GitHub runs, and local test results.

### Problem statement

A shared release branch needs a repeatable way to validate application changes and trace the code that reached each environment.

### Working flow

Feature branch → protected pull request → tests and coverage → Docker smoke check → k6 → publish to GHCR → staging → approval → production simulation.

### Tools used

Python, Git, GitHub Actions, Coverage.py, Ruff, Docker, GitHub Container Registry and Grafana k6.

## Lab 1 — Git workflow and pull requests

I created a separate public repository under `amirmughal44` for the lab code. The initial `main` commit added the Python app, README and `.gitignore`. I then enabled pull-request protection for `main` and applied it to the administrator account. For the solo lab, I left pull-request review approvals off. I deleted the first three feature branches after their merges.

| Pull request | Change | Merge method |
| --- | --- | --- |
| [#1](https://github.com/amirmughal44/cicd-math-api-lab/pull/1) | Windows quick start | Merge commit |
| [#2](https://github.com/amirmughal44/cicd-math-api-lab/pull/2) | Validation description and README conflict | Squash and merge |
| [#3](https://github.com/amirmughal44/cicd-math-api-lab/pull/3) | Subtraction endpoint and consolidated README | Rebase and merge |

Both documentation branches changed the same README summary line from the same initial commit. After PR #1 merged, GitHub showed conflict markers in PR #2. I accepted both changes in the GitHub editor, marked the file resolved, and committed the resolution. PR #3 consolidated the two descriptions into one sentence.

**Local Git log** I repeated the branch and conflict sequence on the Windows checkout and ran `git log --oneline --graph --all`. The following are the local commit IDs. The links in the table identify the corresponding GitHub PRs.

```text
* 895f720 Add the subtraction endpoint
* 8617c78 Explain predictable validation errors
*   107c253 Merge quick-start guide
|\  
| * c9aa093 Document the Windows quick start
|/  
* aa702f3 Initialize the Math API and local run guide
```

**Why avoid direct commits to main?** They can bypass review and checks, leaving the shared release branch broken and making it harder to trace or revert a change.

**How do the merge options differ?** A merge commit links both histories and retains individual branch commits. Squashing combines a change into one commit, useful when its intermediate history contains corrections. Rebasing replays commits onto the base, creating a linear history while retaining individual changes with new IDs.

![GitHub repository and starter files](evidence/01-repository.jpg)

![The main rule applies to one branch](evidence/03-branch-protected.jpg)

![PR #1 merged with a merge commit](evidence/04-pr1-merged.jpg)

![GitHub conflict editor for PR #2](evidence/06-conflict-markers.jpg)

![PR #2 merged with squash](evidence/07-pr2-squashed.jpg)

![PR #3 merged with rebase](evidence/08-pr3-rebased.jpg)

## Lab 2 — Continuous integration

I added standard-library unit tests for every route in PR #4. The tests cover normal results, zero, negative and large operands, blank parameters, duplicates, special characters and HTTP 400/404 responses. The initial five tests passed locally. GitHub Actions then checked out the code, set up Python, installed Ruff and Coverage.py, linted the code, and ran the unit tests.

The first GitHub run passed. I changed the expectation for `add(20, 22)` from 42 to 43 and pushed the change. The `Tests` check failed with `42 != 43`. I had selected `Tests` as a required check in branch protection. The PR became mergeable after I restored the correct expectation. The README badge reflects CI on `main`.

[PR #4](https://github.com/amirmughal44/cicd-math-api-lab/pull/4) · [Successful workflow](https://github.com/amirmughal44/cicd-math-api-lab/actions/runs/47796757017/job/146552333068?pr=4) · [Deliberately failing workflow](https://github.com/amirmughal44/cicd-math-api-lab/actions/runs/47797080716/job/146553427739?pr=4)

**What triggers CI?** Pushes to `main` and pull requests targeting `main` trigger it. The final workflow also includes a nightly schedule.

**What if the pull_request trigger were removed?** A regular PR update would no longer start this workflow for the merge candidate. A required check might remain missing and block merging. A push-only run tests the post-merge revision on `main`.

**Job versus step.** A job is scheduled on a runner. Steps execute commands or reusable actions within that job and share its workspace.

![The initial GitHub Tests job passed](evidence/09-ci-green.jpg)

![The deliberate test failure in GitHub Actions](evidence/11-ci-red.jpg)

![GitHub passing check after the assertion was repaired](evidence/12-ci-repaired.jpg)

## Lab 3 — Coverage, matrix and caching

PR #5 runs Python 3.12 and 3.13 in parallel and enforces an 80% line-coverage threshold. The stable `Tests` job runs only after the matrix succeeds. GitHub uploaded one coverage artifact per runtime. I downloaded `coverage-3.13.zip` and checked `coverage.xml` on Windows. It recorded 46 covered statements out of 51, or 90.2%. The later local suite recorded 92% on the final application.

| Timing comparison | GitHub observation |
| --- | --- |
| Earlier CI without cache, Python 3.13 Tests job | 9 s |
| First matrix run with cache configured | 29 s total |
| Rerun of the same matrix workflow | 29 s total |
| Comparable first-matrix versus repeat duration | 0 s difference |

The single-job and matrix times have different scopes. The repeat includes time spent waiting for runners, other jobs and artifact transfer. A provisioned pip cache does not guarantee a shorter end-to-end run. For the mutation check I locally replaced multiplication with addition. Both the core and HTTP endpoint tests caught the bug. The original code was retained.

**Why test several versions?** This identifies compatibility differences that can otherwise appear only on a different interpreter. **Cache versus artifact.** A cache makes reusable dependencies available to later runs. An artifact preserves a concrete output for inspection. **Does full coverage prove correctness?** No. Coverage reports which code executed. It cannot show that tests used enough inputs or made the right assertions.

[PR #5](https://github.com/amirmughal44/cicd-math-api-lab/pull/5) · [Matrix run](https://github.com/amirmughal44/cicd-math-api-lab/actions/runs/47797778401)

![Parallel Python jobs and the dependent Tests job](evidence/14-matrix-graph.jpg)

![Coverage artifacts published by GitHub Actions](evidence/15-coverage-artifacts.jpg)

![Timing of the repeated matrix run](evidence/19-cache-rerun.jpg)

## Lab 4 — Containers and the registry

The Dockerfile uses `python:3.13-slim`, installs runtime requirements before copying the source, and runs the service as UID/GID 10001. `.dockerignore` excludes Git metadata, tests and local environments. The dependency instructions can reuse cached layers when only `app.py` changes. Running as an unprivileged UID limits what a compromised app process can change inside its container.

The first GitHub build succeeded, but the smoke probe reached the socket before the app was ready and curl reported a connection reset. I changed the probe to retry errors with time limits. The container and performance jobs then passed.

Docker Desktop started on Windows. The tool session received a named-pipe access error when connecting to the Linux engine, so local builds, registry pulls, container inspection, and browser access to the running local container are unverified. The GitHub-hosted Docker runs are recorded below.

**Image versus container.** The image is the packaged filesystem and configuration. The container is a running instance that adds process state and a writable layer. **Why tag with the SHA?** The SHA identifies the build's source version for tracing and rollback. The `latest` tag moves forward with releases. **Where does registry authentication come from?** GitHub Actions issues a short-lived `GITHUB_TOKEN` for the publish job. The workflow uses `packages: write` to push, so no separately created personal token is needed by CI.

[PR #6](https://github.com/amirmughal44/cicd-math-api-lab/pull/6) · [Container failure and readiness log](https://github.com/amirmughal44/cicd-math-api-lab/actions/runs/47799171096/job/146560663137?pr=6) · [Registry package](https://github.com/amirmughal44/cicd-math-api-lab/pkgs/container/cicd-math-api-lab)

![The first CI smoke run reported a connection reset](evidence/22-container-startup-race.jpg)

![The container and load checks passed after the readiness fix](evidence/24-container-all-checks.jpg)

![Published GitHub Container Registry package and SHA tag](evidence/27-ghcr-package.jpg)

## Lab 5 — Load testing

The k6 script requests `/health` and `/multiply?a=6&b=7`, checks both responses, and runs only against a loopback container. The short CI gate requires p95 below 500 ms, request failures below 1%, and successful checks above 99%. The full experiment separates baseline, stress, spike and soak profiles. The performance change enabled HTTP/1.1 persistent connections and disabled Nagle delays on the handler socket so repeated client requests can reuse their connection.

| Profile | Mean ms | p95 ms | Requests/s | Error rate |
| --- | ---: | ---: | ---: | ---: |
| CI baseline, 5 virtual users, 20 s | 1.27 | 2.17 | 186.45 | 0.00% |
| Before HTTP keep-alive, 8 users, 30 s | 1.23 | 2.21 | 300.08 | 0.00% |
| After HTTP keep-alive, 8 users, 30 s | 0.92 | 1.74 | 305.21 | 0.00% |
| Stress, 8 users | 0.96 | 1.64 | 304.59 | 0.00% |
| Stress, 20 users | 0.95 | 2.09 | 764.24 | 0.00% |
| Stress, 40 users | 0.98 | 2.32 | 1,528.44 | 0.00% |
| Stress, 80 users | 1.01 | 2.49 | 3,050.04 | 0.00% |
| Stress, 120 users | 1.20 | 3.24 | 4,538.34 | 0.00% |
| Spike, 8 to 80 users | 0.84 | 1.91 | 1,622.42 | 0.00% |
| Soak, 12 users, 3 min | 0.86 | 1.61 | 459.14 | 0.00% |

I downloaded the k6 JSON artifacts and checked these values on Windows. These tests ran against isolated Linux containers on GitHub-hosted runners. In the comparable 8-user baseline, p95 decreased by about 21%. Latency increased at each stress level while throughput continued to rise. Zero request errors at the tested maximum of 120 users means the run did not establish a breaking point. The spike and three-minute soak met the stated targets.

**What does each test measure?** A load test measures expected traffic. A stress test increases traffic in steps to look for degradation. A spike test checks recovery after an abrupt traffic change. A soak test looks for failures that accumulate over time at a sustained load.

**Why report p95?** It makes the slow tail visible. A small average can hide the latency experienced by users whose requests are slow. **Why avoid heavy testing on production or shared servers?** Test traffic competes with real users for capacity and can trigger timeouts, rate-limiting or resource exhaustion. The experiment uses an isolated container with no public target.

[CI run and downloadable k6 report](https://github.com/amirmughal44/cicd-math-api-lab/actions/runs/47799564388) · [Standalone performance experiment](https://github.com/amirmughal44/cicd-math-api-lab/actions/runs/47800715472)

![The GitHub-hosted k6 gate passed](evidence/23-k6-metrics.jpg)

![Downloadable k6 results attached to the CI run](evidence/26-load-artifact.jpg)

![Measured runner experiment results](evidence/36-experiment-summary.jpg)

## Lab 6 — Secrets, environments and deployment

The app reads configuration from `DEPLOY_ENV`, `RELEASE_SHA` and `LAB_MESSAGE`. The health route reports whether `LAB_MESSAGE` was supplied without exposing the value. I configured a repository secret under that name and a non-sensitive `LAB_LABEL` variable. The staging and production environments use two additional, distinct demo values with the same secret name. The production environment requires a reviewer. The reviewer is the lab repository owner because there is no partner on this solo exercise.

The first simulated release used SHA `a3558444e6f8c0403120a4e6363eb90f802e001c`. GitHub published its image, staging passed in 10 seconds, and production waited for the repository owner's approval. Production passed its smoke test in 8 seconds after approval. The job confirmed the published SHA, configured environment and presence of the stage secret. These were short-lived runner containers rather than a public production server.

**Secrets, variables and environment secrets.** A repository secret is encrypted and available according to the workflow's permissions and event. A variable stores ordinary configuration and is visible to authorized users. An environment secret is available only to a job that references its environment and passes that environment's protection rules.

**What happens if a secret is printed?** GitHub attempts to replace matching values with `***`. Encoded, transformed or partial values can evade matching. The workflow checks secret presence and omits the actual value from logs. The names referenced in the code and history are configuration keys. The configured demo values were entered in GitHub settings.

**Forks.** GitHub withholds repository secrets from normal fork-originated `pull_request` runs. The repository's probe checks that expected behavior when a fork PR is received. A separate-account fork PR was not executed for this solo run. [GitHub Docs](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows)

**Continuous delivery versus deployment.** Continuous delivery prepares a deployable release automatically and can require human approval. Continuous deployment promotes after every successful release without approval. This implementation simulates continuous delivery because production waits for a reviewer.

**What if a secret is committed?** Revoke or rotate it immediately, check audit logs, update its authorized consumers, and remove the compromised material from Git history if appropriate. Coordinate any history rewrite with collaborators and account for forks, caches and existing clones.

![Staging environment secret name](evidence/16-staging-secret.jpg)

![Production requires a reviewer](evidence/17-production-reviewer.jpg)

![Non-sensitive repository variable](evidence/18-repository-variable.jpg)

![Production approval gate after staging](evidence/30-production-approval.jpg)

![Successful staging and production simulation](evidence/31-production-success.jpg)

## Lab 7 — Complete release and rollback

PR #8 added `GET /divide`, with tests for fractional output and rejection of a zero divisor. The final seven tests passed locally. All seven GitHub checks passed, including the container, coverage and load checks. The merged image SHA was `3d668f38309575765b134d054fcda1ac7980b9ae`. GitHub published the SHA, staging passed in 12 seconds, and production passed in 11 seconds after approval.

The pipeline adds a nightly CI schedule. Scheduled runs validate the application and cannot trigger publication because the registry job requires a successful `push` run from `main`. [PIPELINE.md](https://github.com/amirmughal44/cicd-math-api-lab/blob/main/PIPELINE.md) shows the workflow and approval boundary.

**Rollback.** I used the older SHA `55b935b9bc9b64679527884cf9ee7c7078da2119` as a controlled faulty candidate. Its `/health` response lacked the newer deployment metadata and the approved production simulation failed its smoke check. I dispatched the workflow again with the previously verified SHA `a3558444e6f8c0403120a4e6363eb90f802e001c`, approved the production job, and confirmed that it passed. GitHub reported 1 minute 31 seconds for the rollback run and 10 seconds for the production job. [Faulty candidate](https://github.com/amirmughal44/cicd-math-api-lab/actions/runs/47801902389) · [Successful rollback](https://github.com/amirmughal44/cicd-math-api-lab/actions/runs/47802297634)

| AI review finding | Decision | Reason |
| --- | --- | --- |
| Move artifact uploads from v4 to v7 | Accepted | Removed the observed Node 20 action warning and kept artifact outputs usable. |
| Keep read-only CI permissions and disable persisted checkout credentials | Accepted | Unit and container tests need source access only. |
| Validate `workflow_run` origin and release SHA | Accepted | Publish and deploy use the trusted repository's completed release, with no PR artifact executed by a privileged job. |
| Retry the health probe with bounded timeouts | Accepted | The Docker port can accept a connection before the application responds. |
| Keep demo secrets out of output | Accepted | Checking presence is enough to prove the wiring without displaying values. |
| Publish every PR container | Declined | Publishing is a release operation and should follow the protected main branch. |

### Reflection on AI assistance

AI helped me most when turning the lab requirements into a sequence I could test. A small arithmetic API made it easy to explain the role of each stage. I could change a known result, watch the check fail, and follow the same commit from the pull request to the image and deployment. The assistant also helped map the test matrix, Docker health check and production reviewer to specific jobs in the workflow. GitHub’s actual run pages made the consequences visible, especially when a failure stopped dependent work.

The lab showed how easily a reasonable-looking setup can be incomplete. The first readiness check retried connection refusals but hit a connection reset while the container started. The log gave me the exact error needed to fix it. GitHub also warned about the older artifact action. I learned to verify the action version against current release notes and the runner output. Caching did not make the entire repeat run faster in this sample. I would need more comparable runs to attribute a timing change to dependency caching.

Before deploying a real service, I would read every line that executes with privileged credentials, handles a secret, accepts workflow input or changes the deployment target. I would verify which SHA is checked out and pulled, what permissions each job receives, and what happens after a failed smoke check. A real environment would also need a rollback plan that I can execute during an incident and a health check that tests behavior users actually depend on. For load tests, I would verify the target and test profile before running a script, then use the measured request rate and latency to decide what to investigate. The parts of this work I can explain confidently are the ones I checked with logs, artifacts, status checks and the source files.

![The final feature passed its pull-request checks](evidence/34-final-feature.jpg)

![The final SHA completed the deployment chain](evidence/35-final-deployment.jpg)

![Successful rollback run and total GitHub duration](evidence/37-rollback.jpg)

![The rollback log verifies the previous published SHA](evidence/38-rollback-sha.jpg)

## References

[GitHub Actions workflow events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows) · [GitHub deployment environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments) · [GitHub artifact action releases](https://github.com/actions/upload-artifact/releases) · [Grafana k6 installation](https://grafana.com/docs/learning-paths/run-first-k6-test/install-k6/)
