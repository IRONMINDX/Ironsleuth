"""Minimal Androguard adapter for decoding an APK Android manifest."""

from pathlib import Path


class ManifestParsingError(ValueError):
    """Raised when Androguard cannot decode an APK's Android manifest."""


def decode_android_manifest(apk_path: Path) -> str:
    """Return decoded AndroidManifest.xml text for an APK path.

    The returned value is a plain string so Androguard objects do not become
    part of IronSleuth's internal data model.
    """
    try:
        apk = _load_apk(apk_path)
        manifest = apk.get_android_manifest_axml()
        if manifest is None:
            raise ManifestParsingError(
                "APK does not contain a readable AndroidManifest.xml"
            )
        if not manifest.is_valid():
            raise ManifestParsingError("Androguard could not decode AndroidManifest.xml")
        return manifest.get_xml().decode("utf-8")
    except ManifestParsingError:
        raise
    except Exception as exc:
        raise ManifestParsingError(
            f"Androguard failed to parse Android manifest in {apk_path}: {exc}"
        ) from exc


def _load_apk(apk_path: Path) -> object:
    """Load an APK through Androguard while keeping the import lazy for tests."""
    from androguard.core.apk import APK

    return APK(str(apk_path), skip_analysis=False)
