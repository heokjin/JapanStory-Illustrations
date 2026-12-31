#!/usr/bin/env python3
"""Validate public picture content and its Android offline copies."""
import argparse
import json
import re
import shutil
from functools import lru_cache
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
LANGUAGES = "en ko ar zh cs nl fi fr he hi hu id it ja nb pl pt ro ru sk es th tr uk vi".split()
BASE = dict(move=16, daily=16, give=12, change=20, contrast=16, space=12, sound=20)
KINDS = {"review", "comparison", "grammar"}
errors = []


def check(condition, location, message):
    if not condition:
        errors.append(f"{location}: {message}")
    return condition


def load(path):
    try:
        if path.stat().st_size > 8 * 1024 * 1024:
            raise ValueError("JSON exceeds 8 MiB")
        data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)
        if not isinstance(data, dict):
            raise ValueError("expected JSON object")
        return data
    except (OSError, ValueError) as exc:
        errors.append(f"{path}: {exc}")
        return {}


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key {key}")
        result[key] = value
    return result


def text(value):
    return isinstance(value, str) and 0 < len(value.strip()) and len(value) <= 500


def translations(value, location):
    if not check(isinstance(value, dict), location, "expected translation object"):
        return
    for lang in LANGUAGES:
        check(text(value.get(lang)), f"{location}/{lang}", "missing or invalid translation")
    for tag, translation in value.items():
        check(isinstance(tag, str) and text(translation), f"{location}/{tag}", "invalid translation")


def assembles(answer, parts):
    @lru_cache(None)
    def match(offset, remaining):
        if not remaining:
            return offset == len(answer)
        return any(answer.startswith(parts[i], offset) and
                   match(offset + len(parts[i]), tuple(j for j in remaining if j != i))
                   for i in remaining)
    return match(0, tuple(range(len(parts)))) if len(answer) == sum(map(len, parts)) else False


