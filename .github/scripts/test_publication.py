import io
import json
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

import publication as p


class PublicationTests(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual(24, len(set(p.MODULES)))
        self.assertIn("fiktion-core-iossimulatorarm64", p.MODULES)

    @patch("publication.urlopen")
    def test_only_not_found_is_absence(self, read):
        for status in (401, 403, 429, 500):
            read.side_effect = HTTPError("url", status, "", {}, None)
            with self.assertRaises(HTTPError):
                p.pom(p.GROUP, "fiktion-core", "0.7.0")
        read.side_effect = HTTPError("url", 404, "", {}, None)
        self.assertFalse(p.pom(p.GROUP, "fiktion-core", "0.7.0"))

    @patch("publication.pom")
    def test_partial_release_stops_preflight(self, read):
        read.side_effect = lambda group, name, version: name == p.MODULES[-1]
        with self.assertRaisesRegex(ValueError, "Already published"):
            p.check_publication("preflight", "0.7.0")

    @patch("publication.urlopen")
    def test_wrong_plugin_dependency(self, read):
        read.return_value = io.BytesIO(b"""
        <project xmlns="http://maven.apache.org/POM/4.0.0">
          <groupId>dev.s7a.fiktion</groupId>
          <artifactId>dev.s7a.fiktion.gradle.plugin</artifactId>
          <version>0.7.0</version>
          <dependencies><dependency><version>0.6.3</version></dependency></dependencies>
        </project>""")
        with self.assertRaisesRegex(ValueError, "implementation"):
            p.check_publication("portal", "0.7.0")

    @patch.dict("os.environ", MAVEN_CENTRAL_USERNAME="fixture", MAVEN_CENTRAL_PASSWORD="fixture")
    @patch("publication.build_opener")
    def test_deployments(self, opener):
        for state in ("PUBLISHING", "FAILED", "PUBLISHED"):
            data = {"totalResultCount": 1, "deployments": [{
                "deploymentState": state,
                "deploymentComponents": [{"purl": "pkg:maven/dev.s7a/fiktion-core@0.7.0"}],
            }]}
            opener.return_value.open.return_value = io.BytesIO(json.dumps(data).encode())
            with self.assertRaises(ValueError):
                p.check_deployments("0.7.0")
