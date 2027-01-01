# Shape test data

Start with a rule on the property your test reads. A rule inside `fake { ... }` lasts for that call,
including the nested values Fiktion creates. These examples use the order from
[Your first test](getting-started.md#write-the-test). Put model declarations at file scope
and the `fake` calls inside your tests.

```kotlin
import dev.s7a.fiktion.*
import dev.s7a.fiktion.generators.string

data class Order(val id: String, val customer: Customer, val status: OrderStatus)
data class Customer(val id: String, val email: String)
enum class OrderStatus { Draft, Paid, Shipped }
```

## Nested properties

A receipt test needs the address on one specific customer. Use `/` to follow the path from
the order to the email field.

```kotlin
val order = fake<Order> {
    Order::status generates OrderStatus.Paid
    (Order::customer / Customer::email) generates "buyer@example.test"
}
```

Group several rules under `Order::customer` when they apply to the same nested object. The
customer ID below stays fixed while the order ID is still generated.

```kotlin
val order = fake<Order> {
    Order::customer {
        Customer::id generates "customer-42"
        Customer::email generatesBy { "buyer-${string(length = 8)}@example.test" }
    }
}
```

`generates` reuses the supplied value. Use `generatesBy` when each match needs a fresh object,
especially for mutable fixtures. The lambda receives a [generator context](generators.md#domain-generators)
with a seeded random source.

## Ranges and choices

A valid invoice line can have any quantity between 1 and 20. Use `generatesIn` to bound it and
`generatesOneOf` to choose a shipping service from a list. Both helpers need a rule target,
which `property(...)` creates from the property reference.

```kotlin
data class Line(val quantity: Int, val service: String)

val line = fake<Line> {
    property(Line::quantity) generatesIn 1..20
    property(Line::service) generatesOneOf listOf("ground", "express")
}
```

Use `generates auto` to request automatic generation for a target, even when a broader rule
supplies a value. For an enum you can remove entries before Fiktion chooses one.

```kotlin
val unshipped = fake<Order> {
    Order::status generates auto excluding OrderStatus.Shipped
}
```

Here `unshipped.status` can be `Draft` or `Paid`. Chain `excluding` calls, pass a collection, or
filter with a predicate such as `excluding { status: OrderStatus -> status.name.startsWith("Ship") }`.
Exclusions accumulate on enum, [sealed subtype](types.md#sealed-types) and `generatesOneOf`
selections. Removing every candidate throws `FiktionConfigurationException`.

## Derive a field from earlier values

Use `dependsOn` when one constructor argument should agree with another.

```kotlin
val customer = fake<Customer> {
    Customer::id generates "buyer-7"
    Customer::email.dependsOn(Customer::id) generatesBy { id ->
        "$id@example.test"
    }
}
```

The email is `buyer-7@example.test`. For several dependencies, the lambda receives the values
in the order you list them.

```kotlin
data class Name(val first: String, val last: String, val display: String)

val name = fake<Name> {
    Name::display.dependsOn(Name::first, Name::last) generatesBy { first, last ->
        "$first $last"
    }
}
```

Each dependency must be a direct constructor property of the same object and appear before
the dependent argument in the constructor. Moving the rule higher in the block cannot change
that order. If an earlier argument has a default, give it an explicit value. Kotlin evaluates
defaults during construction, too late for Fiktion to read them.

## Nulls and constructor defaults

For an automatic nullable value, Fiktion chooses `null` half the time. For a constructor argument
with a default, it chooses the default half the time. Give an explicit rule to fix either choice.

```kotlin
data class Contact(val nickname: String?, val locale: String = "en")

val anonymous = fake<Contact> {
    Contact::nickname generates null
    Contact::locale generates default
}
```

Here `anonymous.nickname` is always `null` and `anonymous.locale` is always `"en"`.
`generates default` requires a constructor argument with a declared default.

To vary the result deliberately, set a probability between `0.0` and `1.0` or use `percent`.

```kotlin
val contact = fake<Contact> {
    Contact::nickname generates "Pat" orNullAt 0.3
    Contact::locale generates "fr" orDefaultAt 30.percent
}
```

Both rules now allow a 30% chance of the alternative. Without the modifiers, they always
give `"Pat"` and `"fr"`. For a name-based rule that supplies `null`, specify the nullable type
so Kotlin can infer the intended target, as in `name<String?>("nickname") generates null`.

## Lists, maps and sets

Set the size on the collection and use `element` to control each generated item. The three
quantities below are independent draws from the same range.

```kotlin
val quantities = fake<List<Int>> {
    this using FiktionConfig.Collection.size(3)
    element using FiktionConfig.Int.range(1..20)
}
```

For a list inside another object, target the list and its elements from the outer block.
The shorthand `Cart::quantities { ... }` cannot contain an `element` rule.

```kotlin
data class Cart(val quantities: List<Int>)

val cart = fake<Cart> {
    Cart::quantities using FiktionConfig.Collection.size(3)
    property(Cart::quantities).element using FiktionConfig.Int.range(1..20)
}
```

For maps, configure `key` and `value` separately. Use `index` in the key if you need distinct
keys. Duplicate keys would otherwise reduce the final map size.

```kotlin
val stock = fake<Map<String, Int>> {
    this using FiktionConfig.Map.size(2)
    key generatesBy { "sku-$index" }
    value generatesBy { index + 1 }
}
```

The result is `mapOf("sku-0" to 1, "sku-1" to 2)`. You can chain targets such as `value.element`
for a map of lists, or group the parts of each map in a list.

```kotlin
val batches = fake<List<Map<String, Int>>> {
    element {
        key using FiktionConfig.String.length(4)
        value using FiktionConfig.Int.range(10..20)
    }
}
```

A set drops duplicate values by default. If you need exactly three distinct labels, enable
`UniqueElementStrategy.Exact`.

```kotlin
val labels = fake<Set<String>> {
    this using FiktionConfig.Collection.size(3)
    this using FiktionConfig.Collection.uniqueElementStrategy(
        UniqueElementStrategy.Exact(maxAttemptsPerElement = 16)
    )
}
```

Fiktion tries up to `size * maxAttemptsPerElement` candidates, here 48. If it cannot reach
three distinct values it throws `CannotGenerateException`. A set of three booleans would
always fail, regardless of the retry limit.

## Share rules across tests

Create a `Fiktion` instance when several tests need the same convention. Call `fixtures.fake`
to use it. Other tests can keep calling `fake` without picking up the instance rules.

```kotlin
val fixtures = Fiktion {
    Customer::email generatesBy { "user-${string(length = 8)}@example.test" }
}

val order = fixtures.fake<Order>(seed = 123)
```

Choose the narrowest target that expresses the convention.

| Target in shared configuration | What it matches |
| --- | --- |
| `Customer::id` or `property<Customer, String>("id")` | The customer's string ID, including when nested |
| `property<Customer, String>()` | Any string argument on a customer |
| `property<Customer, String>(".*Id".toRegex())` | String arguments on customers whose names end in `Id` |
| `property(Order::customer / Customer::id)` | The ID along that path |
| `name<String>("id")` | String arguments named `id` across owners |
| `name<String>(".*Name".toRegex())` | String arguments matching a naming convention |
| `type<Customer>()` | Every customer |
| `typeFamily<Box<*>>()` | Every [concrete instantiation of a generic type](addons.md#generic-types) |

When several generation rules match, per-call rules win, followed by instance rules, global
rules, add-ons and built-ins. Within each level, the more specific target wins. A path beats
a name, for example. For equally specific targets the last matching rule wins.
[Generator settings](generators.md#combine-settings) can also combine across these levels.

### Test frameworks

| Framework | Where to create an instance |
| --- | --- |
| `kotlin.test` | Assign `fixtures = Fiktion { ... }` to a `lateinit var` in `@BeforeTest` for a fresh instance per test. |
| JUnit 5 | Use a class property. With `@TestInstance(TestInstance.Lifecycle.PER_CLASS)`, a non-static `@BeforeAll` can initialize one instance for the class. |
| Kotest | Create the instance inside the spec body, alongside the test declarations. With `SingleInstance`, tests in the same spec share it. |

### Process-wide defaults

If an existing helper calls top-level `fake` and must use shared defaults, `Fiktion.configure`
affects the whole process, including instances without a closer matching rule. Keep changes out
of individual tests that can run in parallel. Save and restore the previous configuration.

```kotlin
val snapshot = Fiktion.configure {
    name<String>("email") generates "mailbox@example.test"
}
try {
    check(fake<Customer>().email == "mailbox@example.test")
} finally {
    check(snapshot.restore())
}
```

In a sequential `kotlin.test` suite, pair setup in `@BeforeTest` with restoration in `@AfterTest`.
`restore()` returns `false` if another configuration has taken its place. Locate the other
writer before retrying. `restore(force = true)` overwrites newer changes, so reserve it for
teardown code that owns the entire process.

### JUnit 5 extension

If your JUnit project needs one shared configuration, use a root store. This example
uses JUnit Jupiter 5.13, which closes stored `AutoCloseable` resources by default.
Register the extension with `@ExtendWith(MailboxExtension::class)` on each participating
test class. Once installed, the rules affect all tests in the process until the root closes.

```kotlin
import dev.s7a.fiktion.*
import org.junit.jupiter.api.extension.BeforeAllCallback
import org.junit.jupiter.api.extension.ExtensionContext

class MailboxExtension : BeforeAllCallback {
    override fun beforeAll(context: ExtensionContext) {
        context.root.getStore(ExtensionContext.Namespace.GLOBAL)
            .getOrComputeIfAbsent(Mailbox::class.java) { Mailbox() }
    }

    private class Mailbox : AutoCloseable {
        private val snapshot = Fiktion.configure {
            name<String>("email") generates "mailbox@example.test"
        }

        override fun close() {
            check(snapshot.restore())
        }
    }
}
```

### Kotest project configuration

For a Kotest 5 project with shared defaults, use the project lifecycle. Add the hooks
to your existing project configuration if you already have one.

```kotlin
package io.kotest.provided

import dev.s7a.fiktion.*
import io.kotest.core.config.AbstractProjectConfig

class ProjectConfig : AbstractProjectConfig() {
    private lateinit var snapshot: FiktionSnapshot

    override suspend fun beforeProject() {
        snapshot = Fiktion.configure {
            name<String>("email") generates "mailbox@example.test"
        }
    }

    override suspend fun afterProject() {
        check(snapshot.restore())
    }
}
```
