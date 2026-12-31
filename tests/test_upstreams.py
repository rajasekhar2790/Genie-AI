import importlib.util
from pathlib import Path
import io
import zipfile
import pytest

ROOT=Path(__file__).resolve().parents[1]

def import_script(name):
    spec=importlib.util.spec_from_file_location(name,ROOT/'scripts'/f'{name}.py')
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_commit_checker_reports_updates_and_baselines():
    script=import_script('check_upstreams')
    assert len(script.run(lambda _: 'f'*40))==27
    result=script.run(lambda _: 'e'*40)
    assert result[0]['state']=='baseline_needed'
    assert 'review-only' in script.markdown(result)


def test_accept_requires_review_and_sha(tmp_path,monkeypatch):
    script=import_script('accept_upstream')
    with pytest.raises(ValueError): script.accept('openjarvis','c'*40,False)
    with pytest.raises(ValueError): script.accept('openjarvis','short',True)


def test_zip_stage_protects_paths_and_blocks_copyleft():
    script=import_script('stage_upstream')
    with pytest.raises(ValueError):script.stage('voicestudio','a'*40,include_code=True)
    with pytest.raises(ValueError):script.stage('vaul','a'*40,include_code=True)
    blob=io.BytesIO()
    with zipfile.ZipFile(blob,'w') as z:
        z.writestr('repo/../../bad','malicious')
    with zipfile.ZipFile(io.BytesIO(blob.getvalue())) as z:
        with pytest.raises(ValueError): script.safe_extract_zip(z,Path('/tmp'),True)
    blob=io.BytesIO()
    with zipfile.ZipFile(blob,'w') as z:
        z.writestr('repo/README.md','# safe document')
        z.writestr('repo/bad.sh','echo run')
    with zipfile.ZipFile(io.BytesIO(blob.getvalue())) as z:
        import tempfile
        with tempfile.TemporaryDirectory() as dest:
            copied=script.safe_extract_zip(z,Path(dest),False)
            assert copied==['README.md']
            assert not (Path(dest)/'bad.sh').exists()


def test_scheduled_checker_runs_without_site_packages():
    """The scheduled runner has Python but no installed API dependencies."""
    import subprocess
    import sys
    subprocess.run(
        [sys.executable, '-I', '-S', 'scripts/check_upstreams.py', '--help'],
        cwd=ROOT, check=True, capture_output=True, text=True,
    )
