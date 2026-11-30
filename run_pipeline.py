#!/usr/bin/env python3
"""Read the selected production's authored episodes from the Studio workspace."""
import argparse

from pipeline.config import BASE_DIR
from pipeline.director_linter import DirectorLinter, tomllib
from pipeline.flow_engine import FlowEngine
from pipeline.h3_engine import H3Engine


def project_roots():
    roots = {}
    for root in [BASE_DIR, *sorted((BASE_DIR / "projects").glob("[!.]*"))]:
        facts = root / "fact_sheet.toml"
        if facts.is_file():
            with facts.open("rb") as f:
                key = tomllib.load(f)["project"]["id"]
            if key in roots:
                raise ValueError(f"重复的项目编号 {key}")
            roots[key] = root
    return roots


def run(args, roots):
    if args.list:
        for project, root in roots.items():
            for manifest in sorted((root / "episodes").glob("*/movie.toml")):
                with manifest.open("rb") as f:
                    print(project, manifest.parent.name, tomllib.load(f)["title"])
        return 0
    selected = args.project
    if selected is None:
        active = BASE_DIR / ".active_project"
        selected = active.read_text().strip() if active.exists() else next(iter(roots))
    root = roots[selected]
    if args.engine == "h3":
        engine = H3Engine(base_dir=root)
    else:
        engine = FlowEngine(project_dir=root)
    if args.status:
        if args.engine == "h3":
            print(engine.check_system())
        else:
            print(engine.check_auth())
            print(engine.get_credits())
        return 0
    if args.login:
        return FlowEngine().trigger_login(browser=args.browser)
    if args.clip:
        result = FlowEngine().generate_single_clip(args.clip, out_dir=root / "output" / "raw_clips")
        print(result["output"] or result["error"])
        return 0 if result["success"] else 1
    episode = next((n for n in (args.lint_ep, args.build_ep, args.preview_ep, args.render_ep) if n is not None), 1)
    matches = sorted((root / "episodes").glob(f"ep{episode:02d}_*/movie.toml"))
    if len(matches) != 1:
        raise ValueError(f"{selected} 第 {episode} 集应当有一个现行剧本，找到 {len(matches)} 个")
    manifest = matches[0]
    with manifest.open("rb") as f:
        scene_list = tomllib.load(f)["scenes"]
    if not scene_list:
        raise ValueError(f"{manifest} 未包含分镜")
    report = DirectorLinter(root / "fact_sheet.toml").lint_manifest(manifest)
    print(report.format_report())
    if not report.passed:
        return 1
    if args.build_ep is not None or args.lint_ep is not None:
        print(manifest)
        return 0
    if args.preview_ep is not None and args.engine == "flow":
        for scene in scene_list:
            print(f"{scene['id']}  {scene['duration']}s  {scene['ref_image']}  {scene['action']}")
        return 0
    output = root / "output" / "raw_clips" / manifest.parent.name
    options = dict(out_dir=output, dry_run=args.preview_ep is not None, stitch=not args.test_shot)
    if args.test_shot:
        if args.engine != "h3":
            raise ValueError("--test-shot 适用于 H3")
        options.update(max_scenes=1, duration_override=5)
    result = engine.run_movie_project(manifest, **options)
    print(result.get("stderr") or result.get("error") or result.get("stdout") or "")
    return 0 if result["success"] else 1


def main(argv=None):
    parser = argparse.ArgumentParser(description="当前项目的剧本、分镜与试演入口")
    roots = project_roots()
    parser.add_argument("--project", choices=sorted(roots), help="默认使用 Studio 当前项目")
    parser.add_argument("--engine", choices=["flow", "h3"], default="flow")
    parser.add_argument("--browser", choices=["auto", "chrome", "internal"], default="internal")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--list", action="store_true")
    mode.add_argument("--status", action="store_true")
    mode.add_argument("--login", action="store_true")
    mode.add_argument("--clip", metavar="PROMPT")
    mode.add_argument("--test-shot", action="store_true")
    for flag in ("lint", "build", "preview", "render"):
        mode.add_argument(f"--{flag}-ep", type=int, metavar="N")
    args = parser.parse_args(argv)
    try:
        return run(args, roots)
    except (KeyError, ValueError, OSError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    raise SystemExit(main())