def picture_file(path, location):
    try:
        if not 0 < path.stat().st_size <= 4 * 1024 * 1024:
            raise ValueError("outside 4 MiB size limit")
        with Image.open(path) as img:
            if img.format != "WEBP" or not all(1 <= n <= 4096 for n in img.size):
                raise ValueError("expected WebP, max 4096×4096")
            img.load()
    except (OSError, ValueError) as exc:
        errors.append(f"{location}: {path}: {exc}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--app", type=Path, default=ROOT.parent / "StudioJa")
    parser.add_argument("--sync-bundled", action="store_true")
    parser.add_argument("--baseline", action="store_true", help="check initial counts (optional)")
    args = parser.parse_args()
    assets = args.app / "app/src/main/assets"
    illustrations = assets / "illustrations"
    words = {(unit["id"], w["id"], w["lemma"], w["reading"])
             for unit in load(assets / "word-study.json").get("units", []) for w in unit["words"]}
    manifest = load(ROOT / "manifest.json")
    check(manifest.get("schema") == manifest.get("minReader") == 1 and
          manifest.get("contentId") == "japan-story-pictures", "manifest.json", "invalid header")
    sources = manifest.get("bundled")
    check(sources == {k: f"bundled/{k}.json" for k in ("move", "daily")},
          "manifest.json/bundled", "invalid bundled paths")
    for path in ROOT.glob("*/lessons.json"):
        check(bool(re.fullmatch(r"[a-z][a-z0-9_-]{0,47}", path.parent.name))
              and path.parent.name not in {"move", "daily", "bundled", "extensions"},
              path, "invalid or reserved topic path")
    remote = {p.parent.name: p for p in ROOT.glob("*/lessons.json")
              if re.fullmatch(r"[a-z][a-z0-9_-]{0,47}", p.parent.name)
              and p.parent.name not in ("move", "daily")}
    counts, free_counts, ids = {}, {}, set()
    orders = set()
    grammar_targets = []
    grammar_ids = {}
    comparison_ids = {}
    pictures = {}
    comparison_groups = set()
    question_ids = set()
    comparison_counts = {}
    bundled_comparisons = {}
    bundled_grammars = {}
    grammar_counts = {}
    grammar_refs = set()
    grammar_rules = {}
    for topic, path in {**remote, **{k: ROOT / f"bundled/{k}.json" for k in ("move", "daily")}}.items():
        built = topic in ("move", "daily")
        data = load(path)
        check(data.get("schema") == 1 and type(data.get("order")) is int, path, "invalid schema/order")
        order = data.get("order")
        if type(order) is int:
            check(order > 0 and order not in orders, path, "invalid or duplicate order")
            orders.add(order)
        translations(data.get("title"), f"{path}/title")
        rows = data.get("items")
        if not check(isinstance(rows, list) and 1 <= len(rows) <= 1000, path, "invalid items"):
            continue
        counts[topic], free_counts[topic] = len(rows), 0
        filenames = set()
        for index, row in enumerate(rows):
            loc = f"{path}/items/{index}"
            if not check(isinstance(row, dict), loc, "expected object"):
                continue
            image = row.get("image")
            if not check(isinstance(image, str) and re.fullmatch(r"[a-z0-9_-]{1,120}\.webp", image), loc, "invalid image path"):
                continue
            key = f"{topic}/{image}"
            loc += f" ({key})"
            check(key not in ids, loc, "duplicate picture ID")
            ids.add(key)
            pictures[key] = row
            filenames.add(image)
            picture_file((illustrations / topic if built else path.parent) / image, loc)
            translations(row.get("meaning"), f"{loc}/meaning")
            for field in ("word", "reading", "sentence"):
                check(text(row.get(field)), f"{loc}/{field}", "invalid text")
            parts, sentence = row.get("parts"), row.get("sentence")
            valid_parts = check(isinstance(parts, list) and 2 <= len(parts) <= 20 and
                                all(text(p) for p in parts) and isinstance(sentence, str) and
                                "".join(parts) == sentence.removesuffix("。"), loc, "invalid sentence tiles")
            alternatives = row.get("alsoAccept", [])
            check(isinstance(alternatives, list) and all(text(a) for a in alternatives)
                  and len(set(alternatives)) == len(alternatives)
                  and (not valid_parts or all(assembles(a, parts) for a in alternatives)),
                  loc, "invalid alternate answers")
            if "unit" in row or "wordId" in row:
                check((row.get("unit"), row.get("wordId"), row.get("word"), row.get("reading")) in words,
                      loc, "invalid vocabulary reference")
            if "free" in row:
                check(type(row["free"]) is bool, loc, "free must be boolean")
            if "compare" in row:
                check(text(row["compare"]), loc, "invalid compare group")
            free_counts[topic] += int(built or row.get("free") is True)
        if not built:
            check(filenames == {p.name for p in path.parent.glob("*.webp")}, path, "missing or orphan image")
        if built:
            copy = illustrations / f"{topic}.json"
            check(filenames == {p.name for p in (illustrations / topic).glob("*.webp")},
                  path, "bundled IDs differ from installed image set")
            if not args.sync_bundled:
                check(copy.is_file() and copy.read_bytes() == path.read_bytes(), copy, "bundled copy differs")
    extensions = manifest.get("extensions")
    seen = set()
    review_targets = set()
    if check(isinstance(extensions, list), "manifest.json/extensions", "expected array"):
        for i, item in enumerate(extensions):
            loc = f"manifest.json/extensions/{i}"
            if not check(isinstance(item, dict), loc, "expected object"):
                continue
            identifier, kind = item.get("id"), item.get("type")
            if not check(isinstance(identifier, str) and re.fullmatch(r"[a-z][a-z0-9_-]{0,95}", identifier)
                         and identifier not in seen and isinstance(kind, str) and kind in KINDS, loc, "invalid/duplicate extension ID or type"):
                continue
            seen.add(identifier)
            path = f"extensions/{kind}/{identifier}.json"
            if not check(item.get("path") == path and item.get("schema") == item.get("minReader") == 1,
                         loc, "invalid path or compatibility"):
                continue
            payload = load(ROOT / path)
            check(payload.get("schema") == 1 and payload.get("id") == identifier, path, "invalid payload header")
            translations(payload.get("title"), f"{path}/title")
            refs = payload.get("pictureRefs")
            check(isinstance(refs, list) and bool(refs) and all(isinstance(r, str) and r in ids for r in refs)
                  and len(set(refs)) == len(refs), path, "invalid picture references")
            if kind == "review" and "exercise" in payload:
                check(payload.get("exercise") in {"choose", "listen", "build"}, path, "invalid review exercise")
                check(refs == [payload.get("pictureId")], path, "review reference mismatch")
                translations(payload.get("hint"), f"{path}/hint")
                target = (str(payload.get("pictureId")), str(payload.get("exercise")))
                check(target not in review_targets, path, "duplicate review hint target")
                review_targets.add(target)
            if kind == "comparison":
                topic, group = payload.get("topicId"), payload.get("compare")
                if not check(isinstance(topic, str) and isinstance(group, str) and bool(group),
                             path, "invalid comparison topic/group"):
                    continue
                group_key = (topic, group)
                members = {key for key, row in pictures.items()
                           if key.split("/")[0] == topic and str(row.get("compare", "")) == group}
                check(isinstance(group, str) and bool(group) and len(members) >= 2
                      and isinstance(refs, list) and all(isinstance(ref, str) for ref in refs) and set(refs) == members, path, "invalid comparison group")
                check(group_key not in comparison_groups, path, "duplicate comparison group")
                comparison_groups.add(group_key)
                if topic in {"move", "daily"}:
                    bundled_comparisons[identifier] = {"type": kind, "path": path, "payload": payload}
                translations(payload.get("explanation"), f"{path}/explanation")
                scenes = payload.get("scenes")
                if check(isinstance(scenes, list) and all(isinstance(scene, dict) for scene in scenes), path, "invalid scenes"):
                    scene_refs = [scene.get("pictureId") for scene in scenes]
                    if not check(all(isinstance(ref, str) for ref in scene_refs), path, "invalid scene reference"):
                        continue
                    check(len(scene_refs) == len(members) and set(scene_refs) == members, path, "duplicate or missing scene")
                    for scene in scenes:
                        highlight = scene.get("highlight")
                        sentence = pictures.get(scene.get("pictureId"), {}).get("sentence", "")
                        check(isinstance(highlight, list) and bool(highlight) and all(text(h) and h in sentence for h in highlight)
                              and len(set(highlight)) == len(highlight), path, "invalid highlight")
                mode = payload.get("mode")
                check(mode in {"listen", "sentence", "explain"}, path, "invalid comparison mode")
                if mode == "explain":
                    check("question" not in payload, path, "explanation cannot have a graded question")
                else:
                    question = payload.get("question", {})
                    if check(isinstance(question, dict), path, "invalid question"):
                        qid, options, answer = question.get("id"), question.get("options"), question.get("answerId")
                        check(isinstance(qid, str) and bool(re.fullmatch(r"[a-z][a-z0-9_-]{0,95}", qid))
                              and qid != "base" and qid not in question_ids, path, "invalid or duplicate question ID")
                        if isinstance(qid, str):
                            question_ids.add(qid)
                        check(isinstance(options, list) and all(isinstance(option, str) for option in options)
                              and len(options) == len(members) and set(options) == members
                              and answer in options, path, "duplicate/missing option or answer")
                        check(len({pictures[key]["sentence"] for key in members}) == len(members),
                              path, "duplicate option sentence")
                comparison_ids[identifier] = {"mode": mode, "questionId": payload.get("question", {}).get("id") if isinstance(payload.get("question", {}), dict) else None}
                free = all(key.split("/")[0] in {"move", "daily"} or pictures[key].get("free") is True for key in members)
                comparison_counts[(mode, free)] = comparison_counts.get((mode, free), 0) + 1
            if kind == "grammar":
                rules = payload.get("rules", {})
                questions = payload.get("questions", [])
                if not check(isinstance(rules, dict) and isinstance(questions, list) and questions,
                             path, "invalid grammar rules/questions"):
                    continue
                for rule, values in rules.items():
                    if not check(isinstance(values, dict), path, "invalid grammar rule"):
                        continue
                    check(rule not in grammar_rules or grammar_rules[rule] == values, path, "inconsistent shared grammar rule")
                    grammar_rules[rule] = values
                    for field in ("instruction", "explanation"):
                        translations(values.get(field), f"{path}/rules/{rule}/{field}")
                        localized = values.get(field)
                        if isinstance(localized, dict):
                            check(all(localized.get(lang) != localized.get("en") for lang in LANGUAGES if lang != "en"),
                                  path, "English copied into grammar rule translation")
                actual_refs = set()
                for q in questions:
                    if not check(isinstance(q, dict), path, "invalid grammar question"):
                        continue
                    ref, qid = q.get("pictureId"), q.get("id")
                    check(ref in ids, path, "unknown grammar picture")
                    actual_refs.add(ref)
                    grammar_refs.add(ref)
                    grammar_targets.append(ref)
                    grammar_ids[ref] = qid
                    check(isinstance(qid, str) and bool(re.fullmatch(r"[a-z][a-z0-9_-]{0,95}", qid))
                          and qid != "base" and qid not in question_ids, path, "invalid grammar ID")
                    question_ids.add(qid)
                    check(q.get("ruleId") in rules, path, "unknown grammar rule")
                    for field in ("context", "translation"):
                        localized = q.get(field)
                        translations(localized, f"{path}/{qid}/{field}")
                        if isinstance(localized, dict):
                            check(all(localized.get(lang) != localized.get("en") for lang in LANGUAGES if lang != "en"),
                                  path, "English copied into grammar question translation")
                    sentence, accepted = q.get("sentence"), q.get("accepted")
                    if not check(text(sentence) and sentence.endswith("。") and text(q.get("reading"))
                                 and isinstance(accepted, list) and accepted and all(text(a) and not a.endswith("。") for a in accepted)
                                 and len(set(accepted)) == len(accepted) and sentence[:-1] in accepted,
                                 path, "invalid grammar answer"):
                        continue
                    fmt, prompt, options, parts = (q.get(k) for k in ("format", "prompt", "options", "parts"))
                    if fmt == "build":
                        check(prompt == "" and options == [] and isinstance(parts, list) and 2 <= len(parts) <= 20
                              and all(text(p) for p in parts) and all(assembles(a, parts) for a in accepted),
                              path, "invalid grammar assembly")
                    else:
                        if check(fmt in {"blank", "choice"} and isinstance(prompt, str) and prompt.count("＿") == 1
                                 and parts == [] and isinstance(options, list) and len(options) >= 2
                                 and all(text(o) for o in options) and len(set(options)) == len(options),
                                 path, "invalid grammar choices"):
                            possible = {prompt.replace("＿", o) for o in options}
                            check(set(accepted) <= possible and bool(possible - set(accepted)), path, "invalid grammar choices/answers")
                    topic = str(ref).split("/")[0]
                    grammar_counts[topic] = grammar_counts.get(topic, 0) + 1
                check(actual_refs == set(refs), path, "grammar reference mismatch")
                if actual_refs and all(r.split("/")[0] in ("move", "daily") for r in actual_refs):
                    bundled_grammars[identifier] = {"type": kind, "path": path, "payload": payload}
    expected_groups = {(key.split("/")[0], str(row["compare"])) for key, row in pictures.items() if row.get("compare")}
    check(grammar_refs == ids and len(grammar_targets) == len(ids), "coverage",
          "grammar must target each picture exactly once")
    check(comparison_groups == expected_groups, "coverage", "comparison registration differs from lessons")
    for topic in counts.keys() - BASE.keys():
        groups = {group for owner, group in expected_groups if owner == topic}
        check(counts[topic] == 12 and free_counts[topic] == 2 and len(groups) == 6,
              topic, "expanded topic requires 12 pictures, 2 free and 6 comparison groups")
    for topic, group in expected_groups:
        members = [key for key, row in pictures.items()
                   if key.split("/")[0] == topic and row.get("compare") == group]
        free = [key for key in members if topic in ("move", "daily") or pictures[key].get("free") is True]
        if topic not in BASE:
            check(len(members) == 2, f"{topic}/{group}", "expanded comparison must be a pair")
        check(not free or len(free) == len(members), f"{topic}/{group}", "incomplete free comparison group")
    registered_paths = {entry.get("path") for entry in extensions if isinstance(entry, dict)} if isinstance(extensions, list) else set()
    actual_paths = {p.relative_to(ROOT).as_posix() for p in (ROOT / "extensions").rglob("*.json")}
    check(registered_paths == actual_paths, "coverage", "missing or unregistered extension files")
    remote_images = {p.relative_to(ROOT).as_posix()
                     for folder in ROOT.iterdir() if folder.is_dir() and folder.name != ".git"
                     for p in folder.rglob("*") if p.is_file() and p.suffix.lower() == ".webp"}
    remote_images.update(p.name for p in ROOT.iterdir() if p.is_file() and p.suffix.lower() == ".webp")
    check(remote_images == {key for key in ids if key.split("/")[0] not in ("move", "daily")},
          "coverage", "missing or orphan remote images")
    original = load(ROOT / "tools/baseline-ids.json")
    for key, expected in original.get("pictures", {}).items():
        row = pictures.get(key)
        check(row is not None and {
            "free": key.split("/")[0] in ("move", "daily") or row.get("free") is True,
            "compare": row.get("compare")
        } == expected, key, "original picture ID/free/compare changed")
    for key, identifier in original.get("grammar", {}).items():
        check(grammar_ids.get(key) == identifier, key, "original grammar ID changed")
    for identifier, expected in original.get("comparisons", {}).items():
        check(comparison_ids.get(identifier) == expected, identifier, "original comparison ID/mode/question changed")
    if args.baseline:
        check(len(comparison_groups) == 48, "baseline", "comparison count differs")
        check(sum(value for (mode, free), value in comparison_counts.items() if free) == 17,
              "baseline", "free comparison count differs")
        check(counts == BASE and sum(free_counts.values()) == 49, "baseline", f"{counts}, free={free_counts}")
    bundled_comparison_copy = illustrations / "comparisons.json"
    expected_copy = json.dumps(bundled_comparisons, ensure_ascii=False, indent=2) + "\n"
    if not args.sync_bundled:
        check(bundled_comparison_copy.is_file() and bundled_comparison_copy.read_text(encoding="utf-8") == expected_copy,
              bundled_comparison_copy, "bundled comparison copy differs")
    grammar_copy = illustrations / "grammars.json"
    grammar_data = json.dumps(bundled_grammars, ensure_ascii=False, indent=2) + "\n"
    if not args.sync_bundled:
        check(grammar_copy.is_file() and grammar_copy.read_text(encoding="utf-8") == grammar_data,
              grammar_copy, "bundled grammar copy differs")
    if errors:
        print("\n".join(errors))
        return 1
    if args.sync_bundled:
        for topic in ("move", "daily"):
            shutil.copyfile(ROOT / f"bundled/{topic}.json", illustrations / f"{topic}.json")
        bundled_comparison_copy.write_text(expected_copy, encoding="utf-8")
        grammar_copy.write_text(grammar_data, encoding="utf-8")
    print(f"OK: {counts}; {sum(counts.values())} pictures, {sum(free_counts.values())} free; {len(LANGUAGES)} languages")
    print(f"Comparison groups by (mode, free): {comparison_counts}")
    print(f"Grammar questions: {grammar_counts}; {len(grammar_refs)} pictures")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
