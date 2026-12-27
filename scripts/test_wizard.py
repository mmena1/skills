#!/usr/bin/env python3
"""Exercise the shared wizard helpers without running its example stages."""

import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
LIBRARY = (ROOT / "skills/wizard/template.sh").read_text(encoding="utf-8").split(
    "# STAGES: author this section.", 1
)[0]


class WizardTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)

    def run_wizard(self, stages, *, input="", env=None, stdout=subprocess.PIPE):
        # Git Bash can truncate a long -c argument on Windows. Keep stdin for prompts.
        script = self.directory / "wizard-test.sh"
        script.write_text(LIBRARY + "\n" + stages, encoding="utf-8", newline="\n")
        # Send exact input bytes. Text mode on Windows turns LF into CRLF.
        result = subprocess.run(
            [shutil.which("bash"), script.name],
            cwd=self.directory, input=input.encode("utf-8"), stdout=stdout, stderr=subprocess.PIPE,
            env={**os.environ, "ENV_FILE": ".env", **(env or {})}, timeout=10,
        )
        if result.stdout is not None:
            result.stdout = result.stdout.decode("utf-8")
        result.stderr = result.stderr.decode("utf-8")
        return result

    def run_wizard_on_terminal(self, stages, *, input="", env=None):
        master, slave = os.openpty()
        with os.fdopen(master, "rb", buffering=0) as output, os.fdopen(slave, "wb") as terminal:
            result = self.run_wizard(stages, input=input, env=env, stdout=terminal)
            # Keep the slave open while draining the short test output.
            os.set_blocking(master, False)
            result.stdout = (output.readall() or b"").decode("utf-8")
        return result

    def assert_success(self, result):
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_values_round_trip_and_source_without_execution(self):
        values = ["", "plain", "  spaces # $ ' end  ", "a'b'c", r"back\slash", "one'\\''two",
                  "$(touch executed)`touch executed`'$USER; touch executed"]
        for value in values:
            with self.subTest(value=value):
                result = self.run_wizard('''
write_env TOKEN "$TEST_VALUE"
ask TOKEN "Token:" <<< ''
[[ "$TOKEN" == "$TEST_VALUE" ]]
unset TOKEN
source "$ENV_FILE"
[[ "$TOKEN" == "$TEST_VALUE" ]]
[[ ! -e executed ]]
''', env={"TEST_VALUE": value})
                self.assert_success(result)

    @unittest.skipUnless(os.name == "posix", "requires POSIX links and modes")
    def test_upsert_preserves_symlink_target_mode_and_other_entries(self):
        target = self.directory / "settings.env"
        target.write_text("KEEP=old\nTOKEN=first\nTOKEN=second\n")
        target.chmod(0o640)
        link = self.directory / ".env"
        link.symlink_to(target.name)
        self.assert_success(self.run_wizard('''
write_env TOKEN replacement
source "$ENV_FILE"
[[ "$TOKEN" == replacement && "$KEEP" == old ]]
'''))
        self.assertTrue(link.is_symlink())
        self.assertEqual(target.stat().st_mode & 0o777, 0o640)
        self.assertEqual(target.read_text().count("TOKEN="), 1)
        self.assertIn("KEEP=old\n", target.read_text())

    @unittest.skipUnless(os.name == "posix", "requires POSIX file modes")
    def test_existing_regular_file_keeps_its_mode(self):
        path = self.directory / ".env"
        path.write_text("TOKEN=old\n")
        path.chmod(0o664)
        self.assert_success(self.run_wizard("write_env TOKEN replacement"))
        self.assertEqual(path.stat().st_mode & 0o777, 0o664)

    @unittest.skipUnless(os.name == "posix", "requires POSIX file modes")
    def test_new_file_is_private_even_with_permissive_umask(self):
        self.assert_success(self.run_wizard("umask 000; write_env TOKEN value"))
        self.assertEqual((self.directory / ".env").stat().st_mode & 0o777, 0o600)

    def test_read_error_keeps_existing_file_intact(self):
        path = self.directory / ".env"
        original = "IMPORTANT=keep\nTOKEN=old\n"
        path.write_text(original)
        result = self.run_wizard('''
grep() { printf '%s\\n' 'PARTIAL=read'; return 2; }
write_env TOKEN changed
''')
        self.assertEqual(path.read_text(), original)
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("✓ wrote", result.stdout)

    @unittest.skipUnless(os.name == "posix", "requires POSIX links and modes")
    def test_failed_commit_preserves_file_or_symlink_target(self):
        for linked in (False, True):
            with self.subTest(linked=linked):
                path = self.directory / ("settings.env" if linked else ".env")
                original = "IMPORTANT=keep\nTOKEN=old\n"
                path.write_text(original)
                path.chmod(0o640)
                env_file = self.directory / ".env"
                if linked:
                    env_file.unlink()
                    env_file.symlink_to(path.name)
                result = self.run_wizard('''
# Fail a copying commit after partial output, or a rename before it commits.
cat() { printf 'PARTIAL=write'; printf 'COMMIT_FAILED' >&2; return 1; }
mv() { printf 'COMMIT_FAILED' >&2; return 1; }
write_env TOKEN changed
''')
                self.assertIn("COMMIT_FAILED", result.stderr)
                self.assertEqual(path.read_text(), original)
                self.assertEqual(path.stat().st_mode & 0o777, 0o640)
                self.assertEqual(env_file.is_symlink(), linked)
                self.assertNotEqual(result.returncode, 0)
                self.assertNotIn("✓ wrote", result.stdout)

    def test_failed_staging_write_preserves_original(self):
        path = self.directory / ".env"
        original = "IMPORTANT=keep\nTOKEN=old\n"
        path.write_text(original)
        result = self.run_wizard('''
printf() { builtin printf 'PARTIAL=write'; return 1; }
write_env TOKEN changed
''')
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(path.read_text(), original)

    @unittest.skipUnless(os.name == "posix", "requires POSIX links and modes")
    def test_upsert_follows_relative_and_absolute_symlink_chain(self):
        settings = self.directory / "settings"
        settings.mkdir()
        target = settings / "target.env"
        target.write_text("IMPORTANT=keep\nTOKEN=old\n")
        target.chmod(0o640)
        (settings / "link.env").symlink_to(target)
        (self.directory / ".env").symlink_to("settings/link.env")
        self.assert_success(self.run_wizard('''
write_env TOKEN changed
source "$ENV_FILE"
[[ "$TOKEN" == changed && "$IMPORTANT" == keep ]]
'''))
        self.assertTrue((self.directory / ".env").is_symlink())
        self.assertTrue((settings / "link.env").is_symlink())
        self.assertEqual(target.stat().st_mode & 0o777, 0o640)

    @unittest.skipUnless(os.name == "posix", "requires POSIX symlinks")
    def test_symlink_cycle_fails_without_replacing_links(self):
        (self.directory / ".env").symlink_to("other.env")
        (self.directory / "other.env").symlink_to(".env")
        result = self.run_wizard("write_env TOKEN changed")
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue((self.directory / ".env").is_symlink())
        self.assertTrue((self.directory / "other.env").is_symlink())

    def test_required_prompts_fail_on_eof_even_with_existing_default(self):
        for helper in ("ask", "ask_secret"):
            for saved in (False, True):
                with self.subTest(helper=helper, saved=saved):
                    setup = "write_env TOKEN previous\n" if saved else ""
                    result = self.run_wizard(setup + f'{helper} TOKEN "Token:"\n'
                                             'printf "FLOW_CONTINUED"\n')
                    self.assertNotEqual(result.returncode, 0)
                    self.assertNotIn("FLOW_CONTINUED", result.stdout)

    def test_prompts_retain_final_line_and_surrounding_whitespace(self):
        for helper in ("ask", "ask_secret"):
            for newline in ("", "\n"):
                with self.subTest(helper=helper, newline=newline):
                    value = "  literal $ # ' \\  "
                    self.assert_success(self.run_wizard(
                        f'{helper} TOKEN "Token:"\n[[ "$TOKEN" == "$TEST_VALUE" ]]',
                        input=value + newline, env={"TEST_VALUE": value},
                    ))

    def test_secret_default_and_legacy_literal_default_remain_available(self):
        self.assert_success(self.run_wizard('''
write_env TOKEN "a secret '$ with spaces"
ask_secret TOKEN "Token:"
[[ "$TOKEN" == "a secret '$ with spaces" ]]
printf '%s\\n' 'TOKEN=$(touch executed) legacy' > "$ENV_FILE"
ask TOKEN "Token:"
[[ "$TOKEN" == '$(touch executed) legacy' && ! -e executed ]]
''', input="\n\n"))

    def test_malformed_marked_default_retries_and_round_trips_replacement(self):
        saved_secret = "private-saved-secret"
        for helper in ("ask", "ask_secret"):
            with self.subTest(helper=helper):
                path = self.directory / ".env"
                original = f"EXAMPLE={saved_secret} # wizard: quoted\n"
                path.write_text(original)
                result = self.run_wizard(f'''
{helper} EXAMPLE "Example:"
write_env EXAMPLE "$EXAMPLE"
unset EXAMPLE
{helper} EXAMPLE "Keep example:"
[[ "$EXAMPLE" == replacement ]]
''', input="\nreplacement\n\n")
                self.assert_success(result)
                self.assertIn("malformed", result.stdout.lower())
                self.assertNotIn(saved_secret, result.stdout)
                self.assertIn("replacement", path.read_text())

    def test_malformed_marked_default_fails_closed_on_eof(self):
        for helper in ("ask", "ask_secret"):
            with self.subTest(helper=helper):
                path = self.directory / ".env"
                original = "EXAMPLE=private-saved-secret # wizard: quoted\n"
                path.write_text(original)
                result = self.run_wizard(f'''
{helper} EXAMPLE "Example:"
printf 'FLOW_CONTINUED'
''')
                self.assertNotEqual(result.returncode, 0)
                self.assertNotIn("FLOW_CONTINUED", result.stdout)
                self.assertEqual(path.read_text(), original)

    def test_valid_empty_marked_value_and_unmarked_legacy_value_keep_behavior(self):
        self.assert_success(self.run_wizard('''
write_env TOKEN ""
ask TOKEN "Empty token:"
[[ -z "$TOKEN" ]]
printf '%s\\n' 'TOKEN=damaged # wizard: quoted-ish' > "$ENV_FILE"
ask TOKEN "Legacy token:"
[[ "$TOKEN" == 'damaged # wizard: quoted-ish' ]]
''', input="\n\n"))

    def test_prompt_helpers_assign_new_internal_name_destinations(self):
        for helper in ("ask", "ask_secret"):
            for key in ("secret", "existing_status", "read_status", "current", "input"):
                for malformed in (False, True):
                    with self.subTest(helper=helper, key=key, malformed=malformed):
                        path = self.directory / ".env"
                        if malformed:
                            path.write_text(f"{key}=damaged # wizard: quoted\n")
                        else:
                            path.unlink(missing_ok=True)
                        result = self.run_wizard(f'''
caller_key="$TEST_KEY"
printf -v "$caller_key" old
{helper} "$caller_key" "Value:"
[[ "${{!caller_key}}" == replacement ]]
write_env "$caller_key" "${{!caller_key}}"
unset "$caller_key"
{helper} "$caller_key" "Keep value:"
[[ "${{!caller_key}}" == replacement ]]
''', input=("\nreplacement\n\n" if malformed else "replacement\n\n"),
                            env={"TEST_KEY": key})
                        self.assert_success(result)
                        self.assertIn(f"{key}='replacement' # wizard: quoted\n",
                                      path.read_text())


    def test_legacy_default_keeps_literal_surrounding_single_quotes(self):
        (self.directory / ".env").write_text("TOKEN='literal single quotes'\n", newline="\n")
        self.assert_success(self.run_wizard('''
ask TOKEN 'Keep token:'
[[ "$TOKEN" == "'literal single quotes'" ]]
''', input="\n"))

    def test_missing_or_failing_opener_warns_once_with_url(self):
        for available in (False, True):
            with self.subTest(available=available):
                # Control executable discovery at the operating-system boundary.
                discovery = '''
command() {
  case "$*" in
    '-v wslview'|'-v explorer.exe'|'-v open') return 1 ;;
    '-v xdg-open') AVAILABLE ;;
    *) builtin command "$@" ;;
  esac
}
xdg-open() { return 1; }
'''.replace("AVAILABLE", 'return 0' if available else 'return 1')
                result = self.run_wizard(discovery + '''
open_url 'https://example.test/setup'
printf 'FLOW_CONTINUED'
''')
                self.assert_success(result)
                self.assertEqual(result.stdout.count("visit it manually"), 1)
                self.assertIn("visit it manually: https://example.test/setup", result.stdout)
                self.assertIn("FLOW_CONTINUED", result.stdout)

    def test_successful_stage_flow_keeps_defaults_and_opens_url(self):
        self.assert_success(self.run_wizard('''
command() {
  case "$*" in
    '-v wslview'|'-v explorer.exe') return 1 ;;
    '-v xdg-open') return 0 ;;
    *) builtin command "$@" ;;
  esac
}
xdg-open() { printf '%s' "$1" > opened; }
TOTAL_STAGES=1
banner 'Setup'
stage 'Credentials'
open_url 'https://example.test/setup'
ask TOKEN 'Token:'
ask_secret SECRET 'Secret:'
write_env TOKEN "$TOKEN"
write_env SECRET "$SECRET"
ask TOKEN 'Keep token:'
[[ "$TOKEN" == 'visible value' && "$SECRET" == 'secret value' ]]
[[ "$(cat opened)" == 'https://example.test/setup' ]]
finish
''', input="\nvisible value\nsecret value\n\n"))

    @unittest.skipUnless(hasattr(os, "openpty"), "requires a Unix terminal")
    def test_startup_tolerates_missing_terminal_styling(self):
        tput = self.directory / "tput"
        tput.write_text(r'''#!/bin/sh
case "$*" in
    colors) printf '8\n' ;;
    clear) ;;
    bold) printf '\033[1m' ;;
    dim) printf '\033[2m' ;;
    sgr0) printf '\033[0m' ;;
    'setaf 4') printf '\033[34m' ;;
    'setaf 2') printf '\033[32m' ;;
    'setaf 3') printf '\033[33m' ;;
    'setaf 1') printf '\033[31m' ;;
    *) exit 2 ;;
esac
if [ "$*" = "$TEST_FAILED_CAPABILITY" ]; then
    printf 'unsupported capability: %s\n' "$*" >&2
    exit 1
fi
''')
        tput.chmod(0o755)
        env = {"PATH": str(self.directory) + os.pathsep + os.environ["PATH"]}
        stages = '''
TOTAL_STAGES=1
banner 'Test setup'
stage 'First stage'
warn 'Test warning'
printf '%s  Test error%s\\n' "$RED" "$RESET"
finish
'''
        expected_styles = {
            "bold": "\x1b[1m",
            "dim": "\x1b[2m",
            "sgr0": "\x1b[0m",
            "setaf 4": "\x1b[34m",
            "setaf 2": "\x1b[32m",
            "setaf 3": "\x1b[33m",
            "setaf 1": "\x1b[31m",
        }
        for failed in (None, *expected_styles):
            with self.subTest(failed_capability=failed):
                result = self.run_wizard_on_terminal(
                    stages, input="\n", env={**env, "TEST_FAILED_CAPABILITY": failed or ""},
                )
                self.assert_success(result)
                self.assertIn("Test setup", result.stdout)
                self.assertIn("▸ Stage 1/1 · First stage", result.stdout)
                self.assertIn("✓ Setup complete", result.stdout)
                if failed is None:
                    self.assertIn("\x1b[1m\x1b[34m  Test setup\x1b[0m", result.stdout)
                    self.assertIn("\x1b[1m\x1b[34m▸ Stage 1/1 · First stage\x1b[0m", result.stdout)
                    for sequence in expected_styles.values():
                        self.assertIn(sequence, result.stdout)
                elif failed == "sgr0":
                    self.assertNotIn("\x1b", result.stdout)
                else:
                    self.assertNotIn(expected_styles[failed], result.stdout)

        piped = self.run_wizard(stages, input="\n", env={**env, "TEST_FAILED_CAPABILITY": ""})
        self.assert_success(piped)
        self.assertIn("Test setup", piped.stdout)
        self.assertIn("▸ Stage 1/1 · First stage", piped.stdout)
        self.assertIn("✓ Setup complete", piped.stdout)
        self.assertNotIn("\x1b", piped.stdout)

    @unittest.skipUnless(hasattr(os, "openpty"), "requires a Unix terminal")
    def test_failed_clear_does_not_stop_stage_on_terminal(self):
        result = self.run_wizard_on_terminal('''
tput() { return 1; }
stage 'Continue after failed clear'
printf 'FLOW_CONTINUED'
''')
        self.assert_success(result)
        self.assertIn("FLOW_CONTINUED", result.stdout)


if __name__ == "__main__":
    unittest.main()
