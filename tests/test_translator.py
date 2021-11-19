import sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from watcher import load_processed_urls, save_processed_urls

def test_watcher_state_saving(tmp_path):
    state_file = tmp_path / "test_state.json"
    urls = {"http://test.com/1", "http://test.com/2"}
    
    save_processed_urls(state_file, urls)
    assert state_file.exists()
    
    loaded = load_processed_urls(state_file)
    assert len(loaded) == 2
    assert "http://test.com/1" in loaded
