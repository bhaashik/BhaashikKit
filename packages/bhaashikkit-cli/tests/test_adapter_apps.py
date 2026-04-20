from __future__ import annotations

from pathlib import Path

from typer.testing import CliRunner

from bhaashikkit_cli.adapter_apps import align_app, django_app, lrldata_app, lowres_data_app, morph_app, py_client_app


runner = CliRunner()


def test_lowres_data_adapter_show_routes_to_project_metadata() -> None:
    assert lowres_data_app is lrldata_app

    result = runner.invoke(lrldata_app, ["show"])

    assert result.exit_code == 0
    assert "project_id: lowres-data" in result.stdout
    assert "adapter_command: bk-lrldata" in result.stdout
    assert "import: bhaashik.lowres_data" in result.stdout


def test_lowres_data_adapter_storage_assets_surface_download_scripts() -> None:
    result = runner.invoke(lowres_data_app, ["storage-assets"])

    assert result.exit_code == 0
    assert "project_id: lowres-data" in result.stdout
    assert "config_file_exists: True" in result.stdout
    assert "runtime_file_exists: True" in result.stdout
    assert "download_all_script_exists: True" in result.stdout
    assert "download_nllb_script_exists: True" in result.stdout
    assert "verify_downloads_script_exists: True" in result.stdout
    assert "artifact_inventory_script_exists: True" in result.stdout
    assert "legacy_config_base_dir: /mnt/data/nlp_resources" in result.stdout


def test_lowres_data_adapter_resolve_base_dir_defaults_to_home() -> None:
    result = runner.invoke(lowres_data_app, ["resolve-base-dir"])

    assert result.exit_code == 0
    assert "project_id: lowres-data" in result.stdout
    assert f"effective_base_dir: {Path.home() / 'nlp_resources'}" in result.stdout
    assert f"hf_home: {Path.home() / 'nlp_resources' / 'cache' / 'huggingface'}" in result.stdout
    assert f"transformers_cache: {Path.home() / 'nlp_resources' / 'cache' / 'transformers'}" in result.stdout


def test_lowres_data_adapter_download_all_dry_run_uses_home_default() -> None:
    result = runner.invoke(lowres_data_app, ["download-all"])

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "python scripts/download_all.py --skip-llms" in result.stdout
    assert f"BASE_DIR={Path.home() / 'nlp_resources'}" in result.stdout
    assert f"BHAASHIK_LOWRES_DATA_ROOT={Path.home() / 'nlp_resources'}" in result.stdout
    assert "HF_HOME=" in result.stdout


def test_lowres_data_adapter_download_nllb_dry_run_supports_custom_base_dir() -> None:
    result = runner.invoke(lowres_data_app, ["download-nllb", "--base-dir", "/tmp/lowres-root", "--models", "nllb-200-1.3B"])

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "python scripts/download_nllb.py --models nllb-200-1.3B" in result.stdout
    assert "BASE_DIR=/tmp/lowres-root" in result.stdout
    assert "BHAASHIK_LOWRES_DATA_ROOT=/tmp/lowres-root" in result.stdout
    assert "HF_DATASETS_CACHE=/tmp/lowres-root/cache/datasets" in result.stdout


def test_lowres_data_adapter_artifact_readiness_reports_policy_alignment() -> None:
    result = runner.invoke(lowres_data_app, ["artifact-readiness"])

    assert result.exit_code == 0
    assert "project_id: lowres-data" in result.stdout
    assert "adapter_policy_ready: True" in result.stdout
    assert "repo_policy_ready: True" in result.stdout
    assert "artifact_inventory_script_exists: True" in result.stdout
    assert "legacy_config_base_dir_present: False (/mnt/data/nlp_resources)" in result.stdout
    assert "Treat NLPLowResLangDataCollection as the canonical owner for shared downloaded corpora and models." in result.stdout
    assert "hint_count:" in result.stdout
    assert "command_count:" in result.stdout


def test_lowres_data_adapter_artifact_inventory_dry_run() -> None:
    result = runner.invoke(lowres_data_app, ["artifact-inventory", "--pretty"])

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "python scripts/generate_artifact_inventory.py --pretty" in result.stdout
    assert f"BHAASHIK_LOWRES_DATA_ROOT={Path.home() / 'nlp_resources'}" in result.stdout


def test_lowres_data_adapter_consumer_alignment_reports_declared_consumers() -> None:
    result = runner.invoke(lowres_data_app, ["consumer-alignment"])

    assert result.exit_code == 0
    assert "project_id: lowres-data" in result.stdout
    assert "py_client_repo_exists: True" in result.stdout
    assert "lrl_trans_repo_exists: True" in result.stdout
    assert "bilingual_embeddings_repo_exists: True" in result.stdout
    assert "artifact_inventory_script_exists: True" in result.stdout
    assert "consumers_declared: True" in result.stdout
    assert "bk-lrldata artifact-inventory" in result.stdout
    assert "bk-py-client lowres-data-readiness" in result.stdout


