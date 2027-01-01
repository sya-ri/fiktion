"""Read-only publication gates. Only Gradle writes to the registries."""

import base64
import json
import os
import re
import sys
import time
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, Request, build_opener, urlopen
from xml.etree import ElementTree

GROUP = "dev.s7a"
PLUGIN = "dev.s7a.fiktion"
TARGETS = ("", "-jvm", "-js", "-wasm-js", "-linuxx64", "-macosarm64", "-iossimulatorarm64")
MODULES = [
    f"fiktion-{project}{target}"
    for project in ("core", "addon-arrow-core", "addon-kotlinx-datetime")
    for target in TARGETS
] + ["fiktion-addon-java", "fiktion-compiler-plugin", "fiktion-detekt-rules"]


def pom(group, artifact, version):
    base = ("https://repo.maven.apache.org/maven2" if group == GROUP
            else "https://plugins.gradle.org/m2")
    url = f"{base}/{group.replace('.', '/')}/{artifact}/{version}/{artifact}-{version}.pom"
    try:
        with urlopen(url, timeout=30) as response:
            root = ElementTree.fromstring(response.read())
    except HTTPError as error:
        if error.code == 404:
            return False
        raise
    actual = tuple(root.findtext(f"{{*}}{key}") for key in ("groupId", "artifactId", "version"))
    if actual != (group, artifact, version):
        raise ValueError(f"Unexpected POM at {url}")
    if group == PLUGIN:
        dep = root.find("{*}dependencies/{*}dependency")
        if (dep is None or dep.findtext("{*}groupId") != GROUP
                or dep.findtext("{*}artifactId") != "fiktion-gradle-plugin"
                or dep.findtext("{*}version") != version):
            raise ValueError("Unexpected plugin implementation")
    return True


def check_deployments(version):
    username = os.environ["MAVEN_CENTRAL_USERNAME"]
    password = os.environ["MAVEN_CENTRAL_PASSWORD"]
    if not username or not password:
        raise ValueError("Missing Central credentials")
    auth = base64.b64encode(f"{username}:{password}".encode()).decode()
    endpoint = "https://central.sonatype.com/api/v1/publisher/deployments"
    request = Request(endpoint + "?page=0&size=100", headers={"Authorization": "Bearer " + auth})

    class NoRedirect(HTTPRedirectHandler):
        def redirect_request(self, *args):
            return None

    with build_opener(NoRedirect).open(request, timeout=30) as response:
        page = json.load(response)
    if len(page["deployments"]) != page["totalResultCount"]:
        raise ValueError("Incomplete Central history. Inspect all pages before publishing.")
    for item in page["deployments"]:
        state = item["deploymentState"]
        if state not in ("PUBLISHED", "FAILED"):
            raise ValueError(f"Outstanding Central deployment: {state}")
        components = item.get("deploymentComponents") or []
        if any(c.get("purl") == f"pkg:maven/{GROUP}/{name}@{version}"
               for c in components for name in MODULES):
            raise ValueError(f"Existing Fiktion deployment: {state}")
        if state == "FAILED" and "fiktion" in json.dumps(item).lower() and version in json.dumps(item):
            raise ValueError("Inspect the previous failed Fiktion deployment")


def check_publication(operation, version):
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
        raise ValueError("Expected a stable release version")
    marker = (PLUGIN, f"{PLUGIN}.gradle.plugin", version)
    central = [(GROUP, name, version) for name in MODULES]
    if operation in ("preflight", "check-portal"):
        for coord in ([marker] + central if operation == "preflight" else [marker]):
            if pom(*coord):
                raise ValueError(f"Already published: {coord[1]}. Verify instead of uploading again.")
        if operation == "preflight":
            check_deployments(version)
        return

    missing = central if operation == "central" else [marker]
    deadline = time.monotonic() + 1800
    while missing:
        missing = [coord for coord in missing if not pom(*coord)]
        if not missing:
            print(f"Verified {operation} for {version}")
            return
        print("Waiting for " + ", ".join(coord[1] for coord in missing), flush=True)
        if time.monotonic() >= deadline:
            raise TimeoutError("Check propagation using verify. Do not resubmit.")
        time.sleep(60)


if __name__ == "__main__":
    if sys.argv[1:] not in (["preflight"], ["central"], ["check-portal"], ["portal"]):
        sys.exit("Expected preflight, central, check-portal or portal")
    check_publication(sys.argv[1], os.environ["VERSION"])
