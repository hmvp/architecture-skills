fad := "skills/functional-architecture-diagram"

# List the recipes
default:
    @just --list

# Run every check
check: check-example test-greenhouse test-scripts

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
