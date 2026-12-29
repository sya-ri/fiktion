# Agent skill

The [Fiktion skill](https://github.com/sya-ri/fiktion/tree/main/skills/fiktion) helps a coding
agent set up Fiktion, replace hand-built test fixtures and diagnose generation failures in a
Kotlin project. It includes local copies of the guides so the agent can look up the DSL
while editing a test.

## Install in your project

Use an editor or coding agent that supports Agent Skills. Run the Skills CLI from the
project you want to change. It needs Node.js, npm and access to the public repository.

```sh
npx skills add sya-ri/fiktion --skill fiktion
```

Select your agent and project scope. If your GitHub CLI supports `gh skill`, you can also
preview and install the same directory directly.

```sh
gh skill preview sya-ri/fiktion skills/fiktion
gh skill install sya-ri/fiktion skills/fiktion
```

Start a new session in your project and confirm that `fiktion` appears in your agent's
skill list. The install adds instructions and references. The module still needs
[the Gradle plugin and test dependency](getting-started.md#set-up-gradle).

## Ask for a fixture change

Give the agent access to your build files, the model and the test. It needs the project's
JDK and permission to run the relevant Gradle test task to verify its edits.

For example, in a project with an order test, try this request.

> Use the fiktion skill to replace the manual order fixture in OrderTest. Keep the order
> paid and the buyer's email fixed at buyer@example.test. Let Fiktion fill in both IDs.
> Keep the existing assertions and run the test.

Expect a [property rule and a nested path](rules.md#nested-properties) in the test. A change
to one fixture should leave other tests' defaults alone. The agent should report which test
ran and its result. If it cannot tell which module owns `OrderTest` or which values the test
relies on, it should identify the missing detail before changing the fixture.

For a failure, include the full [exception chain](troubleshooting.md#cannotgenerateexception),
the target source set and the command that reproduces it.
