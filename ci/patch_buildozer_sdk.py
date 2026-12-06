from pathlib import Path


def main():
    import sys

    site_packages = Path(sys.prefix) / "lib"
    matches = list(site_packages.glob("python*/site-packages/buildozer/targets/android.py"))
    if len(matches) != 1:
        raise SystemExit(f"Expected one Buildozer android.py under {site_packages}; found {matches}")
    target = matches[0]

    source = target.read_text(encoding="utf-8")
    old = '''        latest_v_build_tools = sorted(available_v_build_tools)[-1]\n'''
    new = '''        # Do not automatically select preview Android Build Tools (for example 38.0.0rc1).\n        stable_build_tools = [v for v in available_v_build_tools if not v.is_prerelease]\n        if not stable_build_tools:\n            raise BuildozerException("No stable Android Build Tools packages are available")\n        latest_v_build_tools = sorted(stable_build_tools)[-1]\n'''
    if new in source:
        print(f"Stable Build Tools filter already applied to {target}")
        return
    if source.count(old) != 1:
        raise SystemExit(f"Expected exactly one Build Tools selection in {target}; refusing unsafe patch")
    target.write_text(source.replace(old, new), encoding="utf-8")
    print(f"Applied stable Build Tools filter to {target}")


if __name__ == "__main__":
    main()
