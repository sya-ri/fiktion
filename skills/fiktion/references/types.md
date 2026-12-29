# Constructors and factories

The compiler plugin records how to create the concrete types it sees at calls to `fake<T>()`
and `fixtures.fake<T>()`. It follows nested constructor arguments, so a call to
`fake<Envelope<Parcel>>()` can construct the parcel as well.

```kotlin
import dev.s7a.fiktion.*

data class Parcel(val trackingId: String)
data class Envelope<T>(val contents: T)

val envelope = fake<Envelope<Parcel>> {
    (Envelope<Parcel>::contents / Parcel::trackingId) generates "P-123"
}
```

Use concrete type arguments at the call site. An inline helper that forwards an unknown `T`
to `fake<T>()` can hide the concrete request from the plugin. Put generation in an
[enabled compilation](getting-started.md#choose-which-compilations-use-fiktion).

## Which types work automatically?

| Kotlin declaration | How Fiktion creates a value |
| --- | --- |
| Regular class or data class | Fills supported primary constructor arguments, including those on local classes. |
| Value class | Generates the single underlying constructor value. |
| Enum | Chooses an entry. |
| Sealed class or sealed interface | Selects a concrete leaf and generates it. |
| Object or companion object | Uses the singleton. |
| Generic array | Generates elements using the concrete element type visible to the plugin, including nested arrays. |

Keep the example model declarations at file scope. If Kotlin reports an error in
`InventNamesForLocalClasses` during JVM compilation, move the local model outside the test
function. This can occur when generated code in another file refers to a local class.

A constructor can accept a parameter without exposing a public property. Use the parameter name
and type for a private property or a parameter without `val` or `var`.

```kotlin
class Label(private val prefix: String, number: Int) {
    val text = "$prefix-$number"
}

val label = Fiktion {
    property<Label, String>("prefix") generates "box"
    property<Label, Int>("number") generates 7
}.fake<Label>()
```

The result has `text == "box-7"`. For one call, `name<String>("prefix")` in the `fake<Label>`
block also works. A name rule can match other owners, so use the owner-specific form in
shared configuration.

## Use a factory

For a class with a private primary constructor, tell the plugin which top-level, object or
companion object function to use. Import `dev.s7a.fiktion.*` for the DSL in these examples.
Declare `constructsBy` in an enabled compilation. Without the plugin it registers no metadata.

```kotlin
enum class Role { Guest, Admin }

class Account private constructor(val id: String, val role: Role) {
    companion object {
        fun create(id: String, roleName: String = "Guest"): Account =
            Account(id, Role.valueOf(roleName))
    }
}

val accounts = Fiktion {
    type<Account>() constructsBy Account::create
    property<Account, String>("roleName") generates "Admin"
}

val admin = accounts.fake<Account>()
```

`admin.role` is `Role.Admin`. The factory takes a `String` named `roleName` even though the
stored property is a `Role` named `role`. Target the factory parameter so `Role.valueOf`
gets a valid name. To use the factory's default, replace the last rule with
`property<Account, String>("roleName") generates default`.

If several tests need to work directly with `Role`, define a top-level factory in test code,
such as `fun testAccount(id: String, role: Role) = Account.create(id, role.name)`. Choose
`type<Account>() constructsBy ::testAccount` and target `role` as a `Role`.

### Overloaded and nullable factories

For overloaded functions, specify the signature on a local callable reference. Preserve
`KFunction2` so the plugin can read argument names and defaults.

```kotlin
val create: kotlin.reflect.KFunction2<String, String, Account> = Account::create
val guests = Fiktion {
    type<Account>() constructsBy create
    property<Account, String>("roleName") generates default
}
```

A factory returning `Account?` can serve a nullable target with
`type<Account?>() constructsBy Account::createOrNull`. Its metadata applies only to
`fake<Account?>()`. A request for `fake<Account>()` still needs a non-null construction path.

## Value classes

For a public underlying property, target the property itself.

```kotlin
@JvmInline
value class TrackingId(val value: String)

val tracking = fake<TrackingId> {
    TrackingId::value generates "P-123"
}
```

If `value` is private, write `name<String>("value") generates "P-123"` inside the call.
To replace every instance in a fixture, use
`type<TrackingId>() generates TrackingId("P-123")` in `Fiktion { ... }`.

## Sealed types

For a sealed hierarchy, the plugin collects concrete leaves, including leaves nested under
another sealed type. Exclude a subtype to constrain which one it selects.

```kotlin
sealed interface Delivery
data class Courier(val trackingId: String) : Delivery
data object Pickup : Delivery

val delivery = Fiktion {
    type<Delivery>() generates auto excluding Pickup::class
}.fake<Delivery>()
```

Here the result is a `Courier`. For a generic subtype, pass a `KType` such as
`kotlin.reflect.typeOf<BoxMessage<String>>()` to distinguish its type arguments. For a
predicate, give its parameter an explicit type, as in
`excluding { t: kotlin.reflect.KType -> t.classifier == Pickup::class }`.
Leave at least one candidate available.

## Supply an implementation

For an ordinary interface or abstract class, provide an implementation the test can use.

```kotlin
interface Destination
data class Locker(val number: Int) : Destination

val destinations = Fiktion {
    type<Destination>() generatesBy { Locker(random.nextInt(1, 100)) }
}

val destination = destinations.fake<Destination>()
```

A [property rule](rules.md#nested-properties) also works if only one property needs this
implementation. Provide an explicit value, generator or accessible factory for fun interfaces,
annotation classes, inner classes, classes without a primary constructor, private or protected
constructors, and unsupported parameters such as `vararg`. For common third-party types, check
[available add-ons](addons.md) first.