def test_lowres_data_adapter_checklist_reports_ok_status() -> None:
    result = runner.invoke(lowres_data_app, ["checklist"])

    assert result.exit_code == 0
    assert "project_id: lowres-data" in result.stdout
    assert "health: ok" in result.stdout
    assert "- profile_registry_alignment: True" in result.stdout
    assert "- ui_metadata_present: True (desktop=False, web=False)" in result.stdout
    assert "hint_count: 0" in result.stdout


def test_align_adapter_show_routes_to_project_metadata() -> None:
    result = runner.invoke(align_app, ["show"])

    assert result.exit_code == 0
    assert "project_id: align" in result.stdout
    assert "adapter_command: bk-align" in result.stdout
    assert "import: bhaashik.align" in result.stdout


def test_align_adapter_alignment_assets_surface_examples_and_outputs() -> None:
    result = runner.invoke(align_app, ["alignment-assets"])

    assert result.exit_code == 0
    assert "project_id: align" in result.stdout
    assert "examples_dir_exists: True" in result.stdout
    assert "notebooks_dir_exists: True" in result.stdout
    assert "install_doc_exists: False" in result.stdout
    assert "legacy_docs_dir_exists: True" in result.stdout
    assert "test_report_exists: True" in result.stdout
    assert "sample_input_exists: True" in result.stdout
    assert "awesome_align_example.py" in result.stdout
    assert "BhaashikPyAlign_API_Tutorial.ipynb" in result.stdout


def test_align_adapter_sentence_demo_dry_run() -> None:
    result = runner.invoke(align_app, ["sentence-demo"])

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert (
        "python -m bhaashik.align.cli sentence --src 'the cat sat on the mat' --tgt 'le chat était sur le tapis'"
        in result.stdout
    )
    assert "env: PYTHONPATH=src" in result.stdout


def test_align_adapter_file_demo_dry_run() -> None:
    result = runner.invoke(align_app, ["file-demo"])

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "--log-level INFO --log-file alignment.log file" in result.stdout
    assert "--src-file data/corpus.eng.tok --tgt-file data/corpus.fra.tok --output-dir output" in result.stdout
    assert "env: PYTHONPATH=src" in result.stdout


def test_align_adapter_tokenize_demo_dry_run() -> None:
    result = runner.invoke(align_app, ["tokenize-demo"])

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "tokenize --src-dir data/eng --tgt-dir data/fra --src-lang eng --tgt-lang fra" in result.stdout
    assert "--tokenizer whitespace --verbose --dry-run" in result.stdout
    assert "env: PYTHONPATH=src" in result.stdout
    assert "BhaashikSSFPyAPI/src" in result.stdout


def test_align_adapter_dir_demo_dry_run() -> None:
    result = runner.invoke(align_app, ["dir-demo"])

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "dir --src-dir data/eng --tgt-dir data/fra --output-root output --src-lang eng --tgt-lang fra" in result.stdout
    assert "--verbose --dry-run" in result.stdout
    assert "env: PYTHONPATH=src" in result.stdout
    assert "BhaashikSSFPyAPI/src" in result.stdout


def test_align_adapter_refine_demo_dry_run() -> None:
    result = runner.invoke(align_app, ["refine-demo"])

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "refine --alignment-file output/hindi_bhojpuri.A3.final" in result.stdout
    assert "--output-file output/hindi_bhojpuri.refined.A3.final" in result.stdout
    assert "../BhaashikSSFPyAPI/tests/data/simple_sentence.ssf" in result.stdout
    assert "env: PYTHONPATH=src" in result.stdout
    assert "BhaashikSSFPyAPI/src" in result.stdout


def test_align_adapter_workflow_readiness_reports_dependency_state() -> None:
    result = runner.invoke(align_app, ["workflow-readiness"])

    assert result.exit_code == 0
    assert "project_id: align" in result.stdout
    assert "cli_entry_exists: True" in result.stdout
    assert "usage_doc_exists: True" in result.stdout
    assert "install_doc_exists: False" in result.stdout
    assert "environment_yml_exists: False" in result.stdout
    assert "environment_minimal_yml_exists: False" in result.stdout
    assert "sibling_ssf_repo_exists: True" in result.stdout
    assert "module_sortedcontainers:" in result.stdout
    assert "module_torch:" in result.stdout
    assert "module_transformers:" in result.stdout
    assert "module_awesome_align:" in result.stdout
    assert "module_indicnlp:" in result.stdout
    assert "core_ready:" in result.stdout
    assert "hint_count:" in result.stdout
    assert "command_count:" in result.stdout


def test_align_adapter_workflow_readiness_probe_reports_probe_checks() -> None:
    result = runner.invoke(align_app, ["workflow-readiness", "--probe"])

    assert result.exit_code == 0
    assert "cli_probe_ok:" in result.stdout
    assert "refine_probe_ok:" in result.stdout
    assert "hint_count:" in result.stdout
    assert "command_count:" in result.stdout


def test_align_adapter_core_readiness_reports_targeted_checks() -> None:
    result = runner.invoke(align_app, ["core-readiness"])

    assert result.exit_code == 0
    assert "project_id: align" in result.stdout
    assert "module_sortedcontainers:" in result.stdout
    assert "core_ready:" in result.stdout
    assert "neural_ready:" not in result.stdout
    assert "refinement_ready:" not in result.stdout
    assert "command_count:" in result.stdout


