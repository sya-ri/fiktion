# Fiktion

[![CI](https://github.com/sya-ri/fiktion/actions/workflows/ci.yml/badge.svg)](https://github.com/sya-ri/fiktion/actions/workflows/ci.yml)
[![Maven Central](https://img.shields.io/maven-central/v/dev.s7a/fiktion-core?label=maven%20central)](https://central.sonatype.com/artifact/dev.s7a/fiktion-core)
[![Gradle Plugin Portal](https://img.shields.io/gradle-plugin-portal/v/dev.s7a.fiktion?label=gradle%20plugin)](https://plugins.gradle.org/plugin/dev.s7a.fiktion)

Fiktion generates test data for Kotlin Multiplatform. Give `fake<T>()` a Kotlin type and set the properties
that matter to the test. The compiler plugin reads your constructors, so you can use existing models without
adding annotations or writing a fixture builder for each class.

## Generate a paid order

[Apply the Gradle plugin and add the test dependency](https://fiktion.s7a.dev/getting-started.html).
In a Kotlin test source set, define an order with a nested customer.

```kotlin
import dev.s7a.fiktion.fake
import dev.s7a.fiktion.generates
import kotlin.test.Test
import kotlin.test.assertEquals

data class Customer(val id: String, val email: String)
data class Order(val id: String, val customer: Customer, val status: OrderStatus)
enum class OrderStatus { Draft, Paid, Shipped }

class OrderTest {
    @Test
    fun paidOrder() {
        val order = fake<Order>(seed = 123) {
            Order::status generates OrderStatus.Paid
        }

        assertEquals(OrderStatus.Paid, order.status)
    }
}
```

Fiktion fills in both IDs and the customer's email field. Reuse the seed to reproduce those strings.
If the test sends a receipt, [set the nested email address](https://fiktion.s7a.dev/rules.html#nested-properties)
to a valid address for your test mailer.

To run the [JVM example](examples/jvm-basic) from this checkout, use JDK 25 and the Gradle wrapper.

```sh
./gradlew -p examples/jvm-basic test
```

The example also checks that two calls with the same seed and rules produce equal orders.

## Documentation

- [Shape test data](https://fiktion.s7a.dev/rules.html) with property rules, related values, collections and shared test setup.
- [Configure generators](https://fiktion.s7a.dev/generators.html) to control ranges, lengths and formats.
- [Select a factory](https://fiktion.s7a.dev/types.html) for a class with a private constructor or [add support for library types](https://fiktion.s7a.dev/addons.html) from Java, Arrow Core and kotlinx-datetime.
- [Diagnose generation failures](https://fiktion.s7a.dev/troubleshooting.html) or [check test code with Detekt](https://fiktion.s7a.dev/detekt.html).
- [Install the Fiktion agent skill](https://fiktion.s7a.dev/agents.html) to help a coding agent write or review Kotlin fixtures.

See the [API reference](https://fiktion.s7a.dev/api/) for signatures and the [changelog](CHANGELOG.md) for release notes.
For local builds and contributions, read [CONTRIBUTING.md](CONTRIBUTING.md).

Fiktion is distributed under the [MIT License](LICENSE).
