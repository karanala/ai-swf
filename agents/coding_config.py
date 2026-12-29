"""Resolve immutable coding settings from trusted local configuration."""
from dataclasses import dataclass
from pathlib import Path
import json
import subprocess

CONFIG_PATH = Path(__file__).parent / 'config' / 'coding.json'
SUPPORTED = (17, 20, 23)
ARTIFACT_LANGUAGES = tuple(f'cpp{n}' for n in SUPPORTED)

@dataclass(frozen=True)
class CodingConfig:
    standard: int
    compiler: str
    allow_policy_extensions: bool = False
    dialect: str = "c++"

    @property
    def language(self):
        return f'C{self.standard}' if self.dialect == 'c' else f'C++{self.standard}'

    @property
    def flag(self):
        return f'-std={self.dialect}{self.standard}'

    @property
    def artifact_language(self):
        return f'c{self.standard}' if self.dialect == 'c' else f'cpp{self.standard}'

    def render(self, text):
        return (text.replace('{cpp_language}', self.language)
                .replace('{cpp_standard}', str(self.standard))
                .replace('{cpp_flag}', self.flag)
                .replace('{cpp_compiler}', self.compiler))


def pending_web_stack(project_id):
    return json.loads(CONFIG_PATH.read_text()).get('pending_web_stacks', {}).get(project_id)


def resolve(project_id=None, policy=None):
    data = json.loads(CONFIG_PATH.read_text())
    if policy is not None and policy.policy.get('profile', {}).get('platform') == 'AUTOSAR_CLASSIC':
        profile = data['classic_autosar_c']
        compiler = profile['compiler']
        if profile['enabled'] is not True or profile['standard'] != 'C11' or not Path(compiler).is_absolute():
            raise ValueError('Invalid Classic AUTOSAR C compiler configuration.')
        return CodingConfig(11, compiler, dialect='c')
    override = data.get('project_overrides', {}).get(project_id, {})
    baseline = policy.policy.get('language') if policy is not None else None
    default = int(baseline[3:]) if baseline in ('C++17', 'C++20', 'C++23') else data['default_cpp_standard']
    standard = override.get('standard', default)
    compiler = data['compiler']
    extensions = override.get('allow_policy_extensions', False)
    if type(standard) is not int or standard not in SUPPORTED:
        raise ValueError('Unsupported C++ standard.')
    if not isinstance(compiler, str) or not Path(compiler).is_absolute():
        raise ValueError('Compiler must be an absolute executable path.')
    if type(extensions) is not bool:
        raise ValueError('allow_policy_extensions must be boolean.')
    config = CodingConfig(standard, compiler, extensions)
    if policy is not None:
        if baseline != config.language and not extensions:
            raise ValueError(f'Policy language {baseline} differs from {config.language}. Configure an explicit project extension or select the policy baseline.')
    return config


def check_compiler(config):
    try:
        result = subprocess.run([config.compiler, config.flag, '-x', config.dialect, '-fsyntax-only', '-'], input=b'int main(void) { return 0; }', capture_output=True, timeout=15)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ValueError(f'Compiler unavailable: {config.compiler}') from exc
    if result.returncode:
        raise ValueError(f'Compiler does not accept {config.flag}: '+result.stderr.decode(errors='replace')[:500])