def test_align_adapter_neural_readiness_reports_targeted_checks() -> None:
    result = runner.invoke(align_app, ["neural-readiness"])

    assert result.exit_code == 0
    assert "project_id: align" in result.stdout
    assert "module_sortedcontainers:" in result.stdout
    assert "module_torch:" in result.stdout
    assert "module_transformers:" in result.stdout
    assert "module_awesome_align:" in result.stdout
    assert "neural_ready:" in result.stdout
    assert "core_ready:" not in result.stdout
    assert "command_count:" in result.stdout


def test_align_adapter_refinement_readiness_reports_targeted_checks() -> None:
    result = runner.invoke(align_app, ["refinement-readiness", "--probe"])

    assert result.exit_code == 0
    assert "project_id: align" in result.stdout
    assert "sample_input_exists: True" in result.stdout
    assert "sibling_ssf_repo_exists: True" in result.stdout
    assert "module_sortedcontainers:" in result.stdout
    assert "refine_probe_ok:" in result.stdout
    assert "refinement_ready:" in result.stdout
    assert "core_ready:" not in result.stdout
    assert "command_count:" in result.stdout


def test_align_adapter_checklist_reports_ok_status() -> None:
    result = runner.invoke(align_app, ["checklist"])

    assert result.exit_code == 0
    assert "project_id: align" in result.stdout
    assert "health: ok" in result.stdout
    assert "- profile_registry_alignment: True" in result.stdout
    assert "- ui_metadata_present: True (desktop=False, web=True)" in result.stdout
    assert "hint_count: 0" in result.stdout


def test_django_adapter_show_routes_to_project_metadata() -> None:
    result = runner.invoke(django_app, ["show"])

    assert result.exit_code == 0
    assert "project_id: django" in result.stdout
    assert "adapter_command: bk-django" in result.stdout
    assert "import: django_core_extensible_project" in result.stdout


def test_django_adapter_host_assets_surface_generic_host_layout() -> None:
    result = runner.invoke(django_app, ["host-assets"])

    assert result.exit_code == 0
    assert "project_id: django" in result.stdout
    assert "manage_py_exists: True" in result.stdout
    assert "settings_py_exists: True" in result.stdout
    assert "urls_py_exists: True" in result.stdout
    assert "plugin_host_py_exists: True" in result.stdout
    assert "main_app_dir_exists: True" in result.stdout
    assert "templates_dir_exists: True" in result.stdout
    assert "static_dir_exists: True" in result.stdout
    assert "environment_main_yml_exists: True" in result.stdout
    assert "manage_environments_script_exists: True" in result.stdout
    assert "py_client_bridge_script_exists: True" in result.stdout
    assert "align_bridge_script_exists: True" in result.stdout
    assert "ssf_bridge_script_exists: True" in result.stdout
    assert "morph_bridge_script_exists: True" in result.stdout
    assert "plugin_protocol_doc_exists: True" in result.stdout
    assert "backend_dir_exists: False" in result.stdout
    assert "frontend_dir_exists: False" in result.stdout
    assert "apps_dir_exists: False" in result.stdout
    assert "py_client_repo_exists: True" in result.stdout
    assert "align_repo_exists: True" in result.stdout
    assert "ssf_repo_exists: True" in result.stdout
    assert "morph_repo_exists: True" in result.stdout


def test_django_adapter_runserver_dry_run() -> None:
    result = runner.invoke(django_app, ["runserver", "--port", "8100"])

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "python manage.py runserver 8100" in result.stdout
    assert "DJANGO_SETTINGS_MODULE=DjangoCoreMainWebSite.settings" in result.stdout
    assert "PYTHONPATH=." in result.stdout


def test_django_adapter_check_host_dry_run() -> None:
    result = runner.invoke(django_app, ["check-host", "--deploy"])

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "python manage.py check --deploy" in result.stdout
    assert "DJANGO_SETTINGS_MODULE=DjangoCoreMainWebSite.settings" in result.stdout


def test_django_adapter_run_py_client_bridge_dry_run() -> None:
    result = runner.invoke(django_app, ["run-py-client-bridge", "--port", "8010"])

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "python manage.py runserver 8010" in result.stdout
    assert "DCE_PLUGIN_APPS=bhaashik_py_client.django_bridge" in result.stdout
    assert "DCE_PLUGIN_URLS=tools/py-client=bhaashik_py_client.django_bridge.urls" in result.stdout
    assert "BhaashikPyClient/src" in result.stdout
    assert "BhaashikSSFPyAPI/src" in result.stdout
    assert "BhaashikPyAlign" in result.stdout


def test_django_adapter_check_py_client_bridge_dry_run() -> None:
    result = runner.invoke(django_app, ["check-py-client-bridge"])

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "python manage.py check" in result.stdout
    assert "DCE_PLUGIN_APPS=bhaashik_py_client.django_bridge" in result.stdout
    assert "DCE_PLUGIN_URLS=tools/py-client=bhaashik_py_client.django_bridge.urls" in result.stdout
    assert "BhaashikSSFPyAPI/src" in result.stdout
    assert "BhaashikPyAlign" in result.stdout


