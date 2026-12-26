"""
스캔 프리셋 관리자
스캔 설정을 프리셋으로 저장/로드하는 기능을 제공합니다.
"""

import json
import os
from datetime import datetime
from typing import Any


class PresetManager:
    """스캔 프리셋 관리 클래스"""

    DEFAULT_PRESET_DIR = os.path.join(
        os.path.expanduser("~"), ".pyduplicatefinder", "presets"
    )
    SCHEMA_VERSION = 2

    def __init__(self, preset_dir: str | None = None):
        """
        Args:
            preset_dir: 프리셋 저장 디렉토리 (기본값: ~/.pyduplicatefinder/presets)
        """
        self.preset_dir = preset_dir or self.DEFAULT_PRESET_DIR
        os.makedirs(self.preset_dir, exist_ok=True)

    def _get_preset_path(self, name: str) -> str | None:
        """프리셋 파일 경로 반환 (이름이 비면 None)"""
        # 파일명에 사용할 수 없는 문자 제거
        safe_name = "".join(
            c for c in str(name or "") if c.isalnum() or c in (" ", "-", "_")
        ).strip()
        if not safe_name:
            return None
        return os.path.join(self.preset_dir, f"{safe_name}.json")

    def save_preset(self, name: str, config: dict[str, Any]) -> bool:
        """
        프리셋 저장

        Args:
            name: 프리셋 이름
            config: 설정 딕셔너리

        Returns:
            성공 여부
        """
        try:
            preset_data = {
                "name": name,
                "created_at": datetime.now().isoformat(),
                "schema_version": self.SCHEMA_VERSION,
                "config": config,
            }

            path = self._get_preset_path(name)
            if not path:
                return False
            with open(path, "w", encoding="utf-8") as f:
                json.dump(preset_data, f, ensure_ascii=False, indent=2)

            return True
        except Exception as e:
            print(f"Error saving preset: {e}")
            return False

    def load_preset(self, name: str) -> dict[str, Any] | None:
        """
        프리셋 로드

        Args:
            name: 프리셋 이름

        Returns:
            설정 딕셔너리 또는 None
        """
        try:
            path = self._get_preset_path(name)
            if not path or not os.path.exists(path):
                return None

            with open(path, encoding="utf-8") as f:
                preset_data = json.load(f)

            loaded_config = (
                preset_data.get("config", {}) if isinstance(preset_data, dict) else {}
            )
            loaded_config = loaded_config if isinstance(loaded_config, dict) else {}

            # Merge with defaults for schema upgrade/backward compatibility.
            default = get_default_config()
            default.update(loaded_config)
            return default
        except Exception as e:
            print(f"Error loading preset: {e}")
            return None

    def delete_preset(self, name: str) -> bool:
        """
        프리셋 삭제

        Args:
            name: 프리셋 이름

        Returns:
            성공 여부
        """
        try:
            path = self._get_preset_path(name)
            if not path:
                return False
            if os.path.exists(path):
                os.remove(path)
                return True
            return False
        except Exception as e:
            print(f"Error deleting preset: {e}")
            return False

    def list_presets(self) -> list[dict[str, Any]]:
        """
        모든 프리셋 목록 반환

        Returns:
            [{'name': ..., 'created_at': ..., 'path': ...}, ...]
        """
        presets = []
        try:
            for filename in os.listdir(self.preset_dir):
                if filename.endswith(".json"):
                    path = os.path.join(self.preset_dir, filename)
                    try:
                        with open(path, encoding="utf-8") as f:
                            data = json.load(f)
                            presets.append(
                                {
                                    "name": data.get("name", filename[:-5]),
                                    "created_at": data.get("created_at", ""),
                                    "path": path,
                                }
                            )
                    except Exception:
                        continue
        except Exception:
            pass

        # 생성일 기준 정렬
        presets.sort(key=lambda x: x.get("created_at", ""), reverse=True)
        return presets

    def get_preset_names(self) -> list[str]:
        """프리셋 이름 목록만 반환"""
        return [p["name"] for p in self.list_presets()]

    def export_preset(self, name: str, export_path: str) -> bool:
        """
        프리셋을 외부 파일로 내보내기

        Args:
            name: 프리셋 이름
            export_path: 내보낼 파일 경로

        Returns:
            성공 여부
        """
        try:
            src_path = self._get_preset_path(name)
            if not src_path or not os.path.exists(src_path):
                return False

            import shutil

            shutil.copy(src_path, export_path)
            return True
        except Exception as e:
            print(f"Error exporting preset: {e}")
            return False

    def import_preset(self, import_path: str) -> str | None:
        """
        외부 파일에서 프리셋 가져오기

        Args:
            import_path: 가져올 파일 경로

        Returns:
            가져온 프리셋 이름 또는 None
        """
        try:
            with open(import_path, encoding="utf-8") as f:
                data = json.load(f)

            name = data.get("name", os.path.basename(import_path)[:-5])
            config = data.get("config", {})

            if self.save_preset(name, config):
                return name
            return None
        except Exception as e:
            print(f"Error importing preset: {e}")
            return None

    def preset_exists(self, name: str) -> bool:
        """프리셋 존재 여부 확인"""
        path = self._get_preset_path(name)
        return bool(path) and os.path.exists(path)


def get_default_config() -> dict[str, Any]:
    """기본 스캔 설정 반환"""
    return {
        "folders": [],
        "extensions": "",
        "min_size_kb": 0,
        "protect_system": True,
        "byte_compare": False,
        "same_name": False,
        "name_only": False,
        "skip_hidden": False,
        "follow_symlinks": False,
        "include_patterns": [],
        "exclude_patterns": [],
        "use_similar_image": False,
        "use_mixed_mode": False,
        "detect_duplicate_folders": False,
        "incremental_rescan": False,
        "baseline_session_id": 0,
        "similarity_threshold": 0.9,
        "use_trash": False,
        "selection_policy": "smart",
        "compare_mode": "none",
        "folder_roles": {},
        "use_similar_document": False,
        "document_similarity_threshold": 0.9,
        "watch_mode": False,
        "apply_exemptions": True,
        "post_cleanup_empty_dirs": False,
    }
