# Generator settings

Use `using` to change the output of a generator without replacing it. For example, make a
six-digit recovery code. The result is a string, so it can start with a zero.

```kotlin
import dev.s7a.fiktion.*
import dev.s7a.fiktion.generators.*

val code = fake<String> {
    this using FiktionConfig.String.length(6)
    this using FiktionConfig.String.charset(FiktionCharset.Numeric)
}
```

Inside `fake<String>`, `this using` configures the root type. It is a member of the receiver.
If you use explicit imports, include `dev.s7a.fiktion.invoke` for configuration keys such as
`charset`. Generator functions such as `string` and `int` are in `dev.s7a.fiktion.generators`.

## Set defaults and override a property

An instance can apply the same settings to all matching values. Here a batch contains three
records. Their IDs have twelve characters and their labels have eight.

```kotlin
data class Record(val id: String, val label: String)

val fixtures = Fiktion {
    this using FiktionConfig.Collection.size(3)
    this using FiktionConfig.String.length(8)
    property(Record::id) using FiktionConfig.String.length(12)
}

val records = fixtures.fake<List<Record>>()
```

In a single `fake<Record>` call you can use the shorter form
`Record::id using FiktionConfig.String.length(12)`.
For parts of a container, use [element, key and value](rules.md#lists-maps-and-sets).

## Combine settings

A range defines the initial choices. Set a lower or upper bound and then remove any gaps.
The only possible scores in this example are 15 and 18.

```kotlin
val score = fake<Int> {
    this using FiktionConfig.Int.range(10..20)
    this using FiktionConfig.Int.min(15)
    this using FiktionConfig.Int.max(18)
    this using FiktionConfig.Int.excluding(listOf(16..17))
}
```

Fiktion applies matching settings from lower to higher [rule priority](rules.md#share-rules-across-tests).
For the same scope and target, declaration order matters.

- `range(10..20)` followed by `min(15)` leaves `15..20`. Reversing the calls leaves `10..20`.
- `range`, `length` and `size` replace both bounds and clear earlier exclusions. For a fixed
  value, use `size(3)`.
- Each `excluding` setting replaces the previous list for that key. To remove two intervals,
  pass both in one call, such as `excluding(listOf(11..12, 16..17))`. This differs from
  [chaining exclusions on a selection](rules.md#ranges-and-choices).

Empty ranges, negative sizes or lengths, and non-positive steps cause
`FiktionConfigurationException`. A very sparse range may also fail to yield a candidate.

### Setting names

Each group below lives under `FiktionConfig`. For example, `String` uses
`FiktionConfig.String.minLength(4)` to set its lower bound. Strings default to 1–32
alphanumeric characters. Collections and maps default to 0–5 generated elements or entries.

| Group | Set both bounds | Adjust one bound | Exclude intervals |
| --- | --- | --- | --- |
| Numeric values and `Duration` | `range` | `min`, `max` | `excluding` |
| `String`, `Regex` | `length` | `minLength`, `maxLength` | `excludingLengths` |
| `Collection`, `Map`, `Array` | `size` | `minSize`, `maxSize` | `excludingSizes` |
| Range and progression endpoints, e.g. `IntRange` | `bounds` | `minBound`, `maxBound` | `excludingBounds` |
| Progression steps, e.g. `IntProgression` | `step` | `minStep`, `maxStep` | `excludingSteps` |
| `Instant` seconds | `epochSeconds` | `minEpochSeconds`, `maxEpochSeconds` | `excludingEpochSeconds` |
| `Instant` fractional part | `nanosecond` | `minNanosecond`, `maxNanosecond` | `excludingNanoseconds` |

## Domain generators

A string generator knows nothing about email syntax. Write a `FakeContext` extension when
several tests need the same format, then register it on the matching field.

```kotlin
data class Subscriber(val email: String)

fun FakeContext.mailbox(): String {
    val local = string(length = 8, charset = FiktionCharset.LowercaseAlpha)
    return "$local@example.test"
}

val subscribers = Fiktion {
    Subscriber::email generatesBy { mailbox() }
}

val subscriber = subscribers.fake<Subscriber>(seed = 123)
```

To reuse the settings at the current target, call a helper without an argument. For example,
`int()` samples the configured integer range. You can also sample directly with
`FiktionConfig.Int.range()`, `FiktionConfig.String.length()` or `FiktionConfig.Collection.size()`.
Use `string(length = 8)` when the length is part of the format.

For locale-specific names or addresses on the JVM, a library such as
[Datafaker](https://www.datafaker.net/) can supply values inside `generatesBy`. A separate
random source needs its own seed if the test must repeat.

### Seeds and child values

Set `fake<T>(seed = 123)` to repeat a call with the same inputs. A `withSeed` inside the
`fake` block takes priority over the argument, which takes priority over an instance or
global seed. Use one source for the call. To fix just one generator's seed, append
`withSeed 456` to its rule.

Inside a generator use `random` for seeded draws. `seed`, `type`, `property`, `path`, `depth` and
`index` describe the current request. When a custom generator invokes a child lambda, pass
a child context so each child receives its own seed and position.

```kotlin
fun <T> FakeContext.twoSamples(sample: FakeContext.() -> T): List<T> =
    List(2) { index -> sample(childContext(index)) }
```

`childContext` increases the depth and derives a seed from the index. When two children
share a public index, supply different `seedIndex` values. For generic maps,
[`fakeKey` and `fakeValue`](addons.md#generic-types) already do this.

## Built-in helpers

Call these functions inside a generator lambda or a `FakeContext` extension.
Use [`fake<T>()`](getting-started.md#write-the-test) outside that context.

| Data | Examples |
| --- | --- |
| Numbers | `byte()`, `short()`, `int(1..6)`, `long(1L, 10L)`, `float()`, `double()`, `ubyte()`, `ushort()`, `uint()`, `ulong()` |
| Characters and text | `char('a'..'z')`, `string(length = 4..8)`, `regex()` |
| Choices | `boolean()`, `oneOf("small", "large")`, `oneOf(listOf(1, 2, 3) excluding 2)` |
| Time and identifiers | `duration()`, `durationUnit()`, `instant()`, `uuid()` |
| Ranges and progressions | `intRange()`, `longProgression()`, `uintRange()`, `ulongProgression()`, `charRange()` |
| Containers | `list(size = 3) { int() }`, `set { string() }`, `map(key = { string() }, value = { int() })`, `sequence { int() }` |
| Mutable containers | `mutableList { int() }`, `mutableSet { string() }`, `mutableMap(key = { string() }, value = { int() })` |
| Primitive arrays | `byteArray()`, `intArray()`, `charArray()`, `booleanArray()` and the other primitive and unsigned variants |
| Tuples and results | `pair(first = { int() }, second = { string() })`, `triple({ int() }, { int() }, { int() })`, `result(failureProbability = 30.percent) { string() }` |
| Exceptions | `exception()`, `illegalStateException()`, `illegalArgumentException()`, `noSuchElementException()`, `assertionError()` |

`FiktionCharset` includes `LowercaseAlpha`, `UppercaseAlpha`, `Alpha`, `Numeric`, `LowercaseAlphaNumeric`,
`UppercaseAlphaNumeric` and `AlphaNumeric`. Use `+` to combine character sets. The
[API reference](https://fiktion.s7a.dev/api/) lists overloads and default arguments.