def test_django_adapter_run_align_bridge_dry_run() -> None:
    result = runner.invoke(django_app, ["run-align-bridge", "--port", "8011"])

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "python manage.py runserver 8011" in result.stdout
    assert "DCE_PLUGIN_APPS=bhaashik_py_align.django_bridge" in result.stdout
    assert "DCE_PLUGIN_URLS=tools/align=bhaashik_py_align.django_bridge.urls" in result.stdout
    assert "BhaashikPyAlign" in result.stdout


def test_django_adapter_check_align_bridge_dry_run() -> None:
    result = runner.invoke(django_app, ["check-align-bridge"])

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "python manage.py check" in result.stdout
    assert "DCE_PLUGIN_APPS=bhaashik_py_align.django_bridge" in result.stdout
    assert "DCE_PLUGIN_URLS=tools/align=bhaashik_py_align.django_bridge.urls" in result.stdout
    assert "BhaashikPyAlign" in result.stdout


def test_django_adapter_run_ssf_bridge_dry_run() -> None:
    result = runner.invoke(django_app, ["run-ssf-bridge", "--port", "8012"])

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "python manage.py runserver 8012" in result.stdout
    assert "DCE_PLUGIN_APPS=bhaashik.ssf.django_bridge" in result.stdout
    assert "DCE_PLUGIN_URLS=tools/ssf=bhaashik.ssf.django_bridge.urls" in result.stdout
    assert "BhaashikSSFPyAPI/src" in result.stdout


def test_django_adapter_check_ssf_bridge_dry_run() -> None:
    result = runner.invoke(django_app, ["check-ssf-bridge"])

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "python manage.py check" in result.stdout
    assert "DCE_PLUGIN_APPS=bhaashik.ssf.django_bridge" in result.stdout
    assert "DCE_PLUGIN_URLS=tools/ssf=bhaashik.ssf.django_bridge.urls" in result.stdout
    assert "BhaashikSSFPyAPI/src" in result.stdout


def test_django_adapter_run_morph_bridge_dry_run() -> None:
    result = runner.invoke(django_app, ["run-morph-bridge", "--port", "8013"])

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "python manage.py runserver 8013" in result.stdout
    assert "DCE_PLUGIN_APPS=bhaashik.morph.django_bridge" in result.stdout
    assert "DCE_PLUGIN_URLS=tools/morph=bhaashik.morph.django_bridge.urls" in result.stdout
    assert "BhaashikMorphologician/src" in result.stdout


def test_django_adapter_check_morph_bridge_dry_run() -> None:
    result = runner.invoke(django_app, ["check-morph-bridge"])

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "python manage.py check" in result.stdout
    assert "DCE_PLUGIN_APPS=bhaashik.morph.django_bridge" in result.stdout
    assert "DCE_PLUGIN_URLS=tools/morph=bhaashik.morph.django_bridge.urls" in result.stdout
    assert "BhaashikMorphologician/src" in result.stdout


def test_django_adapter_plugin_readiness_reports_current_host_gap() -> None:
    result = runner.invoke(django_app, ["plugin-readiness"])

    assert result.exit_code == 0
    assert "project_id: django" in result.stdout
    assert "manage_py_exists: True" in result.stdout
    assert "main_app_dir_exists: True" in result.stdout
    assert "plugin_host_py_exists: True" in result.stdout
    assert "templates_dir_exists: True" in result.stdout
    assert "environment_main_yml_exists: True" in result.stdout
    assert "plugin_protocol_doc_exists: True" in result.stdout
    assert "py_client_bridge_script_exists: True" in result.stdout
    assert "apps_dir_exists: False" in result.stdout
    assert "generic_host_ready: True" in result.stdout
    assert "plugin_host_ready: False" in result.stdout
    assert "documented_split_matches_repo: False" in result.stdout
    assert "hint_count:" in result.stdout
    assert "command_count:" in result.stdout


def test_django_adapter_py_client_bridge_readiness_reports_desktop_handoff_state() -> None:
    result = runner.invoke(django_app, ["py-client-bridge-readiness"])

    assert result.exit_code == 0
    assert "project_id: django" in result.stdout
    assert "py_client_repo_exists: True" in result.stdout
    assert "py_client_integration_matrix_exists: True" in result.stdout
    assert "py_client_django_dir_exists: True" in result.stdout
    assert "py_client_django_readme_exists: True" in result.stdout
    assert "py_client_django_bridge_exists: True" in result.stdout
    assert "py_client_plugin_app_exists: True" in result.stdout
    assert "py_client_plugin_urls_exists: True" in result.stdout
    assert "py_client_bridge_script_exists: True" in result.stdout
    assert "py_client_lowres_bridge_exists: True" in result.stdout
    assert "py_client_integration_bridge_exists: True" in result.stdout
    assert "bridge_declared: True" in result.stdout
    assert "desktop_handoff_ready: True" in result.stdout
    assert "bk-py-client sync-frontend-bridges" in result.stdout


