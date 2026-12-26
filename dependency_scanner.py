#!/usr/bin/env python3
"""
Dependency Scanner - Ensures Package Compatibility
Created: July 16, 2025
Version: 2025.7.16

This module scans all dependencies to ensure compatibility and prevent conflicts.
"""

import json
import logging
import re
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Set, Tuple, Optional

try:
    import pkg_resources
except ImportError:
    pkg_resources = None
    
try:
    from packaging import version
    from packaging.requirements import Requirement
except ImportError:
    version = None
    Requirement = None

logger = logging.getLogger(__name__)


class DependencyScanner:
    """Scans and analyzes project dependencies."""
    
    def __init__(self, project_root: Optional[Path] = None):
        self.project_root = project_root or Path(__file__).parent
        self.requirements_file = self.project_root / "requirements.txt"
        self.vulnerability_db = self.project_root / "vulnerability_cache.json"
        
    def scan_dependencies(self) -> Dict:
        """Scan all project dependencies."""
        logger.info("Scanning project dependencies...")
        
        if pkg_resources is None:
            logger.warning("pkg_resources not available. Install setuptools.")
            return {
                'installed_count': 0,
                'required_count': 0,
                'missing': [],
                'outdated': [],
                'conflicts': [],
                'unused': [],
                'security_issues': []
            }
        
        # Get installed packages
        installed = {pkg.key: pkg for pkg in pkg_resources.working_set}
        
        # Get required packages
        required = self._parse_requirements()
        
        # Analyze dependencies
        analysis = {
            'installed_count': len(installed),
            'required_count': len(required),
            'missing': [],
            'outdated': [],
            'conflicts': [],
            'unused': [],
            'security_issues': []
        }
        
        # Check for missing packages
        for req_name, req_version in required.items():
            if req_name not in installed:
                analysis['missing'].append({
                    'package': req_name,
                    'required_version': req_version
                })
        
        # Check for outdated packages
        if version:
            for pkg_name, pkg in installed.items():
                if pkg_name in required:
                    req_version = required[pkg_name]
                    if req_version and version.parse(pkg.version) < version.parse(req_version):
                        analysis['outdated'].append({
                            'package': pkg_name,
                            'installed': pkg.version,
                            'required': req_version
                        })
        
        # Check for conflicts
        conflicts = self._check_conflicts(installed)
        analysis['conflicts'] = conflicts
        
        # Find unused packages
        used_packages = self._find_used_packages()
        for pkg_name in installed:
            if pkg_name not in used_packages and pkg_name not in required:
                analysis['unused'].append(pkg_name)
        
        # Security scan
        analysis['security_issues'] = self._security_scan(installed)
        
        return analysis
    
    def _parse_requirements(self) -> Dict[str, Optional[str]]:
        """Parse requirements.txt file."""
        requirements: Dict[str, Optional[str]] = {}
        
        if self.requirements_file.exists():
            with open(self.requirements_file, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        if '==' in line:
                            name, version_str = line.split('==')
                            requirements[name.strip().lower()] = version_str.strip()
                        elif '>=' in line:
                            name = line.split('>=')[0].strip().lower()
                            requirements[name] = None
        
        return requirements
    
    def _check_conflicts(self, installed: Dict) -> List[Dict]:
        """Check for dependency conflicts."""
        conflicts = []
        
        if Requirement is None:
            logger.warning("packaging not available. Install with: pip install packaging")
            return conflicts
        
        for pkg_name, pkg in installed.items():
            if hasattr(pkg, 'requires'):
                for req in pkg.requires():
                    try:
                        requirement = Requirement(req)
                        req_name = requirement.name.lower()
                        
                        if req_name in installed:
                            installed_version = installed[req_name].version
                            if not requirement.specifier.contains(installed_version):
                                conflicts.append({
                                    'package': pkg_name,
                                    'requires': str(requirement),
                                    'installed': f"{req_name}=={installed_version}",
                                    'conflict': True
                                })
                    except:
                        pass
        
        return conflicts
    
    def _find_used_packages(self) -> Set[str]:
        """Find packages actually used in the code."""
        used = set()
        
        # Common standard library modules to exclude
        stdlib_modules = {
            'os', 'sys', 'json', 'datetime', 'pathlib', 'logging',
            'asyncio', 'subprocess', 'shutil', 'time', 'random',
            'collections', 'itertools', 'functools', 're', 'math'
        }
        
        # Scan Python files for imports
        for py_file in self.project_root.rglob("*.py"):
            if 'venv' in py_file.parts or '__pycache__' in py_file.parts:
                continue
                
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Find import statements
                import_pattern = r'(?:from\s+(\S+)|import\s+(\S+))'
                matches = re.findall(import_pattern, content)
                
                for match in matches:
                    module = match[0] or match[1]
                    if module:
                        # Get top-level module name
                        top_module = module.split('.')[0]
                        if top_module not in stdlib_modules:
                            used.add(top_module.lower())
            except:
                pass
        
        return used
    
    def _security_scan(self, installed: Dict) -> List[Dict]:
        """Scan for known security vulnerabilities."""
        vulnerabilities = []
        
        # Run safety check if available
        try:
            result = subprocess.run(
                [sys.executable, "-m", "safety", "check", "--json"],
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                data = json.loads(result.stdout)
                for vuln in data:
                    vulnerabilities.append({
                        'package': vuln['package'],
                        'installed_version': vuln['installed_version'],
                        'vulnerability': vuln['vulnerability'],
                        'severity': vuln.get('severity', 'unknown')
                    })
        except:
            logger.warning("Safety check not available. Install with: pip install safety")
        
        # Run pip-audit if available
        try:
            result = subprocess.run(
                [sys.executable, "-m", "pip_audit", "--format", "json"],
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                data = json.loads(result.stdout)
                for dep in data.get('dependencies', []):
                    for vuln in dep.get('vulns', []):
                        vulnerabilities.append({
                            'package': dep['name'],
                            'installed_version': dep['version'],
                            'vulnerability': vuln['id'],
                            'description': vuln.get('description', ''),
                            'fix_versions': vuln.get('fix_versions', [])
                        })
        except:
            logger.warning("pip-audit not available. Install with: pip install pip-audit")
        
        return vulnerabilities
    
    def generate_dependency_graph(self) -> Dict:
        """Generate a dependency graph."""
        graph = {}
        
        if pkg_resources is None:
            logger.warning("pkg_resources not available")
            return graph
        
        for pkg in pkg_resources.working_set:
            dependencies = []
            if hasattr(pkg, 'requires'):
                for req in pkg.requires():
                    try:
                        if Requirement:
                            requirement = Requirement(req)
                            dependencies.append({
                                'name': requirement.name,
                                'specifier': str(requirement.specifier)
                            })
                    except:
                        pass
            
            graph[pkg.key] = {
                'version': pkg.version,
                'dependencies': dependencies
            }
        
        return graph
    
    def check_compatibility(self, package: str, target_version: str) -> Dict:
        """Check if upgrading a package would cause compatibility issues."""
        logger.info(f"Checking compatibility for {package} upgrade to {target_version}")
        
        compatibility = {
            'compatible': True,
            'warnings': [],
            'errors': [],
            'affected_packages': []
        }
        
        if pkg_resources is None or Requirement is None:
            logger.warning("Required modules not available")
            return compatibility
        
        # Get packages that depend on this one
        dependents = []
        for pkg in pkg_resources.working_set:
            if hasattr(pkg, 'requires'):
                for req in pkg.requires():
                    try:
                        requirement = Requirement(req)
                        if requirement.name.lower() == package.lower():
                            dependents.append({
                                'package': pkg.key,
                                'requirement': str(requirement)
                            })
                    except:
                        pass
        
        # Check if target version satisfies all requirements
        for dep in dependents:
            req_str = dep['requirement']
            try:
                requirement = Requirement(req_str)
                if not requirement.specifier.contains(target_version):
                    compatibility['compatible'] = False
                    compatibility['errors'].append(
                        f"{dep['package']} requires {req_str}, "
                        f"but {package}=={target_version} would be installed"
                    )
                    compatibility['affected_packages'].append(dep['package'])
            except:
                compatibility['warnings'].append(
                    f"Could not parse requirement: {req_str}"
                )
        
        return compatibility
    
    def optimize_dependencies(self) -> Dict:
        """Suggest dependency optimizations."""
        logger.info("Analyzing dependencies for optimization...")
        
        optimizations = {
            'remove_unused': [],
            'consolidate_duplicates': [],
            'update_insecure': [],
            'pin_versions': []
        }
        
        # Get analysis
        analysis = self.scan_dependencies()
        
        # Suggest removing unused packages
        optimizations['remove_unused'] = analysis['unused']
        
        # Find duplicate functionality
        package_categories = {
            'http_clients': ['requests', 'httpx', 'aiohttp', 'urllib3'],
            'json_parsers': ['ujson', 'orjson', 'simplejson'],
            'date_utils': ['python-dateutil', 'arrow', 'pendulum'],
            'cli_tools': ['click', 'typer', 'argparse']
        }
        
        if pkg_resources:
            installed = {pkg.key for pkg in pkg_resources.working_set}
            
            for category, packages in package_categories.items():
                found = [pkg for pkg in packages if pkg in installed]
                if len(found) > 1:
                    optimizations['consolidate_duplicates'].append({
                        'category': category,
                        'found': found,
                        'suggestion': f"Consider using only {found[0]}"
                    })
        
        # Security updates
        for issue in analysis['security_issues']:
            optimizations['update_insecure'].append({
                'package': issue['package'],
                'current': issue['installed_version'],
                'fix_versions': issue.get('fix_versions', [])
            })
        
        # Suggest pinning versions for unpinned dependencies
        requirements = self._parse_requirements()
        if pkg_resources:
            for pkg in pkg_resources.working_set:
                if pkg.key not in requirements or requirements[pkg.key] is None:
                    optimizations['pin_versions'].append({
                        'package': pkg.key,
                        'current_version': pkg.version,
                        'suggestion': f"{pkg.key}=={pkg.version}"
                    })
        
        return optimizations


def main():
    """Main function for testing."""
    scanner = DependencyScanner()
    
    # Scan dependencies
    print("Scanning dependencies...")
    analysis = scanner.scan_dependencies()
    
    print(f"\nDependency Analysis:")
    print(f"Installed packages: {analysis['installed_count']}")
    print(f"Required packages: {analysis['required_count']}")
    print(f"Missing packages: {len(analysis['missing'])}")
    print(f"Outdated packages: {len(analysis['outdated'])}")
    print(f"Conflicts: {len(analysis['conflicts'])}")
    print(f"Unused packages: {len(analysis['unused'])}")
    print(f"Security issues: {len(analysis['security_issues'])}")
    
    # Get optimizations
    print("\n\nOptimization suggestions:")
    optimizations = scanner.optimize_dependencies()
    
    if optimizations['remove_unused']:
        print(f"\nConsider removing {len(optimizations['remove_unused'])} unused packages:")
        for pkg in optimizations['remove_unused'][:5]:
            print(f"  - {pkg}")
    
    if optimizations['consolidate_duplicates']:
        print("\nDuplicate functionality found:")
        for dup in optimizations['consolidate_duplicates']:
            print(f"  {dup['category']}: {', '.join(dup['found'])}")


if __name__ == "__main__":
    main() 