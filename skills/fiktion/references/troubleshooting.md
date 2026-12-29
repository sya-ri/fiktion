# Troubleshooting

## CannotGenerateException

Read the causes down to the failing type. The outer exception may name the order being
created, while the innermost exception identifies the customer field that needs a rule.
For a missing generator, the message includes the requested type, property path or
container part when available, the active configuration and suggested rules.

| What failed | What to try |
| --- | --- |
| An ordinary Kotlin class | [Check the plugin and source set](getting-started.md#choose-which-compilations-use-fiktion). Call `fake<YourClass>()` directly in that compilation. |
| A request hidden behind a generic helper | Replace the helper call temporarily with a direct, concrete request. If that works, move the call into a helper that names the actual model. |
| An interface or abstract class | [Supply a concrete implementation](types.md#supply-an-implementation) for that field or type. |
| A private constructor | [Select a factory](types.md#use-a-factory) and target the factory's input names and types. |
| A sealed hierarchy with no candidates | Ensure the plugin can see concrete leaves in the compilation, or choose a value explicitly. |
| A value class | Check the underlying type and [target its constructor value](types.md#value-classes) if needed. |
| An external library type | [Add the matching dependency](addons.md#choose-the-test-dependency) to the test compilation. |
| `Array<T>` | Use the compiler plugin and a concrete call such as `fake<Array<String>>()`. The runtime alone lacks the element construction metadata for generic arrays. |
| A missing type argument | Replace a star projection in the request with a concrete type. Check the [argument index](addons.md#generic-types) in a custom generator. |

For example, if `Delivery.address` requires an implementation, fix just that property.
This keeps other uses of the interface independent.

```kotlin
import dev.s7a.fiktion.*

interface Address
data class Street(val name: String) : Address
data class Delivery(val address: Address)

val delivery = fake<Delivery> {
    Delivery::address generates Street("Maple Street")
}
```

## The build cannot resolve Fiktion

If Gradle cannot find the plugin, check `pluginManagement.repositories` for the Gradle
Plugin Portal. For a missing test artifact, check Maven Central and the dependency scope.
If the plugin loads but reports incompatible compiler classes or methods, compare the
consumer Kotlin version with [the supported compiler line](getting-started.md#kotlin-compatibility).

If Kotlin reports an unresolved DSL operation, check the receiver as well as imports.
Inside `fake<Order>`, use `Order::id generates "123"`. For range or choice helpers use
`property(Order::quantity) generatesIn 1..5` on a model with a `quantity` field.
Put `type<T>()` and `typeFamily<T>()` rules in `Fiktion { ... }` or a shared configuration.
Import `dev.s7a.fiktion.invoke` for configuration keys and `dev.s7a.fiktion.generators`
functions individually when you use them.

## An add-on is present but its types still fail

Verify that the dependency is on the classpath of the compilation calling `fake`. Try
[an explicit install](addons.md#install-an-add-on-explicitly) with the same request.
If that works, check whether the plugin runs for this source set and inspect the packaged
add-on's `META-INF/fiktion/addons` resource. It should contain one fully qualified object
name per line.

### Time zones on the JVM

With Fiktion 0.6.3 and JDK 25, a direct `fake<kotlinx.datetime.TimeZone>()` call can
cause an `IllegalAccessError` for `java.time.ZoneRegion`. It can surface in another test
when Fiktion registers the compilation's metadata. Use the
[datetime add-on's `timeZone()` helper](addons.md#kotlinx-datetime) inside a generator
if you need a zone ID.

## A property rule has no effect

Check [scope and priority](rules.md#share-rules-across-tests). A per-call rule overrides
an instance rule. Within one scope, use an exact owner and type, such as
`property<Customer, String>("id")`, to distinguish matching names. If you supply an entire
customer, Fiktion has no reason to generate its nested properties.

- **Nulls.** A fixed nullable rule returns its supplied value. Use `orNullAt 30.percent`
  to allow `null`, or `name<String?>("nickname") generates null` to require it.
- **Defaults.** Use `generates default` or `orDefaultAt` only for arguments that declare a
  default. A root request has no constructor default to select.
- **Dependencies.** A value read with `dependsOn` must come from the same object's earlier
  constructor arguments. Set an explicit dependency value if Kotlin would supply its default.

## FiktionConfigurationException

Look for an empty set of choices or incompatible bounds. Check the
[order of generator settings](generators.md#combine-settings), especially when a per-call
setting changes only one bound of a shared range. Remove exclusions temporarily to confirm
whether they exhaust the available values. Check that lengths and sizes are non-negative
and progression steps are positive.

## The collection has the wrong size

A collection can be empty by default. Set `FiktionConfig.Collection.size` for lists and sets,
`FiktionConfig.Map.size` for maps, and `FiktionConfig.Array.size` for arrays.
Duplicate set elements or map keys can shrink the result. Use
[distinct keys or an exact set strategy](rules.md#lists-maps-and-sets). When exact generation
runs out of attempts, first make sure the requested number of distinct values exists.

If the elements generate correctly but the requested collection class cannot be built,
[register a converter](addons.md#collection-converters). Check whether the target accepts
null elements, keys and values.

## A failure changes between runs

Pass a seed explicitly, for example `fake<Order>(seed = 123)`. Repeat the same request with
the same rules. Check for a `withSeed` override or a custom generator that reads the clock
or creates a separate random source. Use the [generator context](generators.md#seeds-and-child-values)
for reproducible child values.

If the test only fails in a suite, look for `Fiktion.configure` without restoration and
[move local rules into an instance](rules.md#share-rules-across-tests). A failed
`snapshot.restore()` means another configuration has replaced the one you installed.
