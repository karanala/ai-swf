import json
import hashlib
import re

from pathlib import Path


POLICY_DIR = (
    Path(__file__).resolve().parents[1]
    / "policies"
)


class PolicyEngine:

    def __init__(self, policy_name):

        if not re.fullmatch(
            r"[a-zA-Z0-9_-]+", policy_name
        ):
            raise ValueError("Invalid policy name")

        self.path = POLICY_DIR / (
            policy_name + ".json"
        )

        if not self.path.is_file():
            raise RuntimeError(
                f"Engineering policy missing: {policy_name}"
            )

        raw = self.path.read_bytes()

        self.policy = json.loads(raw)

        self.policy_hash = (
            hashlib.sha256(raw).hexdigest()
        )

    def get_agent_rules(self, role):

        return self.policy.get(
            "agent_rules", {}
        ).get(role, [])

    def get_restrictions(self):

        return self.policy.get(
            "project_restrictions", {}
        )

    def get_verification_rules(self):

        return self.policy.get(
            "verification", {}
        )

    def get_metadata(self):

        return {
            "policy_id": self.policy["policy_id"],
            "version": self.policy.get("version",self.policy.get("schema_version","1.0.0")),
            "sha256": self.policy_hash
        }

    def build_agent_context(self, role):

        context = {
            "policy": self.get_metadata(),
            "language": self.policy.get("language") or self.policy.get("profile", {}).get("language"),
            "coding_standard": self.policy.get("coding_standard") or self.policy.get("profile", {}).get("coding_standard"),
            "role_rules": self.get_agent_rules(role),
            "project_restrictions":
                self.get_restrictions()
        }

        return (
            "APPROVED ENGINEERING POLICY:\n"
            + json.dumps(context, indent=2)
        )

def available_policies():
    entries = []
    for path in sorted(POLICY_DIR.glob('*.json')):
        if path.stem == 'project_policies':
            continue
        engine = PolicyEngine(path.stem)
        language = engine.policy.get('language') or engine.policy.get('profile', {}).get('language')
        if engine.policy.get('policy_id') and language:
            entries.append(dict(name=path.stem, language=language, **engine.get_metadata()))
    return entries


def policy_for(project):
    if isinstance(project, dict):
        selected = project.get('codingPolicy')
        if selected:
            if selected not in {entry['name'] for entry in available_policies()}:
                raise ValueError('Saved coding policy is unavailable. Select an installed policy.')
            return PolicyEngine(selected)
        project = project['id']
    mapping = json.loads((POLICY_DIR / 'project_policies.json').read_text())
    if not isinstance(mapping, dict):
        raise ValueError('Invalid project policy mapping.')
    name = mapping.get(project)
    return PolicyEngine(name) if name else None


def policy_system(system, policy, role, config=None):

    if policy is None:
        return system

    common = (
        "\nPreserve approved requirements, interfaces "
        "and output schema. "
        "Never claim compliance or approval."
    )

    role_guidance = {

        "requirements": (
            "Identify missing engineering constraints. "
            "Never invent stakeholder obligations."
        ),

        "decomposition": (
            "Derive verifiable child requirements. "
            "Maintain parent traceability. "
            "Identify unresolved engineering constraints."
        ),

        "architecture": (
            "Make architecture-level engineering decisions "
            "within approved system constraints."
        ),

        "design": (
            "Define implementation-ready interfaces, "
            "data types, algorithms, initialization, "
            "ownership and error handling."
        ),

        "code": (
            "Generate a complete implementation using the resolved project language standard. "
            "Make implementation-level decisions within "
            "approved requirements and interfaces. "
            "Select appropriate local variables, control "
            "structures and algorithms. "
            "Do not invent external behaviour or safety limits. "
            "Return empty source only when essential "
            "behavioural or interface information is "
            "missing or contradictory."
        ),

        "tests": (
            "Derive tests from approved behaviour. "
            "Cover normal, boundary and failure conditions."
        )
    }

    if config is not None:
        common += f" Target {config.language}."
        policy_language=policy.policy.get("language") or policy.policy.get("profile",{}).get("language")
        if policy_language != config.language:
            common += " Policy language is the guideline baseline only; project extensions are not MISRA compliance. Independent assessment required."

    return (
        system
        + "\n"
        + policy.build_agent_context(role)
        + common
        + "\n"
        + role_guidance.get(role, "")
    )