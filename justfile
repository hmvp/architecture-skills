fad := "skills/functional-architecture-diagram"

# List the recipes
default:
    @just --list

# Run every check
check: check-status check-example test-greenhouse test-scripts

# Check that every skill states its status, and that the README gives the same
check-status:
    #!/usr/bin/env python3
    import pathlib, re, sys
    readme = pathlib.Path("README.md").read_text()
    wrong = []
    for skill in sorted(pathlib.Path("skills").iterdir()):
        head = (skill / "SKILL.md").read_text().split("\n---\n")[0]
        found = re.search(r"^metadata:\n  status: (experimental|beta|stable)$", head, re.M)
        row = re.search(rf"^\| \[{skill.name}\]\(.*\| (\w+) \|$", readme, re.M)
        if not found:
            wrong.append(f"{skill.name}: no `metadata.status` of experimental, beta or stable in its SKILL.md")
        elif not row or row.group(1) != found.group(1):
            wrong.append(f"{skill.name}: SKILL.md says {found.group(1)}, the README says {row.group(1) if row else 'nothing'}")
    sys.exit("\n".join(wrong) if wrong else None)

# Check the diagram skill's worked example against the drawing rules and its citations against the sample service
check-example:
    python3 {{fad}}/scripts/check.py {{fad}}/references/example-model.json

# Run the sample service's tests
test-greenhouse:
    python3 -m unittest discover -s examples/greenhouse/tests -t examples/greenhouse

# Run the tests of the skills' own scripts
test-scripts:
    python3 -m unittest discover -s dev/change-coupling-review/tests
    python3 -m unittest discover -s dev/module-dependency-review/tests
    python3 -m unittest discover -s dev/decision-recovery/tests

# Build the worked example's page into a directory to look at (default: out/greenhouse)
build out="out/greenhouse":
    mkdir -p "{{out}}"
    python3 {{fad}}/scripts/build.py {{fad}}/references/example-model.json -o "{{out}}/index.html"

# Screenshot the built page: every figure, scenario and the code view
shoot out="out/greenhouse": (build out)
    python3 {{fad}}/scripts/shoot.py "{{out}}/index.html" "{{out}}/shots"

# Print every file:line the worked example cites next to the code at that line
cites:
    python3 {{fad}}/scripts/cites.py {{fad}}/references/example-model.json
