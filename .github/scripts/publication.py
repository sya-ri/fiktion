"""Read-only publication gates. Only Gradle writes to the registries."""

import argparse
import base64
import json
import os
import re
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


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def deployments():
    username = os.environ["MAVEN_CENTRAL_USERNAME"]
    password = os.environ["MAVEN_CENTRAL_PASSWORD"]
    if not username or not password:
        raise ValueError("Missing Central credentials")
    auth = base64.b64encode(f"{username}:{password}".encode()).decode()
    endpoint = "https://central.sonatype.com/api/v1/publisher/deployments"
    client = build_opener(NoRedirect)
    index = 0
    seen = set()
    while True:
        request = Request(f"{endpoint}?page={index}&size=100",
                          headers={"Authorization": "Bearer " + auth})
        with client.open(request, timeout=30) as response:
            page = json.load(response)
        if page["page"] != index:
            raise ValueError("Unexpected Central history page")
        for item in page["deployments"]:
            seen.add(item["deploymentId"])
            yield item
        index += 1
        if index >= page["pageCount"]:
            if len(seen) != page["totalResultCount"]:
                raise ValueError("Incomplete Central history")
            return


def check_deployments(version):
    expected = {f"pkg:maven/{GROUP}/{name}@{version}" for name in MODULES}
    for item in deployments():
        state = item["deploymentState"]
        components = item.get("deploymentComponents") or []
        if any(c.get("purl") in expected for c in components):
            raise ValueError(f"Existing Fiktion deployment: {state}")
        if not components or not all(c.get("purl") for c in components):
            if state not in ("PUBLISHED", "FAILED"):
                raise ValueError(f"Unidentified Central deployment: {state}")
            details = json.dumps(item).lower()
            if "fiktion" in details and re.search(rf"(?<![\d.]){re.escape(version)}(?!\d)", details):
                raise ValueError(f"Inspect the previous Fiktion deployment: {state}")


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
    parser = argparse.ArgumentParser()
    parser.add_argument("operation", choices=["preflight", "central", "check-portal", "portal"])
    check_publication(parser.parse_args().operation, os.environ["VERSION"])
