# Your first test

A test for a paid order needs a specific status. The order ID and the customer can vary.
Set the status in `fake<Order>()` and let Fiktion construct the rest.

## Set up Gradle

The examples use Fiktion 0.6.3, Kotlin 2.4.0 and JDK 25. Run Gradle with JDK 25 and use the same
Fiktion version for the plugin, core and any add-ons. The Gradle plugin enables Kotlin compiler
support in test compilations. The core library provides `fake` and the rule DSL at runtime.

In `settings.gradle.kts`, make the Gradle Plugin Portal and Maven Central available to plugins
and Maven Central available to dependencies. If your project already has these repositories,
keep its existing settings.

```kotlin
pluginManagement {
    repositories {
        gradlePluginPortal()
        mavenCentral()
    }
}

dependencyResolutionManagement {
    repositories {
        mavenCentral()
    }
}
```

### Kotlin/JVM

In the module that compiles your tests, add the plugin and dependencies to `build.gradle.kts`.

```kotlin
plugins {
    kotlin("jvm") version "2.4.0"
    id("dev.s7a.fiktion") version "0.6.3"
}

dependencies {
    testImplementation("dev.s7a:fiktion-core:0.6.3")
    testImplementation(kotlin("test"))
}

kotlin {
    jvmToolchain(25)
}
```

Put the [order test](#write-the-test) in `src/test/kotlin/OrderTest.kt`.

### Kotlin Multiplatform

Apply the same plugin to the Multiplatform module. Put the dependencies in `commonTest` to share
the test across targets. This example uses JVM and JavaScript with Node.js.

```kotlin
plugins {
    kotlin("multiplatform") version "2.4.0"
    id("dev.s7a.fiktion") version "0.6.3"
}

kotlin {
    jvmToolchain(25)
    jvm()
    js {
        nodejs()
    }
    sourceSets {
        commonTest.dependencies {
            implementation("dev.s7a:fiktion-core:0.6.3")
            implementation(kotlin("test"))
        }
    }
}
```

Put the test in `src/commonTest/kotlin/OrderTest.kt`. Core also publishes targets for `wasmJs`,
`linuxX64`, `macosArm64` and `iosSimulatorArm64`. Keep JVM-only dependencies such as
[the Java add-on](addons.md#java) in `jvmTest`.

## Write the test

```kotlin
import dev.s7a.fiktion.fake
import dev.s7a.fiktion.generates
import kotlin.test.Test
import kotlin.test.assertEquals

data class Order(val id: String, val customer: Customer, val status: OrderStatus)
data class Customer(val id: String, val email: String)
enum class OrderStatus { Draft, Paid, Shipped }

class OrderTest {
    @Test
    fun paidOrder() {
        val order = fake<Order>(seed = 123) {
            Order::status generates OrderStatus.Paid
        }

        assertEquals(OrderStatus.Paid, order.status)
        assertEquals(order, fake<Order>(seed = 123) {
            Order::status generates OrderStatus.Paid
        })
    }
}
```

For JVM, run `./gradlew test`. For the Multiplatform example, run `./gradlew jvmTest jsNodeTest`.
Both assertions should pass. The first checks the field you fixed. The second checks that the other
values repeat when you use the same seed and rules.

If you already have a Fiktion checkout, you can run the
[standalone JVM example](https://github.com/sya-ri/fiktion/tree/main/examples/jvm-basic)
with `./gradlew -p examples/jvm-basic test`. It resolves the published artifacts independently of the library build.

## Choose which values to fix

Leave out the seed when any generated data will do. Keep a seed when reproducing a failure.
An arbitrary generated string in `customer.email` need not be a valid email address. If your code
validates it, [target that property](rules.md#nested-properties) or use a [domain generator](generators.md#domain-generators).

A direct call to `fake<Order>()` or `fixtures.fake<Order>()` lets the compiler plugin discover
`Order` and `Customer`. If a type fails to generate, check the
[constructor or factory](types.md) and the [exception's cause](troubleshooting.md#cannotgenerateexception).

## Choose which compilations use Fiktion

By default, the plugin checks the compilation's default source set name. It enables `test` and names
ending in `Test`, including `jvmTest` and `jsTest`. Shared `commonTest` code is compiled as part of
each target's tests.

To enable only JVM tests in a Multiplatform project, disable the test convention and opt that
compilation back in.

```kotlin
fiktion {
    testEnabled.set(false)
    sourceSet("jvmTest") {
        enabled.set(true)
    }
}
```

For code in a JVM module's `main` source set, put `fiktion-core` on `implementation` and enable
`sourceSet("main") { enabled.set(true) }` inside `fiktion { ... }`. In Multiplatform, use the
default source set of each relevant compilation, such as `jvmMain`. To enable every compilation,
set `enabled.set(true)` on the extension. An explicit source set setting takes priority over
the project-wide switches.

## Kotlin compatibility

Fiktion 0.6.3 supports Kotlin 2.4.x. The [consumer check](https://github.com/sya-ri/fiktion/tree/main/compatibility/jvm-consumer)
uses Kotlin 2.4.0. Kotlin 2.2.x and 2.3.x are unsupported because the compiler plugin uses Kotlin
compiler APIs that differ across compiler versions. Check the supported Kotlin line before changing
your project's Kotlin version.

During 0.x, the project aims to keep the test DSL, add-on installation and generator helpers
source-compatible across patch releases. Lower-level APIs marked `@ExperimentalFiktionApi`,
including generated metadata and automatic registration, may change before 1.0.
