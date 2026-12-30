# Changelog

## v0.7.0

- Updated the compiler plugin for Kotlin 2.5.0. Projects on Kotlin 2.4.x should stay on Fiktion 0.6.3.
- Fixed JVM metadata initialization for `constructsBy` factories declared in another module. Global configuration and
  add-ons can register these factories before the first `fake` call.
- Updated the datetime add-on to kotlinx-datetime 0.9.1. Import `kotlin.time.Instant` for its instant generator and
  configuration keys. Time zone generation now uses `TimeZoneContext.System`.
- Updated the Arrow add-on to Arrow Core 2.4.0 and the optional rules to Detekt 2.0.0-alpha.8.

## v0.6.3

- Changed compiler-generated metadata registration to run when `constructsBy` factory declarations are configured, so
  factory-based metadata is available immediately without waiting for a later `fake` call.
- Added compiler-plugin smoke coverage for automatic metadata registration at factory configuration time.

## v0.6.2

- Added `constructsBy` for compiler-generated metadata, so classes with private constructors can be generated through
  explicitly selected top-level, object, or companion object factory methods.
- Added support for nullable factory metadata, overloaded factory names with explicit `KFunctionN` references, factory
  default parameters, and factory parameter type metadata collection.
- Documented factory parameter targeting and test-code factory patterns for constructors that convert or rename
  production factory arguments.

## v0.6.1

- Fixed compiler-generated metadata for generic classes instantiated with concrete type arguments, so types such as
  `Holder<BoxImpl<String>>` can be generated and targeted by property rules without internal type-argument errors.
- Documented explicit rule targets for private constructor properties and plain constructor parameters that do not have
  public property references.
- Added compiler-plugin smoke coverage for private constructor argument overrides, plain constructor parameters, and
  generic constructor property type substitution.

## v0.6.0

- Added property dependency rules with `dependsOn(...)`, so generated constructor properties can derive values from
  earlier properties in the same generated object.
- Added `excluding` support for selection-based generation, including enum entries, sealed subtypes, and
  `generatesOneOf` candidate lists.
- Added composable generator candidate configuration for numeric ranges, range/progression bounds, progression steps,
  string and regex lengths, collection/map/array sizes, `Duration`, and `Instant`.
- Added min/max and excluded-range configuration keys such as `min`, `max`, `minLength`, `maxLength`, `minSize`,
  `maxSize`, and `excludingSizes`, while keeping `range(...)`, `length(...)`, and `size(...)` as full candidate-set
  replacements.
- Added fixed closed-range config shorthand so equal-bound ranges such as `FiktionConfig.Int.range(3..3)` can be written
  as `FiktionConfig.Int.range(3)`.
- Changed built-in and add-on collection/map generators to consume the composed candidate sets, so size constraints and
  excluded sizes apply consistently to core, Arrow Core, and Java container generation.

## v0.5.1

- Fixed nullable type rule selection so nullable targets can use the most specific matching rules.
- Changed the Arrow Core add-on build to target Arrow 2.2.3.
- Changed the Gradle wrapper used by the project to 9.6.1.
- Changed the Maven publishing plugin used by the build to 0.37.0.
- Updated GitHub Actions workflow dependencies to use `actions/checkout` v7.
- Documented Kotlin compatibility, `FiktionConfig` invoke imports, and bundled Fiktion skill scopes more clearly.

## v0.5.0

- Added Qodana configuration for the recommended JVM inspection profile, excluding explicit visibility modifier
  findings because public ABI declarations intentionally keep visibility explicit.
- Changed kotlinx-datetime `TimeZone` generation to pick from the available zone IDs instead of always returning UTC.
- Added Java add-on coverage for collection and map generator helpers that were previously only kept alive by unused
  suppressions.
- Cleaned up Qodana inspection findings for unused imports, explicit type arguments, unused receiver parameters, and
  deprecated Kotlin compiler configuration access.
- Changed compiler-generated metadata registration APIs from `Fiktion.registerGeneratedMetadata(...)` and
  `Fiktion.registerAutomaticAddon(...)` to overloaded `Fiktion.register(...)` entry points.
- Changed `FiktionConfig` construction to use a regular constructor and removed the stored scope type from
  configuration keys.
- Removed compiler-generated runtime helper APIs that are now generated directly by the compiler plugin:
  `generatedArray(...)`, `generatedObjectArgumentValue(...)`, and `generatedObjectArgumentUsesDefault(...)`.

## v0.4.2

- Added richer generation failure diagnostics with request context, current configuration details, add-on guidance, and
  explicit type, property, or name rule examples.
- Added a runnable JVM example project under `examples/jvm-basic` that demonstrates using published Fiktion artifacts
  from a standalone consumer build.
- Changed the Kotlin build and documented consumer examples to Kotlin 2.4.0.
- Changed documentation to clarify 0.x API stability boundaries, local class metadata support, direct `fake<T>()`
  compiler-plugin entry points, and unsupported shapes that need explicit rules.

## v0.4.1

