"""Tests of the module-dependency skill's `deps.py`, on a small tree written for the purpose."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[3] / "skills/module-dependency-review/scripts/deps.py"

ENV = {
    **os.environ,
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_CONFIG_SYSTEM": os.devnull,
    "GIT_AUTHOR_NAME": "Ada",
    "GIT_AUTHOR_EMAIL": "ada@example.org",
    "GIT_COMMITTER_NAME": "Ada",
    "GIT_COMMITTER_EMAIL": "ada@example.org",
}

FILES = {
    # Rust: a workspace of two crates. `engine` re-exports from its modules and has a cycle inside.
    "rs/engine/Cargo.toml": '[package]\nname = "game-engine"\n',
    "rs/engine/src/lib.rs": "pub mod physics;\npub mod render;\nmod shapes;\npub use shapes::*;\npub use physics::Body;\n",
    "rs/engine/src/physics.rs": (
        "use crate::render::{self, Frame};\n"
        "pub struct Body;\n"
        "// use crate::nothing::here;\n"
        'const NOTE: &str = "crate::render::in_a_string";\n'
        "#[cfg(test)]\nmod tests {\n    use super::*;\n}\n"
    ),
    "rs/engine/src/render.rs": "pub struct Frame;\npub fn draw() { let _ = crate::physics::Body; }\n",
    "rs/engine/src/shapes.rs": "pub struct Cube;\n",
    # A private `use` in the root that descendants name through `crate::`; test-only code.
    "rs/game/src/paint.rs": "pub struct Paint;\n",
    "rs/game/src/testing.rs": "use crate::rooms::Lobby;\n",
    "rs/game/src/hall.rs": (
        "use crate::Paint;\n"
        "#[cfg(test)]\nmod tests {\n    use game_engine::render::Frame;\n}\n"
        "#[cfg(test)]\nuse game_engine::shapes::Cube;\n"
    ),
    "rs/game/Cargo.toml": '[package]\nname = "game"\n',
    "rs/game/src/main.rs": (
        "mod rooms;\nmod paint;\nmod hall;\n#[cfg(test)]\nmod testing;\n"
        "use game_engine::{Body, Cube};\nuse rooms::Lobby;\nuse paint::Paint;\nfn main() {}\n"
    ),
    "rs/game/src/rooms.rs": "use game_engine::render::Frame;\npub struct Lobby;\n",
    # Python: two projects; `app` imports the library, lazily, type-only and inside a function.
    "py/lib/pyproject.toml": "[project]\nname = 'lib'\n",
    "py/lib/src/toolbox/__init__.py": "",
    "py/lib/src/toolbox/units.py": "X = 1\n",
    "py/lib/tests/__init__.py": "",
    "py/lib/tests/conftest.py": "",
    "py/app/pyproject.toml": "[project]\nname = 'app'\n",
    "py/app/src/app/__init__.py": "",
    "py/app/src/app/main.py": (
        "import json\n"
        "from typing import TYPE_CHECKING\n"
        "from toolbox.units import X\n"
        "from . import store\n"
        "lazy from app import late\n"
        "if TYPE_CHECKING:\n    from app.typed import T\n"
        "def run():\n    from app import inner\n"
    ),
    "py/app/src/app/store.py": "from .main import run\n",
    "py/app/src/app/late.py": "",
    "py/app/src/app/typed.py": "T = int\n",
    "py/app/src/app/inner.py": "",
    "py/app/src/app/spec/__init__.py": "",
    "py/app/src/app/spec/schema.py": "import importlib\nfrom app.spec.missing.deep import thing\nplugin = importlib.import_module('app.late')\n",
    "py/app/tests/conftest.py": "",
    "py/app/tests/test_main.py": "from tests.conftest import nothing\nfrom app.main import run\n",
    # TypeScript and Vue: an alias from tsconfig, an index file, a type-only and a dynamic import.
    "web/tsconfig.json": '{\n  // the alias\n  "compilerOptions": {"paths": {"@/*": ["./src/*"]},},\n}\n',
    "web/src/main.ts": (
        "import App from './App.vue'\n"
        "import { api } from '@/api'\n"
        "import type { Thing } from '@/types/thing'\n"
        "import 'external-package'\n"
        "const page = () => import('./pages/Home.vue')\n"
    ),
    "web/src/App.vue": "<script setup lang=\"ts\">\nimport { api } from './api/index'\n</script>\n",
    "web/src/api/index.ts": "export { api } from './client'\n",
    "web/src/api/client.ts": "import type { Thing } from '../types/thing'\nexport const api = 1\n",
    "web/src/types/thing.ts": "export type Thing = number\n",
    "web/src/pages/Home.vue": "<script>\nimport missing from './Missing.vue'\n</script>\n",
}


def run(repo: str, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args, "--repo", repo], check=check, capture_output=True, text=True, env=ENV,
    )


class DepsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.repo = cls.tmp.name
        for name, text in FILES.items():
            path = Path(cls.repo) / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
        for command in (["init", "-q", "-b", "main"], ["add", "-A"], ["commit", "-q", "-m", "All of it"]):
            subprocess.run(["git", "-C", cls.repo, *command], check=True, env=ENV, capture_output=True)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def scan(self, *args: str) -> dict:
        out = Path(self.repo) / "out.json"
        try:
            run(self.repo, "scan", "--json", str(out), *args)
            return json.loads(out.read_text())
        finally:
            out.unlink(missing_ok=True)

    def edges(self, result: dict) -> dict:
        return {(edge["from"], edge["to"]): edge["places"] for edge in result["file_edges"]}

    def test_rust_paths_reach_the_file_that_defines_the_item(self):
        found = self.edges(self.scan("rs"))
        engine = "rs/engine/src/"
        # Through the named and the glob re-export of lib.rs, to the defining modules.
        self.assertIn(("rs/game/src/main.rs", engine + "physics.rs"), found)
        self.assertIn(("rs/game/src/main.rs", engine + "shapes.rs"), found)
        self.assertNotIn(("rs/game/src/main.rs", engine + "lib.rs"), found)
        self.assertIn(("rs/game/src/rooms.rs", engine + "render.rs"), found)
        # A child module named without `crate::`.
        self.assertIn(("rs/game/src/main.rs", "rs/game/src/rooms.rs"), found)
        # A path without `use`, and the line it is on.
        self.assertEqual(found[(engine + "render.rs", engine + "physics.rs")][0]["line"], 2)
        self.assertEqual(found[(engine + "lib.rs", engine + "shapes.rs")][0]["kind"], "re-export")

    def test_rust_ignores_comments_strings_and_super_in_an_inline_module(self):
        found = self.edges(self.scan("rs"))
        physics = "rs/engine/src/physics.rs"
        self.assertEqual([to for source, to in found if source == physics], ["rs/engine/src/render.rs"])
        self.assertEqual(len(found[(physics, "rs/engine/src/render.rs")]), 1)

    def test_python_imports_and_their_kinds(self):
        found = self.edges(self.scan("py"))
        main = "py/app/src/app/main.py"
        kinds = {to.rsplit("/", 1)[-1]: places[0]["kind"] for (source, to), places in found.items() if source == main}
        self.assertEqual(kinds, {
            "units.py": "", "store.py": "", "late.py": "deferred", "typed.py": "type-only", "inner.py": "deferred",
        })
        self.assertIn(("py/app/src/app/store.py", main), found)

    def test_python_test_packages_stay_inside_their_project(self):
        result = self.scan("py")
        found = self.edges(result)
        test = "py/app/tests/test_main.py"
        self.assertIn((test, "py/app/tests/conftest.py"), found)
        self.assertNotIn((test, "py/lib/tests/conftest.py"), found)
        self.assertIn((test, "py/app/src/app/main.py"), found)

    def test_typescript_and_vue_imports(self):
        result = self.scan("web")
        found = self.edges(result)
        main = "web/src/main.ts"
        kinds = {to[len("web/src/"):]: places[0]["kind"] for (source, to), places in found.items() if source == main}
        self.assertEqual(kinds, {
            "App.vue": "", "api/index.ts": "", "types/thing.ts": "type-only", "pages/Home.vue": "deferred",
        })
        self.assertIn(("web/src/App.vue", "web/src/api/index.ts"), found)
        self.assertEqual(
            [(entry["file"], entry["line"]) for entry in result["scan"]["unresolved"]], [("web/src/pages/Home.vue", 2)]
        )

    def test_groups_cycles_and_draft_layers(self):
        result = self.scan("--depth", "2", "rs")
        self.assertEqual(result["cycles"], [])
        self.assertEqual(result["draft_layers"], [["rs/game"], ["rs/engine"]])
        self.assertEqual([(c["group"], len(c["files"])) for c in result["file_cycles"]], [("rs/engine", 2)])
        self.assertEqual(result["file_cycles"][0]["breakers"], [])
        deeper = self.scan("--depth", "4", "py/app/src")
        self.assertEqual(deeper["cycles"], [])
        web = self.scan("web")
        self.assertEqual(web["cycles"], [])
        strict = self.scan("--strict", "py/app/src")
        targets = {edge["to"].rsplit("/", 1)[-1] for edge in strict["file_edges"]}
        self.assertNotIn("typed.py", targets)

    def test_a_cycle_between_groups_names_its_dependencies(self):
        rules = Path(self.repo) / "groups.txt"
        rules.write_text("rs/engine/src/physics.rs physics\nrs/engine/src/render.rs render\n")
        try:
            result = self.scan("--groups", str(rules), "--depth", "2", "rs")
            self.assertEqual([cycle["groups"] for cycle in result["cycles"]], [["physics", "render"]])
            self.assertEqual(len(result["cycles"][0]["edges"]), 2)
            checked = run(self.repo, "scan", "--check", "--groups", str(rules), "--depth", "2", "rs", check=False)
            self.assertEqual(checked.returncode, 1)
        finally:
            rules.unlink()

    def test_layers_report_what_goes_upward(self):
        layers = Path(self.repo) / "layers.txt"
        layers.write_text("# top first\nrs/engine\nrs/game\n")
        try:
            result = self.scan("--layers", str(layers), "--depth", "2", "rs")
            self.assertEqual([(row["from"], row["to"], row["why"]) for row in result["layer_violations"]],
                             [("rs/game", "rs/engine", "upward")])
            layers.write_text("rs/game\nrs/engine\n")
            self.assertEqual(self.scan("--layers", str(layers), "--depth", "2", "rs")["layer_violations"], [])
            self.assertEqual(run(self.repo, "scan", "--check", "--layers", str(layers), "--depth", "2", "rs").returncode, 0)
        finally:
            layers.unlink()

    def test_peers_of_a_layer_may_depend_on_each_other_unless_a_bar_parts_them(self):
        layers = Path(self.repo) / "layers.txt"
        try:
            layers.write_text("rs/game rs/engine\n")
            self.assertEqual(self.scan("--layers", str(layers), "--depth", "2", "rs")["layer_violations"], [])
            layers.write_text("rs/game | rs/engine\n")
            result = self.scan("--layers", str(layers), "--depth", "2", "rs")
            self.assertEqual([(row["from"], row["why"]) for row in result["layer_violations"]], [("rs/game", "between peers")])
            # A layers file written for other groups matches nothing: the check must not pass on that.
            layers.write_text("game\nengine\n")
            result = self.scan("--layers", str(layers), "--depth", "2", "rs")
            self.assertEqual(result["layer_names_without_a_group"], ["game", "engine"])
            checked = subprocess.run(
                [sys.executable, str(SCRIPT), "scan", "--check", "--layers", str(layers), "--depth", "2", "rs",
                 "--repo", str(self.repo)], capture_output=True, text=True, env=ENV, check=False,
            )
            self.assertEqual(checked.returncode, 1)
            self.assertIn("match no group of this scan", checked.stdout)
        finally:
            layers.unlink()

    def test_depth_zero_makes_every_file_a_group_and_a_line_keeps_every_name(self):
        result = self.scan("--depth", "0", "rs/engine")
        self.assertIn(["rs/engine/src/physics.rs", "rs/engine/src/render.rs"], [c["groups"] for c in result["cycles"]])
        found = self.edges(self.scan("rs"))
        texts = [place["text"] for (source, _), places in found.items() if source == "rs/game/src/main.rs" for place in places]
        # `use game_engine::{Body, Cube};` is one line that imports two names from two files.
        self.assertTrue(any("Body" in text for text in texts) and any("Cube" in text for text in texts))

    def test_edges_lists_the_imports_behind_a_row(self):
        out = run(self.repo, "edges", "--depth", "2", "rs/game", "rs/engine").stdout
        self.assertTrue(out.startswith("5 file pairs: rs/game depends on rs/engine"))
        self.assertIn("rs/game/src/rooms.rs:1 -> rs/engine/src/render.rs", out)

    def test_rust_test_code_and_private_imports(self):
        found = self.edges(self.scan("rs/game"))
        game = "rs/game/src/"
        # `crate::Paint` is what main.rs imports from paint.rs, not main.rs itself.
        self.assertIn((game + "hall.rs", game + "paint.rs"), found)
        self.assertNotIn((game + "hall.rs", game + "main.rs"), found)
        kinds = {to: places[0]["kind"] for (source, to), places in self.edges(self.scan("rs")).items()
                 if source == game + "hall.rs"}
        self.assertEqual(kinds["rs/engine/src/render.rs"], "test-only")
        self.assertEqual(kinds["rs/engine/src/shapes.rs"], "test-only")
        without = self.scan("--no-tests", "rs")
        files = {path for edge in without["file_edges"] for path in (edge["from"], edge["to"])}
        self.assertNotIn(game + "testing.rs", files)
        self.assertNotIn((game + "hall.rs", "rs/engine/src/render.rs"), self.edges(without))

    def test_a_directory_named_spec_is_not_tests_and_names_are_not_shortened_too_far(self):
        result = self.scan("--no-tests", "py/app/src")
        found = self.edges(result)
        schema = "py/app/src/app/spec/schema.py"
        self.assertIn(schema, {edge["from"] for edge in result["file_edges"]} | {e["file"] for e in result["scan"]["unresolved"]})
        # `app.spec.missing.deep` does not exist: that is not a dependency on `app/spec/__init__.py`.
        self.assertNotIn((schema, "py/app/src/app/spec/__init__.py"), found)
        self.assertEqual([entry["line"] for entry in result["scan"]["unresolved"]], [2])
        self.assertEqual([(entry["file"], entry["line"]) for entry in result["scan"]["computed"]], [(schema, 3)])

    def test_accepted_dependencies_are_left_out_of_the_cycles(self):
        rules = Path(self.repo) / "groups.txt"
        rules.write_text("rs/engine/src/physics.rs physics\nrs/engine/src/render.rs render\n")
        accept = Path(self.repo) / "accept.txt"
        accept.write_text("render physics  # until the frame type moves\nrender nowhere\n")
        scan = Path(self.repo) / "scan.json"
        try:
            args = ["--groups", str(rules), "--depth", "2", "rs"]
            run(self.repo, "scan", "--json", str(scan), *args)
            listed = subprocess.run(
                [sys.executable, str(SCRIPT), "cycle", "--from", str(scan), "physics"],
                check=True, capture_output=True, text=True, env=ENV,
            ).stdout
            self.assertTrue(listed.startswith("A cycle of 2: physics, render"))
            self.assertIn("render -> physics (and back): 1 file pairs", listed)
            result = self.scan("--accept", str(accept), *args)
            self.assertEqual(result["cycles"], [])
            self.assertEqual(result["accepted"], ["render -> physics"])
            self.assertEqual(result["accepted_but_absent"], ["render -> nowhere"])
            self.assertEqual(run(self.repo, "scan", "--check", "--accept", str(accept), *args).returncode, 0)
        finally:
            for path in (rules, accept, scan):
                path.unlink(missing_ok=True)

    def test_edges_reads_a_written_scan(self):
        out = Path(self.repo) / "scan.json"
        try:
            run(self.repo, "scan", "--json", str(out), "--depth", "2", "rs")
            listed = subprocess.run(
                [sys.executable, str(SCRIPT), "edges", "--from", str(out), "rs/game", "rs/engine"],
                check=True, capture_output=True, text=True, env=ENV, cwd="/",
            ).stdout
        finally:
            out.unlink(missing_ok=True)
        self.assertTrue(listed.startswith("5 file pairs: rs/game depends on rs/engine"))

    def test_a_cargo_modules_graph_adds_what_the_scan_missed(self):
        dot = Path(self.repo) / "engine.dot"
        dot.write_text(
            'digraph {\n'
            '    "game_engine::shapes" [label="mod|shapes"]; // "mod" node\n'
            '    "game_engine" -> "game_engine::shapes" [label="owns"]; // "owns" edge\n'
            '    "game_engine::shapes" -> "game_engine::render::Frame" [label="uses", style="dashed"]; // "uses" edge\n'
            '    "game_engine::physics" -> "game_engine::render" [label="uses", style="dashed"]; // "uses" edge\n'
            '}\n'
        )
        try:
            result = self.scan("--cargo-modules", str(dot), "rs")
        finally:
            dot.unlink()
        self.assertEqual(result["scan"]["only_from_cargo_modules"], ["rs/engine/src/shapes.rs -> rs/engine/src/render.rs"])

    def test_edges_from_another_tool_are_added(self):
        extra = Path(self.repo) / "extra.txt"
        extra.write_text("rs/engine/src/shapes.rs rs/game/src/rooms.rs  # found by another tool\n")
        try:
            result = self.scan("--edges", str(extra), "--depth", "2", "rs")
            self.assertEqual([cycle["groups"] for cycle in result["cycles"]], [["rs/engine", "rs/game"]])
        finally:
            extra.unlink()


if __name__ == "__main__":
    unittest.main()
