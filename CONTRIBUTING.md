# Contribution Guide

## Branches

Fiktion uses a stable `main` branch and release-line development branches.

- `main` points at the latest published release.
- `release/0.x` is the development branch for the current pre-1.0 release line.
- Feature, fix, and dependency update pull requests should target `release/0.x`.
- Each push to `release/0.x` opens or updates a publish pull request to `main`.
- Merging that pull request triggers the documentation deployment. For a release, [publish the artifacts](#publishing) from the merge commit.

## Pull Requests

Open pull requests against `release/0.x` unless a maintainer explicitly asks for another base branch.

Use short, descriptive titles without agent-specific prefixes. Keep changes focused on one behavior, fix, or release task.

## Dependency Updates

Renovate opens dependency updates against `release/0.x`. When a Kotlin or add-on update changes
the JavaScript dependencies, run `./gradlew kotlinUpgradeYarnLock kotlinWasmUpgradeYarnLock`
and include the changes under `kotlin-js-store/`. Gradle manages those locks for Kotlin/JS
and Wasm. The documentation site uses pnpm.

## Documentation

The site includes the Markdown files under `skills/fiktion/references/` and the
[Detekt README](fiktion-detekt-rules/README.md). Edit those sources so the installed skill and
the guides show the same examples. Keep links between the skill references relative to the reference directory.
The changelog comes from [CHANGELOG.md](CHANGELOG.md).

Use Node.js 26 and the pnpm version in `package.json`. From the project root, run these commands to edit the guides.

```sh
pnpm install --frozen-lockfile --ignore-scripts
pnpm docs:dev
```

Run `pnpm docs:build` to check the guides, navigation and README links. To preview the complete site,
including the Kotlin API, run the following with JDK 25.

```sh
./gradlew :dokkaGeneratePublicationHtml
pnpm docs:pages
pnpm docs:preview
```

### Publish with API history

For the version selector, start in a clean checkout or run `./gradlew clean`. Prepare the published
API snapshots before running the Dokka and Pages commands above.

```sh
git clone --depth 1 --branch gh-pages https://github.com/sya-ri/fiktion.git ../fiktion-published
node docs/.vitepress/versions.mjs ../fiktion-published "$(./gradlew -q printVersion)"
```

The Pages workflow builds the complete site on pull requests with read-only access.
Only a push to `main` or a manual run on `main` can update `gh-pages`.
GitHub Pages serves the guides at [fiktion.s7a.dev](https://fiktion.s7a.dev/) and
the versioned reference at [`/api/`](https://fiktion.s7a.dev/api/). Keep the source set to the
root of `gh-pages`. The branch holds the released Dokka HTML used to build the next version selector.

When you change workflow dependencies, refresh the lock with `gh actions-lock --no-narrow`
and verify it with `gh actions-lock --no-fix`.

## Quality Checks

The JVM example resolves the plugin and core library from their public repositories.
After publishing, run `./gradlew -p examples/jvm-basic test` to check the release.

Before publishing, test compiler changes against locally built artifacts using the same
Kotlin version as the CI matrix.

```sh
./gradlew publishToMavenLocal
./gradlew -p compatibility/jvm-consumer test -Pconsumer.kotlin.version=2.5.0
```

Run Qodana locally with the repository `qodana.yaml` configuration:

```shell
docker run -it -v "$PWD":/data/project jetbrains/qodana-jvm-community:2026.3
```

## Publishing

Publish pull requests target `main` from `release/0.x`. Merge the publish pull request with a merge commit only when the
release branch is ready to become the latest published state.

Do not squash or rebase publish pull requests. A merge commit preserves the release branch commits and keeps the next
publish pull request based on the previous published merge point.

After the publish pull request is merged, publish artifacts from `main`, verify that they are available, then create the
GitHub Release.

### Publish release workflow

Wait for the push CI on the merged `main` commit, check the remaining Central allowance, and review
the exact Gradle commands in [Publish release](.github/workflows/publish-release.yml) before dispatch.
The workflow only runs manually on `main`. Enter the version without `v` and confirm with the operation,
a space and the same version.

| Operation | Effect |
| --- | --- |
| `verify` | Check all public Maven POMs and the plugin marker, then test the JVM example. |
| `central` | Sign and publish the six projects in one bundle, then wait for every Maven coordinate. |
| `portal` | Verify Central first, publish the Gradle plugin, then check the marker and JVM example. |
| `both` | Publish to Central, then publish to the Plugin Portal after Central is visible. |

For example, after approval, run
`gh workflow run publish-release.yml --ref main -f version=0.7.0 -f operation=both -f 'confirmation=both 0.7.0'`.
Central uses `MAVEN_CENTRAL_USERNAME`, `MAVEN_CENTRAL_PASSWORD`, `SIGNING_KEY` (ASCII-armored private key)
and `SIGNING_PASSWORD`. The Plugin Portal uses `GRADLE_PUBLISH_KEY` and `GRADLE_PUBLISH_SECRET`.
Configure these in Actions secrets. The workflow never writes a release or a tag.

If an upload times out, inspect the destination before taking further action.
Use `verify` for propagation delays and `portal` only when all Maven artifacts are available and the plugin is absent.
Investigate conflicting or failed deployments in Central before retrying.
Do not rerun a publishing attempt or delete a deployment automatically.
After public verification succeeds, create the GitHub Release at the verified commit.

## Protected Branches

The protected branch set is:

- `main`
- `release/*`

Do not force-push or delete protected branches. Changes should go through pull requests.
Rulesets should allow only merge commits into `main` and only squash merges into `release/*`.
The repository ruleset requires one approving review, except for maintainers listed as pull-request bypass actors.
Required status checks cannot be bypassed.