def test_django_adapter_align_bridge_readiness_reports_hosted_surface_state() -> None:
    result = runner.invoke(django_app, ["align-bridge-readiness"])

    assert result.exit_code == 0
    assert "project_id: django" in result.stdout
    assert "align_repo_exists: True" in result.stdout
    assert "align_django_dir_exists: True" in result.stdout
    assert "align_django_readme_exists: True" in result.stdout
    assert "align_django_bridge_exists: True" in result.stdout
    assert "align_plugin_app_exists: False" in result.stdout
    assert "align_plugin_urls_exists: False" in result.stdout
    assert "align_dashboard_exists: False" in result.stdout
    assert "align_sample_input_exists: True" in result.stdout
    assert "align_bridge_script_exists: True" in result.stdout
    assert "bridge_declared: False" in result.stdout
    assert "hosted_surface_ready: False" in result.stdout
    assert "bk-django check-align-bridge" in result.stdout


def test_django_adapter_ssf_bridge_readiness_reports_hosted_surface_state() -> None:
    result = runner.invoke(django_app, ["ssf-bridge-readiness"])

    assert result.exit_code == 0
    assert "project_id: django" in result.stdout
    assert "ssf_repo_exists: True" in result.stdout
    assert "ssf_django_dir_exists: True" in result.stdout
    assert "ssf_django_readme_exists: True" in result.stdout
    assert "ssf_django_bridge_exists: True" in result.stdout
    assert "ssf_plugin_app_exists: True" in result.stdout
    assert "ssf_plugin_urls_exists: True" in result.stdout
    assert "ssf_dashboard_exists: True" in result.stdout
    assert "ssf_sample_exists: True" in result.stdout
    assert "ssf_bridge_script_exists: True" in result.stdout
    assert "bridge_declared: True" in result.stdout
    assert "hosted_surface_ready: True" in result.stdout
    assert "bk-django check-ssf-bridge" in result.stdout


def test_django_adapter_morph_bridge_readiness_reports_hosted_surface_state() -> None:
    result = runner.invoke(django_app, ["morph-bridge-readiness"])

    assert result.exit_code == 0
    assert "project_id: django" in result.stdout
    assert "morph_repo_exists: True" in result.stdout
    assert "morph_django_dir_exists: True" in result.stdout
    assert "morph_django_readme_exists: True" in result.stdout
    assert "morph_django_bridge_exists: True" in result.stdout
    assert "morph_plugin_app_exists: True" in result.stdout
    assert "morph_plugin_urls_exists: True" in result.stdout
    assert "morph_dashboard_exists: True" in result.stdout
    assert "morph_sample_runtime_exists: True" in result.stdout
    assert "morph_bridge_script_exists: True" in result.stdout
    assert "bridge_declared: True" in result.stdout
    assert "hosted_surface_ready: True" in result.stdout
    assert "bk-django check-morph-bridge" in result.stdout


def test_django_adapter_checklist_reports_ok_status() -> None:
    result = runner.invoke(django_app, ["checklist"])

    assert result.exit_code == 0
    assert "project_id: django" in result.stdout
    assert "health: ok" in result.stdout
    assert "- profile_registry_alignment: True" in result.stdout
    assert "- ui_metadata_present: True (desktop=False, web=True)" in result.stdout
    assert "hint_count: 0" in result.stdout


def test_morph_adapter_show_routes_to_project_metadata() -> None:
    result = runner.invoke(morph_app, ["show"])

    assert result.exit_code == 0
    assert "project_id: morph" in result.stdout
    assert "adapter_command: bk-morph" in result.stdout
    assert "import: bhaashik.morph" in result.stdout


def test_morph_adapter_doctor_routes_to_project_layout_checks() -> None:
    result = runner.invoke(morph_app, ["doctor"])

    assert result.exit_code == 0
    assert "project_id: morph" in result.stdout
    assert "repository_exists: True" in result.stdout


def test_morph_adapter_profile_routes_to_profile_metadata() -> None:
    result = runner.invoke(morph_app, ["show-profile", "dev-uv"])

    assert result.exit_code == 0
    assert "project_id: morph" in result.stdout
    assert "profile_id: dev-uv" in result.stdout
    assert "backend: uv" in result.stdout


def test_morph_adapter_monodix_assets_surfaces_offline_references() -> None:
    result = runner.invoke(morph_app, ["monodix-assets"])

    assert result.exit_code == 0
    assert "project_id: morph" in result.stdout
    assert "hindi_reference_exists: True" in result.stdout
    assert "build_template_exists: True" in result.stdout
    assert "upstream_apertium_output_dir_exists: True" in result.stdout
    assert "bhojpuri-monodix.dix" in result.stdout
    assert "magahi-wx.dix" in result.stdout


def test_morph_adapter_build_template_monodix_dry_run() -> None:
    result = runner.invoke(morph_app, ["build-template-monodix"])

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "build-monodix --config configs/apertium-build.template.toml" in result.stdout


