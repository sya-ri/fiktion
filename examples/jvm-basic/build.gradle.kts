plugins {
    kotlin("jvm") version "2.5.0"
    id("dev.s7a.fiktion") version "0.7.0"
}

dependencies {
    testImplementation("dev.s7a:fiktion-core:0.7.0")
    testImplementation(kotlin("test"))
}

kotlin {
    jvmToolchain(25)
}
