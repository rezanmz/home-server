#!/usr/bin/env python3
"""Regression tests for the repository service-integration catalog."""

from __future__ import annotations

import copy
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import service_catalog  # noqa: E402


class ServiceCatalogTests(unittest.TestCase):
    def setUp(self) -> None:
        self.catalog = service_catalog.load_catalog()

    def test_catalog_structure_is_valid(self) -> None:
        errors: list[str] = []
        service_catalog.validate_catalog_structure(self.catalog, errors)
        self.assertEqual(errors, [])

    def test_generated_aggregate_files_are_current(self) -> None:
        errors: list[str] = []
        service_catalog.validate_generated_outputs(self.catalog, errors)
        self.assertEqual(errors, [])

    def test_catalog_is_decentralized_and_versioned(self) -> None:
        self.assertFalse((REPO_ROOT / "catalog" / "services.yaml").exists())
        entries = service_catalog.services(self.catalog)
        self.assertEqual(len(entries), 39)
        sources = [entry["_source"] for entry in entries]
        self.assertEqual(len(sources), len(set(sources)))
        self.assertTrue(all(source.endswith(".catalog.yaml") for source in sources))
        for source in sources:
            text = (REPO_ROOT / source).read_text()
            self.assertIn(
                "apiVersion: catalog.reza.network/v1alpha1",
                text,
            )

    def test_catalog_json_schemas_are_closed_and_valid_json(self) -> None:
        for name in ("cluster.schema.json", "service.schema.json"):
            schema = json.loads((REPO_ROOT / "catalog" / name).read_text())
            self.assertEqual(
                schema["$schema"], "https://json-schema.org/draft/2020-12/schema"
            )
        service_schema = json.loads(
            (REPO_ROOT / "catalog" / "service.schema.json").read_text()
        )
        self.assertFalse(
            service_schema["$defs"]["service"]["additionalProperties"]
        )
        self.assertFalse(
            service_schema["$defs"]["service"]["properties"]["spec"][
                "additionalProperties"
            ]
        )

    def test_schema_allows_groups_only_for_forward_auth(self) -> None:
        schema = json.loads(
            (REPO_ROOT / "catalog" / "service.schema.json").read_text()
        )
        forward_auth = schema["$defs"]["forwardAuth"]
        self.assertEqual(
            forward_auth["properties"]["profile"]["enum"],
            [
                "authentik-forward-single-v1",
                "authentik-forward-single-v2",
            ],
        )
        self.assertNotIn(
            "allowedGroups", schema["$defs"]["oidcAuth"]["properties"]
        )
        self.assertNotIn(
            "allowedGroups", schema["$defs"]["reasonAuth"]["properties"]
        )
        allowed_groups = forward_auth["properties"]["allowedGroups"]
        self.assertEqual(allowed_groups["type"], "array")
        self.assertEqual(allowed_groups["minItems"], 1)
        self.assertTrue(allowed_groups["uniqueItems"])
        self.assertEqual(
            allowed_groups["items"], {"type": "string", "minLength": 1}
        )
        self.assertNotIn("allowedGroups", forward_auth["required"])
        self.assertEqual(
            forward_auth["allOf"],
            [
                {
                    "if": {
                        "properties": {
                            "profile": {
                                "const": "authentik-forward-single-v1"
                            }
                        }
                    },
                    "then": {"not": {"required": ["allowedGroups"]}},
                    "else": {"required": ["allowedGroups"]},
                }
            ],
        )

    def test_authentik_blueprints_are_generated_from_service_descriptors(self) -> None:
        document = service_catalog.load_single_document(
            REPO_ROOT / "apps" / "authentik" / "application-blueprints.yaml"
        )
        data = document["data"]
        self.assertEqual(
            sorted(data),
            [
                "actual-budget.yaml",
                "audiobookshelf.yaml",
                "forward-auth.yaml",
                "headlamp.yaml",
                "mcphub.yaml",
                "open-webui.yaml",
            ],
        )
        self.assertIn(
            "actual-budget-60d8e2eef4cf4c928ee18cd2",
            data["actual-budget.yaml"],
        )
        self.assertIn(
            '"preferred_username": request.user.email',
            data["actual-budget.yaml"],
        )
        self.assertIn(
            "https://audiobooks.reza.network/auth/openid/mobile-redirect",
            data["audiobookshelf.yaml"],
        )
        self.assertIn("mode: forward_single", data["forward-auth.yaml"])

    def test_forward_auth_blueprint_has_one_authoritative_outpost(self) -> None:
        document = service_catalog.load_single_document(
            REPO_ROOT / "apps" / "authentik" / "application-blueprints.yaml"
        )
        data = document["data"]
        combined = "\n".join(data.values())
        self.assertEqual(
            combined.count("model: authentik_outposts.outpost"),
            1,
        )

        forward_auth = data["forward-auth.yaml"]
        outpost = forward_auth.split(
            "  - model: authentik_outposts.outpost",
            maxsplit=1,
        )[1]
        provider_ids = sorted(
            service["web"]["auth"]["application"]["slug"] + "-provider"
            for service in service_catalog.services(self.catalog)
            if service.get("web", {}).get("auth", {}).get("mode")
            == "forward-auth"
        )
        self.assertEqual(
            outpost.count("        - !KeyOf "),
            len(provider_ids),
        )
        for provider_id in provider_ids:
            self.assertIn(f"        - !KeyOf {provider_id}", outpost)

    def test_maintainerr_forward_auth_binds_home_admins(self) -> None:
        maintainerr = next(
            service
            for service in service_catalog.services(self.catalog)
            if service["id"] == "maintainerr"
        )
        auth = maintainerr["web"]["auth"]
        self.assertEqual(auth["mode"], "forward-auth")
        self.assertEqual(
            auth["profile"], "authentik-forward-single-v2"
        )
        self.assertEqual(auth["application"]["slug"], "maintainerr")
        self.assertEqual(auth["allowedGroups"], ["home-admins"])

        blueprint = service_catalog.authentik_forward_blueprint(
            [(maintainerr, auth)]
        )
        self.assertEqual(
            blueprint.count(
                "model: authentik_policies_expression.expressionpolicy"
            ),
            1,
        )
        self.assertEqual(
            blueprint.count("model: authentik_policies.policybinding"), 1
        )
        self.assertIn(
            "id: maintainerr-allowed-groups",
            blueprint,
        )
        self.assertIn(
            'name: "maintainerr allowed groups"',
            blueprint,
        )
        self.assertIn(
            "return any(ak_is_group_member(request.user, name=group) "
            'for group in ["home-admins"])',
            blueprint,
        )
        self.assertIn(
            "policy: !KeyOf maintainerr-allowed-groups",
            blueprint,
        )
        self.assertIn(
            "target: !Find [authentik_core.application, [slug, maintainerr]]",
            blueprint,
        )
        self.assertIn("order: 0", blueprint)

        document = service_catalog.load_single_document(
            REPO_ROOT / "apps" / "authentik" / "application-blueprints.yaml"
        )
        forward_auth = document["data"]["forward-auth.yaml"]
        self.assertIn(
            "id: maintainerr-allowed-groups",
            forward_auth,
        )
        self.assertIn(
            "return any(ak_is_group_member(request.user, name=group) "
            'for group in ["home-admins"])',
            forward_auth,
        )
        self.assertIn(
            "target: !Find [authentik_core.application, [slug, maintainerr]]",
            forward_auth,
        )

    def test_forward_auth_allowed_groups_emit_deterministic_bindings(self) -> None:
        service = {
            "id": "maintainerr",
            "name": "Maintainerr",
            "web": {"hostname": "maintainerr.reza.network"},
        }
        auth = {
            "application": {"slug": "maintainerr"},
            "profile": "authentik-forward-single-v2",
            "allowedGroups": ["zeta", "home-admins", "alpha"],
        }
        blueprint = service_catalog.authentik_forward_blueprint([(service, auth)])

        self.assertEqual(
            blueprint.count(
                "model: authentik_policies_expression.expressionpolicy"
            ),
            1,
        )
        self.assertEqual(
            blueprint.count("model: authentik_policies.policybinding"), 1
        )
        self.assertIn(
            "return any(ak_is_group_member(request.user, name=group) "
            'for group in ["alpha", "home-admins", "zeta"])',
            blueprint,
        )
        self.assertEqual(
            blueprint.count(
                "target: !Find [authentik_core.application, [slug, maintainerr]]"
            ),
            1,
        )
        self.assertEqual(
            blueprint,
            service_catalog.authentik_forward_blueprint([(service, auth)]),
        )

        # shrinking the group list updates the same policy in place instead
        # of accumulating bindings, so revoked groups lose access
        shrunk = dict(auth, allowedGroups=["home-admins"])
        shrunk_blueprint = service_catalog.authentik_forward_blueprint(
            [(service, shrunk)]
        )
        self.assertEqual(
            shrunk_blueprint.count(
                "model: authentik_policies_expression.expressionpolicy"
            ),
            1,
        )
        self.assertEqual(
            shrunk_blueprint.count("model: authentik_policies.policybinding"),
            1,
        )
        self.assertIn(
            "return any(ak_is_group_member(request.user, name=group) "
            'for group in ["home-admins"])',
            shrunk_blueprint,
        )
        self.assertIn(
            "id: maintainerr-allowed-groups",
            shrunk_blueprint,
        )

    def test_forward_auth_policy_identity_survives_display_rename(self) -> None:
        service = {
            "id": "maintainerr",
            "name": "Maintainerr",
            "web": {"hostname": "maintainerr.reza.network"},
        }
        auth = {
            "application": {"slug": "maintainerr"},
            "profile": "authentik-forward-single-v2",
            "allowedGroups": ["home-admins"],
        }
        before = service_catalog.authentik_forward_blueprint([(service, auth)])

        renamed = dict(service, name="Maintainerr Media Manager")
        after = service_catalog.authentik_forward_blueprint([(renamed, auth)])

        def policy_blocks(blueprint: str) -> list[str]:
            blocks: list[str] = []
            lines = blueprint.splitlines()
            start: int | None = None
            for index, line in enumerate(lines):
                if line.startswith(
                    "  - model: authentik_policies_expression."
                    "expressionpolicy"
                ):
                    start = index
                elif line.startswith("  - model:") and start is not None:
                    blocks.append("\n".join(lines[start:index]))
                    start = None
            if start is not None:
                blocks.append("\n".join(lines[start:]))
            return blocks

        self.assertEqual(policy_blocks(before), policy_blocks(after))
        self.assertIn(
            'name: "Maintainerr Media Manager"',
            after,
        )
        self.assertNotIn('name: "Maintainerr Media Manager"', before)

    def test_forward_auth_without_groups_emits_no_bindings(self) -> None:
        for service in service_catalog.services(self.catalog):
            auth = service.get("web", {}).get("auth", {})
            if auth.get("mode") != "forward-auth":
                continue
            if auth.get("allowedGroups") is None:
                emitted = service_catalog.authentik_forward_blueprint(
                    [(service, auth)]
                )
                self.assertNotIn(
                    "authentik_policies.policybinding",
                    emitted,
                    msg=(
                        f"{service['id']} forward-auth entry must not gain "
                        "policy bindings"
                    ),
                )
                self.assertNotIn(
                    "authentik_policies_expression.expressionpolicy",
                    emitted,
                    msg=(
                        f"{service['id']} forward-auth entry must not gain "
                        "expression policies"
                    ),
                )

        with_groups = [
            service["id"]
            for service in service_catalog.services(self.catalog)
            if service.get("web", {}).get("auth", {}).get("mode")
            == "forward-auth"
            and service["web"]["auth"].get("allowedGroups")
        ]
        self.assertEqual(with_groups, ["maintainerr"])

    def test_forward_auth_allowed_groups_must_be_unique_nonempty(self) -> None:
        catalog = copy.deepcopy(self.catalog)
        service = next(
            item for item in catalog["services"] if item["id"] == "maintainerr"
        )
        service["web"]["auth"]["allowedGroups"] = ["home-admins", "home-admins"]
        errors: list[str] = []
        service_catalog.validate_catalog_structure(catalog, errors)
        self.assertTrue(
            any(
                "allowedGroups must be a non-empty list of unique "
                "non-empty group names"
                in error
                for error in errors
            )
        )

    def test_forward_auth_v2_requires_allowed_groups(self) -> None:
        catalog = copy.deepcopy(self.catalog)
        service = next(
            item for item in catalog["services"] if item["id"] == "maintainerr"
        )
        del service["web"]["auth"]["allowedGroups"]
        errors: list[str] = []
        service_catalog.validate_catalog_structure(catalog, errors)
        self.assertTrue(
            any(
                "allowedGroups is required with profile "
                "authentik-forward-single-v2"
                in error
                for error in errors
            )
        )

    def test_forward_auth_v1_forbids_allowed_groups(self) -> None:
        catalog = copy.deepcopy(self.catalog)
        service = next(
            item for item in catalog["services"] if item["id"] == "maintainerr"
        )
        service["web"]["auth"]["profile"] = "authentik-forward-single-v1"
        errors: list[str] = []
        service_catalog.validate_catalog_structure(catalog, errors)
        self.assertTrue(
            any(
                "allowedGroups is only valid with profile "
                "authentik-forward-single-v2"
                in error
                for error in errors
            )
        )

    def test_allowed_groups_are_rejected_outside_forward_auth(self) -> None:
        catalog = copy.deepcopy(self.catalog)
        service = next(
            item for item in catalog["services"] if item["id"] == "open-webui"
        )
        service["web"]["auth"]["allowedGroups"] = ["home-admins"]
        errors: list[str] = []
        service_catalog.validate_catalog_structure(catalog, errors)
        self.assertTrue(
            any(
                "web.auth contains unknown field: allowedGroups"
                in error
                for error in errors
            )
        )

    def test_authentik_worker_patch_contains_only_confidential_clients(self) -> None:
        patch = service_catalog.load_single_document(
            REPO_ROOT
            / "apps"
            / "authentik"
            / "generated-oidc-worker-env.yaml"
        )
        env = patch["spec"]["template"]["spec"]["containers"][0]["env"]
        names = [entry["name"] for entry in env]
        self.assertEqual(
            names,
            [
                "AUTHENTIK_OIDC_ACTUAL_BUDGET_CLIENT_SECRET",
                "AUTHENTIK_OIDC_AUDIOBOOKSHELF_CLIENT_SECRET",
                "AUTHENTIK_OIDC_HEADLAMP_CLIENT_SECRET",
                "AUTHENTIK_OIDC_MCPHUB_CLIENT_SECRET",
                "AUTHENTIK_OIDC_OPEN_WEBUI_CLIENT_SECRET",
            ],
        )

    def test_public_oidc_clients_require_verified_pkce(self) -> None:
        for service in service_catalog.services(self.catalog):
            client = service.get("web", {}).get("auth", {}).get("client")
            if not client or client["type"] != "public":
                continue
            self.assertTrue(client["pkce"]["verified"])
            self.assertNotIn("secret", client)

    def test_authentik_profile_is_version_pinned(self) -> None:
        for service in service_catalog.services(self.catalog):
            auth = service.get("web", {}).get("auth", {})
            if auth.get("mode") == "oidc":
                self.assertEqual(auth["profile"], "authentik-oidc-v1")
            elif auth.get("mode") == "forward-auth":
                self.assertIn(
                    auth["profile"],
                    {
                        "authentik-forward-single-v1",
                        "authentik-forward-single-v2",
                    },
                )

    def test_homepage_order_survives_decentralized_discovery(self) -> None:
        groups = {
            group: [next(iter(card)) for card in cards]
            for document in service_catalog.homepage_document(self.catalog)
            for group, cards in document.items()
        }
        self.assertEqual(
            groups["Home & Identity"],
            ["Home Assistant", "Authentik", "Actual Budget", "Actual Horizon"],
        )
        self.assertEqual(
            groups["AI & Data"],
            ["Open WebUI", "MCPHub", "9Router", "Shared Memory"],
        )
        self.assertEqual(groups["Productivity"], [])
        self.assertEqual(
            groups["Media"],
            [
                "Jellyfin",
                "Seerr",
                "Navidrome",
                "Audiobookshelf",
                "VocaBet",
                "Calibre-Web",
            ],
        )
        self.assertEqual(
            groups["Downloads & Automation"],
            [
                "qBittorrent",
                "SABnzbd",
                "Prowlarr",
                "Radarr",
                "Sonarr",
                "Lidarr",
                "Shelfmark",
                "Soularr",
                "slskd",
                "Maintainerr",
            ],
        )
        self.assertEqual(
            groups["Operations"],
            ["Headlamp", "Syncthing", "WireGuard"],
        )

    def test_seerr_identity_has_no_retired_jellyseerr_integration(self) -> None:
        seerr = next(
            service
            for service in service_catalog.services(self.catalog)
            if service["id"] == "seerr"
        )
        self.assertEqual(seerr["name"], "Seerr")
        self.assertEqual(seerr["path"], "apps/seerr")
        self.assertEqual(seerr["workload"]["app"], "seerr")
        self.assertEqual(seerr["web"]["hostname"], "seerr.reza.network")
        self.assertFalse((REPO_ROOT / "apps" / "jellyseerr").exists())

        for path in (
            REPO_ROOT / "apps" / "homepage" / "config" / "services.yaml",
            REPO_ROOT / "apps" / "cloudflare-ddns" / "kustomization.yaml",
            REPO_ROOT / "apps" / "blocky" / "config.yml",
        ):
            self.assertNotIn("jellyseerr", path.read_text().lower())

    def test_vocabet_identity_has_no_retired_word_riot_integration(self) -> None:
        vocabet = next(
            service
            for service in service_catalog.services(self.catalog)
            if service["id"] == "vocabet"
        )
        self.assertEqual(vocabet["name"], "VocaBet")
        self.assertEqual(vocabet["path"], "apps/vocabet")
        self.assertEqual(vocabet["workload"]["app"], "vocabet")
        self.assertEqual(vocabet["web"]["hostname"], "vocabet.app")
        self.assertFalse((REPO_ROOT / "apps" / "word-riot").exists())

        for path in (
            REPO_ROOT / "apps" / "homepage" / "config" / "services.yaml",
            REPO_ROOT / "apps" / "cloudflare-ddns" / "kustomization.yaml",
            REPO_ROOT / "apps" / "blocky" / "config.yml",
        ):
            text = path.read_text().lower()
            self.assertIn("vocabet.app", text)
            self.assertNotIn("word-riot", text)
            self.assertNotIn("wordriot", text)

    def test_web_hostname_outside_managed_domains_is_rejected(self) -> None:
        catalog = copy.deepcopy(self.catalog)
        service = next(
            item for item in catalog["services"] if item["id"] == "vocabet"
        )
        service["web"]["hostname"] = "vocabet.example.net"
        errors: list[str] = []
        service_catalog.validate_catalog_structure(catalog, errors)
        self.assertTrue(
            any(
                "web.hostname must be under a managed domain" in error
                for error in errors
            )
        )

    def test_extra_domains_must_be_separate_domains(self) -> None:
        catalog = copy.deepcopy(self.catalog)
        catalog["dns"]["extraDomains"] = ["apps.reza.network"]
        errors: list[str] = []
        service_catalog.validate_catalog_structure(catalog, errors)
        self.assertTrue(
            any(
                "extraDomains entries must be separate domains" in error
                for error in errors
            )
        )

    def test_unknown_nested_field_is_rejected(self) -> None:
        catalog = copy.deepcopy(self.catalog)
        catalog["services"][0]["homepage"]["typo"] = True
        errors: list[str] = []
        service_catalog.validate_catalog_structure(catalog, errors)
        self.assertTrue(
            any("homepage contains unknown field: typo" in error for error in errors)
        )

    def test_application_owned_oidc_secret_does_not_require_a_manifest(self) -> None:
        audiobookshelf = next(
            service
            for service in service_catalog.services(self.catalog)
            if service["id"] == "audiobookshelf"
        )
        secret = audiobookshelf["web"]["auth"]["client"]["secret"]
        self.assertEqual(secret["managedBy"], "application-state")
        self.assertNotIn("manifest", secret)
        self.assertNotIn("key", secret)

    def test_cross_host_oidc_redirect_is_rejected(self) -> None:
        catalog = copy.deepcopy(self.catalog)
        service = next(
            item for item in catalog["services"] if item["id"] == "open-webui"
        )
        service["web"]["auth"]["client"]["redirectUris"][0]["url"] = (
            "https://evil.example/callback"
        )
        errors: list[str] = []
        service_catalog.validate_catalog_structure(catalog, errors)
        self.assertTrue(
            any("must be an exact https URL on chat.reza.network" in error for error in errors)
        )


    def test_cross_host_authentik_launch_url_is_rejected(self) -> None:
        catalog = copy.deepcopy(self.catalog)
        service = next(
            item for item in catalog["services"] if item["id"] == "open-webui"
        )
        service["web"]["auth"]["application"]["launchUrl"] = (
            "https://evil.example/"
        )
        errors: list[str] = []
        service_catalog.validate_catalog_structure(catalog, errors)
        self.assertTrue(
            any(
                "application.launchUrl must be an HTTPS URL on chat.reza.network"
                in error
                for error in errors
            )
        )

    def test_generated_identifiers_reject_yaml_syntax(self) -> None:
        catalog = copy.deepcopy(self.catalog)
        service = next(
            item for item in catalog["services"] if item["id"] == "open-webui"
        )
        service["web"]["auth"]["application"]["slug"] = "open-webui\nentries"
        errors: list[str] = []
        service_catalog.validate_catalog_structure(catalog, errors)
        self.assertTrue(
            any("application.slug must be a DNS label" in error for error in errors)
        )

    def test_invalid_catalog_does_not_partially_render(self) -> None:
        catalog = copy.deepcopy(self.catalog)
        before = {
            path: path.read_text()
            for path in service_catalog.generated_outputs(self.catalog)
        }
        catalog["services"][0]["placement"]["mode"] = "undecided"
        output = io.StringIO()
        with redirect_stderr(output), self.assertRaises(service_catalog.CatalogError):
            service_catalog.render(catalog)
        self.assertIn("placement.mode must be one of", output.getvalue())
        after = {path: path.read_text() for path in before}
        self.assertEqual(before, after)

    def test_explain_separates_generated_and_manual_responsibilities(self) -> None:
        output = io.StringIO()
        with redirect_stdout(output):
            service_catalog.explain(self.catalog, "actual-budget")
        text = output.getvalue()
        self.assertIn("Reachable from: LAN and WireGuard only", text)
        self.assertIn("Generated by the catalog compiler:", text)
        self.assertIn("Authentik application/provider blueprint", text)
        self.assertIn(
            "Validated but still explicitly owned by manifests:", text
        )
        self.assertIn("Relying application's OIDC settings", text)

    def test_explain_includes_required_mixed_data_boundary(self) -> None:
        output = io.StringIO()
        with redirect_stdout(output):
            service_catalog.explain(self.catalog, "audiobookshelf")
        text = output.getvalue()
        service = next(
            item for item in service_catalog.services(self.catalog)
            if item["id"] == "audiobookshelf"
        )
        self.assertEqual(service["data"]["class"], "mixed")
        self.assertIn("State: mixed; protection: longhorn-b2", text)
        self.assertIn(f"State boundary: {service['data']['note']}", text)

    def test_homepage_self_omission_is_explicit(self) -> None:
        entries = {
            service["id"]: service
            for service in service_catalog.services(self.catalog)
        }
        self.assertFalse(entries["homepage"]["homepage"]["enabled"])
        rendered_names = {
            next(iter(card))
            for group in service_catalog.homepage_document(self.catalog)
            for cards in group.values()
            for card in cards
        }
        self.assertNotIn("Homepage", rendered_names)

    def test_path_traversal_is_rejected(self) -> None:
        with self.assertRaises(service_catalog.CatalogError):
            service_catalog.repo_path("../outside")

    def validate_rendered_text(
        self, catalog: dict[str, object], rendered: str
    ) -> list[str]:
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml") as manifest:
            manifest.write(rendered)
            manifest.flush()
            errors: list[str] = []
            service_catalog.validate_rendered_cluster(
                catalog, Path(manifest.name), errors
            )
        return errors

    def test_private_route_requires_declared_ip_allowlist(self) -> None:
        catalog = {
            "services": [
                {
                    "web": {
                        "hostname": "example.reza.network",
                        "visibility": "private",
                        "accessMiddleware": "lan-only",
                        "auth": {"mode": "native"},
                    }
                }
            ]
        }
        rendered = """
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata: {name: example, namespace: apps}
spec:
  hostnames: [example.reza.network]
  rules: [{}]
"""
        errors = self.validate_rendered_text(catalog, rendered)
        self.assertTrue(
            any(
                "does not reference access middleware lan-only" in item
                for item in errors
            )
        )

    def test_public_route_rejects_hidden_ip_allowlist(self) -> None:
        catalog = {
            "services": [
                {
                    "web": {
                        "hostname": "example.reza.network",
                        "visibility": "public",
                        "auth": {"mode": "native"},
                    }
                }
            ]
        }
        rendered = """
apiVersion: traefik.io/v1alpha1
kind: Middleware
metadata: {name: lan-only, namespace: apps}
spec:
  ipAllowList:
    sourceRange: [192.168.1.0/24]
---
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata: {name: example, namespace: apps}
spec:
  hostnames: [example.reza.network]
  rules:
    - filters:
        - type: ExtensionRef
          extensionRef:
            group: traefik.io
            kind: Middleware
            name: lan-only
"""
        errors = self.validate_rendered_text(catalog, rendered)
        self.assertTrue(
            any("cataloged public" in item and "lan-only" in item for item in errors)
        )

    def test_public_path_carve_out_requires_a_matching_ungated_rule(self) -> None:
        def catalog_with(public_paths):
            return {
                "services": [
                    {
                        "web": {
                            "hostname": "example.reza.network",
                            "visibility": "private",
                            "accessMiddleware": "lan-only",
                            "publicPaths": public_paths,
                            "auth": {"mode": "native"},
                        }
                    }
                ]
            }

        rendered = """
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata: {name: example, namespace: apps}
spec:
  hostnames: [example.reza.network]
  rules:
    - matches:
        - path: {type: PathPrefix, value: /v1}
      filters:
        - type: ExtensionRef
          extensionRef: {group: traefik.io, kind: Middleware, name: lan-only}
"""
        # Declared as public but still gated: the exemption is not real.
        stale = self.validate_rendered_text(
            catalog_with([{"path": "/v1", "reason": "remote model clients"}]), rendered
        )
        self.assertTrue(
            any("declared public path /v1 is not rendered without" in item for item in stale)
        )

        # Ungated without declaring it: an undeclared hole in the allow-list.
        ungated = rendered.replace(
            "        - type: ExtensionRef\n"
            "          extensionRef: {group: traefik.io, kind: Middleware, name: lan-only}\n",
            "",
        )
        undeclared = self.validate_rendered_text(catalog_with(None), ungated)
        self.assertTrue(
            any(
                "does not apply access middleware lan-only" in item
                for item in undeclared
            )
        )
        undeclared_other = self.validate_rendered_text(
            catalog_with([{"path": "/other", "reason": "unrelated path"}]), ungated
        )
        self.assertTrue(
            any("exposes undeclared public path /v1" in item for item in undeclared_other)
        )

    def test_public_path_carve_out_accepts_the_declared_rule(self) -> None:
        catalog = {
            "services": [
                {
                    "web": {
                        "hostname": "example.reza.network",
                        "visibility": "private",
                        "accessMiddleware": "lan-only",
                        "publicPaths": [
                            {"path": "/v1", "reason": "remote model clients"}
                        ],
                        "auth": {"mode": "native"},
                    }
                }
            ]
        }
        rendered = """
apiVersion: traefik.io/v1alpha1
kind: Middleware
metadata: {name: lan-only, namespace: apps}
spec:
  ipAllowList:
    sourceRange: [192.168.1.0/24]
---
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata: {name: example, namespace: apps}
spec:
  hostnames: [example.reza.network]
  rules:
    - matches:
        - path: {type: PathPrefix, value: /v1}
    - filters:
        - type: ExtensionRef
          extensionRef: {group: traefik.io, kind: Middleware, name: lan-only}
"""
        self.assertEqual(self.validate_rendered_text(catalog, rendered), [])

    def test_catch_all_rule_cannot_be_a_public_carve_out(self) -> None:
        catalog = {
            "services": [
                {
                    "web": {
                        "hostname": "example.reza.network",
                        "visibility": "private",
                        "accessMiddleware": "lan-only",
                        "publicPaths": [
                            {"path": "/v1", "reason": "remote model clients"}
                        ],
                        "auth": {"mode": "native"},
                    }
                }
            ]
        }
        # An ungated catch-all would make the whole hostname public.
        rendered = """
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata: {name: example, namespace: apps}
spec:
  hostnames: [example.reza.network]
  rules:
    - filters:
        - type: ExtensionRef
          extensionRef: {group: traefik.io, kind: Middleware, name: custom-errors}
    - filters:
        - type: ExtensionRef
          extensionRef: {group: traefik.io, kind: Middleware, name: lan-only}
"""
        errors = self.validate_rendered_text(catalog, rendered)
        self.assertTrue(
            any(
                "matches every path and cannot be an Internet-reachable public path"
                in item
                for item in errors
            )
        )

    def test_public_paths_rejected_on_a_public_route(self) -> None:
        catalog = {
            "services": [
                {
                    "web": {
                        "hostname": "example.reza.network",
                        "visibility": "public",
                        "publicPaths": [
                            {"path": "/v1", "reason": "remote model clients"}
                        ],
                        "auth": {"mode": "native"},
                    }
                }
            ]
        }
        rendered = """
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata: {name: example, namespace: apps}
spec:
  hostnames: [example.reza.network]
  rules:
    - filters:
        - type: ExtensionRef
          extensionRef: {group: traefik.io, kind: Middleware, name: custom-errors}
"""
        errors = self.validate_rendered_text(catalog, rendered)
        self.assertTrue(
            any("is cataloged public and cannot declare publicPaths" in item for item in errors)
        )

    def test_public_paths_structural_validation(self) -> None:
        def errors_for(entry):
            catalog = copy.deepcopy(self.catalog)
            service = next(
                item for item in catalog["services"] if item["id"] == "9router"
            )
            service["web"]["publicPaths"] = [entry]
            found: list[str] = []
            service_catalog.validate_catalog_structure(catalog, found)
            return found

        self.assertTrue(
            any("must be an absolute path prefix" in item for item in errors_for(
                {"path": "/", "reason": "root is not a carve-out"}
            ))
        )
        self.assertTrue(
            any("must not have a trailing or doubled slash" in item for item in errors_for(
                {"path": "/v1/", "reason": "trailing slash"}
            ))
        )
        self.assertTrue(
            any("publicPaths[0].reason" in item for item in errors_for({"path": "/v1"}))
        )
        self.assertTrue(
            any("publicPaths[0]" in item and "unknown" in item.lower() for item in
                errors_for({"path": "/v1", "reason": "has an extra field", "extra": 1}))
        )

        catalog = copy.deepcopy(self.catalog)
        service = next(item for item in catalog["services"] if item["id"] == "9router")
        service["web"]["visibility"] = "public"
        found: list[str] = []
        service_catalog.validate_catalog_structure(catalog, found)
        self.assertTrue(
            any("only valid for private routes" in item for item in found)
        )

    def test_9router_declares_its_internet_reachable_api_path(self) -> None:
        service = next(
            item
            for item in service_catalog.services(self.catalog)
            if item["id"] == "9router"
        )
        web = service["web"]
        self.assertEqual(web["visibility"], "private")
        self.assertEqual(web["accessMiddleware"], "lan-vpn-only")
        self.assertEqual(
            [entry["path"] for entry in web["publicPaths"]],
            ["/v1"],
        )

    def test_explain_reports_public_paths_for_a_private_route(self) -> None:
        output = io.StringIO()
        with redirect_stdout(output):
            service_catalog.explain(self.catalog, "9router")
        text = output.getvalue()
        self.assertIn("the public Internet on declared paths", text)
        self.assertIn("Public path: /v1", text)

        output = io.StringIO()
        with redirect_stdout(output):
            service_catalog.explain(self.catalog, "actual-budget")
        self.assertNotIn("Public path", output.getvalue())


if __name__ == "__main__":
    unittest.main()
