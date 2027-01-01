# Add-ons

When a model contains a Java, Arrow Core or kotlinx-datetime type, add the matching dependency
to the module that calls `fake`. With [the Gradle plugin](getting-started.md#set-up-gradle)
enabled for that compilation, Fiktion discovers the add-on automatically.

## Choose the test dependency

Use the same release as `fiktion-core`. Keep just the lines for the libraries your tests use.

```kotlin
dependencies {
    testImplementation("dev.s7a:fiktion-addon-java:0.7.0")
    testImplementation("dev.s7a:fiktion-addon-arrow-core:0.7.0")
    testImplementation("dev.s7a:fiktion-addon-kotlinx-datetime:0.7.0")
}
```

In a Multiplatform build, make the portable add-ons available to shared tests. The Java add-on
belongs in the JVM source set.

```kotlin
kotlin {
    sourceSets {
        commonTest.dependencies {
            implementation("dev.s7a:fiktion-addon-arrow-core:0.7.0")
            implementation("dev.s7a:fiktion-addon-kotlinx-datetime:0.7.0")
        }
        jvmTest.dependencies {
            implementation("dev.s7a:fiktion-addon-java:0.7.0")
        }
    }
}
```

## Java

Use the Java add-on for JVM types such as `java.time.Instant`, `java.util.UUID` and
`java.util.Optional`. For a test that needs timestamps in the first minute of 1970, restrict
the epoch seconds.

```kotlin
import dev.s7a.fiktion.*
import dev.s7a.fiktion.addon.java.JavaFiktionConfig
import java.time.Instant
import java.util.Optional
import java.util.UUID

val timestamp = fake<Instant> {
    this using JavaFiktionConfig.Instant.epochSeconds(0L..59L)
}
val id = fake<UUID>()
val result = fake<Optional<List<Int>>>()
```

`JavaFiktionConfig` also controls local dates and times, zone offsets and durations.
The add-on includes generators for Java collections and concurrent containers, buffers,
file and network types, and selected classes from packages such as `java.math`, `java.sql`,
`java.text` and `java.util.zip`. Look up the specific generator in the
[API reference](https://fiktion.s7a.dev/api/) when choosing a type.

## Arrow Core

Use the Arrow add-on for `Option`, `Either`, `Ior`, `NonEmptyList` and `NonEmptySet`.
The concrete type arguments determine what Fiktion puts inside each container.

```kotlin
import arrow.core.Either
import arrow.core.NonEmptyList
import arrow.core.Option
import dev.s7a.fiktion.*

val optional = fake<Option<Int>>()
val result = fake<Either<String, Int>>()
val items = fake<NonEmptyList<String>> {
    this using FiktionConfig.Collection.size(3)
}
```

Both non-empty containers generate at least one item, even when the sampled size is zero.
Duplicates can reduce the final size of a `NonEmptySet`. Use
[exact set generation](rules.md#lists-maps-and-sets) if you need a specific number of distinct values.

## kotlinx-datetime

Use the datetime add-on for local dates and times, time zones, offsets, periods, months and
days of the week. The following example always generates a date in 2025.

```kotlin
import dev.s7a.fiktion.*
import dev.s7a.fiktion.addon.kotlinx.datetime.KotlinxDatetimeFiktionConfig
import dev.s7a.fiktion.addon.kotlinx.datetime.generators.timeZone
import kotlinx.datetime.LocalDate

val date = fake<LocalDate> {
    this using KotlinxDatetimeFiktionConfig.LocalDate.year(2025)
}
val zoneId = Fiktion {
    type<String>() generatesBy { timeZone().id }
}.fake<String>()
```

`KotlinxDatetimeFiktionConfig` also exposes clock fields, UTC offset hours, period components
and instant seconds and nanoseconds. For the instant generator, use `kotlin.time.Instant`
with kotlinx-datetime 0.9.1. By default the day ranges from 1 to 28. If you widen it,
pick a month and year that allow every candidate date. The available time zone IDs depend on
the platform. The example uses the add-on's `timeZone()` helper to avoid a
[JVM metadata error](troubleshooting.md#time-zones-on-the-jvm).

## Install an add-on explicitly

If the compiler plugin is disabled in the calling source set, install the add-on on a
`Fiktion` instance. Explicit installation supplies its rules. Generating your own Kotlin
models still requires compiler metadata or an explicit rule.

```kotlin
import dev.s7a.fiktion.Fiktion
import dev.s7a.fiktion.addon.java.JavaFiktionAddon
import dev.s7a.fiktion.fake
import java.util.UUID

val fixtures = Fiktion {
    install(JavaFiktionAddon)
}
val id = fixtures.fake<UUID>()
```

For Arrow, import `dev.s7a.fiktion.addon.arrow.core.ArrowCoreFiktionAddon`. For datetime,
import `dev.s7a.fiktion.addon.kotlinx.datetime.KotlinxDatetimeFiktionAddon`. Pass the object
to `install` in the same way.

## Write a project add-on

Use a [local generator](generators.md#domain-generators) for one test suite. When several modules
share the same types and conventions, package the rules together. Give the add-on a stable ID.
The ID identifies the installed add-on across calls.

```kotlin
package example

import dev.s7a.fiktion.*
import dev.s7a.fiktion.generators.string

data class Ticket(val code: String)
data class Box<T>(val item: T)

object TicketsAddon : FiktionAddon {
    override val id = "example-tickets"

    override fun install(builder: FiktionAddonBuilder) {
        with(builder) {
            type<Ticket>() generatesBy {
                Ticket("T-" + string(length = 8))
            }
            typeFamily<Box<*>>() generatesBy {
                Box(fake(index = 0, argumentIndex = 0))
            }
        }
    }
}
```

Install it in a test in the same package with `import dev.s7a.fiktion.*`.

```kotlin
val tickets = Fiktion { install(TicketsAddon) }
val box = tickets.fake<Box<Ticket>>(seed = 123)
check(box.item.code.startsWith("T-"))
```

Per-call, instance and global rules can override add-on rules. Add-ons take priority over
built-in generators.

### Generic types

In `typeFamily<Box<*>>()`, the star matches any instantiation. Request a concrete type in
`fake<Box<Ticket>>()` so the generator knows what to put inside.

A `TypeFamilyGenerationContext` lets you control the type and position separately.

| Call | Result |
| --- | --- |
| `argumentType(0)` | The first requested `KType`, or `CannotGenerateException` for an unavailable argument |
| `fake(0)` | A value of the first argument type with `index == 0` |
| `fake(index = 1, argumentIndex = 0)` | A second draw from that same type argument |
| `fakeElement(index)` | A collection element with the caller's `element` rules |
| `fakeKey(index)` and `fakeValue(index)` | Key and value with distinct seeds and the caller's `key` and `value` rules |

For a custom list generator, use `List(FiktionConfig.Collection.size()) { i -> fakeElement(i) }`.
For a map, use `List(FiktionConfig.Map.size()) { i -> fakeKey(i) to fakeValue(i) }`.
Reading the composed size preserves the caller's bounds and exclusions.

### Collection converters

For a concrete container with a custom constructor, register a converter so `generates auto`
can build it from generated elements or entries. These wrappers implement Kotlin's collection
interfaces.

```kotlin
class Labels<T>(items: Set<T>) : Set<T> by items
class Lookup<K, V>(entries: Map<K, V>) : Map<K, V> by entries

val containers = Fiktion {
    configureCollection<Labels<*>>(unique = true) { elements ->
        Labels(elements.toSet())
    }
    configureMap<Lookup<*, *>> { entries ->
        Lookup(entries.toMap())
    }
    type<Labels<String>>() generates auto
    type<Lookup<String, Int>>() generates auto
}
```

`unique = true` enables the configured set strategy. For sorted containers, supply an ordering
that works for the generated keys. Respect the target's null restrictions, especially for
concurrent Java collections.

## Register a published add-on automatically

Expose `fiktion-core` as an API dependency of your add-on module. Include a text resource at
`META-INF/fiktion/addons` in its artifact. List one fully qualified Kotlin object name per line.

```text
example.TicketsAddon
```

The Gradle plugin reads the index from compilation dependencies. The compiler plugin inserts
the registration into the consumer's code. Verify the packaged artifact in a consumer test
using `fake<Box<Ticket>>()` without `install`. Check the `T-` prefix as well as the type so a
fallback constructor cannot hide a missing registration.
