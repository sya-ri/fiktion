---
name: fiktion
description: Set up Fiktion in Gradle, write or review Kotlin test fixtures, configure generators and add-ons, run Detekt checks, and diagnose CannotGenerateException in JVM and Multiplatform projects.
---

# Fiktion

Use this skill in a project that consumes Fiktion. Work from the test's assertions, the code
under test and its Kotlin model declarations. The linked references ship with the skill.

## Identify the target

Find the test, its Gradle module and source set. Inspect the module build, version catalog,
plugin management and existing test helpers. Identify the project's Kotlin and Fiktion
versions and the test task that covers this source set.

For setup, follow [Your first test](references/getting-started.md). Keep the existing version
management and test framework. Use matching Fiktion plugin, core and add-on versions.
If the Kotlin line is incompatible, report the constraint before proposing a project-wide
upgrade. If multiple fixtures match the request and the code cannot disambiguate them,
ask which test to change.

## Make the smallest fixture that exercises the behavior

1. Identify the values the test depends on, including validation, branch conditions, keys
   and relationships between fields. Preserve the assertions. Keep exact values when the
   test checks them. A seed alone is a poor substitute for a required business condition.
2. Use a direct `fake<Model>()` call in an enabled test compilation. Start with
   [per-call property rules](references/rules.md#nested-properties). Use `dependsOn` for
   earlier constructor arguments. Check nulls, defaults and collection sizes whenever
   they affect the result.
3. For repeated constraints use [generator settings](references/generators.md) or a
   `FakeContext` helper. Use the context's random source. For several tests, prefer a
   [local instance](references/rules.md#share-rules-across-tests). Restore the snapshot
   after any process-wide `Fiktion.configure` change.
4. For a private constructor, interface or unusual Kotlin type, check
   [constructors and factories](references/types.md). For library types, check
   [add-ons](references/addons.md) before writing a custom rule. Keep Java-specific
   dependencies in JVM source sets.
5. For a reported failure, follow the [diagnosis guide](references/troubleshooting.md)
   from the innermost cause. When reviewing a lint finding, check the
   [Detekt rules](references/detekt-rules.md) and the project's overrides.

## Verify the change

Run the narrowest applicable test task from the consumer project, for example
`./gradlew :orders:test --tests 'example.OrderTest'` on JVM. For shared fixtures, run the
relevant target tests, such as `:orders:jvmTest` and `:orders:jsNodeTest`. Follow the
project's existing lint workflow if enabled.

Check that the requested values and relationships hold and that the assertions still
exercise the original behavior. For a seed-dependent failure, reproduce it with the
recorded seed. If a test needs a specific state, set that state directly and try
another seed. Report which tests ran, what changed and any verification blocked by
missing dependencies, tools or access.
