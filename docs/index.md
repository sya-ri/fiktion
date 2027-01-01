---
layout: home
title: Fiktion
titleTemplate: Kotlin test data
hero:
  name: Fiktion
  text: Test data for Kotlin
  tagline: Pick the values your test depends on. Fiktion fills in the remaining constructor arguments, including nested objects.
  actions:
    - theme: brand
      text: Write your first test
      link: /getting-started
    - theme: alt
      text: Shape test data
      link: /rules
---

<div class="home-example">
<div>

## A paid order

```kotlin
val order = fake<Order>(seed = 123) {
    Order::status generates OrderStatus.Paid
}
```

The status is always `Paid`. The seed lets you reproduce the generated order ID and customer when a test fails.

</div>
<div>

## Working with your models

- [Set a nested property](./rules.md#nested-properties) on the customer.
- [Configure generators](./generators.md) for values such as prices and dates.
- [Choose a factory](./types.md) for a private constructor.
- [Use add-ons](./addons.md) for Arrow, Java and kotlinx-datetime.

</div>
</div>