- Added `AvoidNonPropertyRuleTargets`, an opt-in detekt rule for teams that want Fiktion rules to target explicit
  properties only.
- Added `PreferFixedNullProbability`, a detekt rule that rewrites `orNullAt 0.0`/`0.percent` to the fixed generated
  value and `orNullAt 1.0`/`100.percent` to `generates null` when the target is explicitly nullable.
- Added `generates default` for selecting constructor default values explicitly.
- Added `PreferFixedDefaultProbability`, a detekt rule that rewrites `orDefaultAt 0.0`/`0.percent` to the fixed
  generated value and `orDefaultAt 1.0`/`100.percent` to `generates default`.
- Changed nullable rules so `generates value` always returns that value unless `orNullAt` is set explicitly.
- Changed automatic nullable and defaultable generation to use `null` or constructor defaults with 50% probability while
  keeping explicit `generates value` rules fixed unless `orNullAt` or `orDefaultAt` is set.

## v0.4.0

- Added `fiktion-detekt-rules`, an optional detekt rule set for keeping Fiktion DSL usage focused and consistent.
- Added `fiktion-addon-arrow-core` with generation rules for Arrow Core `Option`, `Either`, `Ior`, `NonEmptyList`, and
  `NonEmptySet`.
- Added `FiktionConfig.Collection.uniqueElementStrategy` plus unique/minimum-size collection converter support for
  opt-in exact distinct-element generation.

## v0.3.0

- Added typed generator configuration for changing built-in and add-on generator defaults, including container part
  defaults and rules such as `fake<List<Map<String, Int>>> { element { key using FiktionConfig.String.length(4) } }`.
- Changed default collection and map sizes to include empty containers by default.
- Consolidated collection and map customization onto container targets plus `FiktionConfig.Collection.size` and
  `FiktionConfig.Map.size`.

## v0.2.4

- Fixed automatic add-on discovery for dependencies provided through Gradle test fixtures.
- Fixed compiler-plugin metadata generation for generic value classes such as `@JvmInline value class MyList<T>`.
- Added `fiktion-addon-kotlinx-datetime` with generation rules for common `kotlinx-datetime` types.
- Added coverage for exact generic type rules taking precedence over broader type-family rules independent of
  registration order.
- Reduced duplicated CI work by running the full build on Ubuntu and Apple native checks on macOS.

## v0.2.3

- Fixed value class underlying property overrides so public property references and private-property name rules can
  control generated value class values.
- Documented value class override patterns in the README and Fiktion skill guidance.

## v0.2.2

- Fixed the Gradle plugin wiring so applying `dev.s7a.fiktion` resolves the matching `fiktion-compiler-plugin`
  version instead of the initial `0.1.0` compiler plugin.

## v0.2.1

- Changed compiler-plugin metadata collection to register metadata for types reached from `fake<T>()` calls instead of
  pre-collecting every supported class in the source set.
- Added metadata collection for constructor property types and their type arguments when they are reached from a
  generated root type.
- Note that wrapper functions around `fake<T>()` are not metadata collection entry points; call `fake<T>()` or
  `Fiktion.fake<T>()` directly when compiler-generated metadata is needed.

## v0.2.0

- Added reified `KProperty1` rule APIs backed by KType-aware overloads.
- Added built-in generation for Kotlin function types from `Function0` through `Function22`.
- Added Java add-on generation for `Runnable` and `java.util.function` functional interfaces.
- Removed `@PublishedApi` exposure from core rule/path internals.
- Made `PropertyPath.properties` internal.

## v0.1.0

Initial release of Fiktion.

This version establishes the first published API surface and artifact layout for generating fake Kotlin test data with
`fake<T>()`, compiler-generated metadata, and reusable rule configuration.

### Published Artifacts

- `dev.s7a:fiktion-core:0.1.0`
  Runtime APIs, rule DSL, built-in generators, object graph generation, and add-on support.
- `dev.s7a:fiktion-compiler-plugin:0.1.0`
  Kotlin compiler plugin that generates runtime metadata for supported Kotlin types.
- `dev.s7a.fiktion` Gradle plugin `0.1.0`
  Gradle wiring for enabling the compiler plugin on Kotlin test source sets.
- `dev.s7a:fiktion-addon-java:0.1.0`
  Add-on rules and generators for common Java/JVM standard library types.

### Initial Scope

- Runtime fake data generation through top-level and instance-based `fake<T>()`.
- Rule DSL for per-call, instance, global, add-on, and built-in configuration.
- Compiler-plugin metadata registration for supported Kotlin classes, value classes, enums, sealed hierarchies, and
  singleton objects.
- Built-in rules and generators for Kotlin primitive and standard library types.
- Collection and map generation, including automatic element/key/value generation and concrete type converters.
- Add-on infrastructure, including automatic discovery from `META-INF/fiktion/addons`.
- Java/JVM standard library add-on.
- README and Codex skill documentation for the initial API set.

### Release Notes

Fiktion is still pre-1.0. API names and compiler-generated metadata internals may change while the project incorporates
real usage feedback.