def test_morph_adapter_validate_reference_dix_dry_run() -> None:
    result = runner.invoke(morph_app, ["validate-reference-dix", "--lt-comp"])

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "validate-dix input/hindi/apertium-hin.hin.dix --lt-comp" in result.stdout
    assert "env: PYTHONPATH=src" in result.stdout


def test_morph_adapter_audit_hindi_notation_dry_run() -> None:
    result = runner.invoke(morph_app, ["audit-hindi-notation", "--output", "reports/test-audit.txt"])

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "audit-hindi-notation --output reports/test-audit.txt" in result.stdout


def test_morph_adapter_compare_upstream_dix_dry_run() -> None:
    result = runner.invoke(
        morph_app,
        [
            "compare-upstream-dix",
            "/tmp/built.dix",
            "--upstream-name",
            "magahi-wx.dix",
        ],
    )

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "compare-dix /tmp/built.dix" in result.stdout
    assert "ApertiumDataCreator/output/magahi-wx.dix" in result.stdout


def test_morph_adapter_parity_workflow_dry_run() -> None:
    result = runner.invoke(
        morph_app,
        [
            "parity-workflow",
            "--output",
            "output/test-bhojpuri.dix",
            "--upstream-name",
            "bhojpuri-monodix.dix",
            "--lt-comp",
        ],
    )

    assert result.exit_code == 0
    assert "workflow_steps: 3" in result.stdout
    assert "step_1_label: build-template-monodix" in result.stdout
    assert "build-monodix --config configs/apertium-build.template.toml --output output/test-bhojpuri.dix" in result.stdout
    assert "step_2_label: validate-built-dix" in result.stdout
    assert "validate-dix output/test-bhojpuri.dix --lt-comp" in result.stdout
    assert "step_3_label: compare-upstream-dix" in result.stdout
    assert "ApertiumDataCreator/output/bhojpuri-monodix.dix" in result.stdout
    assert "step_1_env: PYTHONPATH=src" in result.stdout
    assert "mode: dry-run" in result.stdout


def test_morph_adapter_package_desktop_release_dry_run() -> None:
    result = runner.invoke(morph_app, ["package-desktop-release"])

    assert result.exit_code == 0
    assert "workflow_steps: 2" in result.stdout
    assert "step_1_label: build-desktop-client" in result.stdout
    assert "step_2_label: package-desktop-release" in result.stdout
    assert "mode: dry-run" in result.stdout


def test_morph_adapter_runtime_smoke_dry_run() -> None:
    result = runner.invoke(morph_app, ["runtime-smoke", "--pyfoma"])

    assert result.exit_code == 0
    assert "workflow_steps: 2" in result.stdout
    assert "step_1_label: analyze-monodix" in result.stdout
    assert "analyze-monodix input/hindi/apertium-hin.hin.dix 'भारत' --pyfoma" in result.stdout
    assert "step_2_label: generate-monodix" in result.stdout
    assert "generate-monodix input/hindi/apertium-hin.hin.dix 'भारत' --tags 'np|top|sg' --pyfoma" in result.stdout
    assert "step_1_env: PYTHONPATH=src" in result.stdout
    assert "mode: dry-run" in result.stdout


def test_morph_adapter_desktop_readiness_reports_assets_and_hints() -> None:
    result = runner.invoke(morph_app, ["desktop-readiness"])

    assert result.exit_code == 0
    assert "project_id: morph" in result.stdout
    assert "ui_entry_exists: False" in result.stdout
    assert "hindi_reference_exists: True" in result.stdout
    assert "desktop_file_exists: True" in result.stdout
    assert "appdata_file_exists: True" in result.stdout
    assert "tool_python: True" in result.stdout
    assert "module_pyinstaller:" in result.stdout
    assert "launch_ready: False" in result.stdout
    assert "release_ready:" in result.stdout
    assert "hint_count:" in result.stdout
    assert "command_count:" in result.stdout


def test_morph_adapter_desktop_readiness_probe_reports_probe_checks() -> None:
    result = runner.invoke(morph_app, ["desktop-readiness", "--probe"])

    assert result.exit_code == 0
    assert "launch_probe_ok:" in result.stdout
    assert "release_probe_ok:" in result.stdout
    assert "hint_count:" in result.stdout
    assert "command_count:" in result.stdout


def test_morph_adapter_checklist_reports_ok_status() -> None:
    result = runner.invoke(morph_app, ["checklist"])

    assert result.exit_code == 0
    assert "project_id: morph" in result.stdout
    assert "health: ok" in result.stdout
    assert "- profile_registry_alignment: True" in result.stdout
    assert "- ui_metadata_present: True (desktop=True, web=True)" in result.stdout
    assert "hint_count: 0" in result.stdout


def test_py_client_adapter_status_routes_to_project_status() -> None:
    result = runner.invoke(py_client_app, ["status", "--profile", "runtime-desktop"])

    assert result.exit_code == 0
    assert "project_id: py-client" in result.stdout
    assert "profile_id: runtime-desktop" in result.stdout
    assert "backend: conda" in result.stdout


def test_py_client_adapter_workspace_assets_surfaces_repo_specific_artifacts() -> None:
    result = runner.invoke(py_client_app, ["workspace-assets"])

    assert result.exit_code == 0
    assert "project_id: py-client" in result.stdout
    assert "frontend_dir_exists: True" in result.stdout
    assert "frontend_package_json_exists: True" in result.stdout
    assert "linux_packaging_script_exists: True" in result.stdout
    assert "release_packaging_doc_exists: True" in result.stdout
    assert "integration_matrix_exists: True" in result.stdout
    assert "django_dir_exists: True" in result.stdout
    assert "lowres_data_repo_exists: True" in result.stdout
    assert "lowres_data_integration_matrix_exists: True" in result.stdout


def test_py_client_adapter_lowres_data_readiness_reports_shared_root_alignment() -> None:
    result = runner.invoke(py_client_app, ["lowres-data-readiness"])

    assert result.exit_code == 0
    assert "project_id: py-client" in result.stdout
    assert "lowres_data_repo_exists: True" in result.stdout
    assert "lrl_trans_repo_exists: True" in result.stdout
    assert "bilingual_embeddings_repo_exists: True" in result.stdout
    assert "integration_matrix_exists: True" in result.stdout
    assert "artifact_inventory_exists: True" in result.stdout
    assert "frontend_bridge_exists: True" in result.stdout
    assert "integration_bridge_exists: True" in result.stdout
    assert "lowres_data_ready: True" in result.stdout
    assert "bk-py-client sync-frontend-bridges" in result.stdout
    assert "BHAASHIK_LOWRES_DATA_ROOT" in result.stdout


def test_py_client_adapter_lowres_data_inventory_dry_run() -> None:
    result = runner.invoke(py_client_app, ["lowres-data-inventory", "--kind", "model", "--present-only"])

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "format_lowres_data_inventory(" in result.stdout
    assert "present_only=True" in result.stdout
    assert "model" in result.stdout
    assert f"BHAASHIK_LOWRES_DATA_ROOT={Path.home() / 'nlp_resources'}" in result.stdout


def test_py_client_adapter_export_lowres_inventory_dry_run() -> None:
    result = runner.invoke(
        py_client_app,
        ["export-lowres-inventory", "--output", "src/frontend/public/custom-inventory.json"],
    )

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "src/scripts/export-lowres-inventory.py" in result.stdout
    assert "--output src/frontend/public/custom-inventory.json" in result.stdout
    assert f"BHAASHIK_LOWRES_DATA_ROOT={Path.home() / 'nlp_resources'}" in result.stdout


def test_py_client_adapter_export_integration_status_dry_run() -> None:
    result = runner.invoke(
        py_client_app,
        ["export-integration-status", "--output", "src/frontend/public/custom-status.json"],
    )

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "src/scripts/export-integration-status.py" in result.stdout
    assert "--output src/frontend/public/custom-status.json" in result.stdout
    assert f"BHAASHIK_LOWRES_DATA_ROOT={Path.home() / 'nlp_resources'}" in result.stdout


def test_py_client_adapter_sync_lowres_bridge_dry_run() -> None:
    result = runner.invoke(py_client_app, ["sync-lowres-bridge"])

    assert result.exit_code == 0
    assert "workflow_steps: 2" in result.stdout
    assert "step_1_label: refresh_artifact_inventory" in result.stdout
    assert "step_2_label: export_frontend_bridge" in result.stdout
    assert "scripts/generate_artifact_inventory.py" in result.stdout
    assert "src/scripts/export-lowres-inventory.py" in result.stdout
    assert "mode: dry-run" in result.stdout


def test_py_client_adapter_sync_frontend_bridges_dry_run() -> None:
    result = runner.invoke(py_client_app, ["sync-frontend-bridges"])

    assert result.exit_code == 0
    assert "workflow_steps: 3" in result.stdout
    assert "step_1_label: refresh_artifact_inventory" in result.stdout
    assert "step_2_label: export_lowres_inventory_bridge" in result.stdout
    assert "step_3_label: export_integration_status_bridge" in result.stdout
    assert "src/scripts/export-lowres-inventory.py" in result.stdout
    assert "src/scripts/export-integration-status.py" in result.stdout
    assert "mode: dry-run" in result.stdout


def test_py_client_adapter_frontend_build_dry_run() -> None:
    result = runner.invoke(py_client_app, ["frontend-build"])

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "pnpm --dir src/frontend build" in result.stdout


def test_py_client_adapter_package_linux_dry_run() -> None:
    result = runner.invoke(py_client_app, ["package-linux"])

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "bash src/scripts/package-linux.sh" in result.stdout


def test_py_client_adapter_package_windows_dry_run() -> None:
    result = runner.invoke(py_client_app, ["package-windows"])

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "pwsh -File src/scripts/package-windows.ps1" in result.stdout


def test_py_client_adapter_integration_diagnostics_dry_run() -> None:
    result = runner.invoke(py_client_app, ["integration-diagnostics"])

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "from bhaashik_py_client.services import IntegrationService" in result.stdout
    assert "PYTHONPATH=src" in result.stdout
    assert "BhaashikSSFPyAPI/src" in result.stdout
    assert "BhaashikPyAlign" in result.stdout


def test_py_client_adapter_integration_diagnostics_execute_uses_workspace_bootstrap() -> None:
    result = runner.invoke(py_client_app, ["integration-diagnostics", "--execute"])

    assert result.exit_code == 0
    assert "mode: execute" in result.stdout
    assert "ok: True" in result.stdout
    assert "Integration health" in result.stdout
    assert "BhaashikSSFPyAPI [OK]" in result.stdout
    assert "props_directory_exists: True" in result.stdout


def test_py_client_adapter_launch_shell_dry_run() -> None:
    result = runner.invoke(py_client_app, ["launch-shell"])

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "python -m bhaashik_py_client" in result.stdout
    assert "PYTHONPATH=src" in result.stdout
    assert "BhaashikSSFPyAPI/src" in result.stdout
    assert "BhaashikPyAlign" in result.stdout


def test_py_client_adapter_release_workflow_dry_run() -> None:
    result = runner.invoke(py_client_app, ["release-workflow", "--target", "windows"])

    assert result.exit_code == 0
    assert "workflow_steps: 2" in result.stdout
    assert "step_1_label: frontend-build" in result.stdout
    assert "pnpm --dir src/frontend build" in result.stdout
    assert "step_2_label: package-windows" in result.stdout
    assert "pwsh -File src/scripts/package-windows.ps1" in result.stdout
    assert "mode: dry-run" in result.stdout


def test_py_client_adapter_desktop_readiness_reports_repo_and_tool_state() -> None:
    result = runner.invoke(py_client_app, ["desktop-readiness"])

    assert result.exit_code == 0
    assert "project_id: py-client" in result.stdout
    assert "launch_entry_exists: True" in result.stdout
    assert "frontend_dir_exists: True" in result.stdout
    assert "fonts_dir_exists: True" in result.stdout
    assert "resources_dir_exists: True" in result.stdout
    assert "props_overrides_dir_exists: True" in result.stdout
    assert "release_packaging_doc_exists: True" in result.stdout
    assert "sibling_ssf_repo_exists: True" in result.stdout
    assert "sibling_pyalign_repo_exists: True" in result.stdout
    assert "tool_python: True" in result.stdout
    assert "launch_ready: True" in result.stdout
    assert "release_ready:" in result.stdout
    assert "hint_count:" in result.stdout
    assert "command_count:" in result.stdout


def test_py_client_adapter_launch_readiness_reports_targeted_checks() -> None:
    result = runner.invoke(py_client_app, ["launch-readiness"])

    assert result.exit_code == 0
    assert "project_id: py-client" in result.stdout
    assert "launch_entry_exists: True" in result.stdout
    assert "sibling_ssf_repo_exists: True" in result.stdout
    assert "launch_ready: True" in result.stdout
    assert "release_ready:" not in result.stdout
    assert "hint_count:" in result.stdout
    assert "command_count:" in result.stdout


def test_py_client_adapter_release_readiness_reports_targeted_checks() -> None:
    result = runner.invoke(py_client_app, ["release-readiness"])

    assert result.exit_code == 0
    assert "project_id: py-client" in result.stdout
    assert "frontend_dir_exists: True" in result.stdout
    assert "release_packaging_doc_exists: True" in result.stdout
    assert "tool_node:" in result.stdout
    assert "tool_corepack:" in result.stdout
    assert "tool_pnpm:" in result.stdout
    assert "module_pyside6:" in result.stdout
    assert "module_pyinstaller:" in result.stdout
    assert "release_ready:" in result.stdout
    assert "launch_ready:" not in result.stdout
    assert "hint_count:" in result.stdout
    assert "command_count:" in result.stdout
    assert "corepack prepare pnpm@10.7.0 --activate" in result.stdout


def test_py_client_adapter_launch_readiness_probe_reports_probe_check() -> None:
    result = runner.invoke(py_client_app, ["launch-readiness", "--probe"])

    assert result.exit_code == 0
    assert "launch_probe_ok:" in result.stdout
    assert "hint_count:" in result.stdout
    assert "command_count:" in result.stdout


def test_py_client_adapter_release_readiness_probe_reports_probe_check() -> None:
    result = runner.invoke(py_client_app, ["release-readiness", "--probe"])

    assert result.exit_code == 0
    assert "release_probe_ok:" in result.stdout
    assert "hint_count:" in result.stdout
    assert "command_count:" in result.stdout


def test_py_client_adapter_checklist_reports_ok_status() -> None:
    result = runner.invoke(py_client_app, ["checklist"])

    assert result.exit_code == 0
    assert "project_id: py-client" in result.stdout
    assert "health: ok" in result.stdout
    assert "- profile_registry_alignment: True" in result.stdout
    assert "- ui_metadata_present: True (desktop=True, web=False)" in result.stdout
    assert "hint_count: 0" in result.stdout


def test_py_client_adapter_install_dry_run_routes_to_shared_install_flow() -> None:
    result = runner.invoke(py_client_app, ["install", "--profile", "dev-conda"])

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "project_id: py-client" in result.stdout
    assert "profile_id: dev-conda" in result.stdout
